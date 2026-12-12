"""Fenêtres synthétiques locales. Aucun appel à Keycloak."""
from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta, timezone
from math import cos, pi, sin
from random import Random

import pandas as pd

ROLES = ("ADMIN_SYS", "ADMIN_HOSP", "ASSISTANT", "MEDECIN")
CURRENT = ("failures", "attempts", "hour", "unusual_ip")
EXTENDED = ("attempts", "failure_rate", "hour_sin", "hour_cos", "unusual_ip", "log_gap")
FEATURES = {"quatre": CURRENT, "cyclique": EXTENDED}
WINDOW = timedelta(minutes=10)
IP_HISTORY = timedelta(days=30)


def generate(config, panel):
    spec = config["panels"][panel]
    rng = Random(spec["seed"])
    profiles = config["profiles"]
    start = datetime.fromisoformat(spec["start"]).replace(tzinfo=timezone.utc)
    rows = []
    for user in range(spec["users"]):
        profile = rng.choices(tuple(profiles), weights=spec["weights"])[0]
        params = profiles[profile]
        role = rng.choice(ROLES)
        subject = f"{panel}-{user:04d}"
        home_ip = f"192.0.2.{1 + user % 250}"
        for day in range(spec["days"]):
            if rng.random() > spec["frequency"]:
                continue
            scenario = "ordinaire"
            if rng.random() < spec["anomaly"]:
                scenario = rng.choice(config["scenarios"])
            elif rng.random() < config["rare_probability"]:
                scenario = "maintenance"
            label = int(scenario not in {"ordinaire", "maintenance"})
            hour = round(rng.gauss(params["hour"], params["spread"])) % 24
            size = 1 + min(10, int(rng.expovariate(1 / params["volume"])))
            probability = params["failure"]
            ip = f"198.51.100.{rng.randint(1, 250)}" if rng.random() < params["rotate"] else home_ip
            outcome = config["scenario_parameters"].get(scenario, {})
            if scenario == "rafale":
                size += rng.randint(*outcome["added_attempts"])
                probability = outcome["failure"]
            elif scenario == "faible_volume":
                size = rng.randint(*outcome["attempts"])
                hour = (hour + rng.randint(*outcome["hour_shift"])) % 24
            elif scenario == "combine":
                hour = (hour + rng.randint(*outcome["hour_shift"])) % 24
                probability = outcome["failure"]
                ip = f"203.0.113.{rng.randint(1, 250)}"
            elif scenario == "maintenance":
                size += rng.randint(*outcome["added_attempts"])
                probability = outcome["failure"]
                ip = f"198.51.100.{rng.randint(1, 250)}"
            session = f"{subject}-{day:02d}"
            moment = start + timedelta(days=day, hours=hour, minutes=rng.randrange(45))
            for number in range(size):
                moment += timedelta(seconds=rng.randint(*config["duration_seconds"]))
                failed = rng.random() < probability
                rows.append({"event_id": f"{session}-{number:02d}", "user": subject, "role": role,
                             "profile": profile, "session": session, "timestamp": moment,
                             "kind": "LOGIN_ERROR" if failed else "LOGIN",
                             "result": "échec" if failed else "succès", "ip": ip,
                             "scenario_id": session, "scenario": scenario, "is_anomaly": label})
    return pd.DataFrame(rows).sort_values(["timestamp", "event_id"], ignore_index=True)


def extract(events):
    """L’événement courant entre dans la fenêtre. L’historique d’IP l’exclut."""
    from math import log1p

    recent = defaultdict(deque)
    successes = defaultdict(deque)
    ips = defaultdict(Counter)
    failures = Counter()
    last = {}
    output = []
    # Les événements simultanés contribuent à la fenêtre au fil de l’eau,
    # mais seuls les succès strictement antérieurs établissent l’historique IP.
    for stamp, simultaneous in events.sort_values(["timestamp", "event_id"]).groupby("timestamp", sort=False):
        new_successes = []
        for row in simultaneous.itertuples(index=False):
            uid = row.user
            window = recent[uid]
            past = successes[uid]
            known = ips[uid]
            while window and window[0][0] < stamp - WINDOW:
                failures[uid] -= window.popleft()[1]
            while past and past[0][0] < stamp - IP_HISTORY:
                known[past.popleft()[1]] -= 1
            failed = int(row.kind == "LOGIN_ERROR")
            window.append((stamp, failed))
            failures[uid] += failed
            hour = stamp.hour
            gap = (stamp - last[uid]).total_seconds() if uid in last else None
            output.append({"event_id": row.event_id, "failures": failures[uid], "attempts": len(window),
                           "hour": hour, "unusual_ip": int(bool(past and not known[row.ip])),
                           "failure_rate": failures[uid] / len(window), "weekday": stamp.weekday(),
                           "hour_sin": sin(2 * pi * hour / 24), "hour_cos": cos(2 * pi * hour / 24),
                           "gap_seconds": gap, "log_gap": log1p(min(gap if gap is not None else 86400, 86400))})
            last[uid] = stamp
            if not failed:
                new_successes.append((uid, row.ip))
        for uid, ip in new_successes:
            successes[uid].append((stamp, ip))
            ips[uid][ip] += 1
    return events.merge(pd.DataFrame(output), on="event_id", validate="one_to_one")


def rules(frame):
    success = frame["kind"] == "LOGIN"
    return (((~success) & (frame["failures"] >= 5)) | (frame["attempts"] >= 10)
            | (success & (frame["hour"] < 5)) | (success & (frame["unusual_ip"] == 1))).to_numpy()
