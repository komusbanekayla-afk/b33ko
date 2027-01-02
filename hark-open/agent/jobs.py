"""JobStore: persistent queue + cron jobs.
States: queued, running, done, failed, cancelled, waiting_approval.
Priority (lower first), retries with backoff, idempotency keys."""
import json
import time

STATES = ("queued", "running", "done", "failed", "cancelled", "waiting_approval")
MAX_ATTEMPTS = 3


class JobStore:
    def __init__(self, memory):
        self.m = memory
        with self.m._lock:
            cols = self.m.backend.table_columns("jobs", self.m.conn)
            if "priority" not in cols:
                self.m.conn.execute("ALTER TABLE jobs ADD COLUMN priority INTEGER DEFAULT 10")
            if "idempotency_key" not in cols:
                self.m.conn.execute("ALTER TABLE jobs ADD COLUMN idempotency_key TEXT DEFAULT ''")
            self.m.conn.commit()

    def _norm(self, status):
        return {"pending": "queued"}.get(status, status)

    def add(self, kind, payload, run_after=None, priority=10, idempotency_key=""):
        if idempotency_key:
            with self.m._lock:
                r = self.m.conn.execute(
                    "SELECT id FROM jobs WHERE idempotency_key=? AND status IN "
                    "('queued','running','waiting_approval')", (idempotency_key,)).fetchone()
                if r:
                    return r["id"]  # idempotent replay: same job
        with self.m._lock:
            sql = ("INSERT INTO jobs(kind, payload, status, run_after, created, priority,"
                   " idempotency_key) VALUES(?,?,?,?,?,?,?)")
            params = (kind, json.dumps(payload), "queued", run_after or time.time(),
                      time.time(), int(priority), idempotency_key)
            if self.m.backend.dialect == "postgres":
                cur = self.m.conn.execute(sql + " RETURNING id", params)
                job_id = cur.fetchone()["id"]
            else:
                cur = self.m.conn.execute(sql, params)
                job_id = cur.lastrowid
            self.m.conn.commit()
            return job_id

    def due(self, now=None, limit=20):
        now = now or time.time()
        with self.m._lock:
            rows = self.m.conn.execute(
                "SELECT * FROM jobs WHERE status IN ('pending','queued') AND run_after<=?"
                " ORDER BY priority, id LIMIT ?", (now, limit)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["status"] = self._norm(d["status"])
            out.append(d)
        return out

    def pending(self):
        with self.m._lock:
            rows = self.m.conn.execute(
                "SELECT * FROM jobs WHERE status IN ('pending','queued','running',"
                "'waiting_approval') ORDER BY priority, id").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["status"] = self._norm(d["status"])
            out.append(d)
        return out

    def mark(self, jid, status, result=""):
        assert status in STATES, status
        with self.m._lock:
            self.m.conn.execute("UPDATE jobs SET status=?, result=? WHERE id=?",
                                (status, str(result)[:4000], jid))
            self.m.conn.execute("INSERT INTO runs(job_id, status, detail, ts) VALUES(?,?,?,?)",
                                (jid, status, str(result)[:2000], time.time()))
            self.m.conn.commit()

    def fail_or_retry(self, jid, error):
        with self.m._lock:
            r = self.m.conn.execute("SELECT attempts FROM jobs WHERE id=?", (jid,)).fetchone()
            attempts = (r["attempts"] if r else 0) + 1
            if attempts >= MAX_ATTEMPTS:
                self.m.conn.execute(
                    "UPDATE jobs SET attempts=?, status='failed', result=? WHERE id=?",
                    (attempts, str(error)[:2000], jid))
            else:
                backoff = (2 ** attempts) * 60
                self.m.conn.execute(
                    "UPDATE jobs SET attempts=?, status='queued', run_after=?, result=? WHERE id=?",
                    (attempts, time.time() + backoff, str(error)[:2000], jid))
            self.m.conn.execute("INSERT INTO runs(job_id, status, detail, ts) VALUES(?,?,?,?)",
                                (jid, "failed" if attempts >= MAX_ATTEMPTS else "retry",
                                 str(error)[:2000], time.time()))
            self.m.conn.commit()
            return "failed" if attempts >= MAX_ATTEMPTS else "retry"

    def get(self, jid):
        with self.m._lock:
            r = self.m.conn.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["status"] = self._norm(d["status"])
        return d

    def cancel(self, jid):
        self.mark(jid, "cancelled", "cancelled by operator")
