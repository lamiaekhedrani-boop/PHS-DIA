"""Figures statiques de synthèse; ne charge que des résultats déjà calculés."""
import os
os.environ['MPLCONFIGDIR']='/tmp/phs-ml-docs-mpl'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='2'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv,json
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'docs/ml_scientific';F=R/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
def save(name):
 plt.savefig(F/(name+'.svg'),bbox_inches='tight');plt.savefig(F/(name+'.png'),dpi=160,bbox_inches='tight');plt.close()
rows=list(csv.DictReader((R/'tables/cv_recomputed.csv').open()))
models=['M1_IF_5pct','M2_Arbre','M3_Foret','M4_GB_top10','M5_Logistique'];fig,ax=plt.subplots(figsize=(8,4))
for split,c,offset in [('train','#93C5FD',-.18),('valid','#0D9488',.18)]:
 d={r['model']:r for r in rows if r['split']==split};ax.bar([i+offset for i in range(len(models))],[100*float(d[m]['ap_mean']) for m in models],width=.36,color=c,label=split,yerr=[100*float(d[m]['ap_std']) for m in models],capsize=3)
ax.set_xticks(range(len(models)),['IF 5 %','Arbre','Forêt','GB Top10','Logistique']);ax.set_ylabel('Average Precision (%)');ax.set_ylim(0,105);ax.set_title('S4 — cinq folds groupés : AP fitting / validation');ax.legend();save('s4_cv')
s5=json.loads((R/'evidence/S5/experiments/ml/corrected_dataset/results/comparison.json').read_text());fig,axs=plt.subplots(1,2,figsize=(10,4))
for ax,metric,title in zip(axs,['recall','fpr'],['Rappel (%)','FPR (%)']):
 for arm,c,offset in [('avant','#93C5FD',-.18),('apres','#0D9488',.18)]:
  ax.bar([i+offset for i in range(3)],[100*s5[f'{arm}_{m}_V1']['panels']['D4b']['all'][metric] for m in ['IF_5pct','IF_50pct','GB_top10']],width=.36,color=c,label=arm)
 ax.set_xticks(range(3),['IF 5 %','IF 50 %','GB Top10']);ax.set_title(title);ax.set_ylim(bottom=0)
axs[0].legend();fig.suptitle('S5 — D4b commun, corrections appariées; seuils issus de D2');save('s5_paired')
s6=json.loads((R/'evidence/S6/experiments/ml/behavioral_features/results/comparison.json').read_text());fig,axs=plt.subplots(1,3,figsize=(12,4))
for ax,metric,title in zip(axs,['ap','recall','fpr'],['AP D3 (%)','Rappel D3 (%)','FPR D3 (%)']):
 for i,(group,color) in enumerate(zip(['A','B','C'],['#93C5FD','#1E40AF','#0D9488'])):
  ax.bar(i,100*s6[f'XGB_neutre_{group}']['D3']['all'][metric],color=color)
 ax.set_xticks(range(3),['A (4)','B (30)','C (43)']);ax.set_ylim(bottom=0);ax.set_title(title)
fig.suptitle('S6 — ablation XGBoost neutre, mêmes événements de sélection D3');save('s6_groups')
# Matrices réellement disponibles, pas une reconstruction de courbes PR à partir de quatre nombres.
final4=json.loads((R/'evidence/S4/experiments/ml/supervised_boosting/results/final.json').read_text())
fig,axs=plt.subplots(1,3,figsize=(11,3.5))
for ax,title,m in [(axs[0],'S4 GB — D4a',final4['panels']['D4a']['metrics']),(axs[1],'S4 GB — D4b',final4['panels']['D4b']['metrics']),(axs[2],'S6 XGB C — D4b',s6['XGB_neutre_C']['D4b']['all'])]:
 a=[[m['tn'],m['fp']],[m['fn'],m['tp']]];ax.imshow(a,cmap='Blues');ax.set_xticks([0,1],['Négatif','Positif']);ax.set_yticks([0,1],['Négatif','Positif']);ax.set_xlabel('Prédiction');ax.set_ylabel('Label');ax.set_title(title)
 for i in range(2):
  for j in range(2):ax.text(j,i,str(a[i][j]),ha='center',va='center',color='white' if a[i][j]>max(sum(a,[]))*.6 else '#172554')
save('confusions')
print('Quatre figures SVG/PNG, résultats sauvegardés uniquement.')
