from ipaddress import IPv4Address, IPv4Network
import json
from unittest import TestCase

import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal

from events import CURRENT, FEATURES, ROLES, extract, generate, rules
from study import ROOT, digest, fit, matrix, measure, predictions, reproduction


class ScientificTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "configs/study.json").read_text())
        cls.raw = generate(cls.config, "train")
        cls.frame = extract(cls.raw)

    def test_generator_deterministic_and_bounded(self):
        assert_frame_equal(self.raw, generate(self.config, "train"))
        self.assertTrue(self.raw["event_id"].is_unique)
        self.assertTrue(set(self.raw["role"]) <= set(ROLES))
        self.assertFalse(self.raw.isna().any().any())
        self.assertEqual(set(self.raw["is_anomaly"]), {0, 1})
        networks = [IPv4Network(cidr) for cidr in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
        self.assertTrue(all(any(IPv4Address(ip) in net for net in networks) for ip in self.raw["ip"].unique()))
        self.assertTrue((self.frame["failures"] <= self.frame["attempts"]).all())

    def test_time_causality_and_cohorts(self):
        first = self.raw.iloc[:350].copy()
        partial = extract(first)
        columns = ["event_id", *CURRENT, "log_gap"]
        assert_frame_equal(partial[columns], self.frame.iloc[:350][columns])
        panels = [generate(self.config, name) for name in self.config["panels"]]
        for i, panel in enumerate(panels):
            for later in panels[i + 1:]:
                self.assertFalse(set(panel["user"]) & set(later["user"]))
                self.assertFalse(set(panel["session"]) & set(later["session"]))
                self.assertLess(panel["timestamp"].max(), later["timestamp"].min())

    def test_window_edges_and_ip(self):
        data = pd.DataFrame({
            "event_id": ["a", "b", "c"], "user": ["u"] * 3,
            "timestamp": pd.to_datetime(["2025-01-01 00:00:00", "2025-01-01 00:10:00", "2025-01-01 00:10:01"], utc=True),
            "kind": ["LOGIN", "LOGIN_ERROR", "LOGIN"],
            "ip": ["192.0.2.1", "192.0.2.2", "192.0.2.1"],
        })
        frame = extract(data)
        self.assertEqual(frame["attempts"].tolist(), [1, 2, 2])
        self.assertEqual(frame["failures"].tolist(), [0, 1, 1])
        self.assertEqual(frame["unusual_ip"].tolist(), [0, 1, 0])
        self.assertEqual(rules(frame).tolist(), [True, False, True])

    def test_scoring_never_uses_labels_and_is_repeatable(self):
        params = dict(n_estimators=10, random_state=42, n_jobs=1)
        changed = self.frame.assign(is_anomaly=1 - self.frame["is_anomaly"])
        for columns in FEATURES.values():
            self.assertTrue(set(columns).isdisjoint({"is_anomaly", "role", "user", "session", "scenario", "ip"}))
            model, _ = fit(self.frame, columns, params)
            replay, _ = fit(changed, columns, params)
            flags, scores = predictions(model, self.frame, columns)
            np.testing.assert_array_equal(scores, predictions(replay, changed, columns)[1])
            np.testing.assert_array_equal(flags, model.predict(matrix(self.frame, columns)) == -1)
        self.assertEqual(digest(self.frame), digest(extract(generate(self.config, "train"))))

    def test_confusion_and_score_orientation(self):
        result = measure([0, 0, 1, 1], [0, 1, 0, 1], [0.0, 0.51, 0.50, 0.9])
        self.assertEqual([result[key] for key in ("tn", "fp", "fn", "tp")], [1, 1, 1, 1])
        self.assertEqual(result["roc_auc"], 0.75)
        self.assertEqual(result["balanced_accuracy"], 0.5)

    def test_reference(self):
        result = reproduction()
        self.assertAlmostEqual(result["candidate"]["test"]["accuracy"], 0.8670212765957447)
        self.assertEqual(result["benchmark"]["candidate"]["fp"], 104)
        self.assertEqual(result["final"]["candidate"]["fn"], 46)
