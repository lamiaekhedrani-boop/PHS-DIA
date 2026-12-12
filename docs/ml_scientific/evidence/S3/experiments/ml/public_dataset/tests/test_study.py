import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.events import DAY, NATIVE, Event, History, from_keycloak, from_rba
from src.prepare import PARTS, boundaries, choose, connect, ingest, profile
from src.runtime import BUDGET, check_memory, rss_mib
from src.study import blind_sample, cutoff, distinct_sample, fit_if, measure, time_score


def event(time, ok=True, subject="u", ip="192.0.2.1"):
    return Event(time, subject, ip, ok)


class EventTests(unittest.TestCase):
    def test_equivalent_events(self):
        rba = from_rba({"User ID": "u", "IP Address": "192.0.2.1",
                        "Login Timestamp": "2020-02-03 12:43:30.772", "Login Successful": "False"})
        _, kc = from_keycloak({"userId": "u", "ipAddress": "::ffff:192.0.2.1",
                               "time": rba.time, "type": "LOGIN_ERROR"})
        self.assertEqual(rba, kc)
        self.assertEqual(History().features(rba), History().features(kc))

    def test_windows_future_and_ties(self):
        h = History()
        original = event(0, False)
        h.features(original)
        h.append(original)
        tie = event(600_000, False)
        self.assertEqual(h.features(tie)["failures_10min"], 2)
        self.assertEqual(h.features(tie)["history_size"], 1)
        h.append(tie)
        self.assertEqual(h.features(event(600_001))["attempts_10min"], 2)
        with self.assertRaises(ValueError):
            h.features(event(0))
        self.assertEqual(h.features(event(31 * DAY))["history_size"], 0)

    def test_new_subject_missing_and_dedup(self):
        h = History()
        anonymous = event(0, False, None, None)
        f = h.features(anonymous)
        h.append(anonymous)
        self.assertEqual(f["missing_subject"], 1)
        self.assertEqual(f["missing_ip"], 1)
        self.assertEqual(h.features(event(1))["history_size"], 0)
        self.assertEqual(h.features(event(1))["unusual_ip"], 0)
        raw = {"time": 0, "type": "LOGIN_ERROR"}
        self.assertEqual(from_keycloak(raw)[0], from_keycloak(raw)[0])
        self.assertNotEqual(from_keycloak(raw)[0], from_keycloak(dict(raw, sessionId="new"))[0])

    def test_historical_ip_only_past_success(self):
        h = History()
        h.append(event(0))
        result = h.features(event(1, ip="192.0.2.2"))
        self.assertEqual(result["unusual_ip"], 1)
        self.assertEqual(result["ip_frequency"], 0)
        self.assertEqual(result["unique_ips_24h"], 2)
        self.assertEqual(tuple(result), NATIVE)
        self.assertTrue({"attack", "ato", "ip", "subject"}.isdisjoint(NATIVE))

    def test_partitions_and_primary_key(self):
        from io import StringIO
        records = "\n".join(f"{i},{1580000000 + i},u,192.0.2.1,true,false,false,desktop" for i in range(100))
        header = "index,Login Timestamp,User ID,IP Address,Login Successful,Is Attack IP,Is Account Takeover,Device Type\n"
        with tempfile.TemporaryDirectory() as directory, connect(Path(directory) / "db") as db:
            ingest(db, StringIO(header + records), 0)
            cuts = boundaries(db, profile(db), True)
            self.assertEqual(len(cuts), len(PARTS) + 1)
            self.assertEqual(sorted(set(cuts)), cuts)
            count = sum(db.execute("SELECT count(*) FROM event WHERE t>=? AND t<?", pair).fetchone()[0]
                        for pair in zip(cuts[:-1], cuts[1:]))
            self.assertEqual(count, 100)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO event SELECT * FROM event LIMIT 1")


class StudyTests(unittest.TestCase):
    def test_ties_and_weighted_metrics(self):
        y = [0, 0, 0, 1]
        scores = [2, 2, 1, 3]
        threshold = cutoff(y, scores, .34)
        self.assertEqual(threshold, 2)
        result = measure(y, scores, threshold, [10, 10, 10, 1])
        self.assertEqual((result["tn"], result["fp"], result["fn"], result["tp"]), (30, 0, 0, 1))
        self.assertIsNone(measure([0], [1], 2)["ap"])

    def test_reproducible_sampling_and_unlabelled_fitting(self):
        frame = pd.DataFrame(np.random.default_rng(42).normal(size=(360, len(NATIVE))), columns=list(NATIVE))
        from src.study import DEVICE_COLUMNS
        for column in DEVICE_COLUMNS:
            frame[column] = 0.
        frame["id"] = range(len(frame))
        frame["attack"] = np.arange(len(frame)) % 2
        self.assertEqual(distinct_sample(frame, 100, 100).id.tolist(), distinct_sample(frame, 100, 100).id.tolist())
        manifest = {"negative_sampling_modulus": 1, "partitions": {"D1": {}}}
        blind = blind_sample(frame, manifest, 300)
        self.assertNotIn("attack", blind)
        self.assertTrue(blind.equals(blind_sample(frame.drop(columns="attack"), manifest, 300)))
        params = dict(n_estimators=8, max_samples=128, contamination="auto", random_state=42)
        one, _ = fit_if(blind, NATIVE[:3], params)
        two, _ = fit_if(blind, NATIVE[:3], params)
        self.assertTrue(np.allclose(time_score(one, blind, NATIVE[:3])[0], time_score(two, blind, NATIVE[:3])[0]))
        self.assertEqual(one.n_features_in_, 3)
        self.assertLess(rss_mib(), BUDGET)
        check_memory()

    def test_memory_guard(self):
        with patch("src.runtime.rss_mib", return_value=BUDGET), self.assertRaises(MemoryError):
            check_memory()
        with patch("src.runtime.available_mib", return_value=100), self.assertRaises(MemoryError):
            check_memory()

    def test_calibration_four_budgets(self):
        labels = [0] * 100 + [1, 1]
        score = np.r_[np.linspace(0, 1, 100), .9, .99]
        for budget in (.01, .03, .05, .10):
            threshold = cutoff(labels, score, budget)
            self.assertLessEqual(measure(labels, score, threshold)["fpr"], budget)

    def test_partition_inclusion(self):
        self.assertTrue(all(choose(i, 0, 0, 1) for i in range(100)))
        self.assertTrue(all(not choose(i, 0, 0, 12) or choose(i, 0, 0, 4) for i in range(1_000)))
