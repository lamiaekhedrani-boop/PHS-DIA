"""Met à jour les tableaux du rapport final depuis les annexes JSON, sans toucher aux preuves."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'docs';OUT=D/'release'
def table(headers,rows):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(v).replace('|',' / ').replace('\n',' ') for v in row)+' |\n' for row in rows)
def link(path):return path[5:] if path.startswith('docs/') else '../'+path
inventory=json.loads((OUT/'inventory.json').read_text());req=json.loads((OUT/'functional_status.json').read_text())['requirements'];other=json.loads((OUT/'nonfunctional_status.json').read_text())
sections={
 'INVENTORY_TABLE':table(['Livrable','Emplacement','Version','État / limite'],[[x['deliverable'],f'[{x["path"]}]({link(x["path"])})',x['version'],x['status']+'; '+x['limit']] for x in inventory]),
 'FUNCTIONAL_TABLE':table(['EF / fonctionnalité','Statut','Preuve / observation'],[[x['id']+' — '+x['title'],x['status'],f'[{Path(x["proof"]).stem}]({link(x["proof"])}) : '+x['observation']] for x in req]),
 'NONFUNCTIONAL_TABLE':table(['ENF','Exigence initiale','État repris des preuves'],[[x['id'],x['requirement'],x['status']] for x in other if x['id'].startswith('ENF-')])}
p=D/'FINAL_PROJECT_REPORT.md';text=p.read_text()
for key,content in sections.items():
 pattern=r'(<!-- '+key+r' -->).*?(<!-- END_'+key+r' -->)'
 text,n=re.subn(pattern,lambda m:m[1]+'\n\n'+content+'\n'+m[2],text,count=1,flags=re.S);assert n==1,key
p.write_text(text)
print('Tableaux insérés :',len(inventory),'livrables,',len(req),'EF,18 ENF.')
