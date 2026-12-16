from datetime import datetime, timedelta, timezone
from unittest import TestCase
from unittest.mock import patch

from app.modules.audit import collector


class CollectorTests(TestCase):
    def test_failure_invalidates_freshness_and_empty_cycle_restores_it(self):
        with patch.object(collector, "_collection_state", (False, None)), patch.object(
            collector, "collect", side_effect=[True, RuntimeError("collecte refusée"), False, True],
        ):
            collector.run_collection()
            success = collector.status()
            self.assertTrue(success["available"])
            with self.assertRaises(RuntimeError):
                collector.run_collection()
            self.assertEqual(collector.status(), {"available": False, "lastSuccessAt": success["lastSuccessAt"]})
            collector.run_collection()
            self.assertFalse(collector.status()["available"])
            collector.run_collection()
            self.assertTrue(collector.status()["available"])

    def test_stale_status_and_anonymous_event(self):
        old = datetime.now(timezone.utc) - timedelta(minutes=4)
        with patch.object(collector, "_collection_state", (True, old)):
            self.assertEqual(collector.status(), {"available": False, "lastSuccessAt": old})
        raw = {"time": 1234, "type": "LOGIN_ERROR", "ipAddress": "192.0.2.1", "details": {"ignored": "secret"}}
        item = collector.normalize(raw)
        self.assertIsNone(item["subject"])
        self.assertEqual(item["occurred_at"], datetime.fromtimestamp(1.234, timezone.utc))
        self.assertEqual(item["id"], collector.normalize(raw)["id"])
        self.assertEqual(set(item), {"id", "occurred_at", "kind", "subject", "ip", "error"})
