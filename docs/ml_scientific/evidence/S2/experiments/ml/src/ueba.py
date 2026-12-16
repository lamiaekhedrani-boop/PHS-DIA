"""Profils persistants simulés et caractéristiques strictement causales."""
from collections import Counter, deque
from datetime import datetime, timedelta, timezone
from math import acos, cos, hypot, log1p, pi, sin
from random import Random

import pandas as pd

from events import CURRENT, ROLES

GROUPS = {
    "local": ("failures", "attempts", "failure_rate", "hour_sin", "hour_cos", "log_gap"),
    "volume": ("failures_1h", "failures_24h", "attempts_24h", "pace_ratio"),
    "habitudes": ("hour_distance", "history_log", "cold"),
    "ip": ("unusual_ip", "ip_frequency"),
}
ALL = sum(GROUPS.values(), ())
DAY = timedelta(days=1)


def simulate(config, name):
    seed, users, start, anomaly_rate, weights = config["cohorts"][name]
    rng = Random(seed)
    start = datetime.fromisoformat(start).replace(tzinfo=timezone.utc)
    warmup = config["warmup_days"]
    total = warmup + config["evaluation_days"]
    rows = []
    for person in range(users):
        profile = rng.choices(("bureau", "garde", "mobile"), weights=weights)[0]
        role = rng.choice(ROLES)
        shift = {"bureau": 12, "garde": 2, "mobile": 16}[profile] + rng.gauss(0, 1.8)
        activity = rng.uniform(0.58, 0.94)
        pace = rng.uniform(1.8, 4.5)
        fail = rng.uniform(0.07, 0.22)
        mobility = rng.uniform(0.20, 0.50) if profile == "mobile" else rng.uniform(0.04, 0.16)
        # Entrants sans historique et variations de planning légitimes.
        first = warmup if person % 9 == 0 else 0
        subject = f"{name}-{person:03d}"
        regular_ips = (f"192.0.2.{person+1}", f"198.51.100.{person+1}")
        for day in range(first, total):
            if rng.random() > activity:
                continue
            session = f"{subject}-{day:02d}"
            scenario = "ordinaire"
            if day >= warmup and rng.random() < anomaly_rate:
                scenario = rng.choice(("rafale", "faible_volume", "combine"))
            elif rng.random() < 0.13:
                scenario = "variation_legitime"
            label = int(scenario in {"rafale", "faible_volume", "combine"})
            rotation = rng.random() < mobility
            ip = regular_ips[int(rotation)]
            hour = round(rng.gauss(shift + (2 if day >= warmup + 10 and person % 5 == 0 else 0), 2.6)) % 24
            size = 1 + min(12, int(rng.expovariate(1 / pace)))
            probability = fail
            if scenario == "variation_legitime":
                hour = (hour + rng.randint(-4, 4)) % 24
                size += rng.randint(0, 4)
                probability = min(fail + 0.15, 1)
                if rng.random() < 0.25:
                    ip = f"203.0.113.{rng.randint(1, 240)}"
            elif scenario == "rafale":
                size += rng.randint(2, 7)
                probability = min(fail + rng.uniform(0.16, 0.52), 1)
            elif scenario == "faible_volume":
                size = rng.randint(1, 3)
                hour = (hour + rng.randint(-4, 5)) % 24
                if rng.random() < 0.24:
                    ip = f"203.0.113.{rng.randint(1, 240)}"
            elif scenario == "combine":
                hour = (hour + rng.randint(-6, 7)) % 24
                probability = min(fail + 0.25, 1)
                if rng.random() < 0.54:
                    ip = f"203.0.113.{rng.randint(1, 240)}"
            timestamp = start + timedelta(days=day, hours=hour, minutes=rng.randrange(40))
            for index in range(size):
                timestamp += timedelta(seconds=rng.randint(12, 90))
                failed = int(rng.random() < probability)
                rows.append(dict(event_id=f"{session}-{index:02d}", user=subject, session=session,
                                 profile=profile, role=role, timestamp=timestamp, ip=ip, scenario=scenario,
                                 kind="LOGIN_ERROR" if failed else "LOGIN", is_anomaly=label, warmup=day < warmup))
    return pd.DataFrame(rows).sort_values(["timestamp", "event_id"], ignore_index=True)


def extract_history(events, minimum):
    result = []
    for _, user in events.sort_values(["timestamp", "event_id"]).groupby("user", sort=False):
        windows = [deque() for _ in range(3)]
        failures = [0, 0, 0]
        history = deque()
        ip_counts = Counter()
        sine = cosine = 0.0
        last = None
        for stamp, same_time in user.groupby("timestamp", sort=False):
            for index, (queue, span) in enumerate(zip(windows, (timedelta(minutes=10), timedelta(hours=1), DAY))):
                while queue and queue[0][0] < stamp - span:
                    failures[index] -= queue.popleft()[1]
            while history and history[0][0] < stamp - 30 * DAY:
                _, past_ip, past_sin, past_cos = history.popleft()
                ip_counts[past_ip] -= 1
                sine -= past_sin
                cosine -= past_cos
            hour = stamp.hour
            angle = 2 * pi * hour / 24
            hs, hc = sin(angle), cos(angle)
            size = len(history)
            cold = int(size < minimum)
            norm = hypot(sine, cosine)
            distance = 0.0 if cold or norm < 1e-9 else acos(max(-1, min(1, (sine * hs + cosine * hc) / norm))) / pi
            gap = (stamp - last).total_seconds() if last is not None else 86400
            pending = []
            for row in same_time.itertuples(index=False):
                failed = int(row.kind == "LOGIN_ERROR")
                for i, queue in enumerate(windows):
                    queue.append((stamp, failed))
                    failures[i] += failed
                attempts = len(windows[0])
                exposure_days = max(1, (stamp - history[0][0]).total_seconds() / 86400) if size else 1
                ratio = min(10, len(windows[2]) / (1 + size / exposure_days)) if not cold else 0
                result.append(dict(event_id=row.event_id, failures=failures[0], attempts=attempts, hour=hour,
                                   unusual_ip=int(size > 0 and not ip_counts[row.ip]), failure_rate=failures[0] / attempts,
                                   hour_sin=hs, hour_cos=hc, log_gap=log1p(min(gap, 86400)), failures_1h=failures[1],
                                   failures_24h=failures[2], attempts_24h=len(windows[2]), pace_ratio=ratio,
                                   hour_distance=distance, history_log=log1p(size), cold=cold,
                                   ip_frequency=ip_counts[row.ip] / size if not cold else 0))
                if not failed:
                    pending.append(row.ip)
            for ip in pending:
                history.append((stamp, ip, hs, hc))
                ip_counts[ip] += 1
                sine += hs
                cosine += hc
            last = stamp
    return events.merge(pd.DataFrame(result), on="event_id", validate="one_to_one")
