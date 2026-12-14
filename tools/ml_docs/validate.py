"""Validation documentaire et descriptive. Aucun import ML, ni accès à Docker/DB."""
from pathlib import Path
import ast,csv,hashlib,json,math,re,statistics,subprocess
from urllib.parse import unquote
R=Path(__file__).resolve().parents[2];D=R/'docs/ml_scientific';errors=[];counts={}
def require(ok,msg):
 if not ok:errors.append(msg)
m=json.loads((D/'evidence_manifest.json').read_text())
editorial_path=D/'editorial_provenance.json'
editorial=json.loads(editorial_path.read_text()) if editorial_path.exists() else {'revisions':[]}
revisions={e['snapshot']:e for e in editorial['revisions']}
for e in m:
 p=D/e['snapshot'];b=p.read_bytes();revision=revisions.get(e['snapshot'])
 if revision:
  require(p.suffix=='.md','editorial changes outside Markdown '+e['snapshot'])
  require(hashlib.sha256(b).hexdigest()==revision['editorial_sha256'],'editorial hash '+e['snapshot'])
  require(len(b)==revision['editorial_bytes'],'editorial bytes '+e['snapshot'])
  require(revision['original_sha256']==e['sha256'],'original hash declaration '+e['snapshot'])
  b=subprocess.check_output(['git','show',revision['original_repository_revision']+':'+str(p.relative_to(R))],cwd=R)
 require(hashlib.sha256(b).hexdigest()==e['sha256'],'snapshot hash '+e['snapshot']);require(len(b)==e['bytes'],'snapshot bytes '+e['snapshot'])
 if e['origin']=='git':original=subprocess.check_output(['git','show',e['commit']+':'+e['source']],cwd=R)
 else:original=(Path('/home/monol/Projets/PHS-DIA')/e['source']).read_bytes()
 require(original==b,'original mismatch '+e['snapshot'])
 require(not any(x in Path(e['snapshot']).parts for x in ['data','artifacts']),'unexpected dataset/model '+e['snapshot'])
counts['snapshots']=len(m)
# CV : comparaison à l’agrégation d’origine à deux en-têtes.
cv=list(csv.DictReader((D/'tables/cv_recomputed.csv').open()));cvmap={(x['model'],x['split']):x for x in cv}
p=D/'evidence/S4/experiments/ml/supervised_boosting/results/cv_summary.csv';original=list(csv.reader(p.open()));checked=0
for row in original[3:]:
 target=cvmap[(row[0],row[1])]
 for i in range(2,len(row)):
  key=original[0][i]+'_'+original[1][i]
  if key in target and row[i] and target[key]:require(abs(float(row[i])-float(target[key]))<1e-10,'CV '+str((row[:2],key)));checked+=1
 require(int(target['folds'])==5,'CV folds '+str(row[:2]))
counts['cv_summary_cells']=checked
# Cohortes : dimensions/répartition décrites et prévalences recalculées depuis manifestes.
for p in json.loads((D/'tables/dataset_panels.json').read_text()):
 n,pos=p['rows'],p['positives']
 if isinstance(n,int) and isinstance(pos,int):require(0<=pos<=n,'classes '+str(p));require(n==p['normal']+pos,'classes sum '+str(p));require(abs(pos/n-p['prevalence'])<1e-14,'prevalence')
counts['panels']=len(json.loads((D/'tables/dataset_panels.json').read_text()))
for f in ['selected_results.csv','verified_metrics.csv']:
 for row in csv.DictReader((D/'tables'/f).open()):
  for k in ['tn','fp','fn','tp']:
   x=float(row[k]);require(x>=0 and x.is_integer(),f+' negative/nonintegral count')
  for k in ['accuracy','precision','recall','f1','f2','fpr','fnr','ap','average_precision','roc_auc','balanced_accuracy']:
   if row.get(k):require(0<=float(row[k])<=1,f+' metric range '+k)
  tn,fp,fn,tp=[float(row[k]) for k in ['tn','fp','fn','tp']]
  if row.get('balanced_accuracy') and tn+fp and tp+fn:
   expected=(tp/(tp+fn)+tn/(tn+fp))/2
   tolerance=max(1e-8,2/min(tn+fp,tp+fn)) if row.get('study')=='S3' else 1e-8
   require(abs(float(row['balanced_accuracy'])-expected)<=tolerance,'balanced accuracy '+row['source'])
mc=json.loads((D/'tables/metric_checks.json').read_text());require(not mc['discrepancies'],'metric discrepancies');counts['metric_records']=mc['metric_records']
# Liens des documents produits (révisions des archives tracées séparément).
files=list(D.glob('*.md'))+[R/'docs/ML_DOCUMENTATION_VALIDATION.md',R/'docs/EDITORIAL_CLEANUP_REPORT.md',R/'docs/README.md']
missing=[];links=0
for p in files:
 if not p.exists():continue
 for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text()):
  if target.startswith(('http:','https:','mailto:','#')):continue
  target=unquote(target.split('#')[0].split(' "')[0]);target=target.strip('<>');q=p.parent/target;links+=1
  if not q.exists():missing.append({'file':str(p.relative_to(R)),'target':target})
require(not missing,'missing authored links: '+str(missing));counts['local_links']=links
# Pas de JWT complet / clé privée; comparaison à des valeurs secrètes locales sans affichage.
secrets=[]
env=Path('/home/monol/Projets/PHS-DIA/.env')
if env.exists():
 for line in env.read_text().splitlines():
  if '=' not in line or line.lstrip().startswith('#'):continue
  k,v=line.split('=',1);v=v.strip().strip('\"\'')
  if re.search(r'PASSWORD|SECRET|TOKEN|PRIVATE',k,re.I) and len(v)>=8:secrets.append(v)
scan=[p for p in D.rglob('*') if p.is_file() and p.suffix in ['.md','.json','.csv','.py','.ipynb','.txt','.html','.mjs']]+list((R/'tools/ml_docs').glob('*.py'))
for p in scan:
 s=p.read_text()
 require(not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',s),'private key '+str(p.relative_to(R)))
 require(not re.search(r'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}',s),'JWT '+str(p.relative_to(R)))
 require(not any(v in s for v in secrets),'local secret match '+str(p.relative_to(R)))
counts['secret_checked_files']=len(scan);counts['local_secret_values']=len(secrets)
for p in (R/'tools/ml_docs').glob('*.py'):ast.parse(p.read_text())
# Préservation des non-suivis du worktree expérimental, si baseline initiale disponible.
baseline=Path('/tmp/lot8c-original-untracked.json')
if baseline.exists():
 old=json.loads(baseline.read_text());exp=Path('/home/monol/Projets/PHS-DIA');current=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=exp,text=True).splitlines();require(set(current)==set(old),'untracked file list changed')
 for n,h in old.items():require((exp/n).is_file() and hashlib.sha256((exp/n).read_bytes()).hexdigest()==h,'untracked changed '+n)
 counts['preserved_untracked_files']=len(old)
else:counts['preserved_untracked_files']='baseline absente : contrôle différentiel non rejoué'
result=dict(checks=counts,errors=errors,missing_links=missing,limitations=['Pas de recalcul AP/AUC sans scores','Pas de réexécution des notebooks/entraînements','Pas de nouvelle recette applicative ou Docker','Originaux des archives préservés; révisions éditoriales Markdown tracées séparément'])
(D/'tables/documentation_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(bool(errors))
