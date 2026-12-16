"""Quatre notebooks reproductibles exécutés sur les résultats gelés."""
from time import perf_counter

from .common import OUT, ROOT, save

import nbformat as nbf
from nbclient import NotebookClient

SETUP = """from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd().parent))
from src.common import OUT, load
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Image, display
"""

LESSONS = [
    ("dataset_and_features", "Cohortes et contrat causal",
     r"Le compteur de tentatives est $1+|H_w(t)|$, avec $H_w(t)=[t-w,t)$. Le statut synthétique d'un incident est indépendant du seuil de décision. Les historiques complets précèdent l'équilibrage, y compris pour D4b.",
     """manifest = load(OUT/'datasets.json')['cohorts']
table = pd.DataFrame.from_dict(manifest, orient='index')
table['normales'] = table.rows - table.positives
display(table[['raw_events','normales','positives','users','incidents','sites','sha256']])
pd.DataFrame({name:value['scenarios'] for name,value in manifest.items()}).T.plot.bar(
    stacked=True, figsize=(10,5), title='Composition des cohortes par scénario')
plt.ylabel('Événements retenus')
plt.show()
display(pd.read_csv(OUT/'descriptive_d1.csv',index_col=0).T.round(2))
print('D4b a 5 % de cas positifs par construction. Les écarts de volume par scénario incluent la dépendance des événements d’un même incident.')
""",
     "Les rôles et profils expliquent la simulation et ne sont pas des variables d'entrée. Le contexte réseau est isolé par site. Les compteurs, moyennes temporelles et ratios peuvent être redondants."),
    ("feature_selection","Sélection par arbres, permutation et stabilité",
     r"L'arbre minimise l'impureté $G=1-sum_k p_k^2$. La permutation mesure la perte d'Average Precision sur un groupe distinct de l'ajustement. Le rang global moyenne cinq classements construits sans les folds externes de validation.",
     """ranking = pd.read_csv(OUT/'ranking.csv')
display(ranking.head(12))
display(pd.read_csv(OUT/'feature_importance_d1.csv').head(12))
display(Image(filename=str(OUT/'arbre.png')))
display(Image(filename=str(OUT/'correlations.png')))
corr = pd.read_csv(OUT/'correlations.csv',index_col=0)
print('Spearman attempts_10min et failures_10min :',round(corr.at['attempts_10min','failures_10min'],3))
print('Les blocs de corrélation suggèrent des variables substituables. L’arbre montre les règles de coupure supervisées et leurs effectifs.')
""",
     "Une forte importance Gini peut refléter un grand nombre de seuils possibles. Une permutation faible peut refléter de la redondance. La comparaison D3 vérifie les sous-ensembles de quatre, cinq et dix variables ainsi que le contrat complet."),
    ("cross_validation_and_comparison","Cinq folds et décision sur D3",
     r"Gradient Boosting ajoute des arbres successifs dans la direction qui réduit la perte logistique. Le seuil D2 est défini indépendamment, avec $mathrm{FPR}=FP/(TN+FP)leq 0{,}05$.",
     """cv = pd.read_csv(OUT/'cv_folds.csv')
display(pd.read_csv(OUT/'folds.csv'))
keys = ['accuracy','recall','precision','f1','ap','roc_auc','fit_seconds']
display(cv.groupby(['model','split'])[keys].agg(['mean','std']).round(3))
display(cv[(cv.model.str.startswith('M4')) & (cv.split=='valid')][['model','fold',*keys]].round(3))
candidates = load(OUT/'candidates.json')
d3 = pd.DataFrame({model: item['D3'] for model,item in candidates.items()}).T
display(d3[['recall','fpr','f1','f2','ap','roc_auc']].round(3))
d3.plot.scatter(x='fpr',y='recall',title='Rappel et faux positifs sur D3')
plt.axvline(.05,color='grey',linestyle='--')
plt.show()
print('La limite de 5 % détermine les points admissibles. Le meilleur rappel dans cette zone détermine V1.')
print('V1 :',load(OUT/'frozen.json')['name'])
""",
     "La validation par site empêche le partage de l'historique IP entre folds. Une bonne AP en CV n'implique pas que le seuil D2 respecte le budget sur D3."),
    ("final_test_and_retraining","Test final et simulation V2",
     r"À rappel $r$ et taux de faux positifs $f$ fixes, la précision est $rpi/[rpi+f(1-pi)]$. Le poids de la prévalence est visible entre D4a et D4b, avec une variation supplémentaire de cohorte.",
     """final = load(OUT/'final.json')
display(pd.DataFrame({name:value['metrics'] for name,value in final['panels'].items()}).T)
for name,item in final['panels'].items():
    m = item['metrics']
    print(name)
    display(pd.DataFrame([[m['tn'],m['fp']],[m['fn'],m['tp']]],
                         index=['Ordinaire','Incident'],columns=['Pas d’alerte','Alerte']))
    display(pd.DataFrame(item['scenarios']))
display(Image(filename=str(OUT/'roc_pr.png')))
print('La ROC compare les taux conditionnels. Les lignes de référence PR reflètent la prévalence différente des deux panels.')
r = load(OUT/'retraining.json')
display(pd.DataFrame([dict(panel=name,version=version,**value['metrics'])
                      for name,panel in r['panels'].items() for version,value in panel.items()]))
print('Décision V2 :',r['decision'])
""",
     "Les performances mesurées portent sur une simulation. V2 utilise les annotations des scénarios lorsqu'il est supervisé. Les logs Keycloak seuls ne fournissent pas ces annotations."),
]


def execute():
    start=perf_counter()
    status={}
    directory=ROOT/"notebooks"
    for index,(slug,title,theory,code,conclusion) in enumerate(LESSONS,1):
        name=f"{index:02d}_{slug}.ipynb"
        book=nbf.v4.new_notebook(cells=[nbf.v4.new_markdown_cell(f"# {title}\n\n{theory}"),
                                       nbf.v4.new_code_cell(SETUP),
                                       nbf.v4.new_code_cell(code.strip()),
                                       nbf.v4.new_markdown_cell(f"## Limites et interprétation\n\n{conclusion}")])
        client=NotebookClient(book,timeout=120,kernel_name="python3",
                              resources={"metadata":{"path":str(directory)}})
        t=perf_counter()
        client.execute()
        nbf.write(book,directory/name)
        status[name]=perf_counter()-t
    save(OUT/"notebooks.json",dict(seconds=perf_counter()-start,notebooks_seconds=status))
