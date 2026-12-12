import unittest
from unittest.mock import patch

from src.common import BUDGET, Event, FEATURES, HISTORICAL, OUT, check_memory, load
from src.dataset import SPECS, extract, render
from src.study import CONFIGS, LIMIT_FITS, cutoff, measure, splits, subset, table

import numpy as np


class ProtocolTests(unittest.TestCase):
    def test_causal_ties_and_network_context(self):
        def pair(time, subject, key, warm=False):
            return Event(time, subject, "192.0.2.1", True), {"event_id": key, "warmup": warm}
        rows = [pair(0,"a","0",True), pair(1,"b","1"), pair(1,"c","2"),
                pair(2,"a","3"), pair(600_003,"b","4"), pair(600_004,None,"5")]
        x=extract(reversed(rows)).set_index("event_id")
        self.assertEqual(x.at["1","users_per_ip_10min"],2)
        self.assertEqual(x.at["2","users_per_ip_10min"],2)
        self.assertEqual(x.at["3","users_per_ip_10min"],3)
        self.assertEqual(x.at["4","users_per_ip_10min"],1)
        self.assertEqual(x.at["5","missing_subject"],1)
        self.assertEqual(x.at["3","attempts_10min"],2)
        self.assertEqual(x.at["3","ip_frequency"],1)
        before=extract(rows[:-1]).set_index("event_id")
        self.assertTrue(before.equals(x.loc[before.index]))

    def test_reproducibility_and_network_isolation(self):
        spec=(15,16,"2022-01-01",0,0,(5,3,2))
        a=list(render("mini",spec))
        self.assertEqual(a,list(render("mini",spec)))
        sites={}
        labels={}
        for event, meta in a:
            sites.setdefault(event.ip,meta["site"])
            labels.setdefault(meta["incident"],meta["label"])
            self.assertEqual(sites[event.ip],meta["site"])
            self.assertEqual(labels[meta["incident"]],meta["label"])

    def test_panels_group_splits_and_contract(self):
        manifest=load(OUT/"datasets.json")["cohorts"]
        seen={"event_id":set(),"user":set(),"incident":set()}
        previous=""
        for name,spec in SPECS.items():
            panel=table(name,manifest)
            self.assertEqual((len(panel),int(panel.label.sum())),(sum(spec[3:5]),spec[4]))
            self.assertGreater(manifest[name]["start"],previous)
            previous=manifest[name]["end"]
            for field, values in seen.items():
                self.assertFalse(values & set(panel[field]))
                values.update(panel[field])
        panel=table("D1",manifest)
        held=[]
        for _, valid in splits(panel):
            held.extend(valid.tolist())
        self.assertEqual(sorted(held),list(range(len(panel))))
        self.assertFalse(set(("event_id","user","incident","site","profile","role","label","scenario")) & set(FEATURES))
        self.assertEqual(tuple(subset("historical",list(FEATURES))), HISTORICAL)
        self.assertEqual(len(subset("top10",list(FEATURES))),10)
        self.assertLessEqual(len(CONFIGS),12)
        self.assertEqual(LIMIT_FITS,79)

    def test_threshold_ties_and_metrics(self):
        y=np.r_[np.zeros(20),1,1]
        score=np.r_[np.zeros(18),.5,.5,.5,.8]
        tau=cutoff(y,score,.05)
        m=measure(y,score,tau)
        self.assertEqual((m["tn"],m["fp"],m["fn"],m["tp"]),(20,0,1,1))
        self.assertEqual(m["recall"],.5)

    def test_guard_and_final_seal(self):
        with patch("src.common.available",return_value=100),self.assertRaises(MemoryError):
            check_memory()
        self.assertLess(check_memory(),BUDGET)
        if (OUT/"final.json").exists():
            f=load(OUT/"frozen.json")
            r=load(OUT/"final.json")
            self.assertEqual(f["threshold"],r["threshold"])
            for name in ("D4a","D4b"):
                m=r["panels"][name]["metrics"]
                self.assertEqual(sum(m[k] for k in ("tn","fp","fn","tp")),sum(SPECS[name][3:5]))
