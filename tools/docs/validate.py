"""Contrôles documentaires locaux, sans DB, Docker, réseau ni entraînement."""
import ast
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[2]
rows=json.loads((ROOT/'docs/specifications/v2/requirements.json').read_text())
assert [r['id'] for r in rows]==[f'EF-{i:02}' for i in range(1,54)]
srs=(ROOT/'docs/specifications/SRS_PHS-DIA_v2.0.md').read_text()
assert len(re.findall(r'^##### EF-\d+',srs,re.M))==53
assert all(r['title'] in srs and r['initial']['Énoncé'] in srs for r in rows)
for p in ROOT.glob('docs/specifications/*v1.0.pdf'):
    old=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT)
    assert hashlib.sha256(old).digest()==hashlib.sha256(p.read_bytes()).digest()
print('53 EF uniques, titres et énoncés conservés; deux PDF v1.0 inchangés')
links=anchors=0
errors=[]
files=[ROOT/'README.md',ROOT/'docs/EDITORIAL_CLEANUP_REPORT.md',*sorted((ROOT/'docs').rglob('*.md'))]
for p in files:
    for raw in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text()):
        raw=raw.strip().strip('<>')
        if raw.startswith(('http:','https:','mailto:')):continue
        target,_,anchor=raw.partition('#');q=p.parent/unquote(target) if target else p
        links+=1
        if not q.exists():errors.append((str(p.relative_to(ROOT)),raw))
        elif anchor and q.suffix=='.md':
            anchors+=1
            hs=[re.sub(r'[^\w\- ]','',x.lower()).replace(' ','-') for x in re.findall(r'^#{1,6}\s+(.+)$',q.read_text(),re.M)]
            if unquote(anchor) not in hs:errors.append((str(p.relative_to(ROOT)),raw))
assert not errors,errors
print('Liens locaux',links,'ancres',anchors,'erreurs 0')
expected=set()
for p in (ROOT/'backend/app/modules').glob('*/router.py'):
    t=ast.parse(p.read_text());prefix=''
    for n in t.body:
        if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and getattr(n.value.func,'id',None)=='APIRouter':
            prefix=next((k.value.value for k in n.value.keywords if k.arg=='prefix'),'')
    for n in ast.walk(t):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            for d in n.decorator_list:
                if isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and getattr(d.func.value,'id',None)=='router':
                    expected.add((d.func.attr.upper(),'/api'+prefix+d.args[0].value))
corpus_files=[*sorted((ROOT/'docs/design').rglob('*.puml')),*sorted((ROOT/'docs/design').glob('*.md')),*sorted((ROOT/'docs/specifications').glob('*v2.0.md'))]
corpus='\n'.join(p.read_text() for p in corpus_files)
refs=set(re.findall(r'\b(GET|POST|PUT|DELETE) (/api/[\w/{}_-]+)',corpus))
assert refs<=expected,(refs-expected)
print('Routes documentées contrôlées',len(refs),'sur',len(expected),'routes métier; aucun endpoint inventé')
dictionary=json.loads((ROOT/'docs/design/data_dictionary.json').read_text())
actual={}
for p in (ROOT/'backend/app/modules').glob('*/models.py'):
    t=ast.parse(p.read_text())
    for n in t.body:
        if isinstance(n,ast.ClassDef):
            table=next((v.value.value for v in n.body if isinstance(v,ast.Assign) and any(getattr(x,'id','')=='__tablename__' for x in v.targets)),None)
            if table:actual[table]={v.target.id for v in n.body if isinstance(v,ast.AnnAssign)}
        elif isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and getattr(n.value.func,'id',None)=='Table':
            actual[n.value.args[0].value]={x.args[0].value for x in n.value.args if isinstance(x,ast.Call) and getattr(x.func,'id',None)=='Column'}
assert {r['table']:{c['name'] for c in r['columns']} for r in dictionary}==actual
print('Dictionnaire conforme aux noms du code:',len(actual),'tables,',sum(map(len,actual.values())),'colonnes')
pu=list((ROOT/'docs/design/uml').glob('*.puml'));assert len(pu)==28
for p in pu:
    s=p.read_text();assert s.count('@startuml')==s.count('@enduml')==1
    assert '!includeurl' not in s and 'http://' not in s and 'https://' not in s
    svg=ROOT/'docs/design/rendered'/f'{p.stem}.svg'
    t=ET.parse(svg);assert t.getroot().tag.endswith('svg')
    assert 'Syntax Error?' not in ''.join(t.getroot().itertext())
print('28 couples PlantUML/SVG valides, aucune inclusion distante')
print('Aucune recette applicative exécutée')
