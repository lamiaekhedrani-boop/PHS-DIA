from hashlib import file_digest
from time import perf_counter
from .features import ROOT, CONFIG, collective, make_raw, make_features

import json
import pandas as pd
from corrected_dataset.src.common import memory


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream,"sha256").hexdigest()


def run():
    start=perf_counter()
    data=ROOT/"data"
    data.mkdir(exist_ok=True)
    previous=ROOT.parent/"corrected_dataset"
    source=json.loads((previous/"results/datasets.json").read_text())["panels"]
    manifest={}
    for name,settings in CONFIG["cohorts"].items():
        spec=list(settings)
        if name.startswith("D4"):
            spec[0]+=13000
            raw=make_raw(name,spec)
            provenance="nouvelle graine"
        else:
            path=previous/"data"/f"{name}_raw.csv.gz"
            provenance=digest(path)
            if provenance!=source[name]["raw_sha256"]:
                raise ValueError(f"Trace source différente : {name}")
            raw=collective(pd.read_csv(path).to_dict("records"),spec[0])
        raw_path=data/f"{name}_raw.csv.gz"
        frame_path=data/f"{name}.csv.gz"
        pd.DataFrame(raw).to_csv(raw_path,index=False,compression={"method":"gzip","mtime":0})
        frame=make_features(raw)
        frame.to_csv(frame_path,index=False,compression={"method":"gzip","mtime":0})
        manifest[name]=dict(seed=spec[0],settings=spec,source=provenance,raw_rows=len(raw),rows=len(frame),
                            positives=int(frame.label.sum()),users=frame.user.nunique(),sites=frame.site.nunique(),
                            start=int(frame.time.min()),end=int(frame.time.max()),
                            scenarios=frame.groupby("scenario").agg(rows=("label","size"),
                                                    incidents=("incident","nunique")).to_dict("index"),
                            raw_sha256=digest(raw_path),sha256=digest(frame_path))
        print(name,len(frame),frame.label.sum(),flush=True)
        del raw,frame
    (ROOT/"results/datasets.json").write_text(json.dumps(dict(panels=manifest,seconds=perf_counter()-start,
                                                   peak_rss_mib=memory()),indent=2)+"\n")


if __name__=="__main__":
    run()
