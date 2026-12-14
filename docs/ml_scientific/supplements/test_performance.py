"""Contrôles de la causalité, du partage et du budget d'alertes."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from optimize import AREA, critical, flags, incident_metrics, risk, threshold
from ueba import ALL, extract_history, simulate


class OptimizationTests(unittest.TestCase):
    def test_threshold_respects_ties(self):
        y = [0, 0, 0, 1, 1, 1]
        s = np.array([.3, .3, .6, .3, .7, .8])
        self.assertEqual(threshold(y, s, budget=0), .7)
        self.assertEqual(flags(s, .7).tolist(), [False, False, False, False, True, True])
        self.assertEqual(threshold(y, s, beta=2), .3)
        self.assertIsNone(threshold([0, 1], np.ones(2), budget=0))

    def test_synthetic_partitions_replay_and_no_future(self):
        config = json.loads((AREA / "config.json").read_text())
        config["cohorts"] = {name: [seed, 12, date, prevalence, weights]
                             for name, (seed, _, date, prevalence, weights) in config["cohorts"].items()}
        train = simulate(config, "train")
        pd.testing.assert_frame_equal(train, simulate(config, "train"))
        final = simulate(config, "final_a")
        self.assertFalse(set(train.user) & set(final.user))
        self.assertFalse(set(train.session) & set(final.session))
        self.assertLess(train.timestamp.max(), final.timestamp.min())
        self.assertTrue(set(ALL).isdisjoint({"user", "session", "role", "scenario", "is_anomaly"}))
        prefix = final.head(len(final) // 2)
        full = extract_history(final, 5)
        before = extract_history(prefix, 5)
        pd.testing.assert_frame_equal(full.head(len(prefix)), before)
        self.assertTrue(np.isfinite(full.loc[:, list(ALL)]).all().all())
        self.assertTrue((full.failures <= full.attempts).all())
        self.assertTrue((full.failures <= full.failures_1h).all())
        self.assertTrue((full.failures_1h <= full.failures_24h).all())
        self.assertTrue(full.ip_frequency.between(0, 1).all())
        self.assertTrue(full.loc[full.cold == 1, "hour_distance"].eq(0).all())
        self.assertTrue(full.groupby("user").head(1).cold.eq(1).all())

    def test_incident_and_critical_override(self):
        frame = pd.DataFrame(dict(user=["u", "u", "u", "v"], session=["a", "a", "b", "c"],
                                  timestamp=pd.to_datetime(["2026-01-01T00:00Z", "2026-01-01T00:06Z",
                                                           "2026-01-01T01:00Z", "2026-01-01T01:10Z"]),
                                  is_anomaly=[1, 1, 0, 0], kind=["LOGIN_ERROR"]*4,
                                  attempts=[5, 6, 1, 10], failures=[5, 6, 1, 4], unusual_ip=0, hour=1))
        predicted = flags(risk(frame, np.zeros(4), np.array([1.])), 2.0)
        np.testing.assert_array_equal(predicted, critical(frame))
        result = incident_metrics(frame, predicted, 30)
        self.assertEqual(result["alert_groups"], 2)
        self.assertEqual(result["false_groups"], 1)
        self.assertEqual(result["incident_recall"], 1.0)


if __name__ == "__main__":
    unittest.main()
