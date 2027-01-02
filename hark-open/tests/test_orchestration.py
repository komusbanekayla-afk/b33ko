import os
import tempfile
import unittest
from agent.orchestration import TaskStore


class FakeAgent:
    def __init__(self, outcome="ok"):
        self.outcome = outcome
    def run(self, prompt, cancel_check=None):
        if cancel_check and cancel_check():
            from agent.orchestration import TaskCancelled
            raise TaskCancelled("cancelled")
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome + ":" + prompt


class OrchestrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "tasks.sqlite")
        self.store = TaskStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_persists_across_store_restart_and_idempotency(self):
        task, created = self.store.create("engineering", "Build API",
            {"message":"build"}, "owner", idempotency_key="same-key")
        self.assertTrue(created)
        restarted = TaskStore(self.path)
        same, created_again = restarted.create("engineering", "Build API",
            {"message":"build"}, "owner", idempotency_key="same-key")
        self.assertFalse(created_again)
        self.assertEqual(task["id"], same["id"])
        self.assertEqual(restarted.get(task["id"])["status"], "queued")

    def test_delegation_dependency_waits_for_parent(self):
        parent, _ = self.store.create("executive","Plan",{"message":"plan"},"owner")
        child, _ = self.store.create("engineering","Implement",{"message":"implement"},
                                     "owner", parent_id=parent["id"], dependencies=[parent["id"]])
        self.assertIsNone(self.store.run_once(lambda _: FakeAgent(), child["id"]))
        self.assertEqual(self.store.get(child["id"])["status"], "queued")
        self.store.run_once(lambda _: FakeAgent("planned"), parent["id"])
        result = self.store.run_once(lambda _: FakeAgent("done"), child["id"])
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(result["result"]["reply"], "done:implement")

    def test_retry_then_success(self):
        task, _ = self.store.create("qa","Retry",{"message":"check"},"owner",max_attempts=2)
        first = self.store.run_once(lambda _: FakeAgent(RuntimeError("temporary")), task["id"])
        self.assertEqual(first["status"], "queued")
        with self.store.db() as c:
            c.execute("UPDATE orchestration_tasks SET available_at=0 WHERE id=?", (task["id"],))
        second = self.store.run_once(lambda _: FakeAgent("passed"), task["id"])
        self.assertEqual(second["status"], "succeeded")
        self.assertEqual(second["attempts"], 2)
        events = [e["event"] for e in self.store.events(task["id"])]
        self.assertIn("retry_scheduled", events)
        self.assertEqual(events[-1], "succeeded")

    def test_queued_cancellation(self):
        task, _ = self.store.create("security","Cancel",{"message":"scan"},"owner")
        cancelled = self.store.cancel(task["id"], "test")
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertIsNone(self.store.run_once(lambda _: FakeAgent(), task["id"]))

    def test_structured_trace_events(self):
        task, _ = self.store.create("research","Trace",{"message":"research"},"owner")
        self.store.run_once(lambda _: FakeAgent("ok"), task["id"])
        events = self.store.events(task["id"])
        self.assertTrue(events)
        self.assertTrue(all(e["trace_id"] == task["trace_id"] for e in events))
        self.assertEqual([e["event"] for e in events], ["queued","running","succeeded"])

    def test_mid_flight_cancellation_uses_synchronization_events(self):
        import threading
        from agent.orchestration import TaskCancelled

        entered = threading.Event()
        release = threading.Event()

        class BlockingAgent:
            def run(self, prompt, cancel_check=None):
                entered.set()
                if not release.wait(timeout=5):
                    raise AssertionError("test did not release blocked agent")
                if cancel_check and cancel_check():
                    raise TaskCancelled("cancelled during execution")
                return "unexpected success"

        task, _ = self.store.create(
            "engineering", "Cooperative cancel",
            {"message": "wait for cancellation"}, "owner"
        )
        result = {}
        runner = threading.Thread(
            target=lambda: result.setdefault(
                "task",
                self.store.run_once(lambda _: BlockingAgent(), task["id"])
            )
        )
        runner.start()
        self.assertTrue(entered.wait(timeout=5), "agent did not enter run()")
        requested = self.store.cancel(task["id"], "test")
        self.assertTrue(requested["cancel_requested"])
        release.set()
        runner.join(timeout=5)
        self.assertFalse(runner.is_alive(), "runner did not finish after release")
        self.assertEqual(result["task"]["status"], "cancelled")
        self.assertEqual(self.store.get(task["id"])["status"], "cancelled")
        event_names = [event["event"] for event in self.store.events(task["id"])]
        self.assertIn("cancellation_requested", event_names)


if __name__ == "__main__":
    unittest.main()
