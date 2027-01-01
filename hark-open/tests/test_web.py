import json
import os
import threading
import time
import tempfile
import unittest
import urllib.request
from agent.memory import Memory
from agent.plugins import PluginRegistry
from agent.web import Backend, make_handler, serve
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from agent.browser_worker import BrowserJobStore, BrowserWorker


class WebCase(unittest.TestCase):
    def start(self, token="t-secret", origin=""):
        os.environ["HARK_API_TOKEN"] = token
        os.environ["HARK_CORS_ORIGIN"] = origin
        mem = Memory(":memory:")
        reg = PluginRegistry("/nonexistent.json")
        self.backend = Backend(memory=mem, plugins=reg, catalog_path="/nonexistent.json")
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.backend))
        self.port = self.srv.server_address[1]
        self.th = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.th.start()

    def tearDown(self):
        try:
            self.srv.shutdown()
        except Exception:
            pass

    def req(self, path, method="GET", body=None, headers=None):
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}",
                                   data=json.dumps(body).encode() if body is not None else None,
                                   headers=headers or {}, method=method)
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode()), dict(resp.headers)
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode() or "{}"), dict(e.headers)


import urllib.error  # noqa: E402


class AuthTest(WebCase):
    def test_token_required(self):
        self.start()
        code, _, _ = self.req("/api/status")
        self.assertEqual(code, 401)
        code, _, _ = self.req("/api/status", headers={"Authorization": "Bearer wrong"})
        self.assertEqual(code, 401)
        code, body, _ = self.req("/api/status", headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(code, 200)
        self.assertTrue(body["ok"])

    def test_cors_only_configured_origin(self):
        self.start(origin="https://app.example")
        _, _, h = self.req("/api/status", headers={"Authorization": "Bearer t-secret",
                                                   "Origin": "https://app.example"})
        self.assertEqual(h.get("Access-Control-Allow-Origin"), "https://app.example")
        _, _, h = self.req("/api/status", headers={"Authorization": "Bearer t-secret",
                                                   "Origin": "https://evil.example"})
        self.assertIsNone(h.get("Access-Control-Allow-Origin"))

    def test_csp_header(self):
        self.start()
        _, _, h = self.req("/api/status", headers={"Authorization": "Bearer t-secret"})
        self.assertIn("default-src 'none'", h.get("Content-Security-Policy", ""))


class StatusTest(WebCase):
    def test_status_reports_chain(self):
        self.start()
        os.environ["LLM_FALLBACK"] = "ollama:llama3.1,groq:llama-3.1-8b-instant"
        _, body, _ = self.req("/api/status", headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(body["provider_chain"], ["ollama:llama3.1", "groq:llama-3.1-8b-instant"])
        self.assertEqual(body["safety"]["approval_default"], "deny")
        del os.environ["LLM_FALLBACK"]


class ApprovalsTest(WebCase):
    def test_request_and_decide(self):
        self.start()
        aid = self.backend.request_approval("send_email", {"to": "a"}, "test")
        _, body, _ = self.req("/api/approvals", headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(len(body["pending"]), 1)
        _, body, _ = self.req("/api/approve", method="POST", body={"id": aid, "ok": False},
                              headers={"Authorization": "Bearer t-secret"})
        self.assertFalse(body["ok"])
        self.assertEqual(self.backend.memory.approvals_log()[0]["decision"], "denied")


class SettingsTest(WebCase):
    def test_ascii_toggle(self):
        self.start()
        _, body, _ = self.req("/api/settings", method="POST", body={"plain_ascii": True},
                              headers={"Authorization": "Bearer t-secret"})
        self.assertTrue(body["ascii"])
        self.assertEqual(os.environ.get("HARK_PLAIN_ASCII"), "1")
        os.environ.pop("HARK_PLAIN_ASCII", None)


class ProjectsTest(WebCase):
    def test_projects_endpoint(self):
        self.start()
        self.backend.memory.project_get_or_create("alpha")
        _, body, _ = self.req("/api/projects", headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(body["projects"][0]["name"], "alpha")


class GoogleSigninTest(WebCase):
    def test_disabled_by_default(self):
        self.start()
        os.environ.pop("HARK_ENABLE_GOOGLE_SIGNIN", None)
        code, body, _ = self.req("/api/auth/google", method="POST", body={"id_token": "x"},
                                 headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(code, 403)
        self.assertIn("flag-gated", body["error"])

    def test_rejects_malformed_token(self):
        self.start()
        os.environ["HARK_ENABLE_GOOGLE_SIGNIN"] = "1"
        os.environ["GOOGLE_SIGNIN_CLIENT_ID"] = "cid"
        code, _, _ = self.req("/api/auth/google", method="POST", body={"id_token": "bad"},
                              headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(code, 400)
        os.environ.pop("HARK_ENABLE_GOOGLE_SIGNIN", None)


class PluginsEndpointTest(WebCase):
    def test_empty_without_config(self):
        self.start()
        _, body, _ = self.req("/api/plugins", headers={"Authorization": "Bearer t-secret"})
        self.assertEqual(body["tools"], [])
        self.assertTrue(body["warnings"])


class MiniAppEndpointsTest(WebCase):
    """Endpoints backing the Telegram Mini App dashboard (same auth/permissions)."""

    def test_memory_roundtrip(self):
        self.start()
        h = {"Authorization": "Bearer t-secret"}
        code, _, _ = self.req("/api/memory", method="POST", body={"fact": ""}, headers=h)
        self.assertEqual(code, 400)
        code, body, _ = self.req("/api/memory", method="POST", body={"fact": "bee likes honey"}, headers=h)
        self.assertEqual(code, 200)
        self.assertTrue(body["ok"])
        _, body, _ = self.req("/api/memory?q=honey", headers=h)
        self.assertEqual(body["facts"], ["bee likes honey"])
        code, _, _ = self.req("/api/memory?q=honey")
        self.assertEqual(code, 401)

    def test_jobs_enqueue_ack(self):
        self.start()
        h = {"Authorization": "Bearer t-secret"}
        code, _, _ = self.req("/api/jobs", method="POST", body={"task": ""}, headers=h)
        self.assertEqual(code, 400)
        code, body, _ = self.req("/api/jobs", method="POST",
                              body={"task": "do x", "priority": 3, "idempotency_key": "idem1"}, headers=h)
        self.assertEqual(code, 200)
        self.assertEqual(body["ack"], "queued")
        _, body2, _ = self.req("/api/jobs", method="POST",
                             body={"task": "do x", "idempotency_key": "idem1"}, headers=h)
        self.assertEqual(body2["job_id"], body["job_id"])
        _, body3, _ = self.req("/api/jobs", headers=h)
        self.assertEqual(len(body3["jobs"]), 1)

    def test_cron_validation(self):
        self.start()
        h = {"Authorization": "Bearer t-secret"}
        code, _, _ = self.req("/api/cron", method="POST",
                           body={"name": "", "task": "t", "every_minutes": 5}, headers=h)
        self.assertEqual(code, 400)
        code, body, _ = self.req("/api/cron", method="POST",
                              body={"name": "c", "task": "t", "every_minutes": 5}, headers=h)
        self.assertEqual(code, 200)
        self.assertTrue(body["ok"])


class TelegramBridgeTest(WebCase):
    def setUp(self):
        os.environ["HARK_TELEGRAM_SHARED_SECRET"] = "telegram-test-secret"

    def tearDown(self):
        os.environ.pop("HARK_TELEGRAM_SHARED_SECRET", None)
        super().tearDown()

    def test_bridge_rejects_missing_or_invalid_secret(self):
        self.start()
        payload = {"message": "hello", "project": "telegram-123", "chat_id": "123"}
        code, _, _ = self.req("/internal/telegram/chat", method="POST", body=payload)
        self.assertEqual(code, 401)
        code, _, _ = self.req("/internal/telegram/chat", method="POST", body=payload,
                              headers={"X-B33KO-Telegram-Secret": "wrong"})
        self.assertEqual(code, 401)

    def test_bridge_persists_and_rehydrates_conversation(self):
        from unittest.mock import patch

        self.start()
        seen = {}

        class FakeAgent:
            def __init__(self, memory=None, plugins=None):
                self.history = []

            def run(self, message):
                seen["history"] = list(self.history)
                return "reply: " + message

        headers = {"X-B33KO-Telegram-Secret": "telegram-test-secret"}
        payload = {"message": "first message", "project": "telegram-123", "chat_id": "123"}
        with patch("agent.core.Agent", FakeAgent):
            code, body, _ = self.req("/internal/telegram/chat", method="POST",
                                     body=payload, headers=headers)
            self.assertEqual(code, 200)
            self.assertEqual(body["reply"], "reply: first message")
            payload["message"] = "second message"
            code, body, _ = self.req("/internal/telegram/chat", method="POST",
                                     body=payload, headers=headers)

        self.assertEqual(code, 200)
        self.assertEqual(body["reply"], "reply: second message")
        self.assertEqual(seen["history"], [
            {"role": "user", "content": "first message"},
            {"role": "assistant", "content": "reply: first message"},
        ])
        saved = self.backend.memory.project_messages("telegram-123", 10)
        self.assertEqual([row["role"] for row in saved],
                         ["user", "assistant", "user", "assistant"])


if __name__ == "__main__":
    unittest.main()


class BrowserWorkerAPIIntegrationTest(WebCase):
    """Exercise browser jobs through the authenticated HTTP API, not the store."""

    def start(self, token="t-secret", origin=""):
        super().start(token=token, origin=origin)
        self.browser_tmp = tempfile.TemporaryDirectory()
        self.fast_started = threading.Event()
        self.slow_started = threading.Event()
        fast_started = self.fast_started
        slow_started = self.slow_started

        class OriginHandler(BaseHTTPRequestHandler):
            def do_GET(handler):
                if handler.path == "/slow":
                    slow_started.set()
                    time.sleep(5)
                else:
                    fast_started.set()
                payload = b"api browser integration result"
                handler.send_response(200)
                handler.send_header("Content-Type", "text/plain")
                handler.send_header("Content-Length", str(len(payload)))
                handler.end_headers()
                try:
                    handler.wfile.write(payload)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def log_message(handler, *args):
                pass

        self.origin = ThreadingHTTPServer(("127.0.0.1", 0), OriginHandler)
        self.origin_thread = threading.Thread(target=self.origin.serve_forever, daemon=True)
        self.origin_thread.start()
        store = BrowserJobStore(os.path.join(self.browser_tmp.name, "api-browser.sqlite"))
        self.backend.browser_worker = BrowserWorker(
            store, allowed_hosts=set(), allow_http_loopback=True
        )

    def tearDown(self):
        try:
            self.origin.shutdown()
            self.origin.server_close()
            self.origin_thread.join(timeout=2)
            self.browser_tmp.cleanup()
        except Exception:
            pass
        super().tearDown()

    def test_submit_poll_retrieve_and_cancel_via_http_api(self):
        self.start()
        headers = {"Authorization": "Bearer t-secret"}
        base = "http://127.0.0.1:%s" % self.origin.server_address[1]

        code, submitted, _ = self.req(
            "/api/browser/jobs",
            method="POST",
            body={"url": base + "/ok", "trace_id": "trace-browser-api-success"},
            headers=headers,
        )
        self.assertEqual(code, 202)
        job_id = submitted["job"]["id"]

        deadline = time.monotonic() + 8
        polled = None
        while time.monotonic() < deadline:
            code, body, _ = self.req("/api/browser/jobs/" + job_id, headers=headers)
            self.assertEqual(code, 200)
            polled = body["job"]
            if polled["status"] in ("succeeded", "failed", "cancelled", "timed_out"):
                break
            time.sleep(0.03)
        self.assertEqual(polled["status"], "succeeded", polled)
        self.assertTrue(self.fast_started.is_set())

        code, retrieved, _ = self.req("/api/browser/jobs/" + job_id, headers=headers)
        self.assertEqual(code, 200)
        self.assertEqual(retrieved["job"]["result"]["body"], "api browser integration result")
        self.assertEqual(retrieved["job"]["trace_id"], "trace-browser-api-success")

        code, second, _ = self.req(
            "/api/browser/jobs",
            method="POST",
            body={"url": base + "/slow", "trace_id": "trace-browser-api-cancel"},
            headers=headers,
        )
        self.assertEqual(code, 202)
        cancel_id = second["job"]["id"]
        self.assertTrue(self.slow_started.wait(4), "slow browser request never started")
        code, active, _ = self.req("/api/browser/jobs/" + cancel_id, headers=headers)
        self.assertEqual(code, 200)
        self.assertIn(active["job"]["status"], ("running", "cancelling"))

        code, cancelled, _ = self.req(
            "/api/browser/jobs/" + cancel_id + "/cancel",
            method="POST",
            body={},
            headers=headers,
        )
        self.assertEqual(code, 200)
        self.assertEqual(cancelled["job"]["status"], "cancelled")
        proc = self.backend.browser_worker.processes.get(cancel_id)
        self.assertIsNone(proc, "cancelled API job retained a live worker process")
