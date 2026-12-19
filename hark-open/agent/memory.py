"""Layered SQLite memory: facts, projects, messages, summaries, jobs, runs, approvals."""
import os
import sqlite3
import threading
import time

SCHEMA_VERSION = 4


class Memory:
    def __init__(self, db_path=None):
        self.db_path = db_path or os.getenv("MEMORY_DB", "./data/memory.sqlite")
        if self.db_path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        self.migrate()

    def migrate(self):
        with self._lock:
            self.conn.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)")
            row = self.conn.execute("SELECT v FROM meta WHERE k='schema'").fetchone()
            ver = int(row["v"]) if row else 0
            self.conn.execute("""CREATE TABLE IF NOT EXISTS facts(
                id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT NOT NULL, ts REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS projects(
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL,
                summary TEXT DEFAULT '', created REAL NOT NULL, updated REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT, project TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL, content TEXT NOT NULL, ts REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS project_messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT, project TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL, content TEXT NOT NULL, ts REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS kg_edges(
                id INTEGER PRIMARY KEY AUTOINCREMENT, src TEXT NOT NULL,
                rel TEXT NOT NULL, dst TEXT NOT NULL, ts REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS summaries(
                id INTEGER PRIMARY KEY AUTOINCREMENT, scope TEXT NOT NULL,
                content TEXT NOT NULL, ts REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS jobs(
                id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL,
                payload TEXT NOT NULL DEFAULT '{}', status TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0, run_after REAL NOT NULL DEFAULT 0,
                result TEXT DEFAULT '', created REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS runs(
                id INTEGER PRIMARY KEY AUTOINCREMENT, job_id INTEGER, status TEXT NOT NULL,
                detail TEXT DEFAULT '', ts REAL NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS approvals_audit(
                id INTEGER PRIMARY KEY AUTOINCREMENT, tool TEXT NOT NULL, args TEXT NOT NULL,
                decision TEXT NOT NULL, by_channel TEXT NOT NULL DEFAULT '',
                ts REAL NOT NULL)""")
            if ver < 4:
                try:
                    self.conn.execute("INSERT INTO project_messages(project, role, content, ts)"
                                      " SELECT project, role, content, ts FROM messages")
                except Exception:
                    pass
            if ver < SCHEMA_VERSION:
                self.conn.execute("INSERT OR REPLACE INTO meta(k,v) VALUES('schema',?)",
                                  (str(SCHEMA_VERSION),))
            self.conn.commit()

    # ---- facts ----
    def remember(self, content):
        content = (content or "").strip()
        if not content:
            raise ValueError("empty memory")
        with self._lock:
            self.conn.execute("INSERT INTO facts(content, ts) VALUES(?,?)", (content, time.time()))
            self.conn.commit()

    def recall(self, query, limit=10):
        like = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        with self._lock:
            rows = self.conn.execute(
                "SELECT content FROM facts WHERE content LIKE ? ESCAPE '\\' ORDER BY ts DESC LIMIT ?",
                (like, limit)).fetchall()
        return [r["content"] for r in rows]

    def all_facts(self, limit=50):
        with self._lock:
            rows = self.conn.execute(
                "SELECT content FROM facts ORDER BY ts DESC LIMIT ?", (limit,)).fetchall()
        return [r["content"] for r in rows]

    # ---- projects (named threads) ----
    def project_get_or_create(self, name):
        name = (name or "").strip().lower().replace(" ", "-")[:60] or "default"
        now = time.time()
        with self._lock:
            self.conn.execute(
                "INSERT OR IGNORE INTO projects(name, created, updated) VALUES(?,?,?)",
                (name, now, now))
            self.conn.execute("UPDATE projects SET updated=? WHERE name=?", (now, name))
            self.conn.commit()
            return self.conn.execute("SELECT * FROM projects WHERE name=?", (name,)).fetchone()

    def project_list(self):
        with self._lock:
            return [dict(r) for r in self.conn.execute(
                "SELECT name, summary, created, updated FROM projects ORDER BY updated DESC")]

    def project_add_message(self, project, role, content):
        with self._lock:
            self.conn.execute(
                "INSERT INTO project_messages(project, role, content, ts) VALUES(?,?,?,?)",
                (project, role, content[:20000], time.time()))
            self.conn.execute("UPDATE projects SET updated=? WHERE name=?", (time.time(), project))
            self.conn.commit()

    def project_messages(self, project, limit=50):
        with self._lock:
            rows = self.conn.execute(
                "SELECT role, content, ts FROM project_messages WHERE project=? ORDER BY id DESC LIMIT ?",
                (project, limit)).fetchall()
        return [dict(r) for r in reversed(rows)]

    def project_set_summary(self, project, summary):
        with self._lock:
            self.conn.execute("UPDATE projects SET summary=? WHERE name=?",
                              (summary[:2000], project))
            self.conn.commit()

    # ---- startup/turn summaries (compact by default, full detail on demand) ----
    def startup_summary(self):
        facts = self.all_facts(10)
        projs = self.project_list()[:10]
        lines = [f"facts: {len(self.all_facts(1000))} stored"]
        lines += [f"- {f[:100]}" for f in facts[:5]]
        lines += [f"project: {p['name']} ({(p['summary'] or 'no summary')[:80]})" for p in projs]
        return "\n".join(lines)

    def save_summary(self, scope, content):
        with self._lock:
            self.conn.execute("INSERT INTO summaries(scope, content, ts) VALUES(?,?,?)",
                              (scope, content[:8000], time.time()))
            self.conn.commit()

    def latest_summary(self, scope):
        with self._lock:
            r = self.conn.execute(
                "SELECT content FROM summaries WHERE scope=? ORDER BY id DESC LIMIT 1",
                (scope,)).fetchone()
        return r["content"] if r else ""

    # ---- knowledge-graph edges ----
    def kg_add(self, src, rel, dst):
        with self._lock:
            self.conn.execute("INSERT INTO kg_edges(src, rel, dst, ts) VALUES(?,?,?,?)",
                              (src[:200], rel[:60], dst[:200], time.time()))
            self.conn.commit()

    def kg_query(self, src=None, rel=None, limit=50):
        q = "SELECT src, rel, dst FROM kg_edges WHERE 1=1"
        args = []
        if src:
            q += " AND src LIKE ?"
            args.append(f"%{src}%")
        if rel:
            q += " AND rel=?"
            args.append(rel)
        q += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        with self._lock:
            return [dict(r) for r in self.conn.execute(q, args)]

    # ---- approvals audit ----
    def audit_approval(self, tool, args, decision, by_channel=""):
        with self._lock:
            self.conn.execute(
                "INSERT INTO approvals_audit(tool, args, decision, by_channel, ts) VALUES(?,?,?,?,?)",
                (tool, str(args)[:2000], decision, by_channel, time.time()))
            self.conn.commit()

    def approvals_log(self, limit=100):
        with self._lock:
            return [dict(r) for r in self.conn.execute(
                "SELECT * FROM approvals_audit ORDER BY id DESC LIMIT ?", (limit,))]
