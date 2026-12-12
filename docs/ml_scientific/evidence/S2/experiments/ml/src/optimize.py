"""Phase 2 : geler sur validation, mesurer sur trois cohortes indépendantes."""
import argparse
import json
from pathlib import Path
from collections import Counter
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, roc_curve

from events import CURRENT, FEATURES, extract, generate, rules
from study import ROOT, baseline, direct, digest, fit, matrix, measure
from ueba import ALL, GROUPS, extract_history, simulate

AREA = ROOT / "performance"


def scores(model, frame, columns):
    return -model.decision_function(matrix(frame, columns))


def threshold(labels, values, budget=None, beta=1):
    fpr, recall, cutoffs = roc_curve(labels, values, drop_intermediate=False)
    if budget is not None:
        valid = np.flatnonzero(fpr <= budget + 1e-12)
        best = min(valid, key=lambda i: (-recall[i], fpr[i], -cutoffs[i]))
    else:
        precision, sensitivity, levels = precision_recall_curve(labels, values)
        numerator = (1 + beta**2) * precision[:-1] * sensitivity[:-1]
        denominator = beta**2 * precision[:-1] + sensitivity[:-1]
        objective = np.divide(numerator, denominator, out=np.zeros_like(numerator), where=denominator > 0)
        best = max(range(len(levels)), key=lambda i: (objective[i], sensitivity[i], levels[i]))
        return float(levels[best])
    return float(cutoffs[best]) if np.isfinite(cutoffs[best]) else None


def flags(values, cutoff):
    return np.zeros(len(values), dtype=bool) if cutoff is None else values >= cutoff


def subgroups(frame, predicted, values):
    for key in ("profile", "role", "scenario", "cold"):
        if key not in frame:
            continue
        for item, group in frame.groupby(key).indices.items():
            yield dict(group=key, value=item, **measure(frame.iloc[group].is_anomaly, predicted[group], values[group]))


def incident_metrics(frame, predictions, gap_minutes):
    """Épisode prédit fusionné si deux alertes du même sujet sont à moins de gap."""
    enriched = frame.assign(flag=predictions)
    truth = set(frame.loc[frame.is_anomaly == 1, "session"])
    hits = set()
    groups = []
    for user, part in enriched.loc[enriched.flag].sort_values("timestamp").groupby("user"):
        current = set()
        last = None
        for row in part.itertuples():
            if last is None or (row.timestamp - last).total_seconds() > gap_minutes * 60:
                if last is not None:
                    groups.append((user, current))
                current = set()
            if row.is_anomaly:
                current.add(row.session)
                hits.add(row.session)
            last = row.timestamp
        if last is not None:
            groups.append((user, current))
    false_groups = sum(not targets for _, targets in groups)
    n_users = frame.user.nunique()
    days = (frame.timestamp.max().normalize() - frame.timestamp.min().normalize()).days + 1
    false_events = int((enriched.flag & (enriched.is_anomaly == 0)).sum())
    return dict(truth_incidents=len(truth), detected_incidents=len(hits), incident_recall=len(hits) / len(truth),
                alert_groups=len(groups), false_groups=false_groups,
                incident_precision=(len(groups) - false_groups) / len(groups) if groups else None,
                false_events=false_events, days=days, users=n_users,
                false_events_per_day=false_events / days, false_events_per_user=false_events / n_users,
                false_groups_per_day=false_groups / days, false_groups_per_user=false_groups / n_users,
                max_false_groups_user=max(Counter(user for user, targets in groups if not targets).values(), default=0))


def critical(frame):
    return (((frame.kind == "LOGIN_ERROR") & (frame.failures >= 5)) | (frame.attempts >= 10)).to_numpy()


def risk(frame, ml_values, calibration):
    # Percentile empirique chez les événements normaux de validation, sans probabilité d'attaque.
    percentile = np.searchsorted(calibration, ml_values, side="right") / len(calibration)
    confirmation = np.zeros(len(frame))
    previous = {}
    for i, row in enumerate(frame.itertuples()):
        before = previous.get(row.user)
        if before and (row.timestamp - before[0]).total_seconds() <= 600:
            confirmation[i] = int(before[1] >= 0.9)
        previous[row.user] = (row.timestamp, percentile[i])
    soft = ((frame.kind == "LOGIN") & ((frame.hour < 5) | (frame.unusual_ip == 1))).to_numpy()
    return 0.75 * percentile + 0.15 * soft + 0.10 * confirmation + 2 * critical(frame)


def original_models():
    prior = json.loads((ROOT / "configs/study.json").read_text())
    old = json.loads((ROOT / "reports/results/summary.json").read_text())
    original_train = extract(generate(prior, "train"))
    m1 = baseline.estimator(direct(), baseline.CURRENT)
    m2 = fit(original_train, CURRENT, old["selected"]["quatre"]["parameters"])[0]
    m3 = fit(original_train, FEATURES["cyclique"], old["selected"]["cyclique"]["parameters"])[0]
    return {"M1": (m1, CURRENT), "M2": (m2, CURRENT), "M3": (m3, FEATURES["cyclique"])}, prior


def run(config, output):
    started = perf_counter()
    output.mkdir(parents=True, exist_ok=True)
    references, prior = original_models()

    # Diagnostic historique. Aucun seuil n'est choisi à partir de ces lignes.
    old_frame = extract(generate(prior, "benchmark"))
    diagnostics, raw = [], []
    for name, (model, columns) in references.items():
        value = scores(model, old_frame, columns)
        predicted = value > 0
        diagnostics.extend(dict(model=name, **item) for item in subgroups(old_frame, predicted, value))
        raw.append(old_frame[["event_id", "profile", "role", "scenario", "is_anomaly", *CURRENT]].assign(model=name, score=value, alert=predicted))
    pd.concat(raw).to_csv(output / "historical_scores.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(output / "historical_errors.csv", index=False)

    def cohort(name):
        events = simulate(config, name)
        frame = extract_history(events, config["history_min_successes"])
        return frame.loc[~frame.warmup].reset_index(drop=True)

    training, validation = cohort("train"), cohort("validation")
    base = {**baseline.PARAMETERS, "max_samples": 256}
    sweep = []
    choices = []
    for group, columns in [("complet", ALL), *((f"sans_{key}", tuple(col for col in ALL if col not in drop)) for key, drop in GROUPS.items()),
                           ("quatre", CURRENT)]:
        settings = [base] if group != "complet" else [base, {**base, "max_samples": 128},
                                                       {**base, "n_estimators": 60}, {**base, "random_state": 73}]
        for params in settings:
            model, duration = fit(training, columns, params)
            value = scores(model, validation, columns)
            cutoff = threshold(validation.is_anomaly, value, budget=config["choose_budget"])
            row = dict(group=group, parameters=params, columns=columns, threshold=cutoff, seconds=duration,
                       **measure(validation.is_anomaly, flags(value, cutoff), value))
            sweep.append(row)
            choices.append((row, model, columns))
    winner, m6, columns6 = max(choices, key=lambda item: (item[0]["recall"], -item[0]["fpr"], -len(item[2])))
    m5 = choices[0][1]
    models = {**references, "M4": references["M1"], "M5": (m5, ALL), "M6": (m6, columns6)}
    contracts = {}
    budgets = [*config["fpr_budgets"], "F1", "F2"]
    for name in ("M4", "M5", "M6"):
        model, columns = models[name]
        value = scores(model, validation, columns)
        contracts[name] = {str(b): threshold(validation.is_anomaly, value, budget=b if isinstance(b, float) else None,
                                               beta=2 if b == "F2" else 1) for b in budgets}
    main_cutoff = str(config["choose_budget"])
    normal_scores = np.sort(scores(m6, validation, columns6)[validation.is_anomaly.to_numpy() == 0])
    risk_validation = risk(validation, scores(m6, validation, columns6), normal_scores)
    calibrated_risk = threshold(validation.is_anomaly, risk_validation, budget=config["choose_budget"])
    # Les règles critiques restent prioritaires même si leur FPR dépasse la cible.
    risk_cutoff = min(calibrated_risk if calibrated_risk is not None else 2.0, 2.0)
    drift = cohort("drift_train")
    drift_validation = cohort("drift_validation")
    candidate, duration = fit(drift, columns6, winner["parameters"])
    drift_cutoff = threshold(drift_validation.is_anomaly, scores(candidate, drift_validation, columns6),
                             budget=config["choose_budget"])
    decision_frame = drift_validation  # indépendant du fit, mais a servi à calibrer le candidat
    old_on_drift = scores(m6, decision_frame, columns6)
    new_on_drift = scores(candidate, decision_frame, columns6)
    old_review = measure(decision_frame.is_anomaly, flags(old_on_drift, contracts["M6"][main_cutoff]), old_on_drift)
    new_review = measure(decision_frame.is_anomaly, flags(new_on_drift, drift_cutoff), new_on_drift)
    frozen = dict(version=config["version"], settings=config, selection=winner,
                  contracts=contracts, risk_cutoff=risk_cutoff,
                  versions={"active": {"features": columns6, "parameters": winner["parameters"], "threshold": contracts["M6"][main_cutoff]},
                            "candidate": {"features": columns6, "parameters": winner["parameters"], "threshold": drift_cutoff}},
                  calibration={"train_sha256": digest(training), "validation_sha256": digest(validation),
                               "drift_train_sha256": digest(drift), "drift_validation_sha256": digest(drift_validation)},
                  drift_validation={"active": old_review, "candidate": new_review})
    (output / "frozen.json").write_text(json.dumps(frozen, indent=2, ensure_ascii=False) + "\n")
    pd.DataFrame(sweep).to_csv(output / "ablation.csv", index=False)

    metrics, operating, groups, incident, curves, sensitivities = [], [], [], [], [], []
    manifests = {}
    seen = [training, validation, drift, drift_validation]
    for panel in ("validation", "final_a", "final_b", "final_c"):
        frame = validation if panel == "validation" else cohort(panel)
        if panel != "validation":
            for other in seen:
                assert not set(frame.user) & set(other.user)
                assert not set(frame.session) & set(other.session)
                assert frame.timestamp.max() < other.timestamp.min() or other.timestamp.max() < frame.timestamp.min()
            seen.append(frame)
        manifests[panel] = dict(sha256=digest(frame), rows=len(frame), subjects=frame.user.nunique(),
                                sessions=frame.session.nunique(), anomaly=int(frame.is_anomaly.sum()))
        outputs = {}
        for name, (model, columns) in models.items():
            value = scores(model, frame, columns)
            predicted = value > 0 if name in references else flags(value, contracts[name][main_cutoff])
            outputs[name] = (predicted, value)
            if name not in references:
                for setting, cutoff in contracts[name].items():
                    operating.append(dict(panel=panel, model=name, setting=setting, cutoff=cutoff,
                                          **measure(frame.is_anomaly, flags(value, cutoff), value)))
        original_rule = rules(frame)
        outputs["Règles"] = (original_rule, original_rule.astype(float))
        old_flags, old_scores = outputs["M2"]
        combined = original_rule | old_flags
        outputs["OR historique"] = (combined, original_rule + np.arctan(old_scores) / np.pi)
        risk_value = risk(frame, outputs["M6"][1], normal_scores)
        outputs["Risque"] = (flags(risk_value, risk_cutoff), risk_value)
        value = scores(candidate, frame, columns6)
        outputs["Candidat dérive"] = (flags(value, drift_cutoff), value)
        for name, (predicted, value) in outputs.items():
            metrics.append(dict(panel=panel, model=name, **measure(frame.is_anomaly, predicted, value)))
            incident.append(dict(panel=panel, model=name, **incident_metrics(frame, predicted, config["incident_gap_minutes"])))
            if panel == "final_a" and name in models:
                for curve, values in (("ROC", roc_curve(frame.is_anomaly, value)[:2]),
                                      ("PR", precision_recall_curve(frame.is_anomaly, value)[1::-1])):
                    curves.extend(dict(model=name, curve=curve, x=float(x), y=float(y)) for x, y in zip(*values))
        for name in ("M1", "M6", "OR historique", "Risque", "Candidat dérive"):
            predicted, value = outputs[name]
            groups.extend(dict(panel=panel, model=name, **item) for item in subgroups(frame, predicted, value))
        if panel == "final_a":
            predicted, value = outputs["M6"]
            neg, pos = np.flatnonzero(frame.is_anomaly.to_numpy() == 0), np.flatnonzero(frame.is_anomaly.to_numpy() == 1)
            rng = np.random.default_rng(1234)
            for fraction in (0.02, 0.05, 0.10, 0.20):
                # Échantillonnage conditionnel sans répétition, la plus petite classe fixe N.
                no = min(len(neg), round(len(pos) * (1-fraction) / fraction))
                yes = min(len(pos), round(no * fraction / (1-fraction)))
                ids = np.r_[rng.choice(neg, no, replace=False), rng.choice(pos, yes, replace=False)]
                sensitivities.append(dict(target=fraction, observed=float(frame.is_anomaly.iloc[ids].mean()),
                    **measure(frame.is_anomaly.iloc[ids], predicted[ids], value[ids])))
    result = pd.DataFrame(metrics)
    compared = result[result.panel == "final_a"].set_index("model")
    active, challenger = compared.loc["M6"], compared.loc["Candidat dérive"]
    # Contrôle critique fixé avant l'essai : aucune perte de détection des rafales sur le benchmark commun.
    common = cohort("final_a")
    critical_truth = common.scenario == "rafale"
    old_hits = int(flags(scores(m6, common, columns6), contracts["M6"][main_cutoff])[critical_truth].sum())
    new_hits = int(flags(scores(candidate, common, columns6), drift_cutoff)[critical_truth].sum())
    accepted = (challenger.recall >= active.recall and challenger.fp <= active.fp
                and challenger.fpr <= config["choose_budget"] and new_hits >= old_hits)
    for name, rows in (("metrics", metrics), ("operating_points", operating), ("errors", groups),
                      ("incidents", incident), ("curves", curves), ("prevalence", sensitivities)):
        pd.DataFrame(rows).to_csv(output / f"{name}.csv", index=False)
    (output / "summary.json").write_text(json.dumps(dict(panels=manifests, duration_seconds=perf_counter()-started,
        retrain=dict(decision="approuvé" if accepted else "rejeté", fit_seconds=duration, active_rafale_hits=old_hits,
                     candidate_rafale_hits=new_hits, common_panel="final_a")), indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=AREA / "results")
    args = parser.parse_args()
    run(json.loads((AREA / "config.json").read_text()), args.output)
