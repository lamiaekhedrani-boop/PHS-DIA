"""Assemble une source principale autonome depuis les chapitres et annexes éditables."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[2]/'docs/ml_scientific'
parts=['01_FOUNDATIONS.md','02_EXPERIMENTS.md','03_DISCUSSION.md','DATASETS.md','FEATURE_DICTIONARY.md','INTEGRATED_ML_GUIDE.md','RESULTS_TABLES.md','CROSS_VALIDATION.md','PARAMETERS_RETRAINING.md','REFERENCES.md']
out=[]
for i,name in enumerate(parts):
 text=(R/name).read_text()
 if i>=3:
  text=re.sub(r'^(#{1,5}) ',r'#\1 ',text,flags=re.M)
 out.append(text)
(R/'ML_SCIENTIFIC_STUDY.md').write_text('\n\n<div class="chapter-break"></div>\n\n'.join(out).rstrip()+'\n')
print('Source principale assemblée :',len(''.join(out).split()),'mots environ')
