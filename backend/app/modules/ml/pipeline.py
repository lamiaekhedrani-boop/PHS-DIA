import csv
from functools import lru_cache
from io import StringIO
from hashlib import sha256
from math import ceil
from random import Random

import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

from .synthetic import BENCHMARK_VERSION, COLUMNS, FEATURES, as_csv, benchmark, final_holdout, synthetic_csv

LEGACY = "legacy-v1"
CURRENT = "unsupervised-v2"
FEATURE_VERSION = "auth-10m-v1"
PARAMETERS = {"n_estimators": 100, "max_samples": "auto", "contamination": 0.15,
              "random_state": 42, "n_jobs": 1}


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
def fit_legacy(samples):
    features = [row[:-1] for row in samples]
    labels = [row[-1] for row in samples]
    x_train, x_test, y_train, y_test = train_test_split(features, labels, stratify=labels, random_state=42)
    model = IsolationForest(random_state=42, contamination=0.1, n_jobs=1)
    model.fit([row for row, label in zip(x_train, y_train) if label == 0])
    accuracy = lambda x, y: float(accuracy_score(y, model.predict(x) == -1))
    return model, accuracy(x_train, y_train), accuracy(x_test, y_test)


def fingerprint(samples):
    return sha256(as_csv(samples).encode("utf-8")).hexdigest()


def internal_split(samples):
    # Même vecteur, même partition, y compris si deux lignes portent des labels différents.
    groups = sorted({row[:-1] for row in samples})
    if len(groups) < 4:
        raise ValueError("Il faut au moins quatre vecteurs distincts.")
    Random(42).shuffle(groups)
    held_out = set(groups[:ceil(len(groups) * 0.25)])
    return (tuple(row for row in samples if row[:-1] not in held_out),
            tuple(row for row in samples if row[:-1] in held_out))


def metrics(model, samples):
    labels = [row[-1] for row in samples]
    predictions = model.predict([row[:-1] for row in samples]) == -1
    tn, fp, fn, tp = map(int, confusion_matrix(labels, predictions, labels=[0, 1]).ravel())

    def ratio(numerator, denominator):
        return numerator / denominator if denominator else None

    return {"accuracy": ratio(tp + tn, len(labels)), "precision": ratio(tp, tp + fp),
            "recall": ratio(tp, tp + fn), "f1": ratio(2 * tp, 2 * tp + fp + fn),
            "tn": tn, "fp": fp, "fn": fn, "tp": tp, "normal": tn + fp, "anomaly": tp + fn}


@lru_cache(maxsize=4)
def estimator(samples, recipe):
    if recipe == LEGACY:
        return fit_legacy(samples)[0]
    if recipe != CURRENT:
        raise ValueError("Recette de modèle inconnue.")
    training, _ = internal_split(samples)
    return IsolationForest(**PARAMETERS).fit([row[:-1] for row in training])


def fit(samples):
    model = estimator(samples, CURRENT)
    training, test = internal_split(samples)
    return model, metrics(model, training)["accuracy"], metrics(model, test)["accuracy"]


def validate_independence(samples):
    # L'identité est testée comme multiensemble de vecteurs, indépendamment de leur ordre et des labels.
    vectors = sorted(row[:-1] for row in samples)
    if any(vectors == sorted(row[:-1] for row in panel) for panel in (benchmark(), final_holdout())):
        raise ValueError("Un jeu d’évaluation réservé ne peut pas servir à l’entraînement.")
    internal_split(samples)


def comparison(candidate, active=None):
    panel = benchmark()
    current = metrics(candidate, panel)
    previous = metrics(active, panel) if active is not None else None
    delta = {key: current[key] - previous[key] for key in ("accuracy", "precision", "recall", "f1")
             if previous and current[key] is not None and previous[key] is not None}
    return {"version": BENCHMARK_VERSION, "sha256": fingerprint(panel), "candidate": current,
            "active": previous, "delta": delta}


def metadata(samples, model):
    training, test = internal_split(samples)
    return {"recipe": CURRENT, "featureVersion": FEATURE_VERSION, "datasetSha256": fingerprint(samples),
            "sklearn": sklearn.__version__, "parameters": PARAMETERS, "threshold": 0,
            "train": metrics(model, training), "test": metrics(model, test)}
