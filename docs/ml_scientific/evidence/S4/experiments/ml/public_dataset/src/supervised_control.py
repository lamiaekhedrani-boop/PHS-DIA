"""Contrôle supervisé 4:1 sur le développement, indépendant du candidat V1."""
from .runtime import OUT, save
from .study import (SEED, DecisionTreeClassifier, NATIVE, RandomForestClassifier, calibrated,
                    distinct_sample, evaluate, read_json, table)

from time import perf_counter


def run():
    out = OUT / "full"
    manifest = read_json(out / "data.json")
    d1, d2, d3 = (table(part, manifest) for part in ("D1", "D2", "D3"))
    positives = min(int(d1.attack.sum()), int((d1.attack == 0).sum()) // 4)
    training = distinct_sample(d1, 4 * positives, positives)
    columns = list(NATIVE)
    rows = []
    for name, model in (
        ("arbre", DecisionTreeClassifier(criterion="gini", max_depth=4, min_samples_leaf=15, random_state=SEED)),
        ("foret", RandomForestClassifier(criterion="gini", max_depth=7, min_samples_leaf=15,
                                        n_estimators=40, random_state=SEED, n_jobs=1)),
    ):
        started = perf_counter()
        model.fit(training[columns].to_numpy(), training.attack)
        fit_seconds = perf_counter() - started
        thresholds = calibrated(model, d2, columns)
        rows.append(dict(family=name, group="controle_effectif_4_1", fit_rows=len(training),
                         fit_positives=positives, fit_seconds=fit_seconds, thresholds=thresholds,
                         validation=evaluate(model, d2, columns, thresholds),
                         benchmark=evaluate(model, d3, columns, thresholds)))
    save(out / "supervised_control.json", rows)


if __name__ == "__main__":
    run()
