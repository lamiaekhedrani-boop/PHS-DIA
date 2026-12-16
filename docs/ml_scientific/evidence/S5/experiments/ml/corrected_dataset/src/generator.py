"""Génération de flux, deux projections IP/horloge appariées et traces vérifiables."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import groupby
from math import atan2, cos, hypot, sin, tau
from random import Random
from time import perf_counter

from .common import CONFIG, DATA, DAY, Event, FEATURES, History, OUT, digest, memory, save

import pandas as pd

SCENARIOS = ("rafale", "faible_volume", "combine", "activite_repartie", "connexion_indiscernable")
WEIGHTS = (.30, .30, .165, .135, .10)
ROLES = ("ADMIN_SYS", "ADMIN_HOSP", "ASSISTANT", "MEDECIN")
ARMS = ("avant", "apres")


def address(site, person, channel, alternate, nat, corrected):
    if nat:
        return f"198.18.{site}.1"
    if not corrected:
        return f"198.18.{site}.{10 + (alternate or person + 1) % 220}"
    if alternate:
        return f"198.19.{site}.{alternate}"
    return f"198.18.{site}.{10 + 2*(person % 8) + channel}"


def observed_error(base, gate, coin, rare_gate, rare, noise):
    primary, extra = noise
    return bool(coin) if gate < primary or (rare and rare_gate < extra) else bool(base)


def latent(name, spec):
    seed, n, date, rare_rate, profile_weights = spec
    rng = Random(seed)
    perturbation = Random(seed + 1000)
    start = int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp())
    warm, days = CONFIG["warmup_days"], CONFIG["evaluation_days"]
    d5 = name.startswith("D5")
    for person in range(n):
        uid = f"{name}-{person:03d}"
        site = person // 8
        profile = rng.choices(("bureau", "garde", "mobile"), weights=profile_weights)[0]
        role = rng.choice(ROLES)
        shift = {"bureau": 12, "garde": 2, "mobile": 16}[profile] + rng.gauss(0, 1.8)
        activity = rng.uniform(.58, .94)
        extra_session = rng.uniform(.20, .65)
        pace = rng.uniform(1.8, 4.5)
        baseline = rng.uniform(.07, .22)
        mobility = rng.uniform(.20, .50) if profile == "mobile" else rng.uniform(.04, .16)
        first = warm if person % 9 == 0 else 0
        for day in range(first, warm + days):
            if rng.random() > activity:
                continue
            sessions = 1 + int(rng.random() < extra_session) + int(rng.random() < extra_session / 3)
            slots = (0, rng.choice((3, 4, 5, 6, -3, -4, -5, -6)), rng.choice((7, 8, 9, 10)))
            for session in range(sessions):
                incident = f"{uid}-{day:02d}-{session}"
                positive = day >= warm and rng.random() < rare_rate
                scenario = rng.choices(SCENARIOS, weights=WEIGHTS)[0] if positive else (
                    "rare_legitime" if rng.random() < .13 else "ordinaire")
                hour = round(rng.gauss(shift + (2 if day >= warm + 10 and person % 5 == 0 else 0), 2.6))
                hour += slots[session]
                size = 1 + min(12, int(rng.expovariate(1 / pace)))
                probability = baseline
                alternative_chance = 0
                if scenario == "rare_legitime":
                    hour += rng.randint(-4, 4)
                    size += rng.randint(0, 4)
                    probability += .15
                    alternative_chance = .25
                elif scenario == "rafale":
                    size += rng.randint(2, 7)
                    probability += rng.uniform(.16, .52)
                elif scenario == "faible_volume":
                    size = rng.randint(1, 3)
                    hour += rng.randint(-4, 5)
                    alternative_chance = .24
                elif scenario in ("combine", "activite_repartie"):
                    hour += rng.randint(-6, 7)
                    probability += .25
                    alternative_chance = .54
                # Les incidents indiscernables suivent les mêmes tirages que les ordinaires.
                channel = int(rng.random() < mobility)
                alternate = rng.randint(1, 240) if rng.random() < alternative_chance else None
                nat = rng.random() < (.36 if d5 else .23)
                if scenario == "activite_repartie":
                    size = max(2, size)
                    length = rng.randint(1, 3)
                else:
                    length = 0
                t = start + day * 86400 + (hour % 24) * 3600 + rng.randrange(40) * 60
                t += 3600 if d5 and profile == "mobile" else 0
                duration = 0
                for j in range(size):
                    duration += rng.randint(12, 90)
                    # Répartit le même incident du jour d'origine jusqu'au dernier jour prévu.
                    spread_days = (j * length) // (size - 1) if length else 0
                    timestamp = (t + spread_days * 86400 + duration) * 1000
                    yield dict(event_id=f"{incident}-{j:02d}", incident=incident, user=uid,
                               site=f"{name}-{site:02d}", profile=profile, role=role, scenario=scenario,
                               label=int(positive), observable=int(positive and scenario!="connexion_indiscernable"),
                               warmup=day < warm, time=timestamp,
                               ip_avant=address(site, person, channel, alternate, nat, False),
                               ip_apres=address(site, person, channel, alternate, nat, True),
                               nat=nat, regular_channel=channel, alternate=alternate,
                               base_error=rng.random() < probability, error_probability=probability,
                               gate=perturbation.random(), rare_gate=perturbation.random(),
                               coin=perturbation.randrange(2))


class CircularHistory(History):
    """Les autres caractéristiques conservent les conventions du contrat précédent."""

    def __init__(self):
        super().__init__()
        self.sine = self.cosine = 0.0

    @staticmethod
    def angle(time):
        return tau * ((time // 3_600_000) % 24) / 24

    def append(self, event):
        super().append(event)
        angle = self.angle(event.time)
        self.sine += sin(angle)
        self.cosine += cos(angle)

    def features(self, event, *, emit=True):
        for old in self.windows["30j"]:
            if old.time >= event.time - 30 * DAY:
                break
            angle = self.angle(old.time)
            self.sine -= sin(angle)
            self.cosine -= cos(angle)
        values = super().features(event, emit=emit)
        if emit:
            count = len(self.windows["30j"])
            mean = atan2(self.sine, self.cosine)
            diff = (self.angle(event.time) - mean + tau/2) % tau - tau/2
            values["hour_deviation"] = abs(diff) * 24 / tau if count and hypot(self.sine,self.cosine) > 1e-9 * count else 0.0
        return values


def extract(raw, arm, noise):
    histories = defaultdict(CircularHistory if arm=="apres" else History)
    current = defaultdict(list)
    result = []
    for time, group in groupby(raw, key=lambda row: row["time"]):
        pending = []
        for row in group:
            ip = row[f"ip_{arm}"]
            error = observed_error(row["base_error"], row["gate"], row["coin"],
                                   row["rare_gate"], row["scenario"]=="rare_legitime", noise)
            event = Event(time, row["user"], ip, not error)
            pending.append(event)
            history = histories[event.subject]
            values = history.features(event, emit=not row["warmup"])
            recent = current[ip]
            if recent and recent[0][0] < time - 600_000:
                recent[:] = [(t, user) for t, user in recent if t >= time - 600_000]
            if values is not None:
                metadata = {key:row[key] for key in ("event_id","incident","user","site","profile","role",
                                                      "scenario","label","observable","time")}
                result.append({**metadata, **values,
                               "users_per_ip_10min":len({user for _,user in recent}|{event.subject})})
        for event in pending:
            histories[event.subject].append(event)
            current[event.ip].append((time,event.subject))
    memory()
    return pd.DataFrame(result)


def generate():
    start = perf_counter()
    DATA.mkdir(exist_ok=True)
    panels = {}
    base_noise = CONFIG["primary_noise"]
    for name, spec in CONFIG["cohorts"].items():
        raw = sorted(latent(name,spec),key=lambda row:(row["time"],row["event_id"]))
        raw_frame = pd.DataFrame(raw)
        for noise_name, noise in CONFIG["noise"].items():
            raw_frame[f"type_{noise_name}"] = [
                "LOGIN_ERROR" if observed_error(r["base_error"],r["gate"],r["coin"],r["rare_gate"],
                                                r["scenario"]=="rare_legitime",noise) else "LOGIN" for r in raw]
        raw_path = DATA/f"{name}_raw.csv.gz"
        raw_frame.to_csv(raw_path,index=False,compression={"method":"gzip","mtime":0})
        eligible = raw_frame.loc[~raw_frame.warmup]
        incidents = eligible.drop_duplicates("incident")
        panels[name] = dict(spec=spec, raw_rows=len(raw_frame), raw_users=raw_frame.user.nunique(),
                            raw_sha256=digest(raw_path), rows=len(eligible), sites=eligible.site.nunique(),
                            positives=int(eligible.label.sum()), observables=int(eligible.observable.sum()),
                            incidents=len(incidents), positive_incidents=int(incidents.label.sum()),
                            observable_incidents=int(incidents.observable.sum()),
                            time_start=int(eligible.time.min()), time_end=int(eligible.time.max()),
                            scenario_rows={str(key):int(n) for key,n in eligible.scenario.value_counts().items()},
                            regular_ip_count={a:raw_frame[f"ip_{a}"].nunique() for a in ARMS}, files={})
        for arm in ARMS:
            scenarios = CONFIG["noise"] if name in ("D4a","D4b") else {base_noise:CONFIG["noise"][base_noise]}
            for noise_name, noise in scenarios.items():
                frame = extract(raw,arm,noise)
                path = DATA/f"{name}_{arm}_{noise_name}.csv.gz"
                frame.to_csv(path,index=False,compression={"method":"gzip","mtime":0})
                panels[name]["files"][f"{arm}_{noise_name}"] = digest(path)
        print(name,len(eligible),panels[name]["positives"],flush=True)
    save(OUT/"datasets.json",dict(config=CONFIG,panels=panels,seconds=perf_counter()-start,peak_rss_mib=memory()))
