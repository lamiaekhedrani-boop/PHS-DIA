"""Tableaux éditoriaux issus exclusivement de résultats sauvegardés; aucun import expérimental."""
import csv,json,statistics
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[2]/'docs/ml_scientific'
P={'S1':'experiments/ml/reports/results','S2':'experiments/ml/performance/results','S3':'experiments/ml/public_dataset/reports/results/full','S4':'experiments/ml/supervised_boosting/results','S5':'experiments/ml/corrected_dataset/results','S6':'experiments/ml/behavioral_features/results'}
def load(s,n):return json.loads((R/'evidence'/s/P[s]/n).read_text())
def rows(s,n):return list(csv.DictReader((R/'evidence'/s/P[s]/n).open()))
def link(s,n):return f'evidence/{s}/{P[s]}/{n}'
def mdtable(headers,values):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(x).replace('|',' / ').replace('\n',' ') for x in v)+' |\n' for v in values)
def pct(v):return 'ND' if v in (None,'') else f'{100*float(v):.2f} %'
def date(v):
 if not v:return 'non enregistré'
 return datetime.fromtimestamp(v/1000,timezone.utc).isoformat() if isinstance(v,(int,float)) else v
selected=[]
def add(s,panel,model,m,source,pointer):selected.append(dict(study=s,panel=panel,model=model,source=source,pointer=pointer,**m))
for s in ['S1','S2']:
 for row in rows(s,'comparison.csv' if s=='S1' else 'metrics.csv'):
  if (s=='S1' and row['panel'] in ['benchmark','final'] and row['model'] in ['M1','M2','M3']) or (s=='S2' and row['panel'].startswith('final') and row['model'] in ['M1','M6']):
   add(s,row['panel'],row['model'],{k:float(v) if v else None for k,v in row.items() if k not in ['model','panel']},link(s,'comparison.csv' if s=='S1' else 'metrics.csv'),'panel/model')
f=load('S3','final.json');add('S3','D4',f['model'],f['metrics'],link('S3','final.json'),'$/metrics')
for panel,x in load('S4','final.json')['panels'].items():add('S4',panel,'M4_GB_top10',x['metrics'],link('S4','final.json'),'$/panels/'+panel+'/metrics')
for k,v in load('S5','comparison.json').items():
 if k.endswith('V1'):
  for panel,x in v['panels'].items():
   if panel in ['D3','D4a','D4b']:add('S5',panel,k,x['all'],link('S5','comparison.json'),'$/'+k+'/panels/'+panel+'/all')
for k,v in load('S6','comparison.json').items():
 for panel in ['D3','D4a','D4b']:
  if panel in v:add('S6',panel,k,v[panel]['all'],link('S6','comparison.json'),'$/'+k+'/'+panel+'/all')
fields=sorted(set().union(*(x.keys() for x in selected)))
with (R/'tables/selected_results.csv').open('w') as f:w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader();w.writerows(selected)
# Matrices, sans mélanger leurs populations dans un classement.
text='# Tableaux des résultats enregistrés\n\nUnités : pourcentages. Chaque bloc constitue une expérience différente; aucun classement entre blocs. CM = (TN, FP, FN, TP). Les modèles homonymes M1/M6 ne désignent pas des recettes universelles.\n\n'
for s in P:
 subset=[x for x in selected if x['study']==s]
 text+=f'## {s}\n\n'+mdtable(['Panel','Modèle','Rappel','Précision','F1','FPR','AP','ROC-AUC','CM'],[[x['panel'],x['model'],*[pct(x.get(k)) for k in ['recall','precision','f1','fpr']],pct(x.get('ap',x.get('average_precision'))),pct(x.get('roc_auc')),', '.join(str(int(float(x[k]))) for k in ['tn','fp','fn','tp'])] for x in subset])+'\n'
text+='## Provenance\n\nLe CSV [selected_results](tables/selected_results.csv) conserve le chemin de chaque source et le pointeur JSON ou couple panel/modèle. Les 1 532 enregistrements contrôlés dans [verified_metrics](tables/verified_metrics.csv) comportent des répétitions entre fichiers; ils ne représentent pas autant d’essais indépendants.\n'
(R/'RESULTS_TABLES.md').write_text(text)
# CV : valeurs individuelles + agrégats recalculés, sans exécuter les modèles.
cv=rows('S4','cv_folds.csv');out=[]
for model in sorted({r['model'] for r in cv}):
 for split in ['train','valid']:
  rr=[r for r in cv if r['model']==model and r['split']==split];d=dict(model=model,split=split,folds=len(rr))
  for metric in ['accuracy','precision','recall','f1','ap','roc_auc','fit_seconds']:
   vals=[float(r[metric]) for r in rr if r[metric]]
   d[metric+'_mean']=statistics.mean(vals) if vals else None;d[metric+'_std']=statistics.stdev(vals) if len(vals)>1 else None
  out.append(d)
with (R/'tables/cv_recomputed.csv').open('w') as f:w=csv.DictWriter(f,list(out[0]),lineterminator="\n");w.writeheader();w.writerows(out)
(R/'CROSS_VALIDATION.md').write_text('# Validation croisée S4\n\nCinq folds StratifiedGroupKFold, groupes sites, sélection des caractéristiques dans chaque fitting. Les écarts-types ci-dessous sont des écarts-types échantillonnaux (ddof=1), pas des intervalles de confiance. Les métriques de classe utilisent le seuil de CV, distinct du seuil calibré ensuite sur D2.\n\n'+mdtable(['Modèle','Partition','Folds','Accuracy','Précision','Rappel','F1','AP','ROC-AUC','Fit moyen s'],[[d['model'],d['split'],d['folds'],*[pct(d[k+'_mean'])+' ± '+pct(d[k+'_std']) for k in ['accuracy','precision','recall','f1','ap','roc_auc']],f"{d['fit_seconds_mean']:.3f}"] for d in out])+'\nScores individuels et temps : [cv_folds.csv]('+link('S4','cv_folds.csv')+'). Agrégats recalculés : [CSV](tables/cv_recomputed.csv). Les modèles sélectionnés utilisent ensuite D2, puis D3; D4 n’intervient pas dans la sélection.\n')
# Fiches quantitatives des panels (les champs non enregistrés restent ND).
datasets=[]
for s in P:
 file='data.json' if s=='S3' else ('summary.json' if s in ['S1','S2'] else 'datasets.json');d=load(s,file)
 panels=d['cohorts' if s=='S4' else ('partitions' if s=='S3' else 'panels')]
 if isinstance(panels,list):panels={str(i):v for i,v in enumerate(panels)}
 for name,v in panels.items():
  if not isinstance(v,dict):continue
  spec=v.get('spec',v.get('settings',[]));n=v.get('rows');pos=v.get('positives',v.get('anomalies',v.get('anomaly',v.get('attack'))))
  # RBA utilise le champ attack_ip.
  if s=='S3':pos=v.get('attack_ip',pos)
  datasets.append(dict(study=s,panel=name,raw_rows=v.get('raw_events',v.get('raw_rows','ND')),eligible=v.get('eligible_rows',n),rows=n,positives=pos,normal=n-pos if isinstance(n,int) and isinstance(pos,int) else None,prevalence=pos/n if isinstance(n,int) and isinstance(pos,int) else None,users=v.get('users',v.get('subjects',v.get('raw_users','ND'))),sites=v.get('sites','ND'),seed=spec[0] if spec else 'voir configuration',start=date(v.get('start',v.get('time_start'))),end=date(v.get('end',v.get('time_end',v.get('end_exclusive')))),sha256=v.get('sha256',v.get('feature_file_sha256',v.get('raw_sha256','ND'))),source=link(s,file),scenarios=v.get('scenarios',v.get('scenario_rows',{}))))
(R/'tables/dataset_panels.json').write_text(json.dumps(datasets,ensure_ascii=False,indent=2)+'\n')
# Page de preuves : une ligne par fichier, hashes dans le manifeste machine.
m=json.loads((R/'evidence_manifest.json').read_text())
text='# Index des preuves et références Git\n\nLes instantanés ont été collectés à l’identique. Les titres/liens de certains Markdown ont ensuite été révisés sans changer leurs résultats; les empreintes avant/après figurent dans le [registre éditorial](editorial_provenance.json). Le manifeste initial et les originaux du commit `fefd429` sont conservés. Aucun dataset brut, modèle entraîné, cache ou secret de configuration n’est transféré. Les deux dernières études étaient non committées : leur rattachement à 1efe6a4 est une base technique, et non un commit validant leurs résultats. Les fichiers du worktree expérimental restent intacts.\n\n'
for s in [*P,'APP_INITIAL','APP_DELIVERED']:
 entries=[e for e in m if e['study']==s];text+=f'## {s}\n\n'+mdtable(['Fichier original → copie','Origine','Référence','Octets'],[[f"[{e['source']}]({e['snapshot']})",e['origin'],e['commit'][:12],e['bytes']] for e in entries])+'\n'
text+='## Interprétation de la reproductibilité\n\nLes tableaux et figures de synthèse sont reproductibles à partir de ces preuves, sans entraînement. Les résultats expérimentaux sont consultables et leurs matrices recalculables; cela ne constitue pas une reproduction des entraînements. Les notebooks archivés ne sont pas réexécutés. Certains rapports historiques pointent vers des données ou artefacts supprimés/ignorés : ces liens ne prouvent pas leur disponibilité. Les empreintes permettent de contrôler un exemplaire retrouvé, pas de recréer un fichier absent. Les valeurs AP/AUC ne sont pas recalculables à partir d’une matrice seule.\n\n[Manifeste SHA-256 complet](evidence_manifest.json) · [Contrôles numériques](tables/metric_checks.json). Les SVG/PNG originaux sont conservés avec leur contexte; les nouveaux graphiques lisent uniquement les résultats sauvegardés.\n'
(R/'EVIDENCE_INDEX.md').write_text(text)
print('Selected',len(selected),'datasets',len(datasets),'CV aggregates',len(out))
