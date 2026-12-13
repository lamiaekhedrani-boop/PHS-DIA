"""Audit Git/documentaire local. Ne modifie ni branches, ni pile, ni historique.
Les résultats n'exposent aucune valeur secrète ni contenu de ligne suspecte.
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from datetime import datetime,timezone
import json,re,subprocess

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/release';OUT.mkdir(exist_ok=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def object_paths(rev):
 result={}
 for line in git('rev-list','--objects',rev).decode().splitlines():
  oid,_,name=line.partition(' ');result.setdefault(oid,name)
 return result
objects=object_paths('--all');release=set(object_paths('HEAD'))
head_rows=[];head_paths=defaultdict(list)
for line in git('ls-tree','-r','--long','HEAD').decode().splitlines():
 meta,path=line.split('\t',1);mode,kind,oid,size=meta.split()
 if kind=='blob':
  head_rows.append(dict(path=path,bytes=int(size),blob=oid));head_paths[oid].append(path)
query='\n'.join(objects)+'\n'
meta=subprocess.check_output(
 ['git','cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)'],input=query.encode(),cwd=ROOT)
blobs=[(oid,int(size)) for oid,kind,size in (row.split() for row in meta.decode().splitlines()) if kind=='blob']
# Secrets locaux connus, jamais affichés.
known=[]
env=Path('/home/monol/Projets/PHS-DIA/.env')
if env.exists():
 for line in env.read_text().splitlines():
  if '=' not in line or line.lstrip().startswith('#'):continue
  key,value=line.split('=',1);value=value.strip().strip('\"\'')
  if re.search(r'PASSWORD|SECRET|TOKEN|PRIVATE',key,re.I) and len(value)>=8:known.append((key,value))
patterns={
 'private_key':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----[\s\S]{32,}?-----END (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----'),
 'jwt_literal':re.compile(r'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}'),
 'github_token':re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),
 'aws_access_id':re.compile(r'AKIA[0-9A-Z]{16}'),
 'slack_token':re.compile(r'xox[baprs]-[A-Za-z0-9-]{25,}'),
}
assignment=re.compile(r'''(?im)["']?([\w]*(?:password|passwd|secret|api_key|access_token|token)[\w]*)["']?\s*[:=]\s*(["'])([^"'\r\n]{8,200})\2''')
findings=[];candidates=[];pdf_count=0;bytes_scanned=0;ignored_placeholders=0
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def record(oid,kind,line=0,label=None):
 item=dict(blob=oid,path=objects[oid],head_paths=head_paths.get(oid,[]),reachable_from_release=oid in release,kind=kind,line=line)
 if label:item['key_name']=label
 return item
def placeholder(value):
 return ('${' in value or '{' in value or value.startswith(('<','http','postgresql:','phs-dia:'))
         or value.lower() in ['changeme','change-me','replace-me','placeholder','password','not-a-token','invalid-token']
         or any(x in value for x in ['request.','data.','process.env','os.getenv','[A-Za-z','(?:','\\s','substring(','password =']))
for oid,size in blobs:
 proc.stdin.write((oid+'\n').encode());proc.stdin.flush()
 header=proc.stdout.readline().decode().split();assert int(header[2])==size
 data=proc.stdout.read(size);assert proc.stdout.read(1)==b'\n';bytes_scanned+=size
 name=objects[oid];text=data.decode('utf-8',errors='ignore')
 if data.startswith(b'%PDF'):
  pdf_count+=1;p=subprocess.run(['pdftotext','-','-'],input=data,capture_output=True)
  if p.returncode==0:text+='\n'+p.stdout.decode('utf-8',errors='replace')
 for key,value in known:
  if value in text:findings.append(record(oid,'known_local_secret',label=key))
 for kind,pattern in patterns.items():
  for hit in pattern.finditer(text):findings.append(record(oid,kind,text[:hit.start()].count('\n')+1))
 # Les littéraux sont des candidats, pas automatiquement des credentials réels.
 if not data.startswith((b'%PDF',b'\x89PNG')):
  for hit in assignment.finditer(text):
   value=hit[3]
   if placeholder(value):ignored_placeholders+=1;continue
   item=record(oid,'credential_literal_candidate',text[:hit.start()].count('\n')+1,label=hit[1]);item['candidate_length']=len(value)
   if hit[1]=='token_type_hint' and value=='access_token':
    item['triage']='Faux positif : valeur de protocole, pas un jeton.'
   elif hit[1]=='passwordPolicy' and value.startswith('length('):
    item['triage']='Faux positif : déclaration de politique de mot de passe.'
   elif name=='infra/postgres/10-databases.sh' and hit[1] in ('app_password','iam_password') and value in ('$PHS_DB_PASSWORD','$KEYCLOAK_DB_PASSWORD'):
    item['triage']='Faux positif : références de variables shell externalisées.'
   elif name=='infra/postgres/10-databases.sh' and hit[1]=='PASSWORD' and value in ('app_password','iam_password'):
    item['triage']='Faux positif : référence de paramètre psql.'
   else:item['triage']='À examiner sans afficher la valeur.'
   candidates.append(item)
  if name.endswith('.json'):
   try:tree=json.loads(text)
   except (ValueError,UnicodeError):tree=None
   def walk(x):
    if isinstance(x,dict):
     if x.get('type')=='password' and isinstance(x.get('value'),str) and len(x['value'])>=8 and not placeholder(x['value']):
      candidates.append({**record(oid,'keycloak_credential_candidate'), 'candidate_length':len(x['value'])})
     for v in x.values():walk(v)
    elif isinstance(x,list):
     for v in x:walk(v)
   walk(tree)
proc.stdin.close();proc.wait();assert proc.returncode==0
message_parts=git('log','--all','--format=%H%x00%B%x00').decode().split('\0')
message_findings=[];message_count=0
for i in range(0,len(message_parts)-1,2):
 oid=message_parts[i].strip();body=message_parts[i+1]
 if not re.fullmatch(r'[0-9a-f]{40}',oid):continue
 message_count+=1
 if any(value in body for _,value in known) or any(pattern.search(body) for pattern in patterns.values()):message_findings.append(oid)
sensitive=[]
for oid,name in objects.items():
 if not name:continue
 base=Path(name).name
 if ((base.startswith('.env') and not base.endswith('.example')) or
     base in ['id_rsa','id_dsa','id_ed25519'] or
     re.search(r'\.(dump|pgdump|p12|pfx|jks|keystore|pem|key|tar|tgz|zip|pkl|joblib)$',base,re.I)):
  sensitive.append(dict(path=name,blob=oid,reachable_from_release=oid in release))
large=[dict(blob=oid,path=objects[oid],bytes=size,reachable_from_release=oid in release) for oid,size in blobs if size>=1_048_576]
temps=[r for r in head_rows if re.search(r'(?:^|/)(?:node_modules|__pycache__|\.venv|dist|build)(?:/|$)|\.(?:log|tmp|bak|swp|pyc)$',r['path'])]
base=git('merge-base','main','HEAD').decode().strip()
exp={line.split()[0]:line.split()[1] for line in git('for-each-ref','--format=%(refname:short) %(objectname)','refs/heads/experiment/').decode().splitlines()}
# Aucun des commits d'étude, distincts de leur base applicative, ne doit entrer dans la livraison.
ancestry={}
for ref in ['5f9e1b7','9b61c56','29c627c','1efe6a4']:
 ancestry[ref]=subprocess.run(['git','merge-base','--is-ancestor',ref,'HEAD'],cwd=ROOT).returncode==0
result=dict(reference=git('rev-parse','HEAD').decode().strip(),date_utc=datetime.now(timezone.utc).isoformat(),
 scope='Blobs Git accessibles depuis toutes les références locales; comparaison aux secrets locaux et motifs. Aucun contenu suspect affiché.',
 counts=dict(reachable_objects=len(objects),unique_blobs=len(blobs),bytes_scanned=bytes_scanned,pdf_blobs_text_extracted=pdf_count,
 known_local_values=len(known),current_files=len(head_rows),current_bytes=sum(r['bytes'] for r in head_rows),placeholder_occurrences=ignored_placeholders),
 findings=findings,literal_candidates=candidates,sensitive_paths=sensitive,large_blobs=large,tracked_temporary_paths=temps,
 commit_message_scan=dict(commits=message_count,findings=message_findings,values_printed=False),
 triage_summary='Revoir les candidats non classés; les classifications connues ne sont pas des valeurs de credential.',
 largest_current=sorted(head_rows,key=lambda r:r['bytes'],reverse=True)[:12],experimental_refs=exp,experimental_commit_ancestors=ancestry,
 git=dict(main=git('rev-parse','main').decode().strip(),merge_base=base,ahead_behind=git('rev-list','--left-right','--count','main...HEAD').decode().strip(),
 commits=git('log','--format=%h %s','main..HEAD').decode().splitlines(),merge_commits=git('rev-list','--merges','main..HEAD').decode().splitlines()),
 limitations=['Motifs et valeurs connus, pas preuve universelle d’absence de secret','Images et données compressées non OCRisées; métadonnées et revues historiques réutilisées',
 'Objets inaccessibles/reflogs non destinés à la publication exclus','Références distantes seulement connues localement; métadonnées GitHub documentées séparément'])
(OUT/'repository_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(counts=result['counts'],findings=len(findings),literal_candidates=len(candidates),sensitive_paths=len(sensitive),large_blobs=len(large),tracked_temps=len(temps),experimental_ancestors=ancestry),ensure_ascii=False,indent=2))
