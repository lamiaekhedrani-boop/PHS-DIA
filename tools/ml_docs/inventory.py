"""Inventaire en lecture seule des références et fichiers conservés (stat, pas de lecture des datasets)."""
from pathlib import Path
import subprocess,json
R=Path(__file__).resolve().parents[2];D=R/'docs/ml_scientific';E=Path('/home/monol/Projets/PHS-DIA')
branches=['feat/complete-business-security-ml','experiment/ml-scientific-validation','experiment/ml-performance-optimization','experiment/ml-public-dataset','experiment/ml-supervised-boosting','experiment/ml-corrected-dataset','experiment/ml-behavioral-ip']
refs={b:subprocess.check_output(['git','rev-parse',b],cwd=R,text=True).strip() for b in branches}
files=[]
for s,prefix in [('S1','experiments/ml'),('S2','experiments/ml/performance'),('S3','experiments/ml/public_dataset'),('S4','experiments/ml/supervised_boosting'),('S5','experiments/ml/corrected_dataset'),('S6','experiments/ml/behavioral_features')]:
 for sub in ['data','artifacts']:
  directory=E/prefix/sub;ff=[p for p in directory.rglob('*') if p.is_file()] if directory.exists() else []
  files.append(dict(study=s,path=str(directory.relative_to(E)),exists=directory.exists(),files=len(ff),bytes=sum(p.stat().st_size for p in ff)))
notebooks=[]
for p in (D/'evidence').rglob('*.ipynb'):
 data=json.loads(p.read_text());cells=[c for c in data['cells'] if c['cell_type']=='code'];errors=[o.get('ename') for c in cells for o in c.get('outputs',[]) if o['output_type']=='error']
 notebooks.append(dict(path=str(p.relative_to(D)),code_cells=len(cells),executed_cells=sum(c.get('execution_count') is not None for c in cells),stored_errors=errors))
(D/'tables/source_inventory.json').write_text(json.dumps(dict(branches=refs,availability=files,notebooks=notebooks,note='Métadonnées seules; notebooks non exécutés au Lot8C; aucun modèle copié.'),ensure_ascii=False,indent=2)+'\n')
print('Branches',len(refs),'notebooks archivés',len(notebooks),'erreurs sorties conservées',sum(len(x['stored_errors']) for x in notebooks))
