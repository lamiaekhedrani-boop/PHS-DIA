import json
from pathlib import Path
import unittest

from src.common import CONFIG, DATA, DAY, Event, FEATURES, History, OLD, OUT, digest
from src.generator import CircularHistory, address, extract, latent, observed_error
from src.study import load_panel, matched_sample, sequence_metrics

import numpy as np
import pandas as pd


class GeneratorTests(unittest.TestCase):
    def test_address_collision_and_nat(self):
        self.assertEqual(address(0,1,0,None,False,False),address(0,1,1,None,False,False))
        for user in range(8):
            addresses = [address(0,i,j,None,False,True) for i in range(8) for j in (0,1)]
            self.assertEqual(len(set(addresses)),16)
            self.assertEqual(address(0,user,0,None,True,True),address(0,user,1,None,True,True))
            self.assertNotIn(address(0,user,0,14,False,True),addresses)
            self.assertNotEqual(address(0,user,0,None,True,True),address(1,user,0,None,True,True))

    def test_circular_window(self):
        h = CircularHistory()
        old = History()
        for time in (23*3_600_000,DAY+3_600_000):
            e = Event(time,"u","192.0.2.1",True)
            for state in (h,old):
                state.features(e)
                state.append(e)
        same = Event(2*DAY,"u","192.0.2.1",True)
        self.assertAlmostEqual(h.features(same)["hour_deviation"],0)
        self.assertAlmostEqual(h.features(same)["hour_deviation"],0)
        self.assertAlmostEqual(old.features(same)["hour_deviation"],12)
        expired = Event(40*DAY,"u","192.0.2.1",True)
        self.assertEqual(h.features(expired)["hour_deviation"],0)

    def test_noise_is_independent_from_labels_and_reproducible(self):
        self.assertTrue(observed_error(True,.04,0,.02,True,(0,0)))
        self.assertFalse(observed_error(True,.04,0,.80,False,(.10,.12)))
        self.assertFalse(observed_error(True,.80,0,.02,True,(.10,.12)))
        self.assertTrue(observed_error(True,.80,0,.02,False,(.10,.12)))
        spec = (89,12,"2020-01-01",.28,[5,3,2])
        a = list(latent("fixture",spec))
        self.assertEqual(a,list(latent("fixture",spec)))
        frame = pd.DataFrame(a)
        self.assertTrue((frame.groupby("incident").label.nunique()==1).all())
        distributed = frame[frame.scenario=="activite_repartie"]
        self.assertGreater(len(distributed),0)
        self.assertTrue(((distributed.groupby("incident").time.max()-distributed.groupby("incident").time.min())>=DAY).all())
        sessions = frame.assign(nominal=frame.incident.str.rsplit("-",n=1).str[0]).groupby("nominal").incident.nunique()
        self.assertGreater(sessions.max(),1)
        self.assertTrue((frame[frame.warmup].label==0).all())

    def test_raw_replay_and_pairing(self):
        data = json.loads((OUT/"datasets.json").read_text())["panels"]
        raw_path = DATA/"D2_raw.csv.gz"
        self.assertEqual(digest(raw_path),data["D2"]["raw_sha256"])
        raw = pd.read_csv(raw_path).to_dict("records")
        reference = CONFIG["noise"][CONFIG["primary_noise"]]
        before = load_panel(data,"D2","avant","reference")
        after = load_panel(data,"D2","apres","reference")
        for key in ("event_id","label","observable","time","incident","attempts_10min","failures_10min"):
            pd.testing.assert_series_equal(before[key],after[key])
        reproduced = extract(raw,"apres",reference)
        np.testing.assert_allclose(reproduced[list(FEATURES)],after[list(FEATURES)],atol=1e-10)
        self.assertEqual(after.event_id.nunique(),len(after))

    def test_independent_partitions_and_balancing(self):
        data = json.loads((OUT/"datasets.json").read_text())["panels"]
        previous = -1
        users = set()
        for name,row in data.items():
            self.assertGreater(row["time_start"],previous)
            previous = row["time_end"]
            frame = load_panel(data,name,"apres","reference")
            self.assertFalse(users.intersection(frame.user))
            users.update(frame.user)
            if name in ("D1","D5a"):
                sample = matched_sample(frame,name,data)
                self.assertEqual(sample.label.value_counts().to_dict(),{0:670,1:650})
                self.assertEqual(sample.event_id.nunique(),1320)

    def test_detection_delay_and_episodes(self):
        frame = pd.DataFrame(dict(label=[0,0,1,1,1,0],observable=[0,0,1,1,0,0],
            user=["n","n","u","u","z","n"], incident=["n1","n2","p","p","q","n3"],
            scenario=["ordinaire","ordinaire","rafale","rafale","connexion_indiscernable","ordinaire"],
            time=[0,60_000,0,620_000,1000,4_000_000],event_id=list("abcdef")))
        result = sequence_metrics(frame,np.array([1,1,0,1,0,1]),.5)
        self.assertEqual(result["episodes"]["false_episodes"],2)
        self.assertEqual(result["incidents"]["all"]["recall"],.5)
        self.assertEqual(result["incidents"]["observable"]["recall"],1)
        self.assertEqual(result["incidents"]["observable"]["median_delay_s"],620)
        self.assertEqual(result["incidents"]["observable"]["within_10m"],0)

    def test_old_data_integrity(self):
        old = json.loads((OLD/"results/datasets.json").read_text())["cohorts"]
        for name,p in old.items():
            self.assertEqual(digest(OLD/"data"/f"{name}.csv"),p["sha256"])
        frozen = json.loads((OLD/"results/frozen.json").read_text())
        self.assertEqual(digest(OLD/"artifacts"/f"{frozen['name']}.joblib"),frozen["artifact_sha256"])


if __name__ == "__main__":
    unittest.main()
