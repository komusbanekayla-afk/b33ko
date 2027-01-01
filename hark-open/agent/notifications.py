"""Durable ordered notification queue with idempotent enqueue and at-least-once delivery."""
import json
import os
import sqlite3
import time
import uuid
from contextlib import contextmanager


class NotificationQueue:
    def __init__(self, path=None):
        self.path = path or os.getenv("NOTIFICATIONS_DB", "./data/notifications.sqlite")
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
            c.execute("""CREATE TABLE IF NOT EXISTS notifications (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                id TEXT NOT NULL UNIQUE,
                dedup_key TEXT NOT NULL UNIQUE,
                channel TEXT NOT NULL,
                recipient TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                payload TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                delivered_at REAL,
                last_error TEXT
            )""")
            c.execute("CREATE INDEX IF NOT EXISTS idx_notifications_ready ON notifications(status,seq)")

    @staticmethod
    def _row(row):
        if not row:
            return None
        value = dict(row)
        value["payload"] = json.loads(value["payload"])
        return value

    def enqueue(self, channel, recipient, title, body, dedup_key, payload=None):
        channel, recipient, title = str(channel).strip(), str(recipient).strip(), str(title).strip()
        dedup_key = str(dedup_key).strip()
        if channel not in ("dashboard", "telegram"):
            raise ValueError("unsupported notification channel")
        if not recipient or not title or not dedup_key:
            raise ValueError("recipient, title and dedup_key are required")
        now, nid = time.time(), str(uuid.uuid4())
        with self.db() as c:
            c.execute("""INSERT OR IGNORE INTO notifications
                (id,dedup_key,channel,recipient,title,body,payload,status,attempts,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?,'pending',0,?,?)""",
                (nid,dedup_key,channel,recipient,title,str(body),json.dumps(payload or {},default=str),now,now))
            row = c.execute("SELECT * FROM notifications WHERE dedup_key=?", (dedup_key,)).fetchone()
            return self._row(row), row["id"] == nid

    def list(self, limit=100):
        with self.db() as c:
            rows = c.execute("SELECT * FROM notifications ORDER BY seq LIMIT ?",
                             (max(1,min(int(limit),500)),)).fetchall()
            return [self._row(row) for row in rows]

    def pending(self, channel="dashboard", limit=100):
        with self.db() as c:
            rows = c.execute("SELECT * FROM notifications WHERE channel=? AND status='pending' ORDER BY seq LIMIT ?",
                             (channel,max(1,min(int(limit),500)))).fetchall()
            return [self._row(row) for row in rows]

    def acknowledge(self, notification_id):
        now = time.time()
        with self.db() as c:
            row = c.execute("SELECT * FROM notifications WHERE id=?", (notification_id,)).fetchone()
            if not row:
                return None
            if row["status"] != "delivered":
                c.execute("UPDATE notifications SET status='delivered',attempts=attempts+1,updated_at=?,delivered_at=?,last_error=NULL WHERE id=?",
                          (now,now,notification_id))
            return self._row(c.execute("SELECT * FROM notifications WHERE id=?", (notification_id,)).fetchone())

    def fail(self, notification_id, error):
        with self.db() as c:
            row = c.execute("SELECT * FROM notifications WHERE id=?", (notification_id,)).fetchone()
            if not row:
                return None
            c.execute("UPDATE notifications SET status='pending',attempts=attempts+1,updated_at=?,last_error=? WHERE id=?",
                      (time.time(),str(error)[:1000],notification_id))
            return self._row(c.execute("SELECT * FROM notifications WHERE id=?", (notification_id,)).fetchone())


class TelegramDelivery:
    """Telegram transport is enabled only when a bot token is configured."""

    token_env = "B33KO_TELEGRAM_BOT_TOKEN"

    def __init__(self, token=None):
        self.token = token or os.getenv(self.token_env, "")

    @property
    def configured(self):
        return bool(self.token)

    def send(self, chat_id, text):
        if not self.configured:
            raise RuntimeError(self.token_env + " is required for Telegram delivery")
        import urllib.parse
        import urllib.request
        data = urllib.parse.urlencode({"chat_id": str(chat_id), "text": str(text)}).encode()
        request = urllib.request.Request(
            "https://api.telegram.org/bot" + self.token + "/sendMessage",
            data=data, method="POST")
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode())
        if not result.get("ok"):
            raise RuntimeError("Telegram delivery was not accepted")
        return result
