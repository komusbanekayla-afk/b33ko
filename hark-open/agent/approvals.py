"""Persistent approval store: request/decide/expire with audit. Default deny."""
import json
import time

DEFAULT_TTL = 600  # 10 minutes


class ApprovalStore:
    def __init__(self, memory, ttl=None):
        self.m = memory
        self.ttl = int(ttl or DEFAULT_TTL)
        with self.m._lock:
            self.m.conn.execute("""CREATE TABLE IF NOT EXISTS approvals_pending(
                id INTEGER PRIMARY KEY AUTOINCREMENT, tool TEXT NOT NULL,
                args TEXT NOT NULL, by_channel TEXT DEFAULT '',
                created REAL NOT NULL, expires REAL NOT NULL)""")
            self.m.conn.commit()

    def request(self, tool, args, by_channel=""):
        now = time.time()
        with self.m._lock:
            cur = self.m.conn.execute(
                "INSERT INTO approvals_pending(tool, args, by_channel, created, expires)"
                " VALUES(?,?,?,?,?)",
                (tool, json.dumps(args)[:4000], by_channel, now, now + self.ttl))
            self.m.conn.commit()
            return cur.lastrowid

    def pending(self):
        self.expire()
        with self.m._lock:
            return [dict(r) for r in self.m.conn.execute(
                "SELECT * FROM approvals_pending ORDER BY id")]

    def decide(self, aid, ok, by="api"):
        with self.m._lock:
            r = self.m.conn.execute(
                "SELECT * FROM approvals_pending WHERE id=?", (aid,)).fetchone()
            if not r:
                return None
            self.m.conn.execute("DELETE FROM approvals_pending WHERE id=?", (aid,))
            self.m.conn.commit()
        self.m.audit_approval(r["tool"], r["args"],
                              "approved" if ok else "denied", by)
        return bool(ok)

    def expire(self):
        now = time.time()
        with self.m._lock:
            old = self.m.conn.execute(
                "SELECT * FROM approvals_pending WHERE expires<=?", (now,)).fetchall()
            self.m.conn.execute("DELETE FROM approvals_pending WHERE expires<=?", (now,))
            self.m.conn.commit()
        for r in old:
            self.m.audit_approval(r["tool"], r["args"], "expired", r["by_channel"] or "")
        return len(old)
