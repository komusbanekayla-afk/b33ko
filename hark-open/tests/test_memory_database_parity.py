"""Backend parity and legacy-upgrade coverage for Hark memory."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agent.memory import Memory


class MemorySQLiteMigrationTests(unittest.TestCase):
    def test_legacy_sqlite_messages_are_preserved_and_copied(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "legacy.sqlite")
            conn = sqlite3.connect(path)
            conn.execute(
                "CREATE TABLE messages (id INTEGER PRIMARY KEY, project TEXT, "
                "role TEXT, content TEXT, ts REAL)"
            )
            conn.execute(
                "INSERT INTO messages(project, role, content, ts) VALUES(?,?,?,?)",
                ("legacy", "user", "keep this message", 123.0),
            )
            conn.commit()
            conn.close()

            memory = Memory(path)
            try:
                rows = memory.project_messages("legacy")
                self.assertEqual(
                    rows,
                    [{"role": "user", "content": "keep this message", "ts": 123.0}],
                )
                version = memory.conn.execute(
                    "SELECT v FROM meta WHERE k='schema'"
                ).fetchone()["v"]
                self.assertEqual(int(version), 4)
            finally:
                memory.close()


@unittest.skipUnless(os.getenv("DATABASE_URL"), "DATABASE_URL is not configured")
class MemoryPostgresParityTests(unittest.TestCase):
    def test_memory_operations_match_sqlite_contract(self):
        # Each CI run uses an isolated Postgres service database. A unique schema
        # keeps this test independent of other tests and repeated test invocations.
        import psycopg
        import uuid
        from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

        schema = "memory_test_" + uuid.uuid4().hex
        dsn = os.environ["DATABASE_URL"]
        with psycopg.connect(dsn, autocommit=True) as admin:
            admin.execute(f'CREATE SCHEMA "{schema}"')
        parts = urlsplit(dsn)
        query = dict(parse_qsl(parts.query))
        query["options"] = f"-csearch_path={schema}"
        isolated_dsn = urlunsplit(
            (parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment)
        )

        old = os.environ.get("DATABASE_URL")
        try:
            with patch.dict(os.environ, {"DATABASE_URL": isolated_dsn}):
                pg = Memory()
            with tempfile.TemporaryDirectory() as tmp:
                sqlite_memory = Memory(str(Path(tmp) / "memory.sqlite"))
                try:
                    # Fixed clock makes timestamp-bearing rows comparable
                    # across independent SQLite and PostgreSQL operations.
                    with patch("agent.memory.time.time", return_value=1700000000.0):
                        for store in (sqlite_memory, pg):
                            store.remember("parity fact")
                            store.project_get_or_create("Parity Project")
                            store.project_add_message("parity-project", "user", "hello")
                            store.save_summary("scope", "summary")
                            store.kg_add("source", "relates", "target")
                            store.audit_approval("tool", {"x": 1}, "allow", "test")

                    self.assertEqual(pg.recall("parity"), sqlite_memory.recall("parity"))
                    self.assertEqual(pg.all_facts(), sqlite_memory.all_facts())
                    self.assertEqual(
                        pg.project_list()[0]["name"],
                        sqlite_memory.project_list()[0]["name"],
                    )
                    self.assertEqual(
                        pg.project_messages("parity-project"),
                        sqlite_memory.project_messages("parity-project"),
                    )
                    self.assertEqual(
                        pg.latest_summary("scope"), sqlite_memory.latest_summary("scope")
                    )
                    self.assertEqual(pg.kg_query(), sqlite_memory.kg_query())
                    self.assertEqual(
                        pg.approvals_log()[0]["decision"],
                        sqlite_memory.approvals_log()[0]["decision"],
                    )
                finally:
                    sqlite_memory.close()
                    pg.close()
        finally:
            with psycopg.connect(dsn, autocommit=True) as admin:
                admin.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')
            if old is None:
                os.environ.pop("DATABASE_URL", None)
            else:
                os.environ["DATABASE_URL"] = old


if __name__ == "__main__":
    unittest.main()
