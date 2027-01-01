import os
import tempfile
import unittest

from agent.notifications import NotificationQueue, TelegramDelivery


class NotificationQueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.queue = NotificationQueue(os.path.join(self.tmp.name, "notifications.sqlite"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_deduplication_returns_one_stable_notification(self):
        first, created = self.queue.enqueue("dashboard", "user-1", "Task done", "finished", "task-1-done")
        second, created_again = self.queue.enqueue("dashboard", "user-1", "Task done duplicate", "duplicate", "task-1-done")
        self.assertTrue(created)
        self.assertFalse(created_again)
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(self.queue.list()), 1)

    def test_pending_delivery_preserves_enqueue_order(self):
        first, _ = self.queue.enqueue("dashboard", "user-1", "First", "one", "order-1")
        second, _ = self.queue.enqueue("dashboard", "user-1", "Second", "two", "order-2")
        pending = self.queue.pending("dashboard")
        self.assertEqual([item["id"] for item in pending], [first["id"], second["id"]])

    def test_acknowledgement_is_idempotent_and_marks_delivery(self):
        item, _ = self.queue.enqueue("dashboard", "user-1", "Ready", "body", "ack-1")
        first = self.queue.acknowledge(item["id"])
        second = self.queue.acknowledge(item["id"])
        self.assertEqual(first["status"], "delivered")
        self.assertEqual(second["status"], "delivered")
        self.assertEqual(second["attempts"], 1)
        self.assertEqual(self.queue.pending("dashboard"), [])

    def test_failed_delivery_returns_to_pending_for_retry(self):
        item, _ = self.queue.enqueue("dashboard", "user-1", "Retry", "body", "retry-1")
        failed = self.queue.fail(item["id"], "temporary transport failure")
        self.assertEqual(failed["status"], "pending")
        self.assertEqual(failed["attempts"], 1)
        self.assertEqual(self.queue.pending("dashboard")[0]["id"], item["id"])

    def test_telegram_transport_is_blocked_without_bot_token(self):
        delivery = TelegramDelivery(token="")
        self.assertFalse(delivery.configured)
        with self.assertRaisesRegex(RuntimeError, "B33KO_TELEGRAM_BOT_TOKEN"):
            delivery.send("123", "no send")

    def test_telegram_transport_can_be_configured_without_sending(self):
        delivery = TelegramDelivery(token="test-token")
        self.assertTrue(delivery.configured)


if __name__ == "__main__":
    unittest.main()
