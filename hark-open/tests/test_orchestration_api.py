import json
import os
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from agent.memory import Memory
from agent.plugins import PluginRegistry
from agent.web import Backend, make_handler


class OrchestrationApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["HARK_API_TOKEN"] = "orchestration-test-token"
        os.environ["ORCHESTRATION_DB"] = os.path.join(self.tmp.name, "orchestration.sqlite")
        backend = Backend(memory=Memory(":memory:"), plugins=PluginRegistry("/missing.json"))
        self.backend = backend
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(backend))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:" + str(self.server.server_address[1])

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        os.environ.pop("ORCHESTRATION_DB", None)
        os.environ.pop("HARK_API_TOKEN", None)
        self.tmp.cleanup()

    def request(self, method, path, body=None, authenticated=True):
        headers = {"Content-Type": "application/json"}
        if authenticated:
            headers["Authorization"] = "Bearer orchestration-test-token"
        req = urllib.request.Request(self.base + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                return res.status, json.loads(res.read().decode())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode())

    def test_dashboard_notification_delivery_end_to_end(self):
        code, created = self.request("POST", "/api/notifications", {
            "channel": "dashboard", "recipient": "dashboard-user",
            "title": "Task completed", "body": "Result is ready",
            "dedup_key": "dashboard-task-complete-1"
        })
        self.assertEqual(code, 201)
        notification_id = created["notification"]["id"]
        code, duplicate = self.request("POST", "/api/notifications", {
            "channel": "dashboard", "recipient": "dashboard-user",
            "title": "Task completed duplicate", "body": "duplicate",
            "dedup_key": "dashboard-task-complete-1"
        })
        self.assertEqual(code, 200)
        self.assertFalse(duplicate["created"])

        code, listing = self.request("GET", "/api/notifications")
        self.assertEqual(code, 200)
        self.assertEqual(len([n for n in listing["notifications"] if n["id"] == notification_id]), 1)
        self.assertEqual(listing["notifications"][0]["status"], "pending")

        code, ack = self.request("POST", "/api/notifications", {
            "action": "ack", "id": notification_id
        })
        self.assertEqual(code, 200)
        self.assertEqual(ack["notification"]["status"], "delivered")

        code, after = self.request("GET", "/api/notifications")
        self.assertEqual(code, 200)
        self.assertEqual(after["notifications"][0]["status"], "delivered")

    def test_authenticated_create_read_cancel(self):
        code, created = self.request("POST", "/api/tasks", {
            "department":"engineering","title":"Demo task",
            "payload":{"message":"prove route"},"idempotency_key":"api-demo-1"})
        self.assertEqual(code, 201)
        task_id = created["task"]["id"]
        self.assertEqual(created["task"]["status"], "queued")
        code, detail = self.request("GET", "/api/tasks/" + task_id)
        self.assertEqual(code, 200)
        self.assertEqual(detail["task"]["id"], task_id)
        code, cancelled = self.request("POST", "/api/tasks/" + task_id + "/cancel", {})
        self.assertEqual(code, 200)
        self.assertEqual(cancelled["task"]["status"], "cancelled")

    def test_idempotency_returns_existing_task(self):
        body={"department":"qa","title":"Repeat","payload":{"message":"test"},"idempotency_key":"once"}
        _, first=self.request("POST","/api/tasks",body)
        code, second=self.request("POST","/api/tasks",body)
        self.assertEqual(code,200)
        self.assertFalse(second["created"])
        self.assertEqual(first["task"]["id"],second["task"]["id"])

    def test_task_route_matrix_valid_and_malformed_paths(self):
        code, listing = self.request("GET", "/api/tasks")
        self.assertEqual(code, 200)
        self.assertIn("tasks", listing)

        code, created = self.request("POST", "/api/tasks", {
            "department": "qa",
            "title": "Route matrix",
            "payload": {"message": "exercise run route"}
        })
        self.assertEqual(code, 201)
        task_id = created["task"]["id"]

        code, detail = self.request("GET", "/api/tasks/" + task_id)
        self.assertEqual(code, 200)
        self.assertEqual(detail["task"]["id"], task_id)

        with patch("agent.core.Agent") as agent_class:
            agent_class.return_value.run.return_value = "route matrix passed"
            code, ran = self.request("POST", "/api/tasks/" + task_id + "/run", {})
        self.assertEqual(code, 200)
        self.assertEqual(ran["task"]["status"], "succeeded")

        code, _ = self.request("GET", "/api/tasks/" + task_id + "/extra")
        self.assertEqual(code, 404)
        code, _ = self.request("POST", "/api/tasks/" + task_id + "/cancel/extra", {})
        self.assertEqual(code, 405)

    def test_unauthenticated_task_api_is_rejected(self):
        code, _ = self.request("GET", "/api/tasks", authenticated=False)
        self.assertEqual(code, 401)

        code, _ = self.request("POST", "/api/tasks", {
            "department": "qa",
            "title": "Unauthenticated request",
            "payload": {"message": "must be rejected"}
        }, authenticated=False)
        self.assertEqual(code, 401)

    def test_teams_task_submission_execution_and_status_api_integration(self):
        # API-level integration for the Teams UI contract; no browser harness is configured.
        code, created = self.request("POST", "/api/tasks", {
            "department": "engineering",
            "title": "Teams integration",
            "payload": {"message": "verify Teams task reaches agent"},
            "idempotency_key": "teams-api-integration"
        })
        self.assertEqual(code, 201)
        task_id = created["task"]["id"]
        self.assertEqual(created["task"]["status"], "queued")

        code, listing = self.request("GET", "/api/tasks")
        self.assertEqual(code, 200)
        self.assertTrue(any(task["id"] == task_id for task in listing["tasks"]))

        with patch("agent.core.Agent") as agent_class:
            agent_class.return_value.run.return_value = "Teams integration result"
            code, executed = self.request("POST", "/api/tasks/" + task_id + "/run", {})
        self.assertEqual(code, 200)
        self.assertEqual(executed["task"]["status"], "succeeded")

        code, detail = self.request("GET", "/api/tasks/" + task_id)
        self.assertEqual(code, 200)
        self.assertEqual(detail["task"]["result"]["reply"], "Teams integration result")
        self.assertTrue(detail["events"])
        self.assertTrue(all(event["trace_id"] == detail["task"]["trace_id"]
                            for event in detail["events"]))

    def test_teams_restart_and_midflight_cancel_api_demo(self):
        # Simulate a backend listener restart while an in-flight handler remains active.
        # This is an API-level harness, not a real OS process-kill test.
        import threading
        from agent.orchestration import TaskCancelled

        code, created = self.request("POST", "/api/tasks", {
            "department": "engineering",
            "title": "Restart and cancel demo",
            "payload": {"message": "wait for cancellation"},
            "idempotency_key": "teams-restart-cancel-demo"
        })
        self.assertEqual(code, 201)
        task_id = created["task"]["id"]
        entered = threading.Event()
        release = threading.Event()

        class BlockingAgent:
            def run(self, prompt, cancel_check=None):
                entered.set()
                if not release.wait(timeout=5):
                    raise AssertionError("demo did not release blocked agent")
                if cancel_check and cancel_check():
                    raise TaskCancelled("cancelled during execution")
                return "unexpected success"

        old_server, old_thread = self.server, self.thread
        run_result = {}
        with patch("agent.core.Agent", return_value=BlockingAgent()):
            runner = threading.Thread(
                target=lambda: run_result.setdefault(
                    "response", self.request("POST", "/api/tasks/" + task_id + "/run", {})
                )
            )
            runner.start()
            self.assertTrue(entered.wait(timeout=5), "agent did not enter run()")

            old_server.shutdown()
            old_thread.join(timeout=2)

            backend = Backend(memory=Memory(":memory:"), plugins=PluginRegistry("/missing.json"))
            self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(backend))
            self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            self.thread.start()
            self.base = "http://127.0.0.1:" + str(self.server.server_address[1])

            code, cancelled = self.request("POST", "/api/tasks/" + task_id + "/cancel", {})
            self.assertEqual(code, 200)
            self.assertTrue(cancelled["task"]["cancel_requested"])
            release.set()
            runner.join(timeout=5)
            self.assertFalse(runner.is_alive(), "run request did not finish")
            old_server.server_close()
            code, detail = self.request("GET", "/api/tasks/" + task_id)
            self.assertEqual(code, 200)
            self.assertEqual(detail["task"]["status"], "cancelled")
            self.assertTrue(detail["events"])
            self.assertTrue(all(event["trace_id"] == detail["task"]["trace_id"]
                                for event in detail["events"]))


if __name__ == "__main__":
    unittest.main()
