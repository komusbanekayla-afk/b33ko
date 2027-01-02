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

    def table_columns(self, table: str, connection=None) -> set[str]:
        """Return column names without exposing dialect-specific catalog SQL."""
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

    def table_columns(self, table: str, connection=None) -> set[str]:
        if not table.replace("_", "").isalnum():
            raise ValueError("invalid table name")
        if connection is not None:
            return {row["name"] for row in connection.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()}
        with self.connection() as conn:
            return {row["name"] for row in conn.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()}

    def execute(self, sql: str, params: Sequence[object] = ()):
        """Execute parameterised SQL in a managed transaction.

        For multi-statement work use transaction() and call conn.execute(...)
        directly so all statements share one atomic transaction.
        """
        with self.transaction() as conn:
            cursor = conn.execute(sql, tuple(params))
            rows = cursor.fetchall() if cursor.description else []
            return rows, cursor.rowcount, cursor.lastrowid


class PostgresConnection:
    """Small DB-API facade translating qmark SQL for psycopg callers."""
    def __init__(self, connection):
        self._connection = connection

    def execute(self, sql, params=()):
        return self._connection.execute(
            PostgresDatabase._translate_placeholders(sql), tuple(params)
        )

    def __getattr__(self, name):
        return getattr(self._connection, name)


class PostgresDatabase:
    """PostgreSQL implementation using psycopg 3.

    The driver is imported lazily so SQLite-only local installs do not require
    PostgreSQL dependencies. Connections are created per context, with dict rows.
    """

    dialect = "postgres"

    def __init__(self, dsn: str | None = None, *, connect_timeout: int = 10):
        self.dsn = dsn or os.getenv("DATABASE_URL")
        if not self.dsn:
            raise ValueError("DATABASE_URL is required for PostgreSQL")
        self.connect_timeout = connect_timeout

    def _connect(self):
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise RuntimeError(
                "PostgreSQL support requires psycopg[binary]>=3.2"
            ) from exc
        return psycopg.connect(
            self.dsn, connect_timeout=self.connect_timeout, row_factory=dict_row
        )

    @contextmanager
    def connection(self):
        conn = self._connect()
        try:
            yield PostgresConnection(conn)
        finally:
            conn.close()

    @contextmanager
    def transaction(self):
        conn = self._connect()
        try:
            with conn.transaction():
                yield PostgresConnection(conn)
        finally:
            conn.close()

    def migrate(self, migrations: Sequence[Migration]) -> None:
        with self.transaction() as conn:
            for migration in migrations:
                migration(conn)

    def placeholder(self, position: int) -> str:
        if position < 1:
            raise ValueError("placeholder position must be >= 1")
        return "%s"

    def table_columns(self, table: str, connection=None) -> set[str]:
        if not table.replace("_", "").isalnum():
            raise ValueError("invalid table name")
        if connection is not None:
            rows = connection.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema=current_schema() AND table_name=?",
                (table,),
            ).fetchall()
        else:
            with self.connection() as conn:
                rows = conn.execute(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema=current_schema() AND table_name=?",
                    (table,),
                ).fetchall()
        return {row["column_name"] for row in rows}

    @staticmethod
    def _translate_placeholders(sql: str) -> str:
        """Translate DB-API qmark placeholders outside quoted SQL literals."""
        out = []
        i = 0
        quote = None
        while i < len(sql):
            ch = sql[i]
            if quote:
                out.append(ch)
                if ch == quote:
                    if i + 1 < len(sql) and sql[i + 1] == quote:
                        out.append(sql[i + 1])
                        i += 1
                    else:
                        quote = None
            elif ch in ("'", '"'):
                quote = ch
                out.append(ch)
            elif ch == "?":
                out.append("%s")
            else:
                out.append(ch)
            i += 1
        return "".join(out)

    def execute(self, sql: str, params: Sequence[object] = ()):
        with self.transaction() as conn:
            cursor = conn.execute(self._translate_placeholders(sql), tuple(params))
            rows = cursor.fetchall() if cursor.description else []
            return rows, cursor.rowcount, None


def database_from_env():
    """Select PostgreSQL when DATABASE_URL is configured; SQLite otherwise."""
    dsn = os.getenv("DATABASE_URL")
    return PostgresDatabase(dsn) if dsn else SQLiteDatabase()
