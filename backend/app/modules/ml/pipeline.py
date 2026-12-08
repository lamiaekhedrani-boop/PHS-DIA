import csv
from functools import lru_cache
from io import StringIO
from random import Random

from sklearn.ensemble import IsolationForest
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

FEATURES = ("failures", "attempts", "hour", "unusual_ip")
COLUMNS = (*FEATURES, "is_anomaly")


def synthetic_csv():
    random = Random(42)
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(COLUMNS)
    for _ in range(160):
        writer.writerow((random.randrange(3), random.randrange(3, 8), random.randrange(7, 20), 0, 0))
    for _ in range(40):
        writer.writerow((random.randrange(5, 20), random.randrange(20, 45), random.randrange(5), 1, 1))
    return output.getvalue()


def parse_csv(content):
    reader = csv.reader(StringIO(content.removeprefix("\ufeff"), newline=""), strict=True)
    if tuple(next(reader, ())) != COLUMNS:
        raise ValueError("Colonnes CSV attendues : " + ", ".join(COLUMNS))
    samples = []
    for row in reader:
        if len(samples) >= 20000 or len(row) != len(COLUMNS):
            raise ValueError("Format CSV invalide ou limite de 20 000 lignes dépassée.")
        failures, attempts, hour, ip, label = map(int, row)
        if not (0 <= failures <= attempts <= 100000 and 0 <= hour < 24 and ip in (0, 1) and label in (0, 1)):
            raise ValueError("Valeurs hors limites dans le dataset.")
        samples.append((failures, attempts, hour, ip, label))
    if min(sum(row[-1] == label for row in samples) for label in (0, 1)) < 5:
        raise ValueError("Le dataset doit contenir au moins cinq exemples de chaque classe.")
    return tuple(samples)


@lru_cache(maxsize=4)
def fit(samples):
    features = [row[:-1] for row in samples]
    labels = [row[-1] for row in samples]
    x_train, x_test, y_train, y_test = train_test_split(features, labels, stratify=labels, random_state=42)
    model = IsolationForest(random_state=42, contamination=0.1, n_jobs=1)
    model.fit([row for row, label in zip(x_train, y_train) if label == 0])
    accuracy = lambda x, y: float(accuracy_score(y, model.predict(x) == -1))
    return model, accuracy(x_train, y_train), accuracy(x_test, y_test)
