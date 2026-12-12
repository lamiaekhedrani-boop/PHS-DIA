import unittest

import pandas as pd
from src.features import C, GROUPS, collective, make_features


def event(key,user,time,error,ip="192.0.2.1"):
    return dict(event_id=key,incident=key,user=user,site="fixture-00",profile="bureau",
                role="MEDECIN",scenario="ordinaire",label=0,observable=0,warmup=False,time=time,
                ip_apres=ip,base_error=error,gate=1,rare_gate=1,coin=0)


class FeaturesTests(unittest.TestCase):
    def test_windows_and_ties(self):
        rows=[event("a","u",0,True),event("b","v",60_000,False),
              event("c","u",60_000,False),event("d","v",300_001,False)]
        feature=make_features(rows).set_index("event_id")
        self.assertEqual(feature.loc["b","ip_attempts_1min"],2)
        self.assertEqual(feature.loc["c","ip_attempts_1min"],2)
        self.assertEqual(feature.loc["b","ip_distinct_users_5min"],2)
        self.assertEqual(feature.loc["c","ip_distinct_users_5min"],1)
        self.assertEqual(feature.loc["d","ip_failures_5min"],0)
        self.assertEqual(feature.loc["c","failure_then_success"],1)
        self.assertEqual(feature.loc["c","user_failures_5min"],1)
        self.assertEqual(feature.loc["c","ip_failure_rate"],.5)
        past=make_features(rows[:-1]).set_index("event_id")
        pd.testing.assert_frame_equal(feature.loc[past.index],past,check_dtype=False)

    def test_last_success_and_privacy(self):
        rows=[event("a","u",0,False),event("b","u",1,True,"192.0.2.2")]
        features=make_features(rows).set_index("event_id")
        self.assertEqual(features.loc["b","new_ip_since_success"],1)
        self.assertTrue(set(GROUPS["A"])<set(GROUPS["B"])<set(C))
        self.assertFalse({"label","event_id","user","site","ip","scenario","base_error"}.intersection(C))

    def test_collective_preserves_events_and_labels(self):
        rows=[event(str(i),str(i % 4),i*60_000,False) for i in range(33)]
        rows[:3]=[{**r,"label":1,"scenario":"rafale"} for r in rows[:3]]
        ids={r["event_id"]:r["label"] for r in rows}
        out=collective(rows,42)
        self.assertEqual(ids,{r["event_id"]:r["label"] for r in out})
        for scenario in ("collectif_suspect","nat_legitime"):
            block=[r for r in out if r["scenario"]==scenario]
            self.assertEqual(len({r["user"] for r in block}),3)
            self.assertEqual(len({r["incident"] for r in block}),1)
            self.assertEqual(len({r["ip_apres"] for r in block}),1)

    def test_saved_protocol(self):
        import json
        from src.features import ROOT
        from src.prepare import digest
        result=ROOT/"results"
        manifest=json.loads((result/"datasets.json").read_text())["panels"]
        previous=-1
        seen={k:set() for k in ("user","incident","site")}
        for panel,spec in manifest.items():
            path=ROOT/"data"/f"{panel}.csv.gz"
            self.assertEqual(digest(path),spec["sha256"])
            self.assertEqual(digest(ROOT/"data"/f"{panel}_raw.csv.gz"),spec["raw_sha256"])
            self.assertGreater(spec["start"],previous)
            previous=spec["end"]
            frame=pd.read_csv(path,usecols=["user","incident","site","label"])
            self.assertEqual(frame.label.sum(),spec["positives"])
            for k,values in seen.items():
                self.assertFalse(values.intersection(frame[k]))
                values.update(frame[k])
        comparison=json.loads((result/"comparison.json").read_text())
        self.assertTrue(all(v["D2"]["all"]["fpr"] <= .05 for v in comparison.values()))
        frozen=json.loads((result/"frozen.json").read_text())
        for name,threshold in frozen["thresholds"].items():
            self.assertEqual(threshold,comparison[name]["threshold"])
