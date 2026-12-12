"""Contexte causal par compte et réseau sur les flux corrigés."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "2"
os.environ.setdefault("MPLCONFIGDIR", "/tmp/phs-behavior-matplotlib")
sys.path.insert(0, str(ROOT.parent))

from collections import Counter, defaultdict, deque
from itertools import groupby
from random import Random

import pandas as pd
from corrected_dataset.src.generator import extract, latent, observed_error
from corrected_dataset.src.common import CONFIG, NATIVE
from public_dataset.src.events import HISTORICAL

WINDOWS = (1, 5, 10, 60)
U = tuple(f"user_{kind}_{w}min" for w in WINDOWS for kind in ("attempts","failures")
          if (kind,w) not in (("attempts",10),("failures",10),("attempts",60),("failures",60)))
IP = tuple(f"ip_{kind}_{w}min" for w in WINDOWS for kind in ("attempts","failures","distinct_users")
           if (kind,w)!=("distinct_users",10)) + ("ip_failure_rate",)
B = (*NATIVE,*U,"new_ip_since_success","failure_then_success")
C = (*B,"users_per_ip_10min",*IP)
GROUPS = {"A":HISTORICAL,"B":B,"C":C}


class Window:
    def __init__(self):
        self.events = deque()
        self.users = Counter()
        self.failures = 0

    def expire(self, lower):
        while self.events and self.events[0][0] < lower:
            _, user, error = self.events.popleft()
            self.failures -= error
            if user:
                self.users[user] -= 1
                if not self.users[user]:
                    del self.users[user]

    def append(self, time, user, error):
        self.events.append((time,user,error))
        self.failures += error
        if user:
            self.users[user] += 1


def make_features(raw):
    raw = sorted(raw,key=lambda r:(r["time"],r["event_id"]))
    noise = CONFIG["noise"][CONFIG["primary_noise"]]
    history = extract(raw,"apres",noise)
    users = defaultdict(lambda:[Window() for _ in WINDOWS])
    ips = defaultdict(lambda:[Window() for _ in WINDOWS])
    last_success = {}
    supplemental = []
    for time, cohort in groupby(raw,key=lambda r:r["time"]):
        pending=[]
        for r in cohort:
            user,ip=r["user"],r["ip_apres"]
            err=observed_error(r["base_error"],r["gate"],r["coin"],r["rare_gate"],r["scenario"]=="rare_legitime",noise)
            user_windows=users[user] if user else ()
            ip_windows=ips[ip] if ip else ()
            if not r["warmup"]:
                values = {key:0 for key in (*U,*IP,"new_ip_since_success","failure_then_success")}
                for owner, windows in (("user",user_windows),("ip",ip_windows)):
                    for w,state in zip(WINDOWS,windows):
                        state.expire(time - w*60_000)
                        values[f"{owner}_attempts_{w}min"]=len(state.events)+1
                        values[f"{owner}_failures_{w}min"]=state.failures+int(err)
                        if owner=="ip":
                            values[f"ip_distinct_users_{w}min"]=len(state.users)+int(bool(user and user not in state.users))
                if ip:
                    values["ip_failure_rate"]=values["ip_failures_5min"]/values["ip_attempts_5min"]
                previous=last_success.get(user)
                values["new_ip_since_success"]=int(bool(ip and previous and previous[1] and previous[1]!=ip
                                                       and time-previous[0]<=30*86_400_000))
                values["failure_then_success"]=int(bool(user_windows and not err and user_windows[1].failures))
                supplemental.append({"event_id":r["event_id"],
                                     **{k:values[k] for k in (*U,*IP,"new_ip_since_success","failure_then_success")}})
            pending.append((user,ip,err,user_windows,ip_windows))
        for user,ip,err,*states in pending:
            for windows in states:
                for w,state in zip(WINDOWS,windows):
                    state.expire(time-w*60_000)
                    state.append(time,user,err)
            if user and not err:
                last_success[user]=(time,ip)
    return history.merge(pd.DataFrame(supplemental),on="event_id",validate="one_to_one")


def collective(rows, seed):
    """Apparie des regroupements bénins et suspects avec le même mécanisme réseau."""
    rng = Random(seed+2000)
    incidents=defaultdict(list)
    for row in rows:
        if not row["warmup"] and row["scenario"] in ("ordinaire","rafale","faible_volume","combine"):
            incidents[row["incident"]].append(row)
    by_context=defaultdict(list)
    for events in incidents.values():
        r=events[0]
        by_context[r["site"],r["time"]//(7*86_400_000),r["label"]].append(events)
    for (_,_,label), sessions in by_context.items():
        rng.shuffle(sessions)
        for _ in range(min(len(sessions)//3,1) if label else min(len(sessions)//30,1)):
            group=[]
            seen=set()
            for events in sessions:
                user=events[0]["user"]
                if user not in seen:
                    group.append(events)
                    seen.add(user)
                if len(group)==3:
                    break
            if len(group)<3:
                continue
            anchor=min(r["time"] for e in group for r in e)
            site=int(group[0][0]["site"].rsplit("-",1)[1])
            key=f"{group[0][0]['incident']}-collectif"
            for events in group:
                first=min(r["time"] for r in events)
                offset=rng.randrange(0,9)*60_000
                for r in events:
                    r["time"]=anchor+offset+r["time"]-first
                    r["ip_apres"]=f"198.18.{site}.1"
                    r["nat"]=True
                    r["incident"]=key
                    r["scenario"]="collectif_suspect" if label else "nat_legitime"
    return rows


def make_raw(name,spec):
    return collective(list(latent(name,spec)),spec[0])
