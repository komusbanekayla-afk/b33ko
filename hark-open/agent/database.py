"""Shared database contract and the behaviour-preserving SQLite adapter.

Stores can depend on DatabaseBackend instead of constructing database connections
or embedding backend lifecycle rules. SQL remains parameterised by callers using
the DB-API execute(sql, params) contract. SQLite remains the default backend.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from typing import Callable, ContextManager, Iterator, Protocol, Sequence, runtime_checkable


Migration = Callable[[object], None]


@runtime_checkable
class DatabaseBackend(Protocol):
    """Storage contract shared by SQLite and PostgreSQL implementations."""

    dialect: str

    def connection(self) -> ContextManager[object]:
        """Open a connection and always close it when the context exits."""
        ...

    def transaction(self) -> ContextManager[object]:
        """Open a connection-scoped transaction; commit or roll back atomically."""
        ...

    def migrate(self, migrations: Sequence[Migration]) -> None:
        """Apply migration callbacks atomically and in the supplied order."""
        ...

    def placeholder(self, position: int) -> str:
        """Return the dialect's parameter placeholder for a 1-based position."""
        ...


class SQLiteDatabase:
    """SQLite implementation retaining the project's existing local defaults."""

    dialect = "sqlite"

    def __init__(self, path: str | None = None, *, timeout: float = 15.0):
        self.path = path or os.getenv("DATABASE_PATH", "./data/b33ko.sqlite")
        self.timeout = timeout
        if self.path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)

    def _open(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.path, timeout=self.timeout, check_same_thread=False
        )
        conn.row_factory = sqlite3.Row
        conn.execute(f"PRAGMA busy_timeout={int(self.timeout * 1000)}")
        if self.path != ":memory:":
            conn.execute("PRAGMA journal_mode=WAL")
        return conn

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        conn = self._open()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        conn = self._open()
        try:
            # Explicit BEGIN makes DDL transactional too; sqlite3's legacy
            # implicit mode otherwise leaves CREATE TABLE outside rollback.
            conn.execute("BEGIN")
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def migrate(self, migrations: Sequence[Migration]) -> None:
        with self.transaction() as conn:
            for migration in migrations:
                migration(conn)

    def placeholder(self, position: int) -> str:
        if position < 1:
            raise ValueError("placeholder position must be >= 1")
        return "?"

    def execute(self, sql: str, params: Sequence[object] = ()):
        """Execute parameterised SQL in a managed transaction.

        For multi-statement work use transaction() and call conn.execute(...)
        directly so all statements share one atomic transaction.
        """
        with self.transaction() as conn:
            cursor = conn.execute(sql, tuple(params))
            rows = cursor.fetchall() if cursor.description else []
            return rows, cursor.rowcount, cursor.lastrowid
