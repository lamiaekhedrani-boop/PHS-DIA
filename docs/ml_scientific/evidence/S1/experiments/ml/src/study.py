"""Exécution locale et séquentielle de l'étude complète."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.metrics import auc, average_precision_score, confusion_matrix, precision_recall_curve, roc_auc_score

from events import CURRENT, FEATURES, extract, generate, rules

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / "backend"))
from app.modules.ml import pipeline as baseline
from app.modules.ml.synthetic import generate as direct


def digest(frame):
    values = frame.sort_values("event_id").to_csv(index=False, lineterminator="\n")
    return sha256(values.encode()).hexdigest()


def measure(y, predicted, scores):
    tn, fp, fn, tp = map(int, confusion_matrix(y, predicted, labels=[0, 1]).ravel())

    def divide(a, b):
        return a / b if b else None

    recall = divide(tp, tp + fn)
    fpr = divide(fp, tn + fp)
    both = recall is not None and fpr is not None
    precision = divide(tp, tp + fp)
    pr, re, _ = precision_recall_curve(y, scores) if both else (None, None, None)
    return dict(accuracy=divide(tn + tp, tn + fp + fn + tp), precision=precision,
                recall=recall, f1=divide(2 * tp, 2 * tp + fp + fn),
                balanced_accuracy=(recall + 1 - fpr) / 2 if both else None, fpr=fpr,
                fnr=1 - recall if recall is not None else None,
                pr_auc=float(auc(re, pr)) if both else None,
                average_precision=float(average_precision_score(y, scores)) if both else None,
                roc_auc=float(roc_auc_score(y, scores)) if both else None,
                tn=tn, fp=fp, fn=fn, tp=tp, normal=tn + fp, anomaly=tp + fn)


def reproduction():
    ref, candidate = direct(seed=42), direct(seed=43)
    first = baseline.estimator(ref, baseline.CURRENT)
    second = baseline.estimator(candidate, baseline.CURRENT)
    result = dict(
        reference=baseline.metadata(ref, first), candidate=baseline.metadata(candidate, second),
        benchmark=baseline.comparison(second, first),
        final={"sha256": baseline.fingerprint(baseline.final_holdout()),
               "reference": baseline.metrics(first, baseline.final_holdout()),
               "candidate": baseline.metrics(second, baseline.final_holdout())},
    )
    assert result["benchmark"]["sha256"] == "16acd2e0aa363e45d17804359516414d9f355946a1f84b79eca8f741f1f53356"
    assert result["final"]["sha256"] == "b6cb3d72f6c65a970d74da45edc183eadaf8c9b24921de9c6393bf48e2b9e20d"
    assert result["benchmark"]["candidate"]["tp"] == result["benchmark"]["active"]["tp"] == 81
    return result


def matrix(frame, columns):
    return frame.loc[:, list(columns)].to_numpy(dtype=float)


def predictions(model, frame, columns):
    scores = -model.decision_function(matrix(frame, columns))
    return scores > 0, scores


def evaluate(model, frame, columns):
    predicted, scores = predictions(model, frame, columns)
    return measure(frame["is_anomaly"], predicted, scores)


def configurations():
    yield "reference", {}
    for name, values in (("n_estimators", (50, 200)), ("contamination", ("auto", 0.05, 0.10)),
                         ("max_samples", (128, 512)), ("random_state", (17, 73))):
        for value in values:
            yield f"{name}={value}", {name: value}


def fit(train, columns, params):
    started = perf_counter()
    model = IsolationForest(**params).fit(matrix(train, columns))
    return model, perf_counter() - started


def criteria(row):
    # F1 en premier. Le rappel puis le taux de faux positifs départagent les égalités.
    return row["f1"], row["recall"], -row["fpr"]


def run(config, output, data=None):
    started = perf_counter()
    output.mkdir(parents=True, exist_ok=True)
    initial = reproduction()
    frames = {name: extract(generate(config, name)) for name in config["panels"]}
    if data:
        data.mkdir(parents=True, exist_ok=True)
        for name, frame in frames.items():
            frame.sort_values("event_id").to_csv(data / f"{name}.csv", index=False, lineterminator="\n")
    names = list(frames)
    for index, name in enumerate(names):
        for other in names[index + 1:]:
            assert not set(frames[name]["user"]) & set(frames[other]["user"])
            assert frames[name]["timestamp"].max() < frames[other]["timestamp"].min()
    train, validation = frames["train"], frames["validation"]
    rows, selected = [], {}
    for name, columns in FEATURES.items():
        candidates = []
        for label, changes in configurations():
            params = {**baseline.PARAMETERS, **changes}
            model, seconds = fit(train, columns, params)
            row = dict(features=name, configuration=label, seconds=seconds, parameters=params,
                       **evaluate(model, validation, columns))
            rows.append(row)
            if "random_state" not in changes:
                candidates.append((row, model))
        selected[name] = max(candidates, key=lambda item: criteria(item[0]))

    model0 = baseline.estimator(direct(), baseline.CURRENT)
    models = {"M1": (model0, CURRENT), "M2": (selected["quatre"][1], CURRENT),
              "M3": (selected["cyclique"][1], FEATURES["cyclique"])}
    # Choix figé sur la validation avant toute mesure sur le benchmark et le test final.
    choice = max(("M2", "M3"), key=lambda name: criteria(selected["quatre" if name == "M2" else "cyclique"][0]))
    model, columns = models[choice]
    # Le candidat est entraîné sur le nouveau régime. L'examen final a lieu après la décision simulée.
    params = selected["quatre" if choice == "M2" else "cyclique"][0]["parameters"]
    candidate, duration = fit(frames["drift"], columns, params)
    reference_b = evaluate(model, frames["benchmark"], columns)
    candidate_b = evaluate(candidate, frames["benchmark"], columns)
    accepted = (candidate_b["f1"] > reference_b["f1"] and candidate_b["recall"] >= reference_b["recall"]
                and candidate_b["fp"] <= reference_b["fp"])

    comparison = []
    for panel in ("train", "validation", "benchmark", "final"):
        frame = frames[panel]
        y = frame["is_anomaly"]
        for name, (detector, variables) in models.items():
            if name == "M1" and panel == "train":
                continue  # métrique d'entraînement M1 disponible dans reproduction.json
            comparison.append(dict(panel=panel, model=name, **evaluate(detector, frame, variables)))
        naive = np.zeros(len(frame), dtype=bool)
        deterministic = rules(frame)
        flags, scores = predictions(model, frame, columns)
        # Le score hybride classe d'abord les observations signalées par une règle.
        ranked = np.arctan(scores) / np.pi + deterministic.astype(int)
        for name, flag, score in (("M0", naive, naive), ("Règles", deterministic, deterministic.astype(int)),
                                  ("Hybride", deterministic | flags, ranked)):
            comparison.append(dict(panel=panel, model=name, **measure(y, flag, score)))

    errors, prevalence = [], []
    panel = frames["benchmark"]
    flags, scores = predictions(model, panel, columns)
    tagged = panel.assign(predicted=flags, score=scores)
    for group in ("profile", "scenario"):
        for name, part in tagged.groupby(group):
            errors.append(dict(group=group, value=name, **measure(part["is_anomaly"], part["predicted"], part["score"])))
    positives = tagged[tagged["is_anomaly"] == 1]
    negatives = tagged[tagged["is_anomaly"] == 0]
    for target in (0.05, 0.10, 0.125):
        count = min(len(positives), round(len(negatives) * target / (1 - target)))
        sample = pd.concat([negatives, positives.sample(count, random_state=902)])
        prevalence.append(dict(target=target, observed=float(sample["is_anomaly"].mean()),
                               **measure(sample["is_anomaly"], sample["predicted"], sample["score"])))
    split = {name: dict(rows=len(frame), users=frame["user"].nunique(), sessions=frame["session"].nunique(),
                        normal=int((frame["is_anomaly"] == 0).sum()), anomalies=int(frame["is_anomaly"].sum()),
                        sha256=digest(frame)) for name, frame in frames.items()}
    pd.DataFrame(rows).to_csv(output / "hyperparameters.csv", index=False)
    pd.DataFrame(comparison).to_csv(output / "comparison.csv", index=False)
    pd.DataFrame(errors).to_csv(output / "errors.csv", index=False)
    pd.DataFrame(prevalence).to_csv(output / "prevalence.csv", index=False)
    (output / "baseline.json").write_text(json.dumps(initial, indent=2, ensure_ascii=False) + "\n")
    result = dict(version=config["version"], sklearn=sklearn.__version__, python=sys.version.split()[0],
                  panels=split, selected={name: row for name, (row, _) in selected.items()}, recommendation=choice,
                  drift=dict(fit_seconds=duration, train=evaluate(candidate, frames["drift"], columns),
                             internal=evaluate(candidate, frames["drift_internal"], columns),
                             active_benchmark=reference_b, candidate_benchmark=candidate_b,
                             candidate_final=evaluate(candidate, frames["final"], columns),
                             decision="approuvé" if accepted else "rejeté",
                             versions={"v1": "archivé" if accepted else "actif", "v2": "actif" if accepted else "rejeté"}),
                  wall_seconds=perf_counter() - started)
    (output / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "reports/results")
    parser.add_argument("--data", type=Path, help="Exporter les panels synthétiques vers un dossier local.")
    parser.add_argument("--config", type=Path, default=ROOT / "configs/study.json")
    args = parser.parse_args()
    result = run(json.loads(args.config.read_text()), args.output, args.data)
    print(json.dumps({"recommandation": result["recommendation"], "secondes": result["wall_seconds"]}))
