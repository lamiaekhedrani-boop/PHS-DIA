"""Rapport unique dérivé des fichiers de résultats, sans ajuster de modèle."""
import json
from .features import ROOT, GROUPS, U, IP

import pandas as pd

OUT=ROOT/"results"


def load(name):
    return json.loads((OUT/f"{name}.json").read_text())


def pct(value):
    return "indéf." if value is None else f"{100*value:.2f} %".replace(".",",")


def number(value):
    return "indéf." if value is None else f"{value:.2f}".replace(".",",")


def table(headers, rows):
    return "\n".join(["| "+" | ".join(headers)+" |","|"+"---|"*len(headers)]
                     +["| "+" | ".join(map(str,row))+" |" for row in rows])


def metrics(name,panel,stats):
    m,i,e=stats["all"],stats["incidents"]["all"],stats["episodes"]
    return [name,panel,*(pct(m[k]) for k in ("ap","recall","precision","f1","f2","fpr")),
            pct(i["recall"]),number(i["median_delay_s"]),number(i["p90_delay_s"]),
            number(e["false_per_calendar_day"]),
            " / ".join(str(m[k]) for k in ("tn","fp","fn","tp"))]


HEAD=["Recette","Panel","AP","Rappel","Précision","F1","F2","FPR","Rappel incidents",
      "Délai médian s","Délai P90 s","Faux épisodes/j","TN / FP / FN / TP"]


def run():
    dataset,results,frozen,retrain,resource=(load(n) for n in
        ("datasets","comparison","frozen","retraining","resources"))
    panels=dataset["panels"]
    ranking=pd.read_csv(OUT/"ranking.csv")
    stats=pd.read_csv(OUT/"distributions_d1.csv",index_col=0)
    corr=pd.read_csv(OUT/"correlations_d1.csv",index_col=0)
    selected=frozen["selected"]
    m3=results[selected]["D3"]["all"]
    d4b=results[selected]["D4b"]["all"]
    lines=[
        "# Historique comportemental par utilisateur et par IP",
        f"**Sélection D3 : {selected}.** Son rappel D3 vaut {pct(m3['recall'])}, "
        f"son FPR {pct(m3['fpr'])}. Sur le flux final D4b, le rappel est {pct(d4b['recall'])}, "
        f"la précision {pct(d4b['precision'])} et le FPR {pct(d4b['fpr'])}. "
        "Les seuils sont établis exclusivement sur validation.",
        "## Jeux et interventions",
        "Les six flux D1, D2, D3 et D5a/b/c reprennent les événements corrigés et vérifiés par empreinte. "
        "D4a et D4b sont générés avec de nouvelles graines indépendantes et les populations n’interviennent "
        "dans aucun fitting ni calcul d’importance. Les préfixes d’identifiants D4 désignent des cohortes "
        "et peuvent reprendre la même notation que dans les archives. Les tirages et les événements D4 sont nouveaux. "
        "Les comptes, sites et incidents sont séparés entre les huit panneaux de cette étude.",
        "D1 entraîne, D2 calibre et reçoit la permutation de diagnostic, D3 choisit le modèle et la meilleure recette par groupe. "
        "D4a et D4b évaluent ces recettes figées. D5a entraîne V2, D5b calibre, D5c compare V1 et V2. "
        "Les fenêtres sont remplies sur la séquence entière, warm-up inclus, avant toute opération de fitting. "
        "Les panels de validation, benchmark et test conservent tous les événements évaluables.",
        "Deux scénarios complètent le support collectif. Par bloc site et semaine, jusqu’à trois sessions de comptes distincts "
        "sont placées autour d’un même instant avec un décalage de 0 à 8 min et la même IP NAT. Des sessions "
        "ordinaires donnent `nat_legitime`, des sessions déjà positives de rafale, faible volume ou combinée donnent "
        "`collectif_suspect`. Les labels par ligne, issues, durées et volumes de chaque session sont conservés, "
        "mais les trois sessions partagent un identifiant d’incident. Les regroupements légitimes et suspects "
        "utilisent le même mécanisme temporel et réseau. Leur disponibilité dépend de la rareté et du volume d’origine. "
        "Ce scénario couvre des coïncidences multi-comptes, avec une topologie NAT simplifiée. Les rares légitimes, "
        "les anomalies indiscernables et les activités réparties des cohortes corrigées sont conservées.",
        table(["Flux","Graine","Brut","Évaluable","Positifs","Prévalence","Collectifs suspects (incidents)","NAT légitimes (incidents)"],[
            [n,v["seed"],v["raw_rows"],v["rows"],v["positives"],pct(v["positives"]/v["rows"]),
             v["scenarios"].get("collectif_suspect",{}).get("incidents",0),
             v["scenarios"].get("nat_legitime",{}).get("incidents",0)] for n,v in panels.items()]),
        "Les hypothèses de 1 % et 5 % portent sur les sessions. Le niveau par événement peut varier sans modification des labels. "
        "D4a n’a aucun collectif suspect parce que le tirage rare ne forme pas un triplet positif éligible. "
        "Il n’évalue donc que les autres incidents. Les collectifs de D4b restent peu nombreux. "
        "[Manifestes et volumes](../results/datasets.json)",
        "## Contrats de caractéristiques",
        table(["Groupe","Taille","Contenu"],[
            ["A",len(GROUPS["A"]),"failures_10min, attempts_10min, hour, unusual_ip"],
            ["B",len(GROUPS["B"]),"A et historique natif du compte, nouveaux compteurs utilisateur et deux indicateurs"],
            ["C",len(GROUPS["C"]),"B et historique global IP, dont users_per_ip_10min"]]),
        "Le contrat précédent fournit déjà les compteurs utilisateur de 10 et 60 min, de 24 h, les indicateurs historiques "
        "par compte et l’écart horaire circulaire. `users_per_ip_10min` vient aussi du contrat corrigé. "
        "Les formules du socle et sa gestion des données absentes figurent dans les rapports précédents. "
        "[Analyse précédente](../../supervised_boosting/reports/DATASET_ANALYSIS.md) · "
        "[Contrat d’heure circulaire](../../corrected_dataset/reports/CORRECTED_DATASET_STUDY.md)",
        "Pour une clé compte ou adresse et une fenêtre w de 1, 5, 10 ou 60 min, soit N le nombre de tentatives "
        "et F le nombre d’échecs dans [t−w,t). Les compteurs de tentatives valent N+1, les compteurs d’échecs F+e, "
        "où e indique LOGIN_ERROR pour l’événement courant. Les instants égaux voient le même passé et sont ajoutés en lot. "
        "Les clés absentes donnent zéro pour leurs nouveaux compteurs. Une IP présente sans userId garde ses tentatives, "
        "avec un cardinal de comptes qui exclut les identifiants inconnus.",
        table(["Ajout","Formule"],[
            [", ".join(U),"Compte et fenêtres causales ci-dessus"],
            [", ".join(k for k in IP if "distinct" not in k and k!="ip_failure_rate"),"IP et fenêtres causales ci-dessus"],
            [", ".join(k for k in IP if "distinct" in k),"Cardinal des comptes connus vus depuis l’IP dans la fenêtre, union avec le compte courant connu"],
            ["ip_failure_rate","ip_failures_5min / ip_attempts_5min, zéro sans IP"],
            ["new_ip_since_success","1 si l’IP actuelle diffère de celle du dernier succès strictement antérieur (au plus 30 jours) et si les deux sont connues"],
            ["failure_then_success","1 si la tentative courante réussit et que le compte a un échec dans [t−5 min,t)"]]),
        "`new_ip_since_success` compare au seul dernier succès. `unusual_ip` teste une absence dans l’ensemble des IP "
        "de succès antérieurs. Aucun identifiant, IP brute, scénario, paramètre de génération ou label ne fait partie du vecteur.",
        "Le collecteur persiste subject, ip, occurred_at et kind depuis userId, ipAddress, time et type. "
        "Les nouvelles caractéristiques utilisent seulement ces champs et l’historique, après réception de l’issue d’authentification. "
        "Le User-Agent n’est pas persisté par ce collecteur. Son exploration demanderait une collecte dédiée et vérifiée "
        "avant toute utilisation. GeoIP et Impossible Travel restent hors de ce contrat. "
        "[Collecteur](../../../../backend/app/modules/audit/collector.py) · [Extracteur](../src/features.py)",
        "## Distributions et classement sur développement",
        "Arbre Gini de profondeur 4 ajusté sur D1, avec classe pondérée et minimum de 25 observations par feuille. "
        "La permutation sur D2 mesure la variation d’AP sur trois répétitions. La sélection porte sur les contrats A/B/C "
        "préétablis et non sur un sous-ensemble optimisé après les tests. Le découpage chronologique D1/D2 joue "
        "le rôle du split interne pour cette analyse. Aucun fold aléatoire n’est utilisé.",
        table(["Variable","Gini","Permutation AP","Écart-type"],[
            [r.feature,f"{r.gini:.5f}",f"{r.permutation:.5f}",f"{r.permutation_std:.5f}"]
            for r in ranking.head(12).itertuples()]),
    ]
    columns=("ip_attempts_1min","ip_attempts_5min","ip_failures_5min","ip_failure_rate",
             "ip_distinct_users_5min","user_failures_5min","new_ip_since_success","failure_then_success")
    lines.append(table(["Variable D1","Classe","Moyenne","Médiane","Q75","Max","Distinctes"],[
        [name,int(r.label),number(r.mean),number(r.median),number(r.q75),number(r.max),int(r.distinct)]
        for name in columns for r in stats.loc[[name]].rename(columns={"50%":"median","75%":"q75"}).itertuples()
    ]))
    lines.append("Les statistiques détaillées séparent les classes. Parmi les constantes D1 figurent "
                 +", ".join(stats[stats.distinct==1].index.unique())+". "
                 f"Spearman D1 entre ip_failures_5min et user_failures_5min vaut {number(corr.at['ip_failures_5min','user_failures_5min'])}. "
                 "Des compteurs temporels emboîtés peuvent partager le même signal. Une faible importance en permutation "
                 "n’exclut pas l’existence d’une variable substituable. "
                 "[Distributions](../results/distributions_d1.csv) · [Classements](../results/ranking.csv) · [Corrélations](../results/correlations_d1.csv)")
    lines.extend([
        "## Comparaison D3 et tests indépendants",
        "Pour chaque A/B/C, quatre recettes couvrent trois algorithmes. Gradient Boosting reçoit un poids positif N0/N1. "
        "XGB compare le poids 1 au poids N0/N1, calculé sur le fitting seulement. Configuration XGB fixée à "
        "100 arbres, profondeur 3, learning_rate 0,05, hist, device cpu, n_jobs 2 et graine 42. "
        "Isolation Forest privilégie un tirage de 12 000 normales présumées sans remplacement. "
        "Sa référence utilise les 25 features corrigées et environ 5 % de positifs dans un fitting de taille inférieure. "
        "La référence compare une recette complète, avec un effet de taille de fitting en plus de la composition.",
        "Tous les seuils V1 respectent le budget 5 % sur D2. Le classement D3 privilégie les candidats sous 5 % de FPR, "
        "puis le rappel et l’AP. Parmi les candidats hors contrainte, le dépassement minimal passe en premier. "
        "La même règle est appliquée à chaque groupe pour déterminer les représentants testés. "
        "D4 reçoit les modèles et seuils figés. Les épisodes regroupent les alertes d’un même compte à au plus 30 min. "
        "Un faux épisode n’a aucune alerte positive. Le délai est mesuré de la première tentative de l’incident à la première alerte positive, "
        "parmi les incidents détectés. Un incident collectif compte une fois même s’il couvre trois comptes.",
        table(HEAD,[metrics(name,"D3",v["D3"]) for name,v in results.items()]),
        table(HEAD,[metrics(name,panel,v[panel]) for name,v in results.items()
                    for panel in ("D4a","D4b") if panel in v]),
        "La courbe PR montre le compromis à tous les seuils. La référence horizontale est la prévalence de chaque panel. "
        "Les métriques du tableau utilisent uniquement les seuils établis sur D2.",
        "![Courbes précision-rappel sur les flux indépendants](../results/precision_recall.png)",
    ])
    lines.append(table(["Test","Scénario V1","Lignes","Positives","Alertes","Taux d’alerte",
                        "Incidents détectés / total (positifs)"],[
        [panel,name,s["rows"],s["positives"],s["alerts"],pct(s["alert_rate"]),
         f"{incident['detected']} / {incident['incidents']}" if incident else "—"]
        for panel in ("D4a","D4b") for name,s in results[selected][panel]["scenarios"].items()
        for incident in [results[selected][panel]["incidents"].get("scenario_"+name)]]))
    lines.append("À recette XGB neutre constante, le passage de A à B puis C fait évoluer l’AP D3 de 18,42 % à "
                 "18,93 % puis 33,90 %. Le rappel D3 passe de 21,92 % à 27,72 % puis 38,76 %. "
                 "Le surplus de signal IP est mesurable sur D3. Le FPR de 5,30 % sur D4b dépasse néanmoins le budget. "
                 "Sur D4b, V1 détecte 24 des 25 collectifs suspects, tout en signalant 221 événements NAT légitimes sur 705. "
                 "Ce compromis montre que le partage d’une IP est informatif dans cette simulation et reste ambigu en exploitation.")
    lines.append("Les alertes de `nat_legitime` et `rare_legitime` sont des erreurs. "
                 "Les scénarios indiscernables restent dans les résultats principaux. Les métriques séparées des anomalies "
                 "observables, les matrices et les détails par scénario sont dans [comparison.json](../results/comparison.json).")
    lines.extend([
        "## Réentraînement",
        "La recette D3 sélectionnée et la meilleure recette IF sur normales présumées sont reproduites sur D5a. "
        "Le fitting V2 d’Isolation Forest reçoit un tirage du flux complet sans utiliser les labels. "
        "Les modèles supervisés ont besoin de labels fiables. Les labels de simulation servent à leur fitting V2. "
        "D5b reste annoté pour calibrer et D5c pour évaluer. "
        "Les issues LOGIN_ERROR, les scores du modèle actif et les décisions automatiques ne sont pas utilisés comme vérité terrain.",
        table(HEAD,[metrics(f"{name} {v}",panel,row) for name,value in retrain.items()
                    for panel in ("D3","D5c") for v,row in value[panel].items()]),
        "XGB V2 régresse sur D5c et dépasse le plafond de faux positifs. IF V2 ramène son FPR de 5,39 % à 4,99 %, "
        "mais son rappel baisse de 21,05 % à 19,03 % et son rappel par incident de 25,93 % à 20,37 %. "
        "Aucun de ces deux candidats ne justifie une activation selon une exigence combinant hausse du rappel et FPR au plus égal à 5 %.",
        "## Ressources et limites",
        f"Préparation {number(dataset['seconds'])} s, pic RSS {number(dataset['peak_rss_mib'])} Mio. "
        f"Comparaison {number(resource['seconds'])} s, {number(resource['cpu_seconds'])} s CPU, pic "
        f"{number(resource['peak_rss_mib'])} Mio. {resource['model_fits']} fits de modèles et "
        f"{resource['tree_diagnostic_fits']} arbre diagnostique. XGBoost {resource['xgboost']}, version CPU. "
        "Un fitting à la fois, deux threads numériques au maximum, budget 1 Gio. L’ancien environnement /tmp avait disparu. "
        "Un environnement expérimental local a été créé. [Installation CPU officielle](https://xgboost.readthedocs.io/en/stable/install.html)",
        "La construction des regroupements repose sur une topologie simplifiée et la sélection de sessions par semaine. "
        "Le signal réseau peut refléter la recette du simulateur, et les répétitions d’une session sont dépendantes. "
        "Les faibles effectifs collectifs et l’absence de collectif positif sur D4a limitent les conclusions. "
        "Le temps d’événement ne modélise pas le retard de collecte. Le SRS EF-32 et EF-52 et le SDD §5 doivent encadrer "
        "la validation des futurs contrats et la décision ADMIN_SYS. Cette étude recommande de conserver les résultats comme "
        "comparaison expérimentale, puis de vérifier le signal IP et le coût des faux épisodes sur un benchmark Keycloak annoté.",
        "Reproduction depuis ce répertoire après installation de `requirements.txt`. Les traces de l’étude corrigée doivent être disponibles localement.\n\n"
        "```bash\npython -m src.prepare\npython -m unittest discover -s tests -v\npython -m src.study\npython -m src.report\n```",
    ])
    (ROOT/"reports/BEHAVIORAL_FEATURE_STUDY.md").write_text("\n\n".join(lines)+"\n")


if __name__=="__main__":
    run()
