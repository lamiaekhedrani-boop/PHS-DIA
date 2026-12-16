from datetime import datetime, timezone
from unittest import TestCase
from unittest.mock import Mock, patch

from app.modules.detection import service


class DetectionTests(TestCase):
    def evaluate(self, hour, kind="LOGIN", subject="test", failures=0, attempts=1, unusual_ip=0):
        event = {"id": "test", "subject": subject, "kind": kind,
                 "occurred_at": datetime(2026, 1, 1, hour, tzinfo=timezone.utc)}
        db = Mock()
        with patch.object(service, "features", return_value=dict(
            hour=hour, failures=failures, attempts=attempts, unusual_ip=unusual_ip,
        )) as extract, patch.object(service, "add_alert") as alert, patch.object(
            service.ml, "infer", return_value=None,
        ) as infer:
            service.evaluate(db, event)
            if not subject or kind == "LOGOUT":
                extract.assert_not_called()
                infer.assert_not_called()
            db.execute.assert_not_called()
            return [(c.args[2], c.args[3]) for c in alert.call_args_list]

    def test_utc_hours_and_only_successes(self):
        for hour in (8, 17):
            self.assertEqual(self.evaluate(hour), [])
        for hour in (7, 18):
            self.assertEqual(self.evaluate(hour), [("Connexion hors plage 08–18 h (UTC)", "Moyenne")])
        self.assertEqual(self.evaluate(18, "LOGIN_ERROR"), [])

    def test_failure_and_volume_boundaries(self):
        self.assertEqual(self.evaluate(9, "LOGIN_ERROR", failures=4, attempts=9), [])
        self.assertEqual(self.evaluate(9, "LOGIN_ERROR", failures=5, attempts=10), [
            ("Échecs répétés sur dix minutes", "Haute"), ("Fréquence de tentatives élevée", "Haute"),
        ])

    def test_ip_and_ineligible_events(self):
        self.assertEqual(self.evaluate(9, unusual_ip=1), [("Adresse IP inhabituelle", "Moyenne")])
        self.assertEqual(self.evaluate(9, "LOGIN_ERROR", unusual_ip=1), [])
        self.assertEqual(self.evaluate(9, subject=None), [])
        self.assertEqual(self.evaluate(9, "LOGOUT"), [])
