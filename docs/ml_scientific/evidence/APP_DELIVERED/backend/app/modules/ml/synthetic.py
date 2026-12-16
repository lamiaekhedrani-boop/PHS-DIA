import csv
from io import StringIO
from random import Random

FEATURES = ("failures", "attempts", "hour", "unusual_ip")
COLUMNS = (*FEATURES, "is_anomaly")
BENCHMARK_VERSION = "auth-benchmark-v1"
FINAL_VERSION = "auth-holdout-v1"


def generate(panel="training", seed=42):
    """Chaque profil représente une histoire synthétique, avec un événement résumant sa fenêtre."""
    if panel not in {"training", "benchmark", "final"}:
        raise ValueError("Panel inconnu.")
    random = Random(seed)
    rows = []
    # Les mélanges diffèrent entre les suites : support nocturne, équipes de jour et accès variables.
    weights = {"training": (5, 3, 2), "benchmark": (4, 4, 2), "final": (3, 4, 3)}[panel]
    for index in range(800):
        profile = random.choices(("jour", "garde", "mobile"), weights=weights)[0]
        hour = round(random.gauss(13 if profile == "jour" else 4 if profile == "garde" else 17, 4)) % 24
        attempts = 1 + min(24, int(random.expovariate(0.42 if profile == "jour" else 0.28)))
        failures = sum(random.random() < (0.22 if profile == "garde" else 0.12) for _ in range(attempts))
        unusual_ip = int(random.random() < (0.40 if profile == "mobile" else 0.12))
        if panel != "training" and not index % 11:
            # Maintenance autorisée : une courte fenêtre dense ou une migration IP légitime.
            attempts += random.randint(3, 8)
            failures += random.randint(0, 3)
            unusual_ip = int(random.random() < 0.65)
        label = int(index < 120)
        if label:
            scenario = index % 3
            if scenario == 0:
                attempts += random.randint(6, 24)
                failures += random.randint(3, 6)
            elif scenario == 1 and panel == "final":
                # Activité nocturne à faible volume. L’IP peut déjà être connue.
                hour = random.choice((23, 0, 1, 5, 6))
                failures += random.randint(0, 2)
            elif scenario == 1:
                # Brève rafale, éventuellement à une heure et depuis une IP habituelles.
                attempts += random.randint(1, 3 if panel == "benchmark" else 5)
                failures += random.randint(1, 3)
            else:
                # Combinaison rare dont chaque valeur isolée reste plausible.
                unusual_ip = 1
                hour = (hour + random.randint(4, 9)) % 24
                failures += random.randint(0, 2)
        rows.append((min(attempts, failures), attempts, hour, unusual_ip, label))
    random.shuffle(rows)
    return tuple(rows)


def as_csv(samples):
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(samples)
    return output.getvalue()


def synthetic_csv(seed=42):
    return as_csv(generate(seed=seed))


def benchmark():
    return generate("benchmark", seed=73013)


def final_holdout():
    return generate("final", seed=92041)
