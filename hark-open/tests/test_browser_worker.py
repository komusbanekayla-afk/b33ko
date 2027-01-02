import os
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agent.browser_worker import BrowserWorker, BrowserJobStore, EgressDenied, _validate_url


class _Handler(BaseHTTPRequestHandler):
    delay = 0

    def do_GET(self):
        if self.delay:
            time.sleep(self.delay)
        body = b"browser worker test page"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


class BrowserWorkerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "browser.sqlite")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()
        self.url = "http://127.0.0.1:%s/page" % self.server.server_address[1]
        self.worker = BrowserWorker(
            BrowserJobStore(self.db), allowed_hosts=set(), allow_http_loopback=True
        )

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join(timeout=2)
        self.tmp.cleanup()

    def wait_for(self, job_id, expected, timeout=8):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            job = self.worker.poll(job_id)
            if job and job["status"] in expected:
                return job
            time.sleep(0.03)
        self.fail("job did not reach expected state: %s" % expected)

    def test_job_runs_in_separate_process_and_returns_result(self):
        job = self.worker.submit(self.url, trace_id="trace-browser-success")
        result = self.wait_for(job["id"], {"succeeded", "failed"})
        self.assertEqual(result["status"], "succeeded", result.get("error"))
        self.assertEqual(result["result"]["body"], "browser worker test page")
        self.assertEqual(result["trace_id"], "trace-browser-success")

    def test_disallowed_egress_is_explicitly_refused(self):
        job = self.worker.submit("https://not-allow-listed.invalid/private")
        result = self.wait_for(job["id"], {"failed", "succeeded"})
        self.assertEqual(result["status"], "failed")
        self.assertIn("egress_denied", result["error"])

    def test_wall_clock_resource_limit_terminates_worker_process(self):
        _Handler.delay = 4
        job = self.worker.submit(self.url, timeout_seconds=1)
        result = self.wait_for(job["id"], {"timed_out", "succeeded", "failed"}, timeout=5)
        self.assertEqual(result["status"], "timed_out")
        _Handler.delay = 0

    def test_cancel_kills_active_worker_and_persists_cancelled_state(self):
        _Handler.delay = 4
        job = self.worker.submit(self.url, timeout_seconds=10)
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            active = self.worker.processes.get(job["id"])
            if active and active[0].poll() is None:
                break
            time.sleep(0.02)
        else:
            self.fail("worker subprocess did not start")
        cancelled = self.worker.cancel(job["id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertIsNotNone(active[0].poll())
        _Handler.delay = 0

    def test_worker_restart_recovers_durable_job_state(self):
        _Handler.delay = 2
        job = self.worker.submit(self.url, timeout_seconds=10)
        active = self.worker.processes[job["id"]][0]
        active.kill()
        active.wait(timeout=3)
        stored = BrowserJobStore(self.db).get(job["id"])
        self.assertEqual(stored["status"], "running")

        restarted = BrowserWorker(
            BrowserJobStore(self.db), allowed_hosts=set(), allow_http_loopback=True
        )
        recovered = restarted.store.get(job["id"])
        self.assertEqual(recovered["status"], "queued")
        restarted.run_queued()
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            result = restarted.poll(job["id"])
            if result["status"] in ("succeeded", "failed"):
                break
            time.sleep(0.03)
        self.assertEqual(result["status"], "succeeded", result.get("error"))
        self.assertEqual(result["trace_id"], job["trace_id"])
        _Handler.delay = 0

    def test_allowlist_refuses_unlisted_destination_without_request(self):
        with self.assertRaisesRegex(EgressDenied, "egress_denied"):
            _validate_url("https://example.org/", {"allowed.example"})

    def test_job_limits_are_validated(self):
        with self.assertRaises(ValueError):
            self.worker.store.submit(self.url, timeout_seconds=0)
        with self.assertRaises(ValueError):
            self.worker.store.submit(self.url, memory_bytes=1024)



    def test_hostname_resolving_to_private_address_is_refused(self):
        import socket
        private = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.20.30.40", 0))
        with self.assertRaisesRegex(EgressDenied, "DNS resolved"):
            _validate_url(
                "https://allowed.example/",
                {"allowed.example"},
                resolver=lambda *args, **kwargs: [private],
            )

    def test_hostname_resolving_to_public_address_passes(self):
        import socket
        public = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0))
        parsed = _validate_url(
            "https://allowed.example/",
            {"allowed.example"},
            resolver=lambda *args, **kwargs: [public],
        )
        self.assertEqual(parsed.hostname, "allowed.example")

    def test_memory_limit_is_enforced_by_worker_process(self):
        import subprocess
        import sys

        code = (
            "from agent.browser_worker import _apply_limits; "
            "_apply_limits(3, 96 * 1024 * 1024); "
            "bytearray(256 * 1024 * 1024)"
        )
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=8,
        )
        self.assertNotEqual(result.returncode, 0, "memory overrun unexpectedly survived")
        self.assertIn("MemoryError", result.stderr, result.stderr)


if __name__ == "__main__":
    unittest.main()
