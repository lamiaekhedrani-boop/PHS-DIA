"""Cinq folds groupés, calibration indépendante, gel D4 et réentraînement D5."""
from hashlib import sha256
from pathlib import Path
from time import perf_counter, process_time

from .common import ARTIFACTS, BUDGET, DATA, FEATURES, HISTORICAL, OUT, ROOT, SEED, VERSION, check_memory, load, save

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, IsolationForest, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve, roc_curve
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, plot_tree
from public_dataset.src.study import cutoff, measure

CONFIGS = {
    "M0_Dummy": ("dummy", "all"),
    "M1_IF_5pct": ("if5", "all"),
    "M1_IF_50pct": ("if50", "all"),
    "M2_Arbre": ("tree", "all"),
    "M3_Foret": ("forest", "all"),
    "M4_GB_historique": ("gb", "historical"),
    "M4_GB_top5": ("gb", "top5"),
    "M4_GB_top10": ("gb", "top10"),
    "M4_GB_toutes": ("gb", "all"),
    "M4_GB_reg_top10": ("gbreg", "top10"),
    "M5_Logistique": ("logistic", "all"),
}
LIMIT_FITS = 5 * (len(CONFIGS)+2) + len(CONFIGS) + 2 + 1


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def matrix(frame, columns):
    return frame.loc[:, list(columns)].to_numpy(dtype=np.float32)


def table(name, manifest):
    path = DATA / f"{name}.csv"
    if digest(path) != manifest[name]["sha256"]:
        raise ValueError(f"Empreinte divergente : {name}")
    return pd.read_csv(path)


def estimator(family):
    match family:
        case "dummy":
            return DummyClassifier(strategy="prior")
        case "if5" | "if50":
            return IsolationForest(n_estimators=60, max_samples=256, contamination=.05,
                                   random_state=SEED, n_jobs=1)
        case "tree":
            return DecisionTreeClassifier(criterion="gini", max_depth=4, min_samples_leaf=20, random_state=SEED)
        case "forest":
            return RandomForestClassifier(criterion="gini", n_estimators=60, max_depth=7,
                                          min_samples_leaf=12, random_state=SEED, n_jobs=1)
        case "gb" | "gbreg":
            return GradientBoostingClassifier(n_estimators=100, learning_rate=.1 if family=="gb" else .05,
                                              max_depth=3 if family=="gb" else 2,
                                              min_samples_leaf=10 if family=="gb" else 20,
                                              random_state=SEED)
        case "logistic":
            return make_pipeline(StandardScaler(), LogisticRegression(max_iter=600, random_state=SEED, n_jobs=1))
    raise ValueError(family)


def fit(frame, columns, family):
    t = perf_counter()
    model = estimator(family)
    fitting = frame
    if family.startswith("if"):
        n = min(3000, frame.label.value_counts().min() * 2)
        n = min(n, int((frame.label == 0).sum() / .95))
        positive = round(n * (.05 if family == "if5" else .5))
        fitting = pd.concat([frame[frame.label == k].sample(n=count, random_state=SEED+k)
                             for k,count in enumerate((n-positive, positive))])
        model.fit(matrix(fitting, columns))
    else:
        model.fit(matrix(fitting, columns), fitting.label.to_numpy())
    check_memory()
    return model, perf_counter()-t, len(fitting)


def scores(model, frame, columns):
    x = matrix(frame, columns)
    return -model.score_samples(x) if isinstance(model, IsolationForest) else model.predict_proba(x)[:,1]


def splits(frame, folds=5, seed=SEED):
    cv = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    for train, valid in cv.split(frame, frame.label, frame.site):
        left,right=frame.iloc[train],frame.iloc[valid]
        for field in ("site","user","incident","event_id"):
            if set(left[field]) & set(right[field]):
                raise ValueError(f"Fuite de {field}.")
        if left.label.nunique() != 2 or right.label.nunique() != 2:
            raise ValueError("Fold sans les deux classes.")
        yield train,valid


def selector(frame, number, plot=False):
    train, val = next(splits(frame, folds=4, seed=SEED+number))
    fitting, validation = frame.iloc[train], frame.iloc[val]
    x_train, x_val = matrix(fitting, FEATURES), matrix(validation, FEATURES)
    tree, forest = (estimator(family).fit(x_train, fitting.label) for family in ("tree","forest"))
    perm = permutation_importance(forest, x_val, validation.label, scoring="average_precision",
                                  n_repeats=2, random_state=SEED, n_jobs=1)
    ranks = pd.DataFrame(dict(feature=FEATURES, tree_gini=tree.feature_importances_,
                              forest_gini=forest.feature_importances_, forest_perm=perm.importances_mean,
                              perm_std=perm.importances_std))
    # L'arbre est le premier critère, avec vérification par forêt et permutation.
    ranks["rank"] = (ranks.tree_gini.rank(ascending=False, method="average")
                     + ranks.forest_gini.rank(ascending=False, method="average")
                     + 2 * ranks.forest_perm.rank(ascending=False, method="average")) / 4
    ranks["fold"] = number
    if plot:
        fig, ax=plt.subplots(figsize=(18,7))
        plot_tree(tree, max_depth=3, feature_names=list(FEATURES), class_names=["Ordinaire","Incident"],
                  fontsize=8, filled=True, ax=ax)
        fig.tight_layout()
        fig.savefig(OUT/"arbre.png",dpi=100)
        plt.close(fig)
    return ranks.sort_values(["rank","feature"])


def subset(name, ranking):
    return {"all": FEATURES, "historical": HISTORICAL, "top5": ranking[:5], "top10": ranking[:10]}[name]


def comparison():
    t,cpu=perf_counter(),process_time()
    manifest=load(OUT/"datasets.json")["cohorts"]
    d1,d2,d3=(table(name,manifest) for name in ("D1","D2","D3"))
    identity=dict(d1_d3={name:manifest[name]["sha256"] for name in ("D1","D2","D3")},
                  code={str(path.relative_to(ROOT.parent)):digest(path) for path in (
                      Path(__file__), ROOT/"src"/"common.py", ROOT/"src"/"dataset.py",
                      ROOT.parent/"src"/"ueba.py", ROOT.parent/"public_dataset"/"src"/"events.py",
                      ROOT.parent/"public_dataset"/"src"/"study.py")},
                  sklearn=sklearn.__version__)
    if (OUT/"final.json").exists():
        raise FileExistsError("Comparaison gelée après le test final.")
    ARTIFACTS.mkdir(exist_ok=True)
    rows, ranks, fold_info=[],[],[]
    for fold,(i,j) in enumerate(splits(d1),1):
        a,b=d1.iloc[i],d1.iloc[j]
        file=OUT/f"fold_{fold}.json"
        if file.exists():
            checkpoint=load(file)
            if checkpoint["identity"]!=identity:
                raise ValueError(f"Checkpoint incompatible : {file}")
            fold_rows=checkpoint["models"]
            ranks.append(pd.DataFrame(checkpoint["ranks"]))
        else:
            rank=selector(a,fold)
            ranks.append(rank)
            order=rank.feature.tolist()
            fold_rows=[]
            for name,(family,group) in CONFIGS.items():
                columns=subset(group,order)
                model,seconds,n=fit(a,columns,family)
                threshold=-float(model.offset_) if isinstance(model,IsolationForest) else .5
                fold_rows.append(dict(fold=fold,model=name,fitting_s=seconds,fit_rows=n,
                                      threshold=threshold, features=list(columns),
                                      train=measure(a.label,scores(model,a,columns),threshold),
                                      valid=measure(b.label,scores(model,b,columns),threshold)))
            save(file,dict(identity=identity,models=fold_rows,ranks=rank.to_dict("records")))
        rows.extend(fold_rows)
        fold_info.append(dict(fold=fold,train_rows=len(a),valid_rows=len(b),train_sites=a.site.nunique(),
                              valid_sites=b.site.nunique(), valid_positives=int(b.label.sum()),
                              sites=sorted(b.site.unique().tolist())))
        print(f"Fold {fold} terminé",flush=True)
    pd.DataFrame(fold_info).to_csv(OUT/"folds.csv",index=False)
    flat=pd.DataFrame([dict(fold=row["fold"],model=row["model"],split=part,fit_seconds=row["fitting_s"],**row[part])
                       for row in rows for part in ("train","valid")])
    flat.to_csv(OUT/"cv_folds.csv",index=False)
    flat.drop(columns="fold").groupby(["model","split"]).agg(["mean","std"]).to_csv(OUT/"cv_summary.csv")
    full=selector(d1,0,plot=True)
    full.to_csv(OUT/"feature_importance_d1.csv",index=False)
    all_ranks=pd.concat(ranks)
    all_ranks.to_csv(OUT/"feature_importance_folds.csv",index=False)
    stable=all_ranks.groupby("feature").agg(rank_mean=("rank","mean"),rank_std=("rank","std"),
                                           top10_count=("rank", lambda values: (values <= 10).sum()))
    stable=stable.reset_index().sort_values(["rank_mean","feature"])
    stable.to_csv(OUT/"ranking.csv",index=False)
    ranking=stable.feature.tolist()
    corr=d1[list(FEATURES)].corr(method="spearman")
    corr.to_csv(OUT/"correlations.csv")
    cmap=plt.get_cmap("coolwarm").copy()
    cmap.set_bad("lightgrey")
    fig,ax=plt.subplots(figsize=(11,9))
    image=ax.imshow(corr,vmin=-1,vmax=1,cmap=cmap)
    ax.set_xticks(range(len(FEATURES)), FEATURES,rotation=90)
    ax.set_yticks(range(len(FEATURES)), FEATURES)
    fig.colorbar(image,ax=ax)
    fig.tight_layout()
    fig.savefig(OUT/"correlations.png")
    plt.close(fig)
    d1[list(FEATURES)].describe().to_csv(OUT/"descriptive_d1.csv")
    lookup={}
    for name,(family,group) in CONFIGS.items():
        columns=subset(group,ranking)
        model,seconds,n=fit(d1,columns,family)
        s2=scores(model,d2,columns)
        threshold=cutoff(d2.label,s2,.05)
        s3=scores(model,d3,columns)
        file=ARTIFACTS/f"{name}.joblib"
        joblib.dump(model,file)
        lookup[name]=dict(family=family,features=list(columns),threshold=threshold,fit_rows=n,
                          fitting_s=seconds,params=model.get_params(deep=False) if family!="logistic"
                          else {"scaler":"StandardScaler","logistic":model[-1].get_params()},
                          D2=measure(d2.label,s2,threshold),D3=measure(d3.label,s3,threshold),
                          artifact_sha256=digest(file))
        save(OUT/"candidates.json",lookup)
    qualified=[name for name,row in lookup.items() if row["D3"]["fpr"]<=.05]
    if qualified:
        chosen=max(qualified,key=lambda name:(lookup[name]["D3"]["recall"],lookup[name]["D3"]["f2"] or 0,
                                              lookup[name]["D3"]["precision"] or 0))
    else:
        chosen=min(lookup,key=lambda name:(lookup[name]["D3"]["fpr"],-lookup[name]["D3"]["recall"]))
    save(OUT/"frozen.json",dict(name=chosen,**lookup[chosen],identity=identity,
                                contract=VERSION+"+ip-global-v1",fit_budget=LIMIT_FITS,
                                D4={k:manifest[k]["sha256"] for k in ("D4a","D4b")}))
    save(OUT/"comparison_resources.json",dict(seconds=perf_counter()-t,cpu_s=process_time()-cpu,
                                               peak_rss_mib=check_memory(),budget_mib=BUDGET))


def restore():
    chosen=load(OUT/"frozen.json")
    path=ARTIFACTS/f"{chosen['name']}.joblib"
    if chosen["identity"]["sklearn"]!=sklearn.__version__ or digest(path)!=chosen["artifact_sha256"]:
        raise ValueError("Artefact ou version Scikit-learn incompatible.")
    if any(digest(ROOT.parent / path)!=checksum for path,checksum in chosen["identity"]["code"].items()):
        raise ValueError("Le code a changé depuis le gel.")
    model=joblib.load(path)
    if model.n_features_in_!=len(chosen["features"]):
        raise ValueError("Contrat de colonnes incompatible.")
    return chosen,model


def evaluate(frame, model, columns, threshold):
    t=perf_counter()
    values=scores(model,frame,columns)
    inference=perf_counter()-t
    metrics=measure(frame.label,values,threshold)
    scenarios=[]
    for key, group in frame.groupby("scenario"):
        idx=group.index.to_numpy()
        flags=values[idx]>threshold
        scenarios.append(dict(scenario=key,label=int(group.label.iloc[0]),rows=len(idx),
                              alerts=int(flags.sum()),alert_rate=float(flags.mean())))
    return dict(metrics=metrics,scenarios=scenarios,inference_s=inference),values


def final():
    if (OUT/"final.json").exists():
        raise FileExistsError("Les tests D4 sont déjà scellés.")
    manifest=load(OUT/"datasets.json")["cohorts"]
    frozen,model=restore()
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    output={}
    for name in ("D4a","D4b"):
        if frozen["D4"][name]!=manifest[name]["sha256"]:
            raise ValueError("Le test final a changé.")
        panel=table(name,manifest)
        result,score=evaluate(panel,model,frozen["features"],frozen["threshold"])
        output[name]=result
        fpr,tpr,_=roc_curve(panel.label,score)
        precision,recall,_=precision_recall_curve(panel.label,score)
        axes[0].plot(fpr,tpr,label=name)
        axes[1].plot(recall,precision,label=name)
        axes[1].axhline(panel.label.mean(),linestyle=":",alpha=.4)
    for ax,x,y in zip(axes,("Faux positifs","Rappel"),("Rappel","Précision"),strict=True):
        ax.set(xlabel=x,ylabel=y,xlim=(0,1),ylim=(0,1.02))
        ax.legend()
    fig.tight_layout()
    fig.savefig(OUT/"roc_pr.png")
    plt.close(fig)
    save(OUT/"final.json",dict(model=frozen["name"],threshold=frozen["threshold"],panels=output,
                                peak_rss_mib=check_memory()))


def retrain():
    manifest=load(OUT/"datasets.json")["cohorts"]
    frozen,v1=restore()
    if not (OUT/"final.json").exists():
        raise ValueError("Le test final doit précéder le réentraînement.")
    frame,d5b,d5c,d3=(table(name,manifest) for name in ("D5a","D5b","D5c","D3"))
    v2,seconds,n=fit(frame,frozen["features"],frozen["family"])
    threshold=cutoff(d5b.label,scores(v2,d5b,frozen["features"]),.05)
    rows={}
    for panel,data in (("D3",d3),("D5c",d5c)):
        rows[panel]={key:evaluate(data,model,frozen["features"],tau)[0] for key,model,tau in
                     (("V1",v1,frozen["threshold"]),("V2",v2,threshold))}
    m1,m2=(rows["D5c"][version]["metrics"] for version in ("V1","V2"))
    h1,h2=(rows["D3"][version]["metrics"] for version in ("V1","V2"))
    accept=m2["fpr"]<=.05 and m2["recall"]>m1["recall"] and h2["fpr"]<=.05 and h2["recall"]>=h1["recall"]
    save(OUT/"retraining.json",dict(model=frozen["name"],panels=rows,threshold_v1=frozen["threshold"],
                                    threshold_v2=threshold,fit_seconds=seconds,fit_rows=n,
                                    decision="acceptation simulée" if accept else "rejet simulé",
                                    peak_rss_mib=check_memory(),
                                    source_sha256={key:manifest[key]["sha256"] for key in ("D5a","D5b","D5c","D3")}))
