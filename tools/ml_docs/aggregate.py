"""Contrôles descriptifs des seuls résultats enregistrés. Aucun import ML/dataset."""
import csv,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]/'docs/ml_scientific'
OUT=ROOT/'tables';OUT.mkdir(exist_ok=True)
rows=[];issues=[];undefined=0
def number(v):
 try:return float(v) if v not in ('',None) else None
 except (ValueError,TypeError):return None
def check(d,source,pointer,context):
 global undefined
 if not {'tn','fp','fn','tp'}<=d.keys():return
 vals={k:number(d[k]) for k in ('tn','fp','fn','tp')}
 if any(v is None for v in vals.values()):return
 tn,fp,fn,tp=(vals[k] for k in ('tn','fp','fn','tp'));n=tn+fp+fn+tp
 if n<=0:return
 calc={'accuracy':((tn+tp),n),'precision':(tp,tp+fp),'recall':(tp,tp+fn),'f1':(2*tp,2*tp+fp+fn),'f2':(5*tp,5*tp+4*fn+fp),'fpr':(fp,fp+tn),'fnr':(fn,fn+tp)}
 record={'study':source.split('/')[1],'source':source,'pointer':pointer,**context,**vals,'population_cm':n}
 for key,(num,den) in calc.items():
  recorded=number(d.get(key));expected=num/den if den else None
  record[key]=recorded
  if expected is None:undefined+=1;continue
  # Comptes RBA pondérés arrondis : tolérance liée à deux observations.
  if recorded is not None and abs(recorded-expected)>(max(1e-8,2/den) if '/S3/' in source else 1e-8):
   issues.append(dict(source=source,pointer=pointer,metric=key,recorded=recorded,recomputed=expected))
 for key in ('ap','average_precision','roc_auc','balanced_accuracy'):
  record[key]=number(d.get(key))
 rows.append(record)
def walk(x,source,path='$',context=None):
 context=dict(context or {})
 if isinstance(x,dict):
  for k in ('model','name','panel','split','version'):
   if isinstance(x.get(k),(str,int,float)):context[k]=x[k]
  check(x,source,path,context)
  for k,v in x.items():
   if isinstance(v,(dict,list)):walk(v,source,path+'/'+str(k),context)
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,source,path+'/'+str(i),context)
for p in sorted((ROOT/'evidence').rglob('*')):
 source=str(p.relative_to(ROOT))
 if p.suffix=='.json':walk(json.loads(p.read_text()),source)
 elif p.suffix=='.csv' and p.name!='cv_summary.csv':
  with p.open() as f:
   for i,d in enumerate(csv.DictReader(f),2):check(d,source,'line:'+str(i),{k:d[k] for k in ('model','panel','split','budget') if k in d})
fields=sorted(set().union(*(r.keys() for r in rows)))
with (OUT/'verified_metrics.csv').open('w') as f:
 w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader();w.writerows(rows)
result=dict(metric_records=len(rows),discrepancies=issues,undefined_denominators=undefined,policy='1e-8 outside S3; max(1e-8,2/denominator) in S3 for rounded weighted counts; no AP/AUC recomputation without scores')
(OUT/'metric_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Metric records',len(rows),'discrepancies',len(issues),'undefined',undefined)
if issues:print(json.dumps(issues[:5],indent=2))
