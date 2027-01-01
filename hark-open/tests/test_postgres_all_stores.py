"""PostgreSQL integration coverage for every persistent agent store."""
import os
import unittest
import uuid
from unittest.mock import patch
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from agent.jobs import JobStore
from agent.memory import Memory
from agent.notifications import NotificationQueue
from agent.orchestration import TaskStore
from agent.secrets_vault import LocalAESGCMProvider, SecretVault


@unittest.skipUnless(os.getenv("DATABASE_URL"), "DATABASE_URL is not configured")
class AllStoresPostgresTests(unittest.TestCase):
    def test_all_five_stores_share_postgres_backend(self):
        import psycopg

        base_dsn = os.environ["DATABASE_URL"]
        schema = "b33ko_stores_" + uuid.uuid4().hex
        with psycopg.connect(base_dsn, autocommit=True) as admin:
            admin.execute(f'CREATE SCHEMA "{schema}"')
        parts = urlsplit(base_dsn)
        query = dict(parse_qsl(parts.query))
        query["options"] = f"-csearch_path={schema}"
        dsn = urlunsplit((parts.scheme, parts.netloc, parts.path,
                          urlencode(query), parts.fragment))

        memory = None
        try:
            with patch.dict(os.environ, {"DATABASE_URL": dsn}):
                memory = Memory()
                jobs = JobStore(memory)
                job_id = jobs.add("integration", {"hello": "world"},
                                  idempotency_key="pg-store-test")
                self.assertEqual(jobs.get(job_id)["status"], "queued")

                notifications = NotificationQueue()
                item, created = notifications.enqueue(
                    "dashboard", "integration-user", "Ready", "Store test",
                    "pg-store-notification")
                self.assertTrue(created)
                self.assertEqual(notifications.pending()[0]["id"], item["id"])
                self.assertEqual(notifications.acknowledge(item["id"])["status"],
                                 "delivered")

                tasks = TaskStore()
                task, created = tasks.create(
                    "qa", "Postgres task", {"message": "verify"}, "integration-user")
                self.assertTrue(created)
                class Agent:
                    def run(self, prompt, cancel_check=None):
                        return "ok:" + prompt
                completed = tasks.run_once(lambda _: Agent(), task["id"])
                self.assertEqual(completed["status"], "succeeded")

                vault = SecretVault(encryption=LocalAESGCMProvider(b"p" * 32))
                vault.put("integration-agent", "TOKEN", "encrypted-value")
                self.assertEqual(vault.get("integration-agent", "TOKEN"),
                                 "encrypted-value")
                self.assertEqual(vault.audit_events("integration-agent")[0]["outcome"],
                                 "success")
        finally:
            if memory is not None:
                memory.close()
            with psycopg.connect(base_dsn, autocommit=True) as admin:
                admin.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')


if __name__ == "__main__":
    unittest.main()
