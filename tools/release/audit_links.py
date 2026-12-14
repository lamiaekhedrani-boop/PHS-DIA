"""Liens locaux du dépôt, avec archives distinguées; aucune requête réseau."""
from pathlib import Path
from collections import Counter
import json,re,subprocess,unicodedata
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/release'
# Inclure les nouveaux Markdown de livraison, sauf répertoires de dépendances ignorés.
names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))
names.update(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))
missing=[];bad_anchors=[];checked=0;external=0;groups=Counter()
def slugs(text):
 out=set();seen=Counter()
 for title in re.findall(r'^#{1,6}\s+(.+?)\s*#*$',text,re.M):
  clean=re.sub(r'[`*_]','',title).lower()
  for name in [clean,unicodedata.normalize('NFKD',clean).encode('ascii','ignore').decode()]:
   name=re.sub(r'[^\w\-\s]','',name);name=re.sub(r'\s+','-',name.strip());n=seen[name];seen[name]+=1
   out.add(name);out.add(name+'-'+str(n))
 out.update(re.findall(r'\bid=["\']([^"\']+)',text))
 return out
for name in sorted(n for n in names if n.endswith('.md')):
 p=ROOT/name
 if not p.is_file():continue
 archived=name.startswith('docs/ml_scientific/evidence/')
 historical=name in ['docs/APPLICATION_STATUS.md','docs/ML_SECURITY_TECHNICAL_GUIDE.md','docs/KEYCLOAK_AUDIT_VALIDATION.md',
 'docs/DETECTION_ML_VALIDATION.md','docs/AUDIT_ALERTS_DASHBOARD_VALIDATION.md','docs/BUSINESS_MODULES_VALIDATION.md',
 'docs/SECURITY_VALIDATION.md','docs/UI_UX_FINALIZATION.md','docs/FINAL_ACCEPTANCE_REPORT.md']
 category='scientific_archive' if archived else 'historical_report' if historical else 'current_documentation'
 for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text()):
  if target.startswith(('https:','http:','mailto:')):external+=1;continue
  raw=unquote(target.split(' "')[0].strip('<>'));file,_,anchor=raw.partition('#')
  q=p.parent/file if file else p;checked+=1;groups[category]+=1
  if not q.exists():missing.append(dict(source=name,target=target,category=category));continue
  if anchor and q.suffix=='.md' and anchor not in slugs(q.read_text()):bad_anchors.append(dict(source=name,target=target,category=category))
result=dict(local_links=checked,external_links_not_requested=external,by_category=dict(groups),missing=missing,bad_anchors=bad_anchors,
 note='Liens locaux après révision éditoriale; originaux et corrections tracés séparément. Les CSV non livrés sont décrits sans lien fictif. Aucun lien externe balayé.')
(OUT/'editorial_link_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(local_links=checked,by_category=dict(groups),missing=len(missing),bad_anchors=len(bad_anchors),missing_by_category=dict(Counter(x['category'] for x in missing))),ensure_ascii=False,indent=2))
print('Liens actuels manquants:',json.dumps([x for x in missing if x['category']=='current_documentation'],ensure_ascii=False))
print('Ancres hors archives:',json.dumps([x for x in bad_anchors if x['category']!='scientific_archive'],ensure_ascii=False))
