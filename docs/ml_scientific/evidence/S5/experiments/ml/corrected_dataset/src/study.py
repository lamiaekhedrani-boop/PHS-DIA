"""Comparaison appariée, calibration indépendante et métriques sur flux complets."""
from time import perf_counter, process_time

from .common import BUDGET, CONFIG, DATA, FEATURES, OLD, OUT, digest, memory, save

import json
import numpy as np
import pandas as pd

from public_dataset.src.study import cutoff, measure
from supervised_boosting.src.study import fit, scores
from .generator import ARMS

MODELS = {"IF_5pct":("if5",FEATURES),"IF_50pct":("if50",FEATURES),
          "GB_top10":("gb",tuple(json.loads((OLD/"results/frozen.json").read_text())["features"]))}


def load_panel(manifest,name,arm,noise):
    path = DATA/f"{name}_{arm}_{noise}.csv.gz"
    if digest(path)!=manifest[name]["files"][f"{arm}_{noise}"]:
        raise ValueError(f"Empreinte invalide : {path}")
    return pd.read_csv(path)


def matched_sample(frame,name,manifest):
    seed = manifest[name]["spec"][0]
    size = CONFIG["training_sample"]
    chosen = [frame[frame.label == label].sample(n=min(n,int((frame.label==label).sum())),
                                                random_state=seed+label)
              for label,n in enumerate(size)]
    return pd.concat(chosen).sort_values(["time","event_id"]).reset_index(drop=True)


def sequence_metrics(frame, score, threshold):
    """Agrège incidents et épisodes sans modifier les seuils ni dédupliquer des positifs."""
    m = {"all":measure(frame.label,score,threshold)}
    keep = (frame.label == 0) | (frame.observable == 1)
    m["observable"] = measure(frame.loc[keep,"label"],score[keep.to_numpy()],threshold)
    active = frame.assign(alert=score>threshold)
    alerts = active.loc[active.alert].sort_values(["user","time","event_id"]).copy()
    if len(alerts):
        gap = alerts.groupby("user").time.diff()
        alerts["episode"] = (gap.isna() | (gap > CONFIG["episode_gap_minutes"] * 60_000)).cumsum()
        false_episodes = int((alerts.groupby("episode").label.max() == 0).sum())
        total_episodes = alerts.episode.nunique()
    else:
        false_episodes = total_episodes = 0
    days = int(active.time.max() // 86_400_000 - active.time.min() // 86_400_000 + 1)
    m["episodes"] = dict(days=days, false_episodes=false_episodes,total_episodes=total_episodes,
                         false_per_calendar_day=false_episodes/days)
    anomalous = active[active.label==1]
    starts = anomalous.groupby("incident").agg(start=("time","min"),observable=("observable","first"),
                                               scenario=("scenario","first"))
    first_alert = anomalous.loc[anomalous.alert].groupby("incident").time.min()
    starts["delay"] = (first_alert - starts.start)/1000
    groups = {"all":starts,"observable":starts[starts.observable==1]}
    groups.update({f"scenario_{key}":part for key,part in starts.groupby("scenario")})
    m["incidents"]={}
    for key, group in groups.items():
        delay = group.delay.dropna()
        m["incidents"][key] = dict(incidents=len(group), detected=len(delay),
              recall=len(delay)/len(group) if len(group) else None,
              median_delay_s=float(delay.median()) if len(delay) else None,
              p90_delay_s=float(delay.quantile(.9)) if len(delay) else None,
              within_10m=int((delay<=600).sum())/len(group) if len(group) else None)
    return m


def controlled():
    started,cpu = perf_counter(),process_time()
    data = json.loads((OUT/"datasets.json").read_text())["panels"]
    base = CONFIG["primary_noise"]
    results = {}
    for arm in ARMS:
        panels = {name:load_panel(data,name,arm,base) for name in data}
        sizes = {name:matched_sample(panels[name],name,data) for name in ("D1","D5a")}
        sensitivity = {(name,noise):load_panel(data,name,arm,noise)
                       for name in ("D4a","D4b") for noise in CONFIG["noise"] if noise!=base}
        for name,(family,cols) in MODELS.items():
            for version,train,validation,tests in (
                ("V1","D1","D2",("D3","D4a","D4b","D5c")),
                ("V2","D5a","D5b",("D3","D5c")),
            ):
                model,fit_seconds,n = fit(sizes[train],cols,family)
                valid = panels[validation]
                valid_score = scores(model,valid,cols)
                threshold = cutoff(valid.label,valid_score,CONFIG["fpr_budget"])
                entry = dict(threshold=threshold, validation=validation,
                             validation_metrics=measure(valid.label,valid_score,threshold),
                             fitting_s=fit_seconds, fit_rows=n,
                             available_balanced_classes=sizes[train].label.value_counts().to_dict(),
                             features=list(cols), panels={})
                for panel in tests:
                    frame = panels[panel]
                    t = perf_counter()
                    value = scores(model,frame,cols)
                    inference = perf_counter()-t
                    entry["panels"][panel] = {"inference_s":inference,
                                               **sequence_metrics(frame,value,threshold)}
                if version=="V1":
                    entry["sensitivity"] = {
                        f"{panel}_{noise}":sequence_metrics(frame,scores(model,frame,cols),threshold)
                        for (panel,noise),frame in sensitivity.items()}
                key = f"{arm}_{name}_{version}"
                results[key] = entry
                print(key, fit_seconds, memory(), flush=True)
                save(OUT/"comparison.json",results)
        del panels,sizes,sensitivity
    save(OUT/"resources.json",dict(seconds=perf_counter()-started,cpu_seconds=process_time()-cpu,
                                    peak_rss_mib=memory(),budget_mib=BUDGET,fits=len(results)))


def diagnostics():
    data = json.loads((OUT/"datasets.json").read_text())["panels"]
    rows, redundancies, collisions = [], [], []
    for name in ("D1","D4a","D4b"):
        for arm in ARMS:
            frame = load_panel(data,name,arm,CONFIG["primary_noise"])
            for feature in FEATURES:
                col = frame[feature]
                grouped = [frame.loc[frame.label==y,feature] for y in (0,1)]
                if col.nunique()<=36:
                    freq = pd.concat([x.value_counts(normalize=True) for x in grouped],axis=1).fillna(0)
                    overlap = freq.min(axis=1).sum()
                else:
                    edges = np.unique(np.quantile(col,np.linspace(0,1,21)))
                    mass = [np.histogram(g,edges)[0]/len(g) for g in grouped]
                    overlap = np.minimum(*mass).sum()
                rows.append(dict(panel=name,arm=arm,feature=feature,min=col.min(),max=col.max(),
                                 mean=col.mean(),median=col.median(),std=col.std(),
                                 missing=int(col.isna().sum()),distinct=col.nunique(),overlap=overlap,
                                 median_normal=grouped[0].median(),median_anomaly=grouped[1].median()))
            corr = frame[list(FEATURES)].corr(method="spearman")
            for i,left in enumerate(FEATURES):
                for right in FEATURES[i+1:]:
                    coefficient = corr.at[left,right]
                    if abs(coefficient) >= .9:
                        redundancies.append(dict(panel=name,arm=arm,left=left,right=right,spearman=coefficient))
            for group, columns in (("complet",FEATURES),("top10",MODELS["GB_top10"][1])):
                # Float32 comme les modèles. Exprime les collisions par vecteurs et lignes.
                features = frame[list(columns)].astype("float32").assign(label=frame.label)
                groups=features.groupby(list(columns),dropna=False).label.agg(["size","nunique"])
                conflicts=groups[groups["nunique"]>1]
                collisions.append(dict(panel=name,arm=arm,group=group,vectors=len(conflicts),
                                       rows=int(conflicts["size"].sum())))
    pd.DataFrame(rows).to_csv(OUT/"distributions.csv",index=False)
    pd.DataFrame(redundancies).to_csv(OUT/"redundancies.csv",index=False)
    pd.DataFrame(collisions).to_csv(OUT/"collisions.csv",index=False)
