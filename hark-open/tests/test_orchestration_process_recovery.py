import os
import subprocess
import sys
import tempfile
import time
import unittest

from agent.orchestration import TaskStore


class ProcessRecoveryTests(unittest.TestCase):
    def test_sigkill_worker_then_restart_recovers_sqlite_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "tasks.sqlite")
            entered = os.path.join(tmp, "entered")
            store = TaskStore(db)
            task, _ = store.create(
                "engineering", "Crash recovery",
                {"message": "resume after worker crash"}, "test-owner",
                max_attempts=3
            )
            env = dict(os.environ)
            env["ORCHESTRATION_DB"] = db
            worker = """
import os, time
from agent.orchestration import TaskStore
class BlockingAgent:
    def __init__(self, marker): self.marker = marker
    def run(self, prompt, cancel_check=None):
        with open(self.marker, "w") as f: f.write("claimed")
        while True: time.sleep(0.05)
TaskStore(os.environ["ORCHESTRATION_DB"]).run_once(
    lambda task: BlockingAgent(os.environ["RECOVERY_MARKER"]),
    os.environ["RECOVERY_TASK_ID"])
"""
            env["RECOVERY_MARKER"] = entered
            env["RECOVERY_TASK_ID"] = task["id"]
            proc = subprocess.Popen([sys.executable, "-c", worker], env=env)
            try:
                deadline = time.time() + 10
                while not os.path.exists(entered) and time.time() < deadline:
                    if proc.poll() is not None:
                        self.fail("worker exited before claiming task")
                    time.sleep(0.02)
                self.assertTrue(os.path.exists(entered), "worker never claimed task")
                self.assertEqual(store.get(task["id"])["status"], "running")
                proc.kill()
                proc.wait(timeout=5)
                self.assertEqual(store.get(task["id"])["status"], "running")

                recovery = """
import json, os
from agent.orchestration import TaskStore
class RecoveryAgent:
    def run(self, prompt, cancel_check=None): return "resumed:" + prompt
store = TaskStore(os.environ["ORCHESTRATION_DB"])
recovered = store.recover_interrupted()
task_id = os.environ["RECOVERY_TASK_ID"]
result = store.run_once(lambda task: RecoveryAgent(), task_id)
print(json.dumps({"recovered": recovered, "result": result}))
"""
                completed = subprocess.run(
                    [sys.executable, "-c", recovery], env=env, cwd=os.getcwd(),
                    capture_output=True, text=True, timeout=10
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(store.get(task["id"])["status"], "succeeded")
                self.assertEqual(store.get(task["id"])["result"]["reply"],
                                 "resumed:resume after worker crash")
                events = [e["event"] for e in store.events(task["id"])]
                self.assertIn("worker_recovered", events)
                self.assertEqual(events[-1], "succeeded")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
