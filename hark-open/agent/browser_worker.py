"""Isolated, durable URL-fetch worker.

This is a constrained page-fetch worker, not a full JavaScript-capable browser.
Only HTTPS requests to explicitly configured public hostnames are allowed.
"""
import json
import logging
import os
import sqlite3
import subprocess
import sys
import time
import uuid
from contextlib import contextmanager
from urllib.parse import urlparse

log = logging.getLogger("b33ko.browser_worker")
TERMINAL = {"succeeded", "failed", "cancelled", "timed_out"}


class EgressDenied(RuntimeError):
    pass


def _resolve_addresses(host, resolver=None):
    import ipaddress
    import socket

    try:
        address = ipaddress.ip_address(host)
        addresses = [address]
    except ValueError:
        resolve = resolver or socket.getaddrinfo
        try:
            records = resolve(host, None, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise EgressDenied("egress_denied: destination DNS resolution failed") from exc
        addresses = []
        for record in records:
            try:
                addresses.append(ipaddress.ip_address(record[4][0].split("%", 1)[0]))
            except (IndexError, ValueError) as exc:
                raise EgressDenied("egress_denied: invalid DNS address") from exc
    if not addresses or any(not address.is_global for address in addresses):
        raise EgressDenied("egress_denied: DNS resolved to loopback, link-local, private or reserved address")
    return list(dict.fromkeys(str(address) for address in addresses))


def _validate_url(url, allowed_hosts, allow_http_loopback=False, resolver=None):
    import ipaddress

    parsed = urlparse(str(url))
    host = (parsed.hostname or "").lower().rstrip(".")
    local_test = allow_http_loopback and parsed.scheme == "http" and host in ("127.0.0.1", "::1")
    if parsed.scheme != "https" and not local_test:
        raise EgressDenied("egress_denied: only HTTPS destinations are allowed")
    if not host or parsed.username or parsed.password:
        raise EgressDenied("egress_denied: invalid destination")
    if host == "localhost" or host.endswith(".localhost"):
        raise EgressDenied("egress_denied: loopback destination refused")
    if local_test:
        return parsed
    if host not in allowed_hosts:
        raise EgressDenied("egress_denied: destination is not allow-listed")
    _resolve_addresses(host, resolver)
    return parsed


def _fetch_page(url, allowed_hosts, timeout=8, allow_http_loopback=False):
    import http.client
    import ipaddress
    import socket
    import ssl
    from urllib.parse import urljoin

    current = url
    for _ in range(6):
        parsed = _validate_url(current, allowed_hosts, allow_http_loopback)
        host = parsed.hostname
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        local_test = allow_http_loopback and parsed.scheme == "http" and host in ("127.0.0.1", "::1")
        pinned = [host] if local_test else _resolve_addresses(host)

        class PinnedHTTPConnection(http.client.HTTPConnection):
            def connect(self):
                last_error = None
                for address in pinned:
                    try:
                        self.sock = socket.create_connection((address, port), self.timeout)
                        return
                    except OSError as exc:
                        last_error = exc
                raise last_error or OSError("no resolved destination")

        class PinnedHTTPSConnection(http.client.HTTPSConnection):
            def connect(self):
                last_error = None
                for address in pinned:
                    raw = None
                    try:
                        raw = socket.create_connection((address, port), self.timeout)
                        self.sock = self._context.wrap_socket(raw, server_hostname=host)
                        return
                    except OSError as exc:
                        last_error = exc
                        if raw:
                            raw.close()
                raise last_error or OSError("no resolved destination")

        if parsed.scheme == "https":
            conn = PinnedHTTPSConnection(host, port, timeout=timeout, context=ssl.create_default_context())
        else:
            conn = PinnedHTTPConnection(host, port, timeout=timeout)
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        try:
            conn.request("GET", path, headers={"Host": host, "User-Agent": "B33KO-BrowserWorker/1.0", "Accept": "text/html,text/plain"})
            response = conn.getresponse()
            if response.status in (301, 302, 303, 307, 308):
                location = response.getheader("Location")
                response.read()
                if not location:
                    raise EgressDenied("egress_denied: redirect missing destination")
                current = urljoin(current, location)
                continue
            raw = response.read(1_000_001)
            if len(raw) > 1_000_000:
                raise ValueError("page exceeds 1 MB response limit")
            charset = response.headers.get_content_charset() or "utf-8"
            return {"url": current, "status": response.status,
                    "content_type": response.getheader("Content-Type", ""),
                    "body": raw.decode(charset, errors="replace")[:20000]}
        finally:
            conn.close()
    raise EgressDenied("egress_denied: too many redirects")


class BrowserJobStore:
    def __init__(self, path=None):
        self.path = path or os.getenv("B33KO_BROWSER_DB", "./data/browser_jobs.sqlite")
        if self.path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with self.db() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS browser_jobs (
                id TEXT PRIMARY KEY, trace_id TEXT NOT NULL, owner TEXT NOT NULL,
                operation TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL,
                result TEXT, error TEXT, created_at REAL NOT NULL, updated_at REAL NOT NULL,
                started_at REAL, finished_at REAL, timeout_seconds REAL NOT NULL,
                cpu_seconds INTEGER NOT NULL, memory_bytes INTEGER NOT NULL
            )""")
            c.execute("CREATE INDEX IF NOT EXISTS idx_browser_jobs_state ON browser_jobs(status,created_at)")

    @contextmanager
    def db(self):
        c = sqlite3.connect(self.path, timeout=15)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA busy_timeout=15000")
        if self.path != ":memory:":
            c.execute("PRAGMA journal_mode=WAL")
        try:
            yield c
            c.commit()
        except Exception:
            c.rollback()
            raise
        finally:
            c.close()

    @staticmethod
    def row(r):
        if not r: return None
        d = dict(r)
        for key in ("payload", "result"):
            if d.get(key):
                try: d[key] = json.loads(d[key])
                except (ValueError, TypeError): pass
        return d

    def submit(self, url, owner="dashboard", trace_id=None, timeout_seconds=20, cpu_seconds=10, memory_bytes=256*1024*1024):
        if not isinstance(url, str) or not url.strip() or len(url) > 2048:
            raise ValueError("a valid URL is required")
        timeout_seconds = float(timeout_seconds)
        cpu_seconds, memory_bytes = int(cpu_seconds), int(memory_bytes)
        if not 1 <= timeout_seconds <= 60 or not 1 <= cpu_seconds <= 30:
            raise ValueError("timeout must be 1..60 seconds and CPU limit 1..30 seconds")
        if not 64*1024*1024 <= memory_bytes <= 1024*1024*1024:
            raise ValueError("memory limit must be 64..1024 MiB")
        jid, trace, now = str(uuid.uuid4()), trace_id or str(uuid.uuid4()), time.time()
        with self.db() as c:
            c.execute("""INSERT INTO browser_jobs
                (id,trace_id,owner,operation,payload,status,created_at,updated_at,timeout_seconds,cpu_seconds,memory_bytes)
                VALUES(?,?,?,'fetch_url',?,'queued',?,?,?,?,?)""",
                (jid, trace, str(owner)[:120], json.dumps({"url":url}), now, now, timeout_seconds, cpu_seconds, memory_bytes))
        return self.get(jid)

    def get(self, jid):
        with self.db() as c: return self.row(c.execute("SELECT * FROM browser_jobs WHERE id=?", (jid,)).fetchone())

    def list(self, limit=100):
        with self.db() as c:
            return [self.row(r) for r in c.execute("SELECT * FROM browser_jobs ORDER BY created_at DESC LIMIT ?", (max(1,min(int(limit),200)),))]

    def events_log(self, job, event, detail=None):
        log.info(json.dumps({"event":event,"job_id":job["id"],"trace_id":job["trace_id"],"detail":detail or {}},separators=(",",":")))

    def claim(self, jid):
        now = time.time()
        with self.db() as c:
            cur = c.execute("UPDATE browser_jobs SET status='running',started_at=?,updated_at=? WHERE id=? AND status='queued'",(now,now,jid))
            if cur.rowcount != 1: return None
        return self.get(jid)

    def finish(self, jid, status, result=None, error=None):
        now = time.time()
        with self.db() as c:
            c.execute("UPDATE browser_jobs SET status=?,result=?,error=?,updated_at=?,finished_at=? WHERE id=? AND status='running'",
                (status,json.dumps(result) if result is not None else None,str(error)[:1000] if error else None,now,now,jid))
        return self.get(jid)

    def cancel(self, jid):
        now=time.time()
        with self.db() as c:
            r=c.execute("SELECT * FROM browser_jobs WHERE id=?",(jid,)).fetchone()
            if not r: return None
            if r["status"]=="queued":
                c.execute("UPDATE browser_jobs SET status='cancelled',updated_at=?,finished_at=? WHERE id=?",(now,now,jid))
            elif r["status"]=="running":
                c.execute("UPDATE browser_jobs SET status='cancelling',updated_at=? WHERE id=?",(now,jid))
        return self.get(jid)

    def recover(self):
        now=time.time()
        with self.db() as c:
            c.execute("UPDATE browser_jobs SET status='queued',error='recovered after worker process restart',updated_at=? WHERE status IN ('running','cancelling')",(now,))
            return c.execute("SELECT * FROM browser_jobs WHERE status='queued' ORDER BY created_at").fetchall()


class BrowserWorker:
    def __init__(self, store=None, allowed_hosts=None, allow_http_loopback=False):
        self.store = store or BrowserJobStore()
        self.allowed_hosts = set(allowed_hosts if allowed_hosts is not None else filter(None, os.getenv("B33KO_BROWSER_ALLOWED_HOSTS","").lower().split(",")))
        self.allow_http_loopback = allow_http_loopback
        self.processes = {}
        self.store.recover()

    def submit(self, url, owner="dashboard", trace_id=None, **limits):
        job = self.store.submit(url, owner, trace_id, **limits)
        self.start(job["id"])
        return self.store.get(job["id"])

    def start(self, jid):
        job = self.store.claim(jid)
        if not job: return self.store.get(jid)
        self.store.events_log(job,"job_started",{"operation":job["operation"]})
        env = dict(os.environ)
        env["B33KO_BROWSER_DB"] = self.store.path
        env["B33KO_BROWSER_ALLOWED_HOSTS"] = ",".join(sorted(self.allowed_hosts))
        env["B33KO_BROWSER_JOB_ID"] = jid
        env["B33KO_BROWSER_TRACE_ID"] = job["trace_id"]
        env["B33KO_BROWSER_ALLOW_HTTP_LOOPBACK"] = "1" if self.allow_http_loopback else "0"
        command=[sys.executable,"-m","agent.browser_worker","--execute",jid]
        proc=subprocess.Popen(command,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        self.processes[jid]=(proc,time.monotonic()+job["timeout_seconds"])
        return self.store.get(jid)

    def poll(self, jid):
        job=self.store.get(jid)
        if not job: return None
        active=self.processes.get(jid)
        if active:
            proc, deadline=active
            if proc.poll() is None and time.monotonic()>deadline:
                proc.kill(); proc.wait()
                self.store.finish(jid,"timed_out",error="wall-clock resource limit exceeded")
                self.store.events_log(job,"job_timed_out",{"limit_seconds":job["timeout_seconds"]})
                self.processes.pop(jid,None)
            elif proc.poll() is not None:
                self.processes.pop(jid,None)
                current=self.store.get(jid)
                if current and current["status"] in ("running","cancelling"):
                    self.store.finish(jid,"failed",error="worker exited without a result")
        return self.store.get(jid)

    def cancel(self, jid):
        job=self.store.cancel(jid)
        if not job: return None
        active=self.processes.get(jid)
        if active:
            proc,_=active
            if proc.poll() is None: proc.kill(); proc.wait()
            self.processes.pop(jid,None)
            with self.store.db() as c:
                c.execute("UPDATE browser_jobs SET status='cancelled',updated_at=?,finished_at=? WHERE id=?",
                          (time.time(),time.time(),jid))
            self.store.events_log(job,"job_cancelled")
        return self.store.get(jid)

    def run_queued(self):
        rows=self.store.recover()
        for row in rows:
            self.start(row["id"])
        return len(rows)


def _apply_limits(cpu_seconds, memory_bytes):
    import resource
    resource.setrlimit(resource.RLIMIT_CPU,(cpu_seconds,cpu_seconds))
    resource.setrlimit(resource.RLIMIT_AS,(memory_bytes,memory_bytes))
    resource.setrlimit(resource.RLIMIT_FSIZE,(2*1024*1024,2*1024*1024))
    resource.setrlimit(resource.RLIMIT_NOFILE,(32,32))


def _execute(jid):
    store=BrowserJobStore()
    job=store.get(jid)
    if not job or job["status"]!="running": return 2
    log.info(json.dumps({"event":"worker_process_started","job_id":jid,"trace_id":job["trace_id"]}))
    try:
        _apply_limits(job["cpu_seconds"],job["memory_bytes"])
        hosts=set(filter(None,os.getenv("B33KO_BROWSER_ALLOWED_HOSTS","").lower().split(",")))
        result=_fetch_page(job["payload"]["url"],hosts,timeout=min(8,job["timeout_seconds"]),
                           allow_http_loopback=os.getenv("B33KO_BROWSER_ALLOW_HTTP_LOOPBACK")=="1")
        store.finish(jid,"succeeded",result=result)
        store.events_log(job,"job_succeeded",{"status":result["status"]})
        return 0
    except EgressDenied as exc:
        store.finish(jid,"failed",error=str(exc))
        store.events_log(job,"egress_refused",{"reason":str(exc)})
        return 3
    except Exception as exc:
        store.finish(jid,"failed",error=type(exc).__name__+": "+str(exc))
        store.events_log(job,"job_failed",{"error_type":type(exc).__name__})
        return 1


if __name__ == "__main__" and len(sys.argv)==3 and sys.argv[1]=="--execute":
    raise SystemExit(_execute(sys.argv[2]))
