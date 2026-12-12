"""Annexes de protocole, paramètres et réentraînement à partir des JSON archivés."""
from tables import R,load,rows,link,mdtable,pct
import json,csv
summary=[
('S1','5f9e1b7','Séquences synthétiques, benchmark','M2','43,00 %','14,35 %','20 configurations, F1 validation','Référence applicative conservée; V2 rejetée'),
('S2','9b61c56','Trois cohortes finales; moyenne non pondérée','M6','22,35 %','3,42 %','Seuil FPR validation5 %, 15 UEBA','Gain limité; V2 rejetée'),
('S3','29c627c','RBA D4 exhaustif; Attack IP','features_top8_0','3,88 %','3,43 %','28 IF, D2 calibration, D3 sélection','Aucun gain suffisant; ATO distinct et insuffisant'),
('S4','1efe6a4','Synthétique D4a équilibré','M4_GB_top10','33,38 %','5,07 %','11 configurations, cinq folds groupés; budget79 fits','Supervision non qualifiée en réel; V2 rejetée'),
('S5','non committé, base1efe6a4','Synthétique D4b apparié après','GB_top10','27,83 %','4,63 %','Deux bras, trois recettes, V1/V2; 12 fits','Corrections méthodologiques; pas de promotion'),
('S6','non committé, base1efe6a4','Nouveau D4b complet, 5,96 %','XGB_neutre_C','30,35 %','5,30 %','13 recettes; 15 fits +1 arbre','Pas de remplacement applicatif; régression V2')]
(R/'EXPERIMENTS_SUMMARY.md').write_text('# Synthèse des six études\n\n**Aucun classement global : les populations, prévalences, labels et seuils diffèrent.** Le tableau décrit le parcours, pas une compétition à données identiques.\n\n'+mdtable(['Étude','Référence','Population','Recette','Rappel','FPR','Protocole','Décision/limite'],summary)+'\n\n[Tables détaillées](RESULTS_TABLES.md) · [provenance et SHA](EVIDENCE_INDEX.md) · [fiches des données](DATASETS.md).\n')
with (R/'tables/experiments_summary.csv').open('w') as f:w=csv.writer(f,lineterminator="\n");w.writerow(['study','reference','population','recipe','recall','fpr','protocol','decision']);w.writerows(summary)
params=[]
def add(s,name,d,src):params.append([s,name,json.dumps(d,ensure_ascii=False,sort_keys=True),f'[{src}]({link(s,src)})'])
for name,x in load('S1','summary.json')['selected'].items():add('S1',name,x['parameters'],'summary.json')
x=load('S2','frozen.json')['selection'];add('S2','M6',x['parameters'],'frozen.json')
x=load('S3','frozen.json');add('S3',x['name'],x['parameters'],'frozen.json')
for name,x in load('S4','candidates.json').items():add('S4',name,x['params'],'candidates.json')
add('S5','IF_5pct / IF_50pct',{'n_estimators':60,'max_samples':256,'contamination':.05,'random_state':42,'n_jobs':1},'comparison.json')
add('S5','GB_top10',{'n_estimators':100,'learning_rate':.1,'max_depth':3,'min_samples_leaf':10,'random_state':42},'comparison.json')
add('S6','IF',{'n_estimators':60,'max_samples':256,'contamination':.05,'random_state':42,'n_jobs':1},'comparison.json')
add('S6','GB',{'n_estimators':100,'learning_rate':.1,'max_depth':3,'min_samples_leaf':10,'random_state':42,'sample_weight_positive':'N0/N1'},'comparison.json')
add('S6','XGB neutre / pondéré',{'n_estimators':100,'max_depth':3,'learning_rate':.05,'tree_method':'hist','device':'cpu','n_jobs':2,'random_state':42,'scale_pos_weight':'1 ou N0/N1'},'comparison.json')
# Fiches détaillées des paramètres : JSON évite les tableaux trop larges en PDF.
text='# Paramètres et réentraînement enregistrés\n\nCes paramètres sont ceux des recettes retenues/comparées, pas une recherche exécutée pendant le Lot8C. Les CSV de recherche S1/S2/S3 conservent les essais non retenus. Les paramètres S5/S6 sont confirmés par les sources archivées `study.py`; leurs JSON de comparaison conservent les tailles/temps/seuils.\n\n'
for s,n,d,src in params:text+=f'## {s} — {n}\n\n```json\n{d}\n```\n\nSource : {src}; code dans l’[index](EVIDENCE_INDEX.md).\n\n'
retrain=[]
def ret(s,panel,name,m):retrain.append([s,panel,name,*[pct(m.get(k)) for k in ['recall','precision','f1','fpr']],', '.join(str(int(m[k])) for k in ['tn','fp','fn','tp'])])
for name,x in load('S3','retraining.json')['models'].items():
 for p in ['D3','D5c']:ret('S3',p,name,x[p]['metrics']['0.05'])
for p,v in load('S4','retraining.json')['panels'].items():
 for name,x in v.items():ret('S4',p,name,x['metrics'])
for name,x in load('S5','comparison.json').items():
 if name.startswith('apres_'):
  for p in ['D3','D5c']:ret('S5',p,name,x['panels'][p]['all'])
for family,x in load('S6','retraining.json').items():
 for p in ['D3','D5c']:
  for v in ['V1','V2']:ret('S6',p,family+'_'+v,x[p][v]['all'])
text+='## Comparaisons V1/V2\n\nChaque ligne concerne le panel indiqué; les seuils V2 viennent de D5b. S3 utilise une vue pondérée et le budget nominal .05. D3 sert ici de contrôle gelé, pas de nouvelle calibration. Les noms V1/V2 ne désignent pas un même estimateur entre études.\n\n'+mdtable(['Étude','Panel','Version/recette','Rappel','Précision','F1','FPR','CM'],retrain)
text+='\nSources : '+', '.join(f'[{s}]({link(s,"retraining.json" if s!="S5" else "comparison.json")})' for s in ['S3','S4','S5','S6'])+'.\n\nPour S1/S2, voir les objets drift/retrain de leurs résumés et les métriques complémentaires indexées. Aucun candidat de ce tableau n’a été transféré ou activé par ce dossier. Les décisions originales RBA peuvent être consultées dans chaque objet V2; une amélioration ponctuelle ne résout pas le très faible rappel ni le problème des labels.\n'
(R/'PARAMETERS_RETRAINING.md').write_text(text)
with (R/'tables/retraining_summary.csv').open('w') as f:w=csv.writer(f,lineterminator="\n");w.writerow(['study','panel','model','recall','precision','f1','fpr','cm']);w.writerows(retrain)
print('Annexes paramètres/réentraînement créées')
