"""Une campagne à groupes figés et calibration temporelle indépendante."""
from time import perf_counter, process_time
from .features import ROOT, GROUPS, C

import json
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, IsolationForest
from sklearn.inspection import permutation_importance
from sklearn.metrics import precision_recall_curve
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
import xgboost
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from public_dataset.src.study import cutoff
from corrected_dataset.src.study import sequence_metrics
from corrected_dataset.src.common import memory
from .prepare import digest

OUT=ROOT/"results"
DATA=ROOT/"data"
BUDGET=.05
CONFIGS={f"{name}_{group}":(name,columns) for group,columns in GROUPS.items()
         for name in ("IF","GB","XGB_neutre","XGB_pondere")}
CONFIGS["IF_reference"]=("IF_ref",(*GROUPS["B"][:24],"users_per_ip_10min"))


def load_panel(name,manifest):
    path=DATA/f"{name}.csv.gz"
    if digest(path)!=manifest[name]["sha256"]:
        raise ValueError(f"Empreinte invalide {name}.")
    return pd.read_csv(path)


def transform(frame, columns):
    return frame.loc[:,list(columns)].to_numpy(dtype="float32")


def weights(y):
    return (len(y)-int(y.sum()))/int(y.sum())


def fit(family,columns,frame,*,blind=False):
    start=perf_counter()
    if family.startswith("IF"):
        model=IsolationForest(n_estimators=60,max_samples=256,contamination=.05,random_state=42,n_jobs=1)
        if family=="IF_ref":
            fitting=pd.concat([frame[frame.label==i].sample(n=min(count,int((frame.label==i).sum())),
                                random_state=42+i) for i,count in ((0,2850),(1,150))])
        else:
            fitting=frame if blind else frame[frame.label==0]
            fitting=fitting.sample(n=min(12_000,len(fitting)),random_state=42)
        model.fit(transform(fitting,columns))
        ratio=None
    else:
        fitting=frame
        y=fitting.label
        ratio=weights(y) if family in ("GB","XGB_pondere") else 1.
        if family=="GB":
            model=GradientBoostingClassifier(n_estimators=100,learning_rate=.1,max_depth=3,
                                              min_samples_leaf=10,random_state=42)
            model.fit(transform(fitting,columns),y,sample_weight=np.where(y==1,ratio,1.))
        else:
            model=XGBClassifier(n_estimators=100,max_depth=3,learning_rate=.05,
                                tree_method="hist",device="cpu",n_jobs=2,random_state=42,
                                scale_pos_weight=ratio)
            model.fit(transform(fitting,columns),y)
    return model,dict(fit_seconds=perf_counter()-start,fit_rows=len(fitting),positive_weight=ratio,
                      peak_rss_mib=memory())


def score(model,columns,frame):
    x=transform(frame,columns)
    return -model.score_samples(x) if isinstance(model,IsolationForest) else model.predict_proba(x)[:,1]


def assess(model,columns,frame,threshold):
    start=perf_counter()
    s=score(model,columns,frame)
    elapsed=perf_counter()-start
    result=sequence_metrics(frame,s,threshold)
    flags=s>threshold
    result["scenarios"]={key:dict(rows=len(group),alerts=int(flags[group.index].sum()),
                                 positives=int(group.label.sum()),alert_rate=float(flags[group.index].mean()))
                         for key,group in frame.groupby("scenario")}
    result["inference_seconds"]=elapsed
    return result,s


def diagnostic(d1,d2):
    cols=list(C)
    model=DecisionTreeClassifier(criterion="gini",max_depth=4,min_samples_leaf=25,
                                 class_weight="balanced",random_state=42)
    model.fit(transform(d1,cols),d1.label)
    p=permutation_importance(model,transform(d2,cols),d2.label,scoring="average_precision",
                             n_repeats=3,n_jobs=1,random_state=42)
    pd.DataFrame(dict(feature=cols,gini=model.feature_importances_,permutation=p.importances_mean,
                      permutation_std=p.importances_std)).sort_values(
                          ["permutation","gini"],ascending=False).to_csv(OUT/"ranking.csv",index=False)
    parts=[]
    for label,frame in d1.groupby("label"):
        summary=frame[cols].describe().T.assign(label=label,distinct=frame[cols].nunique(),
                                               missing=frame[cols].isna().sum())
        parts.append(summary)
    pd.concat(parts).to_csv(OUT/"distributions_d1.csv")
    d1[cols].corr(method="spearman").to_csv(OUT/"correlations_d1.csv")


def save(path,value):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
    tmp.replace(path)


def run():
    started,cpu=perf_counter(),process_time()
    manifest=json.loads((OUT/"datasets.json").read_text())["panels"]
    d1,d2,d3=(load_panel(name,manifest) for name in ("D1","D2","D3"))
    diagnostic(d1,d2)
    pool, rows = {},{}
    for name,(family,columns) in CONFIGS.items():
        model,info=fit(family,columns,d1)
        s=score(model,columns,d2)
        threshold=cutoff(d2.label,s,BUDGET)
        validation,_=assess(model,columns,d2,threshold)
        benchmark,_=assess(model,columns,d3,threshold)
        rows[name]=dict(**info,threshold=threshold,columns=list(columns),D2=validation,D3=benchmark)
        pool[name]=model
        save(OUT/"comparison.json",rows)
        print(name,round(info["fit_seconds"],2),flush=True)
    def rank(name):
        m=rows[name]["D3"]["all"]
        return (m["fpr"]>.05, max(m["fpr"]-.05,0), -m["recall"], -m["ap"])
    winner=min(rows,key=rank)
    best_if=min((x for x in rows if x.startswith("IF_") and x!="IF_reference"),key=rank)
    compare_curves={winner,best_if,*(min((x for x in rows if x.endswith("_"+g)),key=rank) for g in GROUPS)}
    save(OUT/"frozen.json",dict(selected=winner,if_selected=best_if,tests={n:manifest[n]["sha256"] for n in ("D4a","D4b")},
                                 thresholds={n:x["threshold"] for n,x in rows.items()}))
    fig,axes=plt.subplots(1,2,figsize=(12,4),layout="constrained")
    for panel,ax in zip(("D4a","D4b"),axes):
        holdout=load_panel(panel,manifest)
        for name,model in pool.items():
            if name not in compare_curves:
                continue
            columns=CONFIGS[name][1]
            m,s=assess(model,columns,holdout,rows[name]["threshold"])
            rows[name][panel]=m
            p,r,_=precision_recall_curve(holdout.label,s)
            ax.plot(r,p,label=f"{name} (AP {m['all']['ap']:.3f})")
        ax.axhline(holdout.label.mean(),color="grey",linestyle=":")
        ax.set(xlabel="Rappel",ylabel="Précision",title=panel)
        ax.legend(fontsize=7)
    fig.savefig(OUT/"precision_recall.png",dpi=110)
    plt.close(fig)
    save(OUT/"comparison.json",rows)
    d5a,d5b,d5c=(load_panel(name,manifest) for name in ("D5a","D5b","D5c"))
    retrain={}
    for name in dict.fromkeys((winner,best_if)):
        family,columns=CONFIGS[name]
        model,info=fit(family,columns,d5a,blind=family=="IF")
        t=cutoff(d5b.label,score(model,columns,d5b),BUDGET)
        retrain[name]={"V2_fit":info,"V1_threshold":rows[name]["threshold"],"V2_threshold":t}
        for panel,frame in (("D3",d3),("D5c",d5c)):
            retrain[name][panel]={v:assess(m,columns,frame,tau)[0] for v,m,tau in
                                   (("V1",pool[name],rows[name]["threshold"]),("V2",model,t))}
    save(OUT/"retraining.json",retrain)
    save(OUT/"resources.json",dict(seconds=perf_counter()-started,cpu_seconds=process_time()-cpu,
                                  peak_rss_mib=memory(),model_fits=len(rows)+len(retrain),tree_diagnostic_fits=1,
                                  xgboost=xgboost.__version__))


if __name__=="__main__":
    run()
