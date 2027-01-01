import os
import tempfile
import unittest

from agent.secrets_vault import LocalAESGCMProvider, SecretVault


class SecretsVaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "vault.sqlite")
        self.provider = LocalAESGCMProvider(b"v" * 32)
        self.vault = SecretVault(self.db, self.provider)

    def tearDown(self):
        self.tmp.cleanup()

    def test_secret_is_encrypted_at_rest(self):
        secret = "never-store-this-in-plaintext"
        self.vault.put("agent-alpha", "API_KEY", secret)
        with open(self.db, "rb") as handle:
            raw = handle.read()
        self.assertNotIn(secret.encode(), raw)
        self.assertEqual(self.vault.get("agent-alpha", "API_KEY"), secret)

    def test_agent_scope_isolation(self):
        self.vault.put("agent-alpha", "SHARED_NAME", "alpha-value")
        self.vault.put("agent-beta", "SHARED_NAME", "beta-value")
        self.assertEqual(self.vault.get("agent-alpha", "SHARED_NAME"), "alpha-value")
        self.assertEqual(self.vault.get("agent-beta", "SHARED_NAME"), "beta-value")
        with self.assertRaises(KeyError):
            self.vault.get("agent-gamma", "SHARED_NAME")

    def test_retrieval_audit_records_success_and_denial(self):
        self.vault.put("agent-alpha", "TOKEN", "secret-value")
        self.vault.get("agent-alpha", "TOKEN")
        with self.assertRaises(KeyError):
            self.vault.get("agent-alpha", "MISSING")
        events = self.vault.audit_events("agent-alpha")
        self.assertEqual([(e["action"], e["outcome"]) for e in events],
                         [("retrieve", "success"), ("retrieve", "denied")])

    def test_ciphertext_authentication_rejects_wrong_agent_scope(self):
        self.vault.put("agent-alpha", "TOKEN", "secret-value")
        with self.assertRaises(KeyError):
            self.vault.get("agent-beta", "TOKEN")

    def test_invalid_key_length_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalAESGCMProvider(b"short")


if __name__ == "__main__":
    unittest.main()
