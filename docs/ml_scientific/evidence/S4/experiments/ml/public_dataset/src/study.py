"""Sélection D1/D2/D3, évaluation scellée D4 et réentraînement D5."""
from .runtime import CONFIG, DATA, OUT, ROOT, check_memory, digest, rss_mib, save

from hashlib import blake2b, sha256
import json
from time import perf_counter, process_time
import os

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "artifacts" / "matplotlib"))

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.tree import DecisionTreeClassifier

from .events import DEVICES, HISTORICAL, NATIVE, VERSION
from .prepare import connect

SEED = CONFIG["seed"]
BUDGETS = CONFIG["budgets"]
DEVICE_COLUMNS = tuple(f"device_{name}" for name in (*DEVICES, "missing_or_other"))


def read_json(path):
    return json.loads(path.read_text())


def table(part, manifest):
    path = DATA / ("pilot" if manifest["pilot_limit"] else "full") / f"{part}.csv"
    if digest(path) != manifest["partitions"][part]["feature_file_sha256"]:
        raise ValueError(f"Empreinte incorrecte : {part}")
    types = {name: "float32" for name in NATIVE}
    types.update(id="int64", time="int64", attack="int8", ato="int8", device="int8",
                 ip_seen_d1="int8", user_seen_d1="int8", weight="int32")
    frames = []
    for chunk in pd.read_csv(path, dtype=types, chunksize=25_000):
        if "weight" not in chunk:
            chunk["weight"] = 1  # Pilote antérieur au sous-échantillonnage.
        for index, column in enumerate(DEVICE_COLUMNS):
            chunk[column] = (chunk.device == index).astype("float32")
        frames.append(chunk)
        check_memory()
    return pd.concat(frames, ignore_index=True)


def ratio(a, b):
    return float(a / b) if b else None


def measure(y, score, threshold, weights=None):
    y, score = np.asarray(y, dtype=bool), np.asarray(score)
    w = np.ones(len(y), dtype=np.int64) if weights is None else np.asarray(weights)
    positive = score > threshold
    tn, fp = int(w[~positive & ~y].sum()), int(w[positive & ~y].sum())
    fn, tp = int(w[~positive & y].sum()), int(w[positive & y].sum())
    recall, fpr = ratio(tp, tp + fn), ratio(fp, fp + tn)
    both = bool((tp + fn) and (fp + tn))
    return dict(accuracy=ratio(tp + tn, w.sum()), precision=ratio(tp, tp + fp), recall=recall,
                f1=ratio(2*tp, 2*tp+fp+fn), f2=ratio(5*tp, 5*tp+fp+4*fn),
                balanced_accuracy=(recall + 1 - fpr) / 2 if both else None,
                fpr=fpr, fnr=ratio(fn, fn + tp),
                ap=float(average_precision_score(y, score, sample_weight=w)) if both else None,
                roc_auc=float(roc_auc_score(y, score, sample_weight=w)) if both else None,
                tn=tn, fp=fp, fn=fn, tp=tp, sample_rows=len(y))


def cutoff(y, score, budget, weights=None):
    y, score = np.asarray(y), np.asarray(score)
    w = np.ones(len(y), dtype=np.int64) if weights is None else np.asarray(weights)
    values, w = score[y == 0], w[y == 0]
    if not len(values):
        raise ValueError("Calibration impossible sans exemples non annotés positifs.")
    order = np.argsort(values)[::-1]
    index = np.searchsorted(np.cumsum(w[order]), budget * w.sum(), side="right")
    return float(values[order[min(index, len(values) - 1)]])


def time_score(model, frame, columns):
    start = perf_counter()
    x = frame.loc[:, list(columns)].to_numpy(dtype=np.float32)
    score = -model.score_samples(x) if isinstance(model, IsolationForest) else model.predict_proba(x)[:, 1]
    return score, perf_counter() - start


def evaluate(model, frame, columns, thresholds, *, natural=True):
    score, seconds = time_score(model, frame, columns)
    result = {str(b): measure(frame.attack, score, thresholds[str(b)], frame.weight if natural else None)
              for b in BUDGETS}
    return dict(metrics=result, inference_seconds=seconds)


def calibrated(model, frame, columns):
    scores, _ = time_score(model, frame, columns)
    return {str(b): cutoff(frame.attack, scores, b, frame.weight) for b in BUDGETS}


def distinct_sample(frame, negatives, positives, seed=SEED):
    rng = np.random.default_rng(seed)
    pos = np.flatnonzero(frame.attack.to_numpy() == 1)
    neg = np.flatnonzero(frame.attack.to_numpy() == 0)
    if len(neg) < negatives or len(pos) < positives:
        return None
    return frame.iloc[rng.permutation(np.concatenate((rng.choice(neg, negatives, replace=False),
                                                      rng.choice(pos, positives, replace=False))))]


def blind_sample(frame, manifest, limit, seed=SEED, part="D1"):
    # Un tirage indépendant compense les probabilités d'inclusion différentes.
    # Le fitting ne reçoit ni le poids d'inclusion ni les annotations.
    maximum = max(manifest["negative_sampling_modulus"], manifest["partitions"][part].get("attack_modulus", 1))
    random = frame.id.map(lambda key: int.from_bytes(
        blake2b(str(key).encode(), digest_size=8, person=b"rba-blind").digest(), "little") / 2**64)
    weight = frame["weight"] if "weight" in frame else 1
    keep = random < weight / maximum
    pool = frame.loc[keep, ["id", *NATIVE, *DEVICE_COLUMNS]]
    return pool.sample(n=min(limit, len(pool)), random_state=seed)


def fit_if(frame, columns, parameters):
    model = IsolationForest(n_jobs=1, **parameters)
    start = perf_counter()
    model.fit(frame.loc[:, list(columns)].to_numpy(dtype=np.float32))
    check_memory()
    return model, perf_counter() - start


def balanced(frame):
    n = min(650, int(frame.attack.sum()), int((frame.attack == 0).sum()))
    return distinct_sample(frame, min(n + 20, int((frame.attack == 0).sum())), n) if n else None


def supervised(d1, d2, d3, manifest, out):
    import matplotlib.pyplot as plt
    from sklearn.tree import plot_tree

    columns = list(NATIVE)
    ranked = []
    reference = []
    fit_data = blind_sample(d1, manifest, 20_000)
    natural = d1.loc[fit_data.index]
    npos = int(d1.attack.sum())
    nneg = int((d1.attack == 0).sum())
    compositions = {
        "naturelle": (natural, None, None),
        "poids_balances": (natural, "balanced", None),
        "sous_echantillon_4_1": (distinct_sample(d1, min(nneg, 4 * npos), npos), None, None),
        "proche_670_650": (balanced(d1), None, None),
        # Rétablit le poids inverse d'inclusion, avec équilibre pondéré des deux classes.
        "classe_ponderee_population": (d1, None, "balanced_ht"),
    }
    for family, cls in (("arbre", DecisionTreeClassifier), ("foret", RandomForestClassifier)):
        for group, (frame, class_weight, weight_mode) in compositions.items():
            if frame is None or frame.attack.nunique() < 2:
                reference.append(dict(family=family, group=group, state="classes insuffisantes"))
                continue
            params = dict(max_depth=4, min_samples_leaf=15, criterion="gini", random_state=SEED,
                          class_weight=class_weight)
            if family == "foret":
                params.update(n_estimators=40, max_depth=7, n_jobs=1)
            model = cls(**params)
            fit_weights = None
            if weight_mode:
                totals = frame.groupby("attack").weight.sum()
                fit_weights = (frame.weight / frame.attack.map(totals) * totals.sum() / 2).to_numpy()
            start = perf_counter()
            model.fit(frame[columns].to_numpy(), frame.attack, sample_weight=fit_weights)
            seconds = perf_counter() - start
            thresholds = calibrated(model, d2, columns)
            reference.append(dict(family=family, group=group, fit_rows=len(frame),
                                  fit_positives=int(frame.attack.sum()), fit_seconds=seconds,
                                  thresholds=thresholds, validation=evaluate(model, d2, columns, thresholds),
                                  benchmark=evaluate(model, d3, columns, thresholds)))
            if group != "classe_ponderee_population":
                continue
            for name, importance in zip(columns, model.feature_importances_, strict=True):
                ranked.append(dict(method=f"{family}_gini", feature=name, importance=float(importance)))
            if family == "arbre":
                fig, ax = plt.subplots(figsize=(20, 8))
                plot_tree(model, feature_names=columns, class_names=["Non annoté", "IP annotée"],
                          filled=True, max_depth=3, fontsize=8, ax=ax)
                fig.tight_layout()
                fig.savefig(out / "arbre.png", dpi=100)
                plt.close(fig)
            permutation = permutation_importance(model, d2[columns].to_numpy(), d2.attack,
                                                scoring="average_precision", n_repeats=3,
                                                random_state=SEED, n_jobs=1, sample_weight=d2.weight)
            for name, importance, std in zip(columns, permutation.importances_mean, permutation.importances_std, strict=True):
                ranked.append(dict(method=f"{family}_permutation_AP", feature=name,
                                   importance=float(importance), std=float(std)))
    rank = pd.DataFrame(ranked)
    rank["rang"] = rank.groupby("method").importance.rank(method="min", ascending=False).astype(int)
    rank.sort_values(["method", "rang", "feature"]).to_csv(out / "feature_ranking.csv", index=False)
    save(out / "supervised.json", reference)
    return rank[rank.method == "foret_permutation_AP"].sort_values(["rang", "feature"]).feature.tolist()


def eda(d1, out):
    import matplotlib.pyplot as plt

    columns = list(NATIVE)
    d1[columns].describe().T.to_csv(out / "descriptive.csv")
    correlations = d1[columns].corr(method="spearman")
    correlations.to_csv(out / "correlations.csv")
    d1.groupby("attack")[columns].median().T.to_csv(out / "class_medians.csv")
    fig, ax = plt.subplots(figsize=(12, 10))
    image = ax.imshow(correlations, vmin=-1, vmax=1, cmap="coolwarm")
    ax.set_xticks(range(len(columns)), columns, rotation=90)
    ax.set_yticks(range(len(columns)), columns)
    fig.colorbar(image, ax=ax)
    fig.tight_layout()
    fig.savefig(out / "correlations.png")
    plt.close(fig)
    names = ["attempts_10min", "historical_failure_rate", "history_size", "unusual_ip", "hour", "ip_frequency"]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for col, ax in zip(names, axes.flat, strict=True):
        _, bins = np.histogram(d1[col], bins=20)
        for label, group in d1.groupby("attack"):
            ax.hist(group[col], bins=bins, weights=group.weight / group.weight.sum(), alpha=.55,
                    label="IP annotée" if label else "Non annoté")
        ax.set_title(col)
    axes.flat[0].legend()
    fig.tight_layout()
    fig.savefig(out / "histogrammes.png")
    plt.close(fig)
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for col, ax in zip(names, axes.flat, strict=True):
        ax.boxplot([group[col] for _, group in d1.groupby("attack")], tick_labels=["Non annoté", "IP annotée"],
                   showfliers=False)
        ax.set_title(col)
    fig.tight_layout()
    fig.savefig(out / "boxplots.png")
    plt.close(fig)
    save(out / "eda.json", {"constant": [col for col in columns if d1[col].nunique() == 1],
         "low_history_rows": int((d1.history_size < 3).sum()),
         "missing": d1[columns].isna().sum().to_dict(),
         "unannotated_atypical": int(((d1.attack == 0) & (d1.attempts_10min >= 10)).sum()),
         "d1_sample_size": len(d1), "d1_positives": int(d1.attack.sum())})


def dump_model(path, model):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    joblib.dump(model, temp)
    temp.replace(path)


def fingerprint_source():
    paths = [ROOT / "src" / name for name in ("events.py", "prepare.py", "runtime.py", "study.py")]
    paths.append(ROOT / "configs" / "study.json")
    return {path.name: digest(path) for path in paths}


def dominant_subject(db):
    return db.execute("""SELECT subject FROM event WHERE subject IS NOT NULL
                         GROUP BY subject ORDER BY count(*) DESC, subject LIMIT 1""").fetchone()[0]


def dominant_sample_ids(db, ids):
    db.execute("CREATE TEMP TABLE sample_ids (id INTEGER PRIMARY KEY)")
    db.executemany("INSERT INTO sample_ids VALUES (?)", ((int(key),) for key in ids))
    subject = dominant_subject(db)
    return {row[0] for row in db.execute("""SELECT s.id FROM sample_ids AS s
           CROSS JOIN event AS e WHERE e.id=s.id AND e.subject=?""", (subject,))}


def compare(manifest, out):
    d1, d2, d3 = (table(part, manifest) for part in ("D1", "D2", "D3"))
    if min(int(data.attack.sum()) for data in (d1, d2, d3)) < CONFIG["minimum_positives"]:
        raise ValueError("D1, D2 ou D3 comporte trop peu d'IP annotées positives pour la campagne.")
    eda(d1, out)
    ranking = supervised(d1, d2, d3, manifest, out)
    subgroups = {"historique": HISTORICAL, **{f"top{k}": ranking[:k] for k in (3, 5, 8, 12)},
                 "natif": NATIVE, "appareil": (*NATIVE, *DEVICE_COLUMNS)}
    size = CONFIG["fit_rows"]
    d3_balanced = balanced(d3)
    path = out / "candidates.json"
    identity = {"inputs": {p: manifest["partitions"][p]["feature_file_sha256"] for p in ("D1","D2","D3")},
                "code": fingerprint_source(), "sklearn": sklearn.__version__}
    previous = read_json(path) if path.exists() else {"identity": identity, "results": {}}
    if previous["identity"] != identity:
        raise ValueError("Les résultats partiels correspondent à un protocole différent.")
    results = previous["results"]

    def assess(name, group, fraction, *, trees=50, samples=256, contamination="auto", seed=SEED):
        columns = subgroups[group]
        artifact = ROOT / "artifacts" / out.name / f"{name}.joblib"
        if name in results and (results[name]["state"] == "insufficient" or
                                (artifact.exists() and digest(artifact) == results[name]["artifact_sha256"])):
            return
        parameters = dict(n_estimators=trees, max_samples=samples, contamination=contamination, random_state=seed)
        if fraction is None:
            train = blind_sample(d1, manifest, size, seed)
        else:
            count = round(size * fraction)
            train = distinct_sample(d1, size - count, count, seed)
        if train is None or len(train) < 256:
            results[name] = dict(state="insufficient", group=group, fraction=fraction, parameters=parameters)
        else:
            model, fit_seconds = fit_if(train, columns, parameters)
            thresholds = calibrated(model, d2, columns)
            dump_model(artifact, model)
            results[name] = dict(state="fitted", group=group, fraction=fraction, parameters=parameters,
                                 features=list(columns), fit_rows=len(train), fit_seconds=fit_seconds,
                                 fit_input_sha256=sha256(
                                     train.loc[:, ["id", *columns]].to_csv(index=False).encode()).hexdigest(),
                                 artifact_sha256=digest(artifact), thresholds=thresholds,
                                 validation=evaluate(model, d2, columns, thresholds),
                                 benchmark=evaluate(model, d3, columns, thresholds),
                                 benchmark_balanced=evaluate(model, d3_balanced, columns, thresholds, natural=False),
                                 peak_rss_mib=rss_mib())
        save(path, previous)
        print(name, results[name]["state"], flush=True)

    def ordered(names, panel="benchmark"):
        def rank(name):
            row = results[name][panel]["metrics"]["0.05"]
            fpr = row["fpr"]
            if fpr <= .05:
                return (0, -row["recall"], -(row["precision"] or 0), fpr, name)
            return (1, fpr - .05, -row["recall"], -(row["precision"] or 0), name)
        return sorted((name for name in names if results[name]["state"] == "fitted"), key=rank)

    for group in subgroups:
        for fraction in (0, .05):
            assess(f"features_{group}_{fraction}", group, fraction)
    native = ordered([name for name in results if name.startswith("features_") and results[name]["group"] != "appareil"], "validation")
    winner = results[native[0]]
    for fraction in (.01, .10, .15, .5, None):
        assess(f"composition_{fraction}", winner["group"], fraction)
    shortlist = ordered([name for name in results if results[name]["group"] != "appareil"
                         and (name.startswith("features_") or name.startswith("composition_"))], "validation")
    for name in shortlist[:2]:
        candidate = results[name]
        for suffix, overrides in (("forêt100", dict(trees=100)), ("128", dict(samples=128)),
                                  ("100x128", dict(trees=100, samples=128)), ("graine43", dict(seed=43))):
            assess(f"ajustement_{name}_{suffix}", candidate["group"], candidate["fraction"], **overrides)
    # La contamination change l'offset interne, pas le classement de -score_samples.
    best = results[shortlist[0]]
    assess("controle_contamination_005", best["group"], best["fraction"], contamination=.05)
    order = ordered([name for name in results if results[name]["group"] != "appareil"
                     and not name.endswith("_graine43") and name != "controle_contamination_005"])
    selected = order[0]
    chosen = results[selected]
    save(out / "frozen.json", dict(name=selected, **chosen, contract=VERSION, identity=identity,
         pipeline="float32, sans imputation apprise, score=-score_samples, alerte si score>seuil",
         target="Is Attack IP", budget=.05,
         d4_sha256=manifest["partitions"]["D4"]["feature_file_sha256"]))
    artifact = ROOT / "artifacts" / out.name / f"{selected}.joblib"
    model = joblib.load(artifact)
    groups = {}
    for name, flag in (("ip_jamais_vue", "ip_seen_d1"), ("utilisateur_jamais_vu", "user_seen_d1")):
        subset = d3.loc[d3[flag] == 0]
        if not subset.empty:
            groups[name] = evaluate(model, subset, chosen["features"], chosen["thresholds"])
    scope = "pilot" if manifest["pilot_limit"] else "full"
    with connect(DATA / scope / "events.sqlite") as db:
        dominant_ids = dominant_sample_ids(db, d3.id)
    is_dominant = d3.id.isin(dominant_ids)
    for name, subset in (("compte_dominant", d3.loc[is_dominant]),
                         ("hors_compte_dominant", d3.loc[~is_dominant])):
        if not subset.empty:
            groups[name] = evaluate(model, subset, chosen["features"], chosen["thresholds"])
    save(out / "d3_groups.json", groups)
    pd.DataFrame([dict(name=name, **{k: row[k] for k in ("group","fraction","fit_rows","fit_seconds")},
                            **row["benchmark"]["metrics"]["0.05"])
                  for name, row in results.items() if row["state"] == "fitted"]).to_csv(out / "benchmark.csv", index=False)


def restore(out, manifest):
    frozen = read_json(out / "frozen.json")
    if frozen["contract"] != VERSION or frozen["identity"]["sklearn"] != sklearn.__version__:
        raise ValueError("Contrat ou version Scikit-learn incompatible.")
    if frozen["identity"]["code"] != fingerprint_source():
        raise ValueError("Le code a changé depuis le gel.")
    for partition, fingerprint in frozen["identity"]["inputs"].items():
        if manifest["partitions"][partition]["feature_file_sha256"] != fingerprint:
            raise ValueError("Les données de développement ont changé.")
    artifact = ROOT / "artifacts" / out.name / f"{frozen['name']}.joblib"
    if digest(artifact) != frozen["artifact_sha256"]:
        raise ValueError("Artefact modifié depuis le gel.")
    model = joblib.load(artifact)
    if model.n_features_in_ != len(frozen["features"]):
        raise ValueError("Nombre de caractéristiques incompatible.")
    return frozen, model


def exact_holdout(model, manifest, frozen):
    """Inférence exhaustive D4, avec contexte antérieur et scores mappés sur disque."""
    from datetime import datetime
    from itertools import groupby
    from .events import DAY, Event, History

    spec = manifest["partitions"]["D4"]
    start = round(datetime.fromisoformat(spec["start"]).timestamp() * 1000)
    end = round(datetime.fromisoformat(spec["end_exclusive"]).timestamp() * 1000)
    scope = "pilot" if manifest["pilot_limit"] else "full"
    directory = ROOT / "artifacts" / scope
    directory.mkdir(parents=True, exist_ok=True)
    n = spec["rows"]
    scores = np.memmap(directory / "d4_scores.bin", mode="w+", dtype="float64", shape=(n,))
    labels = np.memmap(directory / "d4_labels.bin", mode="w+", dtype="int8", shape=(n,))
    columns = frozen["features"]
    batch, targets = [], []
    position = 0
    inference = 0.0
    flags = []
    groups = {}
    threshold = frozen["thresholds"]["0.05"]

    def flush():
        nonlocal position, inference
        started = perf_counter()
        stop = position + len(batch)
        batch_score = -model.score_samples(np.asarray(batch, dtype=np.float32))
        scores[position:stop] = batch_score
        labels[position:stop] = targets
        predicted = batch_score > threshold
        truth = np.asarray(targets, dtype=bool)
        markers = np.asarray(flags, dtype=bool)
        for index, field in enumerate(("historique_court", "echec_courant", "ip_inhabituelle", "compte_dominant")):
            for value in (False, True):
                selected = markers[:, index] == value
                key = f"{field}={int(value)}"
                counts = groups.setdefault(key, dict(tn=0, fp=0, fn=0, tp=0))
                counts["tn"] += int(np.sum(selected & ~predicted & ~truth))
                counts["fp"] += int(np.sum(selected & predicted & ~truth))
                counts["fn"] += int(np.sum(selected & ~predicted & truth))
                counts["tp"] += int(np.sum(selected & predicted & truth))
        inference += perf_counter() - started
        position = stop
        batch.clear()
        targets.clear()
        flags.clear()
        check_memory()

    with connect(DATA / scope / "events.sqlite") as db:
        dominant = dominant_subject(db)
        cursor = db.execute("""SELECT subject,t,ip,success,attack FROM event INDEXED BY by_subject
                               WHERE t>=? AND t<? ORDER BY subject,t,id""", (start - 30 * DAY, end))
        for subject, user_rows in groupby(cursor, key=lambda row: row[0]):
            history = History()
            for time, group in groupby(user_rows, key=lambda row: row[1]):
                events = []
                for _, _, ip, success, attack in group:
                    event = Event(time, subject, ip, bool(success))
                    values = history.features(event, emit=time >= start)
                    if time >= start:
                        batch.append([values[name] for name in columns])
                        targets.append(attack)
                        flags.append((values["history_size"] < 3, not success, bool(values["unusual_ip"]), subject == dominant))
                        if len(batch) >= 25_000:
                            flush()
                    if subject:
                        events.append(event)
                for event in events:
                    history.append(event)
    if batch:
        flush()
    if position != n or int(labels.sum()) != spec["attack"]:
        raise ValueError("D4 intégral ne correspond pas au manifeste.")
    scores.flush()
    labels.flush()
    return scores, labels, inference, groups


def final(manifest, out):
    path = out / "final.json"
    if path.exists():
        raise FileExistsError("D4 a déjà été évalué, consultez le résultat gelé.")
    frozen, model = restore(out, manifest)
    if frozen["d4_sha256"] != manifest["partitions"]["D4"]["feature_file_sha256"]:
        raise ValueError("L'empreinte de D4 a changé.")
    start = perf_counter()
    score, labels, inference, groups = exact_holdout(model, manifest, frozen)
    result = measure(labels, score, frozen["thresholds"]["0.05"])
    check_memory()
    save(path, dict(model=frozen["name"], threshold=frozen["thresholds"]["0.05"], metrics=result, errors_by_group=groups,
                    inference_seconds=inference, total_seconds=perf_counter()-start, peak_rss_mib=rss_mib(),
                    population="D4 exhaustif", partition_sha256=manifest["partitions"]["D4"]["source_partition_sha256"]))


def retrain(manifest, out):
    frozen, initial = restore(out, manifest)
    frames = {part: table(part, manifest) for part in ("D1", "D3", "D5a", "D5b", "D5c")}
    columns = frozen["features"]
    amount = min(frozen["fit_rows"], len(frames["D5a"]))
    blank = {}
    for part in ("D1", "D5a"):
        blank[part] = blind_sample(frames[part], manifest, amount, part=part)
    amount = min(len(blank["D5a"]), 2 * len(blank["D1"]))
    if amount < 256:
        raise ValueError("Trop peu d'événements pour un réentraînement aveugle comparable.")
    recent = blank["D5a"].iloc[:amount]
    blends = {"V2_nouveau": recent,
              "V2_mixte": pd.concat([recent.iloc[:amount // 2], blank["D1"].iloc[:amount - amount // 2]])}
    tests = ("D3", "D5c")
    initial_results = {part: evaluate(initial, frames[part], columns, frozen["thresholds"]) for part in tests}
    results = {"V1": initial_results}
    for name, fit in blends.items():
        model, seconds = fit_if(fit, columns, frozen["parameters"])
        threshold = calibrated(model, frames["D5b"], columns)
        result = {part: evaluate(model, frames[part], columns, threshold) for part in tests}
        prospective = result["D5c"]["metrics"]["0.05"]
        baseline = initial_results["D5c"]["metrics"]["0.05"]
        historic = result["D3"]["metrics"]["0.05"]
        reference = initial_results["D3"]["metrics"]["0.05"]
        acceptance = (prospective["recall"] is not None and baseline["recall"] is not None
                      and prospective["fpr"] <= .05 and prospective["recall"] > baseline["recall"]
                      and historic["fpr"] <= .05 and historic["recall"] >= reference["recall"])
        artifact = ROOT / "artifacts" / f"{name}.joblib"
        dump_model(artifact, model)
        results[name] = dict(**result, fit_rows=len(fit), fit_seconds=seconds, thresholds=threshold,
                             d5b=evaluate(model, frames["D5b"], columns, threshold),
                             version=VERSION, features=columns, parameters=frozen["parameters"],
                             sklearn=sklearn.__version__, artifact_sha256=digest(artifact),
                             source_sha256={part: manifest["partitions"][part]["feature_file_sha256"]
                                            for part in (("D5a",) if name == "V2_nouveau" else ("D1","D5a"))},
                             decision="favorable_simulee" if acceptance else "rejet_simule")
    from scipy.stats import ks_2samp

    medians = {part: {column: float(np.median(blank[part][column])) for column in columns}
               for part in ("D1", "D5a")}
    drift = {column: float(ks_2samp(blank["D1"][column], blank["D5a"][column]).statistic)
             for column in columns}
    save(out / "retraining.json", dict(models=results, feature_medians=medians,
                                      feature_ks_distance=drift, peak_rss_mib=rss_mib()))


def run(stage):
    out = OUT / "full"
    manifest = read_json(out / "data.json")
    start = perf_counter()
    cpu = process_time()
    if stage == "compare" and (out / "final.json").exists():
        raise FileExistsError("La campagne est gelée après D4.")
    {"compare": compare, "final": final, "retrain": retrain}[stage](manifest, out)
    save(out / f"resources_{stage}.json", dict(total_seconds=perf_counter()-start, cpu_seconds=process_time()-cpu, peak_rss_mib=rss_mib()))
