"""Contrôle de livraison documentaire, sans exécuter tests applicatifs, Docker ou entraînement."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import ast,json,re,subprocess
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/release';errors=[];counts={}
def require(condition,message):
 if not condition:errors.append(message)
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
base='7f507de'
changed=set(git('diff','--name-only',base).decode().splitlines())
changed.update(filter(None,git('ls-files','--others','--exclude-standard','-z').decode().split('\0')))
allowed=lambda n:n in ['.gitignore','README.md','docs/EDITORIAL_CLEANUP_REPORT.md','docs/README.md','docs/APPLICATION_STATUS.md','docs/FINAL_PROJECT_REPORT.md','docs/RELEASE_CHECKLIST.md','docs/RELEASE_NOTES.md','docs/PULL_REQUEST_FINAL.md'] or n.startswith(('docs/release/','tools/release/'))
require(all(allowed(n) for n in changed),'Changement hors périmètre documentaire/hygiène')
require(not git('diff','--name-only','50ad8e1','--','frontend','backend','infra','compose.yaml').decode().strip(),'Sources applicatives modifiées depuis recette')
counts['changed_paths_in_scope']=len(changed)
# Gitignore : protections sans masquer les livrables utiles.
ignored=['.env','frontend/.env.local','backup/app.dump','backups/iam.sql','recovery/compose.env','private.dump','private.pgdump','config.tgz','images.tar.gz','raw.zip','model.pkl','model.joblib','raw.csv.gz','experiments/ml/essai/data/raw.csv','experiments/ml/essai/artifacts/v1.json','frontend/test-results/trace.zip']
kept=['.env.example','frontend/.env.example','docs/GUIDE_UTILISATEUR.pdf','docs/demonstration/fixtures/DEMO-S1-auth10m.csv','backend/migrations/versions/0009_security_views.py','docs/design/rendered/classes_domaine.svg']
for path,expect in [(p,True) for p in ignored]+[(p,False) for p in kept]:
 found=subprocess.run(['git','check-ignore','--no-index','-q',path],cwd=ROOT).returncode==0
 require(found==expect,'Règle ignore incorrecte pour '+path)
counts['ignore_probes']=len(ignored)+len(kept)
# Cohérence des synthèses sans rejouer les mesures antérieures.
f=json.loads((OUT/'functional_status.json').read_text());r=f['requirements']
require([x['id'] for x in r]==[f'EF-{i:02d}' for i in range(1,54)],'53 EF attendues')
require(dict(Counter(x['status'] for x in r))==f['counts'],'Comptes statuts EF')
require(f['counts']=={'Satisfaite dans le périmètre recetté':46,'Partiellement satisfaite':6,'Écart accepté (SDD)':1},'Statuts modifiés sans preuve')
other=json.loads((OUT/'nonfunctional_status.json').read_text())
for prefix,n in [('ENF',18),('EI',16),('EA',5)]:require(len([x for x in other if x['id'].startswith(prefix+'-')])==n,'Nombre '+prefix)
counts['requirements']={'EF':53,'ENF':18,'EI':16,'EA':5}
for item in json.loads((OUT/'inventory.json').read_text()):require((ROOT/item['path']).exists(),'Livrable absent '+item['path'])
counts['inventory_groups']=len(json.loads((OUT/'inventory.json').read_text()))
# Enchaînement Alembic depuis les sources seulement, sans import applicatif ni DB.
revisions={}
for p in (ROOT/'backend/migrations/versions').glob('*.py'):
 values={}
 for node in ast.parse(p.read_text()).body:
  if isinstance(node,ast.Assign):
   for name in node.targets:
    if isinstance(name,ast.Name) and name.id in ['revision','down_revision']:values[name.id]=ast.literal_eval(node.value)
  elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) and node.target.id in ['revision','down_revision']:values[node.target.id]=ast.literal_eval(node.value)
 if 'revision' in values:revisions[values['revision']]=values.get('down_revision')
heads=set(revisions)-set(revisions.values());require(heads=={'0009_security_views'} and len(revisions)==9,'Chaîne Alembic attendue')
counts['migrations']=dict(count=len(revisions),heads=sorted(heads))
# Liens : fichiers actuels sans manque; archives intentionnellement inchangées.
links=json.loads((OUT/'link_audit.json').read_text())
require(not [x for x in links['missing']+links['bad_anchors'] if x['category']!='scientific_archive'],'Lien/ancres actuels invalides')
counts['links']=dict(local=links['local_links'],missing_archives=len(links['missing']),bad_anchors=len(links['bad_anchors']))
# Confidentialité des nouveaux fichiers, y compris copie historique, sans afficher les secrets.
known=[]
env=Path('/home/monol/Projets/PHS-DIA/.env')
if env.exists():
 for line in env.read_text().splitlines():
  if '=' not in line or line.lstrip().startswith('#'):continue
  k,v=line.split('=',1);v=v.strip().strip('\"\'')
  if re.search(r'PASSWORD|SECRET|TOKEN|PRIVATE',k,re.I) and len(v)>=8:known.append(v)
checked=0;shell=0
for name in changed:
 p=ROOT/name
 if not p.is_file():continue
 require(p.stat().st_size<1_048_576,'Fichier volumineux nouveau '+name)
 require(not re.search(r'\.(dump|pkl|joblib|pem|key|zip|tgz|tar|pgdump)$',name),'Artefact sensible ou modèle nouveau '+name)
 if p.suffix.lower() in ['.md','.py','.json','.txt','.csv'] or p.name=='.gitignore':
  text=p.read_text();checked+=1
  require(not any(v in text for v in known),'Valeur secrète connue dans '+name)
  require(not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]{32,}?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',text),'Clé privée dans '+name)
  require(not re.search(r'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}|gh[pousr]_[A-Za-z0-9]{30,}',text),'Jeton dans '+name)
  if p.suffix=='.md' and name!='docs/APPLICATION_STATUS.md':
   for code in re.findall(r'```(?:bash|sh)\n(.*?)```',text,re.S):
    shell+=1;q=subprocess.run(['bash','-n'],input=code,text=True,capture_output=True)
    require(q.returncode==0,'Syntaxe commande documentaire '+name)
 if p.suffix=='.py':ast.parse(p.read_text())
counts['new_text_files_checked']=checked;counts['local_secret_values']=len(known);counts['shell_blocks_syntax_checked']=shell
history=json.loads((OUT/'repository_audit.json').read_text())
require(not history['findings'] and not history['commit_message_scan']['findings'],'Secret historique à traiter sans affichage')
require(all(x.get('triage','').startswith('Faux positif') for x in history['literal_candidates']),'Candidat historique non qualifié')
require(not history['sensitive_paths'] and not history['large_blobs'] and not history['tracked_temporary_paths'],'Fichier historique à examiner')
counts['history_proof_reused']=history['counts']
# Preuve initiale exacte; originaux non suivis et références scientifiques préservés.
a=json.loads((OUT/'initial_audit_provenance.json').read_text());require(sha256((ROOT/a['target']).read_bytes()).hexdigest()==a['sha256'],'Audit initial différent de sa preuve')
require((ROOT/a['target']).read_bytes()==Path(a['source']).read_bytes(),'Source audit initial modifiée')
baseline=Path('/tmp/lot8e-preservation.json')
if baseline.exists():
 saved=json.loads(baseline.read_text());E=Path('/home/monol/Projets/PHS-DIA')
 status=subprocess.check_output(['git','status','--porcelain=v1','-z','-uall'],cwd=E)
 require(status.hex()==saved['status'],'État expérimental modifié')
 for n,h in saved['untracked'].items():require(sha256((E/n).read_bytes()).hexdigest()==h,'Non-suivi expérimental modifié '+n)
 refs=git('for-each-ref','--format=%(refname) %(objectname)','refs/heads/experiment/').decode()
 require(refs==saved['refs'],'Référence scientifique modifiée')
 counts['preserved_experimental_untracked']=len(saved['untracked']);counts['preserved_experimental_refs']=len(refs.splitlines())
else:counts['preservation_baseline']='Absente : ne pas revendiquer un contrôle différentiel nouveau.'
# Comparaison connue de main : pas de merge, simulation ou modification d’historique.
require(git('merge-base','main','HEAD').decode().strip()==git('rev-parse','main').decode().strip(),'Main n’est plus ancêtre : réexaminer les conflits')
require(not git('rev-list','--merges','main..HEAD').decode().strip(),'Merge non attendu')
result=dict(reference_audited=base,checks=counts,errors=errors,not_executed=['tests applicatifs','Docker/application permanente','entraînement ML','push/merge/rebase/fetch','nouveaux scans de vulnérabilités'])
(OUT/'validation_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(bool(errors))
