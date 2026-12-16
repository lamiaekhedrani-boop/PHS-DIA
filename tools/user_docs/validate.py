"""Validation locale du Lot8D : documents, provenance CSV et sources d'interface. Aucun entraînement/API/Docker."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import ast,csv,json,re,subprocess
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs'
OUTPUT=DOCS/'demonstration'
files=[DOCS/n for n in ['GUIDE_UTILISATEUR.md','GUIDE_DEMONSTRATION.md','GUIDE_ACTIVATION_ML.md',
                       'DECISIONS_A_VALIDER.md','USER_DOCUMENTATION_VALIDATION.md','README.md']]
files += [ROOT/'docs/EDITORIAL_CLEANUP_REPORT.md',OUTPUT/'README.md']
errors=[];checks={}
def require(value,message):
 if not value:errors.append(message)
# Liens locaux, ancres explicites existantes et cohérence des tableaux du Markdown.
link_count=0
for p in files:
 require(p.exists(),'Document absent : '+str(p.relative_to(ROOT)))
 if not p.exists():continue
 content=p.read_text()
 for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',content):
  if target.startswith(('http:','https:','mailto:','#')):continue
  target=unquote(target.split('#')[0].split(' "')[0].strip('<>'));link_count+=1
  require((p.parent/target).exists(),'Lien absent '+str(p.relative_to(ROOT))+' -> '+target)
 for block in re.findall(r'```(?:bash|sh)\n(.*?)```',content,re.S):
  result=subprocess.run(['bash','-n'],input=block,text=True,capture_output=True)
  require(result.returncode==0,'Syntaxe bash '+str(p.relative_to(ROOT)))
checks['local_links']=link_count
# Confirmer les sept propositions, en conservant la proposition d'origine textuellement.
original=(DOCS/'design/DECISIONS_ET_ECARTS.md').read_text();decision=(DOCS/'DECISIONS_A_VALIDER.md').read_text()
proposals={row.split('|')[1].strip():row.split('|')[2].strip() for row in original.splitlines() if row.startswith('| P-')}
require(len(proposals)==7,'Sept propositions sources attendues')
heads=re.findall(r'^## (P-\d{2}) ',decision,re.M)
require(set(heads)==set(proposals) and len(heads)==7,'Sections des propositions')
for ident,proposal in proposals.items():require(proposal in decision,'Proposition originale différente : '+ident)
checks['proposals']=len(heads)
# Projection du train S1 : vérifier l'égalité complète des valeurs, pas seulement le schéma.
p=OUTPUT/'fixtures/DEMO-S1-auth10m.provenance.json';meta=json.loads(p.read_text())
source=Path(meta['source']);target=ROOT/meta['target'];expected=['failures','attempts','hour','unusual_ip','is_anomaly']
require(sha256(source.read_bytes()).hexdigest()==meta['source_sha256'],'Empreinte source S1')
require(sha256(target.read_bytes()).hexdigest()==meta['target_sha256'],'Empreinte copie CSV')
with source.open(newline='') as f:original_rows=list(csv.DictReader(f))
with target.open(newline='') as f:
 reader=csv.reader(f);header=next(reader);projected=list(reader)
require(header==expected,'En-tête exact CSV')
require(projected==[[row[k] for k in expected] for row in original_rows],'Projection différente des observations existantes')
counts=Counter(row[-1] for row in projected)
require(dict(counts)==meta['class_counts'] and len(projected)==meta['rows'],'Dimensions/classes CSV')
require(target.stat().st_size==meta['target_bytes']<=2_000_000,'Taille CSV')
require(len(projected)<=20000 and min(counts.get('0',0),counts.get('1',0))>=5,'Limites classes/lignes')
require(len({tuple(row[:-1]) for row in projected})>=4,'Vecteurs distincts')
for row in projected:
 f,a,h,ip,label=map(int,row)
 require(0<=f<=a<=100000 and 0<=h<24 and ip in (0,1) and label in (0,1),'Bornes CSV')
saved=json.loads((DOCS/'ml_scientific/evidence/S1/experiments/ml/reports/results/summary.json').read_text())['panels']['train']
require(saved['sha256']==meta['source_sha256'] and saved['rows']==len(projected),'Correspondance manifeste scientifique S1')
checks['csv']={'rows':len(projected),'classes':dict(counts),'bytes':target.stat().st_size,'projection_identical':True}
# Les libellés importants sont présents dans les vrais composants connectés et les guides.
labels={
 'frontend/src/pages/users/UsersPage.tsx':['Créer un compte','Enregistrer le compte','Désactiver','Débloquer','Synchronisation requise'],
 'frontend/src/pages/patients/PatientsPage.tsx':['Créer un dossier','Sans affectation','Réinitialiser'],
 'frontend/src/pages/assignments/AssignmentsPage.tsx':['Enregistrer le remplacement','Retirer','Historique des affectations'],
 'frontend/src/pages/records/MedicalRecordPage.tsx':['Ajouter une entrée','Enregistrer l’entrée','Dossier médical indisponible'],
 'frontend/src/pages/ml/ModelsPage.tsx':['Importer','Réentraîner','Évaluation','Approuver','Rejeter','Confirmer la décision'],
 'frontend/src/pages/security/ConnectedSecurity.tsx':['Appliquer les filtres','Acquitter l’alerte','Actualiser le statut de la collecte','Début inclus (UTC)','Fin exclue (UTC)'],
 'frontend/src/components/layout/WorkspaceShell.tsx':['Mon compte','Préférences','Déconnexion']}
combined='\n'.join(p.read_text() for p in files[:4]);n=0
for path,values in labels.items():
 code=(ROOT/path).read_text()
 for label in values:
  require(label in code and label in combined,'Libellé incorrect/absent : '+label);n+=1
checks['ui_labels']=n
# Captures choisies : originaux versionnés inchangés; leur contexte historique est déclaré.
images=json.loads((OUTPUT/'captures_manifest.json').read_text())
for entry in images:
 p=ROOT/entry['path'];b=p.read_bytes();require(sha256(b).hexdigest()==entry['sha256'],'Capture modifiée '+entry['path'])
 original=subprocess.check_output(['git','show','334f0d7:'+entry['path']],cwd=ROOT)
 require(b==original,'Capture différente de la référence '+entry['path'])
checks['preserved_captures']=len(images)
# Confidentialité : ne jamais afficher les valeurs comparées.
secrets=[];env=Path('/home/monol/Projets/PHS-DIA/.env')
if env.exists():
 for line in env.read_text().splitlines():
  if '=' not in line or line.lstrip().startswith('#'):continue
  k,v=line.split('=',1);v=v.strip().strip('\"\'')
  if re.search(r'PASSWORD|SECRET|TOKEN|PRIVATE',k,re.I) and len(v)>=8:secrets.append(v)
scan=[p for p in files if p.exists()]+list((ROOT/'tools/user_docs').glob('*'))+list(OUTPUT.rglob('*.json'))+[target]
for p in scan:
 if not p.is_file():continue
 text=p.read_text()
 require(not any(v in text for v in secrets),'Secret local dans '+str(p.relative_to(ROOT)))
 require(not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',text),'Clé privée '+str(p.relative_to(ROOT)))
 require(not re.search(r'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}',text),'JWT '+str(p.relative_to(ROOT)))
pdf_text=Path('/tmp/phs-user-docs-html/GUIDE_UTILISATEUR.txt')
if pdf_text.exists():
 text=pdf_text.read_text();require(not any(v in text for v in secrets),'Secret dans texte PDF');require('\ufffd' not in text,'Caractère de remplacement PDF')
 checks['pdf_text_available']=True
checks['local_secret_values_compared']=len(secrets)
for p in (ROOT/'tools/user_docs').glob('*.py'):ast.parse(p.read_text())
checks['python_ast']='valide'
# Les seules différences doivent être documentaires, y compris après indexation.
changed=set()
for args in [['git','diff','--name-only','334f0d7'],['git','ls-files','--others','--exclude-standard']]:
 changed.update(subprocess.check_output(args,cwd=ROOT,text=True).splitlines())
allowed=lambda p:p in ['docs/EDITORIAL_CLEANUP_REPORT.md','docs/README.md','docs/GUIDE_UTILISATEUR.md','docs/GUIDE_UTILISATEUR.pdf',
 'docs/GUIDE_DEMONSTRATION.md','docs/GUIDE_ACTIVATION_ML.md','docs/DECISIONS_A_VALIDER.md','docs/USER_DOCUMENTATION_VALIDATION.md'] or p.startswith(('docs/demonstration/','tools/user_docs/'))
require(all(allowed(p) for p in changed),'Fichier hors périmètre documentaire modifié')
checks['changed_files_in_scope']=len(changed)
result={'reference':'334f0d7','checks':checks,'errors':errors,'not_executed':['Connexion ou opération sur la pile permanente','Entraînement/activation/inférence ML','Parcours applicatifs du scénario','Tests/lint/build applicatifs (aucun code modifié)']}
(OUTPUT/'validation_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(bool(errors))
