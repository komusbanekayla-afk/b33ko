"""Durable, single-node orchestration store and cooperative task runner.

SQLite is the local/staging adapter. Production multi-replica deployments must use
a shared transactional database before running more than one worker.
"""
import json
import logging
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager

log = logging.getLogger("b33ko.orchestration")
TERMINAL = {"succeeded", "failed", "cancelled"}


class TaskStore:
    def __init__(self, path=None):
        self.path = path or os.getenv("ORCHESTRATION_DB", "./data/orchestration.sqlite")
        if self.path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        self._init()

    @contextmanager
    def db(self):
        conn = sqlite3.connect(self.path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=15000")
        if self.path != ":memory:":
            conn.execute("PRAGMA journal_mode=WAL")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init(self):
        with self.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS orchestration_tasks(
              id TEXT PRIMARY KEY, parent_id TEXT, department TEXT NOT NULL,
              agent_id TEXT, owner TEXT NOT NULL, title TEXT NOT NULL,
              payload TEXT NOT NULL, status TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
              max_attempts INTEGER NOT NULL DEFAULT 3, idempotency_key TEXT UNIQUE,
              trace_id TEXT NOT NULL, result TEXT, error TEXT,
              cancel_requested INTEGER NOT NULL DEFAULT 0,
              created_at REAL NOT NULL, updated_at REAL NOT NULL,
              available_at REAL NOT NULL DEFAULT 0, started_at REAL, finished_at REAL
            );
            CREATE INDEX IF NOT EXISTS idx_orch_ready
              ON orchestration_tasks(status, available_at, created_at);
            CREATE TABLE IF NOT EXISTS orchestration_dependencies(
              task_id TEXT NOT NULL, depends_on TEXT NOT NULL,
              PRIMARY KEY(task_id, depends_on)
            );
            CREATE TABLE IF NOT EXISTS orchestration_events(
              seq INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
              trace_id TEXT NOT NULL, event TEXT NOT NULL, detail TEXT NOT NULL,
              created_at REAL NOT NULL
            );
            """)

    def _event(self, c, task_id, trace_id, event, detail):
        now = time.time()
        c.execute("INSERT INTO orchestration_events(task_id,trace_id,event,detail,created_at) VALUES(?,?,?,?,?)",
                  (task_id, trace_id, event, json.dumps(detail, separators=(",", ":"), default=str), now))
        log.info(json.dumps({"event": event, "task_id": task_id, "trace_id": trace_id,
                             "detail": detail, "timestamp": now}, separators=(",", ":"), default=str))

    def create(self, department, title, payload, owner, agent_id=None,
               idempotency_key=None, parent_id=None, dependencies=None, max_attempts=3):
        department = str(department).strip().lower()
        title = str(title).strip()
        owner = str(owner).strip()
        if not department or len(department) > 60 or not title or len(title) > 200 or not owner:
            raise ValueError("department, title (max 200) and owner are required")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
        if not 1 <= int(max_attempts) <= 8:
            raise ValueError("max_attempts must be between 1 and 8")
        now, tid, trace = time.time(), str(uuid.uuid4()), str(uuid.uuid4())
        with self.db() as c:
            if idempotency_key:
                old = c.execute("SELECT * FROM orchestration_tasks WHERE idempotency_key=?",
                                (str(idempotency_key)[:160],)).fetchone()
                if old:
                    return self._row(old), False
            if parent_id and not c.execute("SELECT 1 FROM orchestration_tasks WHERE id=?", (parent_id,)).fetchone():
                raise ValueError("parent task not found")
            c.execute("""INSERT INTO orchestration_tasks
              (id,parent_id,department,agent_id,owner,title,payload,status,attempts,max_attempts,
               idempotency_key,trace_id,created_at,updated_at,available_at)
              VALUES(?,?,?,?,?,?,?,'queued',0,?,?,?,?,?,?)""",
              (tid,parent_id,department,str(agent_id) if agent_id is not None else None,
               owner,title,json.dumps(payload),int(max_attempts),
               str(idempotency_key)[:160] if idempotency_key else None,trace,now,now,now))
            for dep in dependencies or []:
                if not c.execute("SELECT 1 FROM orchestration_tasks WHERE id=?", (dep,)).fetchone():
                    raise ValueError("dependency task not found: " + str(dep))
                c.execute("INSERT INTO orchestration_dependencies(task_id,depends_on) VALUES(?,?)",(tid,dep))
            self._event(c, tid, trace, "queued", {"department":department,"owner":owner,"parent_id":parent_id})
            return self._row(c.execute("SELECT * FROM orchestration_tasks WHERE id=?", (tid,)).fetchone()), True

    @staticmethod
    def _row(row):
        if not row: return None
        d=dict(row)
        for k in ("payload","result"):
            if d.get(k):
                try: d[k]=json.loads(d[k])
                except (ValueError,TypeError): pass
        d["cancel_requested"]=bool(d.get("cancel_requested"))
        return d

    def get(self, task_id):
        with self.db() as c:
            return self._row(c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task_id,)).fetchone())

    def list(self, limit=100):
        with self.db() as c:
            rows=c.execute("SELECT * FROM orchestration_tasks ORDER BY created_at DESC LIMIT ?",(max(1,min(int(limit),200)),))
            return [self._row(r) for r in rows]

    def events(self, task_id, limit=200):
        with self.db() as c:
            return [dict(r) for r in c.execute(
                "SELECT seq,task_id,trace_id,event,detail,created_at FROM orchestration_events WHERE task_id=? ORDER BY seq LIMIT ?",
                (task_id,max(1,min(int(limit),500))))]

    def cancel(self, task_id, by):
        with self.db() as c:
            r=c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task_id,)).fetchone()
            if not r: return None
            if r["status"] in TERMINAL: return self._row(r)
            now=time.time()
            if r["status"]=="queued":
                c.execute("UPDATE orchestration_tasks SET status='cancelled',cancel_requested=1,updated_at=?,finished_at=? WHERE id=?",(now,now,task_id))
                event="cancelled"
            else:
                c.execute("UPDATE orchestration_tasks SET cancel_requested=1,updated_at=? WHERE id=?",(now,task_id))
                event="cancellation_requested"
            self._event(c,task_id,r["trace_id"],event,{"by":str(by)[:120]})
            return self._row(c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task_id,)).fetchone())

    def _claim(self, task_id=None):
        with self.db() as c:
            now=time.time()
            where="t.status='queued' AND t.available_at<=? AND t.cancel_requested=0"
            args=[now]
            if task_id: where+=" AND t.id=?"; args.append(task_id)
            row=c.execute(f"""SELECT t.* FROM orchestration_tasks t WHERE {where}
              AND NOT EXISTS (SELECT 1 FROM orchestration_dependencies d
                JOIN orchestration_tasks p ON p.id=d.depends_on
                WHERE d.task_id=t.id AND p.status!='succeeded')
              ORDER BY t.created_at LIMIT 1""",args).fetchone()
            if not row: return None
            updated=c.execute("""UPDATE orchestration_tasks SET status='running',attempts=attempts+1,
              started_at=?,updated_at=? WHERE id=? AND status='queued'""",(now,now,row["id"]))
            if updated.rowcount != 1: return None
            self._event(c,row["id"],row["trace_id"],"running",{"attempt":row["attempts"]+1})
            return self._row(c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(row["id"],)).fetchone())

    def _cancelled(self, task_id):
        with self.db() as c:
            r=c.execute("SELECT cancel_requested FROM orchestration_tasks WHERE id=?",(task_id,)).fetchone()
            return not r or bool(r["cancel_requested"])

    def _finish(self, task, status, result=None, error=None):
        now=time.time()
        with self.db() as c:
            r=c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task["id"],)).fetchone()
            if not r: return None
            if r["cancel_requested"]: status="cancelled"
            c.execute("""UPDATE orchestration_tasks SET status=?,result=?,error=?,updated_at=?,finished_at=?
              WHERE id=?""",(status,json.dumps(result,default=str) if result is not None else None,
              str(error)[:2000] if error else None,now,now,task["id"]))
            self._event(c,task["id"],task["trace_id"],status,{"attempt":r["attempts"],"error":str(error)[:300] if error else None})
            return self._row(c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task["id"],)).fetchone())

    def recover_interrupted(self):
        """Requeue tasks left running by a process that exited unexpectedly."""
        recovered = []
        now = time.time()
        with self.db() as c:
            rows = c.execute(
                "SELECT id,trace_id,attempts,max_attempts,cancel_requested FROM orchestration_tasks WHERE status='running'"
            ).fetchall()
            for row in rows:
                if row["cancel_requested"]:
                    status = "cancelled"
                    c.execute(
                        "UPDATE orchestration_tasks SET status=?,error=?,updated_at=?,finished_at=? WHERE id=?",
                        (status, "cancelled while worker process was interrupted", now, now, row["id"])
                    )
                elif row["attempts"] >= row["max_attempts"]:
                    status = "failed"
                    c.execute(
                        "UPDATE orchestration_tasks SET status=?,error=?,updated_at=?,finished_at=? WHERE id=?",
                        (status, "worker process exited during execution", now, now, row["id"])
                    )
                else:
                    status = "queued"
                    c.execute(
                        "UPDATE orchestration_tasks SET status=?,error=?,available_at=?,updated_at=? WHERE id=?",
                        (status, "recovered after worker process exit", now, now, row["id"])
                    )
                self._event(c, row["id"], row["trace_id"], "worker_recovered",
                            {"previous_status": "running", "new_status": status,
                             "attempts": row["attempts"]})
                recovered.append({"id": row["id"], "status": status})
        return recovered

    def run_once(self, agent_factory, task_id=None):
        task=self._claim(task_id)
        if not task: return None
        try:
            if self._cancelled(task["id"]):
                return self._finish(task,"cancelled")
            agent=agent_factory(task)
            prompt=task["payload"].get("message") or task["payload"].get("task") or task["title"]
            result=agent.run(prompt, cancel_check=lambda: self._cancelled(task["id"]))
            if self._cancelled(task["id"]):
                return self._finish(task,"cancelled")
            return self._finish(task,"succeeded",{"reply":result})
        except Exception as exc:
            with self.db() as c:
                row=c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task["id"],)).fetchone()
                cancelled=bool(row["cancel_requested"]) if row else False
                retry=not cancelled and row and row["attempts"] < row["max_attempts"]
                if retry:
                    delay=min(60,2 ** int(row["attempts"]))
                    c.execute("UPDATE orchestration_tasks SET status='queued',error=?,available_at=?,updated_at=? WHERE id=?",
                              (str(exc)[:2000],time.time()+delay,time.time(),task["id"]))
                    self._event(c,task["id"],task["trace_id"],"retry_scheduled",{"attempt":row["attempts"],"delay_seconds":delay,"error_type":type(exc).__name__})
                    return self._row(c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task["id"],)).fetchone())
            return self._finish(task,"cancelled" if cancelled else "failed",error=exc)


class TaskCancelled(Exception):
    pass
