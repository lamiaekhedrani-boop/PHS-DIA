"""Génère puis exécute séquentiellement les neuf notebooks documentaires."""
from .runtime import ROOT

from time import perf_counter

from nbclient import NotebookClient
import nbformat as nbf

from .runtime import OUT, save

LESSONS = [
    ("data_understanding", "Comprendre les deux annotations RBA",
     r"L'objectif est de mesurer la couverture, la période et la fréquence des deux annotations. La prévalence observée vaut $n_+/n$. Attack IP désigne une association avec une adresse connue. ATO désigne une prise de contrôle identifiée. Les cas non annotés peuvent inclure des anomalies inconnues.",
     """m = read('data.json', pilote=True)
if m:
    display(pd.DataFrame(m['profile']['monthly']))
    display(pd.Series({k:v for k,v in m['profile'].items() if k not in ('monthly','users')}))
    display(pd.DataFrame(m['partitions']).T[['rows','users','ips','attack','ato','start','end_exclusive']])
    if m['profile']['monthly']:
        pd.DataFrame(m['profile']['monthly']).set_index('month')[['attack','ato']].plot.bar(logy=True, title='Annotations par mois')
        plt.show()
    print('La distribution mensuelle renseigne la concentration temporelle. Le préfixe du pilote couvre seulement les premières heures.')
""",
     "Les proportions, la diversité des IP et les périodes doivent être interprétées ensemble. Le rattachement à une IP peut produire plusieurs observations dépendantes."),
    ("feature_engineering", "Construire les historiques causaux",
     r"Pour une fenêtre $H_w(t)={i:t-wleq t_i<t}$, le nombre de tentatives vaut $|H_w(t)|+1$. La fréquence historique de l'IP vaut $S_i/S$ sur les succès des 30 jours précédents. Les égalités temporelles utilisent le même passé.",
     """# Le manifeste indique les tailles et les empreintes des partitions déjà calculées.
m = read('data.json', pilote=True)
if m:
    display(pd.DataFrame(m['partitions']).T[['rows','feature_file_bytes','feature_file_sha256']])
    pd.DataFrame(m['partitions']).T['rows'].astype(int).plot.bar(title='Événements par période')
    plt.show()
    print('Les barres décrivent la charge et la taille des périodes avant sous-échantillonnage.')
""",
     "Le regroupement par compte donne les historiques natifs. La variable réseau globale est exclue faute de parcours IP causal dans ce contrat."),
    ("exploratory_analysis", "Explorer les variables D1",
     r"La corrélation de Spearman est la corrélation de Pearson des rangs. Une redondance entre compteurs emboîtés peut répartir artificiellement le gain de Gini.",
     """report = read('eda.json')
if report:
    display(report)
    display(pd.read_csv(results / 'descriptive.csv').round(3))
    figure('histogrammes.png', 'Les barres représentent des masses relatives pondérées par classe. La zone commune représente des valeurs peu discriminantes seules.')
    figure('boxplots.png', 'Les boîtes montrent la médiane et les quartiles du sous-échantillon par classe.')
    figure('correlations.png', 'Les zones rouges et bleues signalent des redondances monotones et inversement monotones.')
""",
     "Les statistiques descriptives représentent les lignes conservées. Les histogrammes pondérés estiment la distribution dans la population de développement."),
    ("decision_tree_feature_selection", "Sélectionner avec Gini et permutation",
     r"$G=1-sum_k p_k^2$. L'arbre choisit le seuil qui maximise $Delta G=G_p-w_gG_g-w_dG_d$. La permutation mesure une baisse d'Average Precision sur D2.",
     """ranking = results / 'feature_ranking.csv'
if ranking.exists():
    display(pd.read_csv(ranking).groupby('method').head(8))
    figure('arbre.png', 'La racine donne la première coupure apprise. Les nœuds suivants montrent comment la classe dominante dépend de combinaisons de variables.')
else:
    print('Le classement attend le fitting supervisé sur D1 et la permutation D2.')
""",
     "Gini privilégie potentiellement les variables ayant de nombreux seuils. Les variables corrélées peuvent se substituer. Le classement doit encore être évalué avec Isolation Forest."),
    ("class_balance_study", "Comparer les compositions de fitting",
     r"À sensibilité $r$ et taux de faux positifs $f$ constants, la précision vaut $rpi/(rpi+f(1-pi))$. Elle diminue lorsque la prévalence $pi$ baisse.",
     """r = read('supervised.json')
if r:
    rows = [dict(famille=x['family'], composition=x['group'], n=x['fit_rows'], positives=x['fit_positives'],
                 **x['benchmark']['metrics']['0.05']) for x in r if 'benchmark' in x]
    display(pd.DataFrame(rows))
    p = read('candidates.json')['results']
    fitted = {k:v for k,v in p.items() if v['state']=='fitted'}
    if fitted:
        display(pd.DataFrame([dict(candidat=k, part=v['fraction'], precision_ponderee=v['benchmark']['metrics']['0.05']['precision'],
                                   precision_equilibree=v['benchmark_balanced']['metrics']['0.05']['precision']) for k,v in fitted.items()]))
else:
    display(read('smoke_fitting.json', pilote=True))
""",
     "L'équilibrage de fitting est une intervention expérimentale. Le benchmark équilibré quantifie la discrimination sur une prévalence modifiée."),
    ("training_validation", "Entraîner et calibrer Isolation Forest",
     r"Le score de risque vaut $-mathrm{score_samples}(x)$. Une alerte est déclenchée lorsque $s(x)>	au$. Le seuil D2 prend en compte les ex æquo et le poids d'inclusion des exemples.",
     """r = read('candidates.json')
if r:
    rows = []
    for model, item in r['results'].items():
        if item['state'] == 'fitted':
            rows.extend(dict(candidat=model, budget=float(b), seuil=item['thresholds'][b], **m)
                        for b,m in item['validation']['metrics'].items())
    display(pd.DataFrame(rows))
""",
     "Les paramètres de contamination modifient l'offset interne de Scikit-learn. La calibration externe porte sur le score brut."),
    ("model_selection", "Choisir sur D3",
     r"Le critère est $max mathrm{rappel}_{D3}$ sous $mathrm{FPR}_{D3}le 0{,}05$. Si aucun candidat ne respecte la contrainte, le protocole signale le dépassement et fige le candidat ayant le plus petit dépassement.",
     """r = read('frozen.json')
if r:
    d = pd.read_csv(results / 'benchmark.csv')
    display(d.sort_values(['recall','fpr'], ascending=[False,True]))
    d.plot.scatter(x='fpr', y='recall', title='Compromis des candidats D3')
    plt.axvline(.05, color='grey', linestyle='--')
    plt.show()
    print('Les points à gauche de la limite remplissent le budget estimé sur D3.')
    print('Candidat figé :', r['name'], r['features'])
    display(read('d3_groups.json'))
""",
     "D3 mesure aussi les performances sur des utilisateurs ou des IP absents de D1. Les observations d'une même IP sont dépendantes."),
    ("final_test", "Évaluer le candidat gelé sur D4",
     r"$F_2=5TP/(5TP+FP+4FN)$ et $mathrm{FPR}=FP/(FP+TN)$. D4 mesure ces quantités sur tous les événements de la période, avec le seul seuil figé à 5 % sur D2.",
     """r = read('final.json')
if r:
    display(pd.Series(r['metrics']))
    m = r['metrics']
    matrix = [[m['tn'],m['fp']],[m['fn'],m['tp']]]
    plt.imshow(np.log1p(matrix), cmap='Blues')
    for i in range(2):
        for j in range(2):
            plt.text(j,i,f'{matrix[i][j]:,}',ha='center')
    plt.xticks([0,1], ['Pas d’alerte','Alerte'])
    plt.yticks([0,1], ['Non annoté','IP annotée'])
    plt.title('D4, effectifs exacts et couleur logarithmique')
    plt.show()
    print('La diagonale contient les décisions concordantes avec les annotations, les autres cases donnent les erreurs apparentes.')
""",
     "La qualité des annotations borne l'interprétation des erreurs. Les seuils restent ceux obtenus avant le test."),
    ("retraining", "Simuler un réentraînement sans labels",
     r"V2 utilise $X$ de D5a, puis reçoit un seuil estimé sur D5b. D5c mesure le transfert temporel. D3 mesure un risque de non-régression sur le benchmark historique.",
     """r = read('retraining.json')
if r:
    comparison = []
    for name, model in r['models'].items():
        for part in ('D3','D5c'):
            comparison.append(dict(version=name, panel=part, **model[part]['metrics']['0.05']))
    d = pd.DataFrame(comparison)
    display(d)
    display(pd.DataFrame(r['feature_medians']))
    d[d.panel=='D5c'].set_index('version')[['recall','precision','fpr']].plot.bar(title='Comparaison D5c')
    plt.show()
    print('Les écarts mesurent le compromis volume d’alertes et rappel sur une période commune.')
""",
     "En déploiement sans annotations, un quantile fixe un budget d'alertes. L'estimation du rappel exige une évaluation étiquetée indépendante."),
]

BOOTSTRAP = """# Charger des sorties légères. Aucun entraînement dans le notebook.
from pathlib import Path
import sys

base = Path.cwd()
if not (base / 'src').is_dir():
    base = base.parent
sys.path.insert(0, str(base))

from src.notebook_support import figure, read, results
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
"""


def run():
    started = perf_counter()
    notebook_dir = ROOT / "notebooks"
    output = {}
    for index, (slug, title, theory, code, conclusion) in enumerate(LESSONS, 1):
        name = f"{index:02d}_{slug}.ipynb"
        notebook = nbf.v4.new_notebook(cells=[
            nbf.v4.new_markdown_cell(f"# {title}\n\n{theory}"),
            nbf.v4.new_code_cell(BOOTSTRAP),
            nbf.v4.new_code_cell(code.strip()),
            nbf.v4.new_markdown_cell(f"## Justification, limites et conclusion\n\n{conclusion}"),
        ])
        path = notebook_dir / name
        nbf.write(notebook, path)
        start = perf_counter()
        client = NotebookClient(notebook, timeout=120, kernel_name="python3",
                                resources={"metadata": {"path": str(notebook_dir)}})
        client.execute()
        nbf.write(notebook, path)
        output[name] = {"seconds": perf_counter()-start, "status": "exécuté"}
    save(OUT / "notebooks.json", {"notebooks": output, "total_seconds": perf_counter()-started})


if __name__ == "__main__":
    run()
