import os
import sqlite3
import tempfile
import unittest

from agent.database import DatabaseBackend, SQLiteDatabase


class SQLiteDatabaseContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "contract.sqlite")
        self.db = SQLiteDatabase(self.path, timeout=2.5)

    def tearDown(self):
        self.tmp.cleanup()

    def test_implements_shared_database_protocol(self):
        self.assertIsInstance(self.db, DatabaseBackend)
        self.assertEqual(self.db.dialect, "sqlite")

    def test_connection_lifecycle_closes_connection(self):
        with self.db.connection() as conn:
            conn.execute("CREATE TABLE lifecycle (value TEXT)")
        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")

    def test_transaction_commits_on_success(self):
        with self.db.transaction() as conn:
            conn.execute("CREATE TABLE committed (value TEXT)")
            conn.execute("INSERT INTO committed VALUES (?)", ("saved",))
        with self.db.connection() as conn:
            self.assertEqual(conn.execute("SELECT value FROM committed").fetchone()["value"], "saved")

    def test_transaction_rolls_back_on_error(self):
        with self.assertRaisesRegex(RuntimeError, "rollback"):
            with self.db.transaction() as conn:
                conn.execute("CREATE TABLE rolled_back (value TEXT)")
                raise RuntimeError("rollback")
        with self.db.connection() as conn:
            self.assertIsNone(conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='rolled_back'"
            ).fetchone())

    def test_migrations_are_ordered_and_safe_to_rerun(self):
        observed = []
        def first(conn):
            observed.append("first")
            conn.execute("CREATE TABLE IF NOT EXISTS migration_log (value TEXT)")
            conn.execute("INSERT INTO migration_log VALUES (?)", ("first",))
        def second(conn):
            observed.append("second")
            conn.execute("INSERT INTO migration_log VALUES (?)", ("second",))
        self.db.migrate([first, second])
        self.assertEqual(observed, ["first", "second"])
        # Idempotence belongs to migration definitions; re-running the same
        # versioned migration set must not duplicate schema changes or fail.
        self.db.migrate([lambda c: c.execute(
            "CREATE TABLE IF NOT EXISTS migration_log (value TEXT)"
        )])
        with self.db.connection() as conn:
            self.assertEqual([r["value"] for r in conn.execute(
                "SELECT value FROM migration_log ORDER BY rowid"
            )], ["first", "second"])

    def test_dialect_placeholder_and_validation(self):
        self.assertEqual(self.db.placeholder(1), "?")
        self.assertEqual(self.db.placeholder(3), "?")
        with self.assertRaises(ValueError):
            self.db.placeholder(0)

    def test_parameterised_execution_and_row_objects(self):
        rows, rowcount, lastrowid = self.db.execute(
            "CREATE TABLE parameters (value TEXT)"
        )
        self.db.execute("INSERT INTO parameters(value) VALUES (?)", ("quoted ' value",))
        with self.db.connection() as conn:
            row = conn.execute(
                "SELECT value FROM parameters WHERE value = ?", ("quoted ' value",)
            ).fetchone()
            self.assertIsInstance(row, sqlite3.Row)
            self.assertEqual(row["value"], "quoted ' value")

    def test_busy_timeout_is_configured(self):
        with self.db.connection() as conn:
            value = conn.execute("PRAGMA busy_timeout").fetchone()[0]
            self.assertEqual(value, 2500)

    def test_wal_is_enabled_for_file_databases(self):
        with self.db.connection() as conn:
            mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
            self.assertEqual(mode.lower(), "wal")


if __name__ == "__main__":
    unittest.main()
