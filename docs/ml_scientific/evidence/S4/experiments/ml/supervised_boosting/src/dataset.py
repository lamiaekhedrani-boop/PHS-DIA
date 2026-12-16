"""Cohortes de simulation PHS-DIA et features natives, calculées avant équilibrage."""
from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import groupby
from random import Random
from time import perf_counter

from .common import DATA, OUT, FEATURES, History, from_keycloak, check_memory, save

import pandas as pd

from ueba import simulate

# Graine, utilisateurs, début UTC de l'historique, normales/anomalies, profils bureau/garde/mobile.
SPECS = {
    "D1": (421, 240, "2023-01-01", 3350, 3250, (5, 3, 2)),
    "D2": (715, 90, "2023-03-01", 670, 650, (5, 3, 2)),
    "D3": (182, 90, "2023-05-01", 670, 650, (4, 4, 2)),
    "D4a": (297, 90, "2023-07-01", 670, 650, (4, 3, 3)),
    "D4b": (818, 130, "2023-09-01", 3800, 200, (4, 3, 3)),
    "D5a": (623, 90, "2023-11-01", 670, 650, (2, 4, 4)),
    "D5b": (995, 65, "2024-01-01", 335, 325, (2, 4, 4)),
    "D5c": (564, 90, "2024-03-01", 670, 650, (2, 4, 4)),
}
WARMUP = 14
DAYS = 28


def render(name, spec):
    seed, users, start, _, _, weights = spec
    rng = Random(seed + 1000)
    source = simulate({"warmup_days": WARMUP, "evaluation_days": DAYS,
                       "cohorts": {name: (seed, users, start, .27, weights)}}, name)
    for incident, rows in source.groupby("session", sort=False):
        first = rows.iloc[0]
        user_number = int(first.user.rsplit("-", 1)[-1])
        site = user_number // 8
        episode = first.scenario
        kind_variant = rng.random()
        if episode == "variation_legitime":
            episode = "rare_legitime"
        elif episode == "ordinaire" and not first.warmup and kind_variant < .045:
            # Même mécanisme observable qu'une session ordinaire.
            episode = "connexion_indiscernable"
        elif episode == "combine" and kind_variant < .45:
            episode = "activite_repartie"
        label = int(episode in ("rafale", "faible_volume", "combine", "activite_repartie",
                                "connexion_indiscernable"))
        shared = rng.random() < (.36 if name.startswith("D5") else .23)
        spread = rng.randint(110, 550) if episode == "activite_repartie" else 0
        for offset, row in enumerate(rows.itertuples(index=False)):
            stamp = int(row.timestamp.timestamp() * 1000) + offset * spread * 1000
            if name.startswith("D5") and row.profile == "mobile":
                stamp += 3600_000
            # Tous les types de sessions peuvent emprunter un NAT de site ou changer d'adresse.
            # Chaque site a son propre espace IP pour isoler le contexte réseau des folds.
            old_octet = int(row.ip.rsplit(".", 1)[-1])
            host = 1 if shared else (10 + old_octet % 220)
            address = f"198.18.{site}.{host}"
            kind = row.kind
            if rng.random() < .10 or (episode == "rare_legitime" and rng.random() < .12):
                kind = rng.choice(("LOGIN", "LOGIN_ERROR"))
            key, event = from_keycloak(dict(id=row.event_id, userId=row.user, ipAddress=address,
                                            time=stamp, type=kind))
            yield event, dict(event_id=key, user=row.user, incident=incident, profile=row.profile,
                              role=row.role, scenario=episode, label=label, warmup=bool(row.warmup),
                              site=f"{name}-{site:02d}", time=stamp)


def extract(stream):
    """Contexte complet, fenêtres réseau antérieures et égalités traitées en lot."""
    rows = sorted(stream, key=lambda pair: (pair[0].time, pair[1]["event_id"]))
    histories = defaultdict(History)
    network = defaultdict(deque)
    network_users = defaultdict(Counter)
    result = []
    for time, group in groupby(rows, key=lambda pair: pair[0].time):
        cohort = list(group)
        for event, meta in cohort:
            if not meta["warmup"]:
                own = histories[event.subject] if event.subject else History()
                values = own.features(event)
                total = 0
                if event.ip:
                    queue, users = network[event.ip], network_users[event.ip]
                    while queue and queue[0][0] < time - 600_000:
                        _, subject = queue.popleft()
                        users[subject] -= 1
                        if not users[subject]:
                            del users[subject]
                    total = len(users) + int(bool(event.subject and event.subject not in users))
                result.append({**meta, **values, "users_per_ip_10min": total})
            elif event.subject:
                histories[event.subject].features(event, emit=False)
        for event, _ in cohort:
            if event.subject:
                histories[event.subject].append(event)
                if event.ip:
                    network[event.ip].append((time, event.subject))
                    network_users[event.ip][event.subject] += 1
    check_memory()
    return pd.DataFrame(result)


def sample(frame, spec):
    seed, _, _, normal, anomaly, _ = spec
    return pd.concat([frame[frame.label == label].sample(n=count, random_state=seed + label)
                      for label, count in enumerate((normal, anomaly))]).sort_values(
        ["time", "event_id"]).reset_index(drop=True)


def generate():
    t = perf_counter()
    DATA.mkdir(exist_ok=True)
    manifest = {}
    for name, spec in SPECS.items():
        started = perf_counter()
        raw = list(render(name, spec))
        eligible = extract(raw)
        panel = sample(eligible, spec)
        path = DATA / f"{name}.csv"
        panel.drop(columns="warmup").to_csv(path, index=False)
        values = panel[list(FEATURES)]
        manifest[name] = dict(spec=spec, raw_events=len(raw), eligible_rows=len(eligible), rows=len(panel),
                              positives=int(panel.label.sum()), users=panel.user.nunique(),
                              incidents=panel.incident.nunique(), sites=panel.site.nunique(),
                              start=pd.to_datetime(panel.time.min(), unit="ms", utc=True).isoformat(),
                              end=pd.to_datetime(panel.time.max(), unit="ms", utc=True).isoformat(),
                              scenarios=panel.scenario.value_counts().to_dict(),
                              profiles=panel.profile.value_counts().to_dict(),
                              roles=panel.role.value_counts().to_dict(),
                              feature_medians=values.median().to_dict(),
                              eligible_classes=eligible.label.value_counts().to_dict(),
                              sha256=sha256(path.read_bytes()).hexdigest(),
                              seconds=perf_counter()-started)
        print(name, len(panel), flush=True)
    save(OUT / "datasets.json", {"warmup_days": WARMUP, "evaluation_days": DAYS, "cohorts": manifest,
                                "seconds": perf_counter()-t, "peak_rss_mib": check_memory()})
