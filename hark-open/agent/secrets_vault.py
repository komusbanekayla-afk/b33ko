"""Scoped encrypted secret storage with a swappable encryption provider."""
import base64
import os
import sqlite3
import time
from abc import ABC, abstractmethod
from contextlib import contextmanager

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class EncryptionProvider(ABC):
    @abstractmethod
    def encrypt(self, plaintext: bytes, associated_data: bytes) -> bytes:
        raise NotImplementedError

    @abstractmethod
    def decrypt(self, ciphertext: bytes, associated_data: bytes) -> bytes:
        raise NotImplementedError


class LocalAESGCMProvider(EncryptionProvider):
    """AES-256-GCM adapter. Key material must be supplied by the runtime."""

    def __init__(self, key: bytes):
        if not isinstance(key, bytes) or len(key) != 32:
            raise ValueError("vault key must be exactly 32 bytes")
        self._aead = AESGCM(key)

    @classmethod
    def from_env(cls, name="B33KO_VAULT_KEY"):
        raw = os.getenv(name, "")
        if not raw:
            raise RuntimeError(name + " is required")
        try:
            key = base64.urlsafe_b64decode(raw.encode("ascii"))
        except Exception as exc:
            raise ValueError(name + " must be URL-safe base64") from exc
        return cls(key)

    def encrypt(self, plaintext: bytes, associated_data: bytes) -> bytes:
        import secrets
        nonce = secrets.token_bytes(12)
        return nonce + self._aead.encrypt(nonce, plaintext, associated_data)

    def decrypt(self, ciphertext: bytes, associated_data: bytes) -> bytes:
        if len(ciphertext) < 28:
            raise ValueError("invalid encrypted secret")
        return self._aead.decrypt(ciphertext[:12], ciphertext[12:], associated_data)


class LocalKeyManagementAdapter:
    """Local key-provider contract; implementations may later wrap a KMS or HSM."""

    def __init__(self, encryption: EncryptionProvider):
        if not isinstance(encryption, EncryptionProvider):
            raise TypeError("encryption must implement EncryptionProvider")
        self._encryption = encryption

    def encryption_provider(self) -> EncryptionProvider:
        return self._encryption


class SecretVault:
    """Local SQLite adapter; callers must always specify an agent scope."""

    def __init__(self, db_path: str, encryption: EncryptionProvider):
        self.db_path = db_path
        self.encryption = encryption
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._init()

    @contextmanager
    def _db(self):
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=15000")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init(self):
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS vault_secrets (
                agent_id TEXT NOT NULL, secret_name TEXT NOT NULL,
                ciphertext BLOB NOT NULL, updated_at REAL NOT NULL,
                PRIMARY KEY(agent_id, secret_name))""")
            db.execute("""CREATE TABLE IF NOT EXISTS vault_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT, agent_id TEXT NOT NULL,
                secret_name TEXT NOT NULL, action TEXT NOT NULL,
                outcome TEXT NOT NULL, created_at REAL NOT NULL)""")

    @staticmethod
    def _validate(agent_id, secret_name):
        if not isinstance(agent_id, str) or not agent_id.strip():
            raise ValueError("agent_id is required")
        if not isinstance(secret_name, str) or not secret_name.strip():
            raise ValueError("secret_name is required")
        if len(agent_id) > 128 or len(secret_name) > 160:
            raise ValueError("agent_id or secret_name too long")

    @staticmethod
    def _aad(agent_id, secret_name):
        return (agent_id + "\\0" + secret_name).encode("utf-8")

    def put(self, agent_id: str, secret_name: str, value: str) -> None:
        self._validate(agent_id, secret_name)
        if not isinstance(value, str) or not value:
            raise ValueError("secret value is required")
        encrypted = self.encryption.encrypt(value.encode("utf-8"),
                                            self._aad(agent_id, secret_name))
        with self._db() as db:
            db.execute("""INSERT INTO vault_secrets(agent_id,secret_name,ciphertext,updated_at)
                VALUES(?,?,?,?) ON CONFLICT(agent_id,secret_name)
                DO UPDATE SET ciphertext=excluded.ciphertext,updated_at=excluded.updated_at""",
                (agent_id, secret_name, encrypted, time.time()))

    def get(self, agent_id: str, secret_name: str) -> str:
        self._validate(agent_id, secret_name)
        missing = False
        with self._db() as db:
            row = db.execute("SELECT ciphertext FROM vault_secrets WHERE agent_id=? AND secret_name=?",
                             (agent_id, secret_name)).fetchone()
            if row is None:
                db.execute("INSERT INTO vault_audit(agent_id,secret_name,action,outcome,created_at) VALUES(?,?,?,?,?)",
                           (agent_id, secret_name, "retrieve", "denied", time.time()))
                missing = True
            else:
                try:
                    plaintext = self.encryption.decrypt(bytes(row["ciphertext"]),
                                                        self._aad(agent_id, secret_name))
                except Exception:
                    db.execute("INSERT INTO vault_audit(agent_id,secret_name,action,outcome,created_at) VALUES(?,?,?,?,?)",
                               (agent_id, secret_name, "retrieve", "error", time.time()))
                    raise
                db.execute("INSERT INTO vault_audit(agent_id,secret_name,action,outcome,created_at) VALUES(?,?,?,?,?)",
                           (agent_id, secret_name, "retrieve", "success", time.time()))
        if missing:
            raise KeyError("secret not found in agent scope")
        return plaintext.decode("utf-8")

    def delete(self, agent_id: str, secret_name: str) -> bool:
        self._validate(agent_id, secret_name)
        with self._db() as db:
            cur = db.execute("DELETE FROM vault_secrets WHERE agent_id=? AND secret_name=?",
                             (agent_id, secret_name))
            return cur.rowcount == 1

    def audit_events(self, agent_id: str):
        if not isinstance(agent_id, str) or not agent_id.strip():
            raise ValueError("agent_id is required")
        with self._db() as db:
            return [dict(row) for row in db.execute(
                "SELECT id,agent_id,secret_name,action,outcome,created_at FROM vault_audit "
                "WHERE agent_id=? ORDER BY id", (agent_id,))]
