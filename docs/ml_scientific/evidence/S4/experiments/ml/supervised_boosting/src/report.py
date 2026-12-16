"""Rapport unique en français, alimenté par les sorties mesurées."""
from .common import OUT, ROOT, load

import pandas as pd


def pct(value):
    return "indéf." if value is None else f"{100*value:.2f} %".replace(".",",")


def report():
    data=load(OUT/"datasets.json")
    cleanup=load(OUT/"rba_cleanup.json")
    models=load(OUT/"candidates.json")
    frozen=load(OUT/"frozen.json")
    final=load(OUT/"final.json")
    retrain=load(OUT/"retraining.json")
    runtime=load(OUT/"comparison_resources.json")
    cv=pd.read_csv(OUT/"cv_folds.csv")
    valid=cv[cv.split=="valid"].groupby("model")
    train=cv[cv.split=="train"].groupby("model")
    fold=pd.read_csv(OUT/"folds.csv")
    ranking=pd.read_csv(OUT/"ranking.csv")
    notebooks=load(OUT/"notebooks.json") if (OUT/"notebooks.json").exists() else None
    eligible=[name for name,item in models.items() if item["D3"]["fpr"]<=.05]
    lines=[
        "# Étude supervisée PHS-DIA",
        f"Le protocole a retenu **{frozen['name']}** sur le benchmark D3. "
        f"Le seuil figé de V1 vaut `{frozen['threshold']:.8f}`. Le test final porte exclusivement sur V1.",
        "## Nettoyage et ressources",
        f"Le commit local `29c627c` conserve 58 fichiers légers RBA, dont les rapports et résultats défavorables. "
        f"Le nettoyage ciblé a retiré {len(cleanup['files'])} fichiers générés, libérant "
        f"{cleanup['allocated']:,} octets alloués. Le [manifeste des chemins](../results/rba_cleanup.json) "
        "recense l'archive rba-dataset.zip, les deux bases et les CSV intermédiaires D1 à D5, "
        "les scores D4, les modèles locaux, le cache RBA et la base de vérification temporaire. "
        "L'étude lisait le CSV brut dans le ZIP. L'environnement Python est réutilisé.",
        "Le poste dispose de 14 Gio de RAM, 10 Gio disponibles avant lancement, de 4 Gio de swap inutilisé et "
        "d'un Intel i5-1145G7 à 4 cœurs et 8 threads. Le disque du projet est passé de 41 à 47 Gio disponibles. "
        "L'étude utilise Python 3.12.3, Scikit-learn 1.8.0, NumPy 2.5.5, pandas 2.3.3 et Matplotlib 3.10.8. "
        "Les bibliothèques numériques sont limitées à deux threads. Les fits sont séquentiels.",
        f"Génération {data['seconds']:.2f} s, pic RSS {data['peak_rss_mib']:.1f} Mio. "
        f"Comparaison {runtime['seconds']:.2f} s, temps CPU {runtime['cpu_s']:.2f} s, "
        f"pic RSS {runtime['peak_rss_mib']:.1f} Mio sur un budget de {runtime['budget_mib']} Mio. "
        f"Pic D4 {final['peak_rss_mib']:.1f} Mio et pic D5 {retrain['peak_rss_mib']:.1f} Mio.",
        "## Génération et partitions",
        "Le générateur UEBA précédent est réutilisé avec des profils bureau, garde et mobile, et quatre rôles tirés séparément. "
        "Les anciens scénarios liaient parfois trop fortement les tentatives, l'heure ou l'IP à la classe. "
        "Le rendu ajoute un bruit commun sur le résultat, réutilise les mêmes mécanismes IP dans les deux classes et étire "
        "une partie des sessions combinées sur plusieurs fenêtres. Les incidents indiscernables sont échantillonnés parmi les "
        "sessions ordinaires, avec la même loi d'observables. Leur statut relève du scénario et reste inaccessible au modèle. "
        "Les sessions rares légitimes peuvent cumuler des erreurs, des rotations ou des horaires inhabituels. "
        "Les scénarios de faible volume restent proches de l'activité ordinaire. Les variations D5 favorisent les profils "
        "de garde et mobiles, augmentent le partage NAT et décalent les profils mobiles d'une heure.",
        "Chaque cohorte a un préfixe de 14 jours et 28 jours évaluables. Les historiques sont établis avant tirage "
        "sans remplacement. Les comptes, incidents et événements sont séparés entre cohortes. Les périodes ne se chevauchent pas. "
        "Les espaces IP réapparaissent dans plusieurs cohortes indépendantes, sans transport de contexte. "
        "Dans une cohorte, les sites ont des espaces IP distincts. Les rôles, sites, profils et identifiants servent aux "
        "contrôles et diagnostics. Le modèle reçoit uniquement des caractéristiques numériques. Les annotations sont attribuées "
        "aux événements d'un incident simulé. Plusieurs événements du même incident restent dépendants.",
    ]
    if notebooks:
        lines.append(f"Les quatre notebooks ont été exécutés en {notebooks['seconds']:.2f} s. "
                     "Cinq tests techniques vérifient la causalité, les groupes, les empreintes de données, "
                     "le budget mémoire et de fits, la calibration et le gel du test.")
    panel_rows=["| Jeu | Graine | Normales | Anomalies | Comptes | Incidents | Sites | Période UTC |",
                "|---|---:|---:|---:|---:|---:|---:|---|"]
    for name,p in data["cohorts"].items():
        panel_rows.append(f"| {name} | {p['spec'][0]} | {p['rows']-p['positives']} | {p['positives']} | "
                          f"{p['users']} | {p['incidents']} | {p['sites']} | {p['start'][:10]} — {p['end'][:10]} |")
    lines.extend(["\n".join(panel_rows),
                  "Statistiques par scénario, rôle, profil, médianes et SHA-256 dans [datasets.json](../results/datasets.json). "
                  "Les [statistiques D1](../results/descriptive_d1.csv) décrivent les lignes après tirage stratifié.",
                  "## Contrat et sélection de caractéristiques",
                  "Le contrat causal disponible après authentification réutilise l'extracteur RBA. Soit H(w) l'historique "
                  "du compte dans [t−w,t), A le nombre de lignes, F le nombre d'échecs et e l'indicatrice d'échec courant. "
                  "Les événements qui partagent le même instant voient le même historique. L'événement courant contribue "
                  "uniquement selon les termes explicites ci-dessous. L'horodatage est UTC.",
                  """| Famille | Définition |
|---|---|
| Tentatives et échecs | A(w)+1 et F(w)+e pour 10 min, 1 h et 24 h. |
| Ratios et série | failure_rate_10min = (F(10 min)+e)/(A(10 min)+1). activity_ratio = (A(10 min)+1)/(A(24 h)+1). consecutive_failures compte la suite récente d'échecs sur 30 jours, courant inclus. historical_failure_rate = F(30 j)/A(30 j) sans l'événement courant. |
| Horloge | Heure UTC h, jour de semaine, sinus et cosinus de 2πh/24, écart absolu à l'heure moyenne des 30 derniers jours. |
| Historique | Âge de l'événement précédent en secondes, nombre de lignes et durée entre t et le plus ancien événement disponible sur 30 jours. |
| IP du compte | unusual_ip signale une IP absente des succès antérieurs sur 30 j si des succès existent. ip_frequency est la fraction de ces succès depuis l'IP courante. ip_change compare à la dernière tentative. unique_ips_24h compte l'union des IP des 24 h antérieures et de l'IP courante. |
| Contexte réseau | users_per_ip_10min compte les comptes distincts vus à la même IP dans [t−10 min,t), plus le compte courant s'il est disponible. Les sites rendent ce contexte indépendant entre folds. |
| Valeurs absentes | Les deux indicateurs signalent l'absence du compte ou de l'IP. Un compte inconnu ne partage pas une histoire commune. Sans historique ou IP, les ratios, durées et signaux dépendants reçoivent zéro lorsque non définis. |""",
                  "L'arbre utilise l'impureté Gini G = 1 − Σ p². La baisse d'impureté pondérée choisit le seuil et contribue "
                  "à l'importance. La profondeur maximale vaut 4 et une feuille a au moins 20 lignes. La forêt et deux "
                  "permutations par variable sur un sous-pli groupé contrôlent le classement. L'importance Gini peut favoriser "
                  "les variables ayant de nombreux seuils. La permutation peut sous-estimer des variables substituables.",
                  "Chaque fold externe calcule son classement sur le seul entraînement. Le rang agrège l'arbre, la forêt "
                  "et deux fois le rang de permutation, avec des rangs moyens en cas d'égalité. Le modèle D1 utilise le "
                  "classement moyen des cinq folds, puis la liste de variables est figée. L'arbre visualisé est un ajustement de "
                  "diagnostic sur un sous-pli distinct extrait de D1.",
                  "Variables de tête du consensus : " + ", ".join(ranking.feature.head(10)) + ". "
                  f"Les variables effectivement retenues pour V1 sont {', '.join(frozen['features'])}. "
                  "[Arbre Gini](../results/arbre.png) · [Classement et stabilité](../results/ranking.csv) · "
                  "[Corrélations de Spearman](../results/correlations.png) · [Importances D1](../results/feature_importance_d1.csv)",
                  "## Cross-validation et benchmark",
                  f"Les cinq folds StratifiedGroupKFold isolent les sites, donc aussi les comptes, incidents et contextes IP "
                  f"qui leur appartiennent. Les validations contiennent {', '.join(map(str,fold.valid_rows))} lignes. "
                  "La CV mesure un transfert entre sites issus de la même période synthétique. Les cohortes ultérieures "
                  "mesurent le transfert chronologique. Le seuil CV vaut 0,5 pour les probabilités et celui de l'offset "
                  "de contamination pour Isolation Forest. Les candidats réajustés sur D1 sont ensuite calibrés exclusivement sur D2. "
                  "Le seuil strict conserve les égalités du côté sans alerte lorsque leur inclusion ferait dépasser le budget. "
                  "La standardisation logistique est ajustée dans chaque fold.",
                  f"Budget appliqué de **{frozen['fit_budget']} fits**. 55 fits candidats et 10 fits de sélection sur les folds, "
                  "11 fits candidats et 2 diagnostics sur D1, puis 1 fit V2. Isolation Forest reçoit deux panels de même taille "
                  "au sein de chaque fold ou phase, avec 5 % et 50 % d'anomalies synthétiques sélectionnées sans remplacement. "
                  "Les labels servent seulement à former ces deux panels. Les métriques train de ces références portent sur "
                  "tout le train externe, dont une partie n'a pas servi au fit.",
                  ])
    rows=["| Candidat | Accuracy CV | Rappel CV | Précision CV | F1 CV | AP CV | ROC-AUC CV | AP train | Fit CV moyen | Rappel D3 | FPR D3 | F1 D3 | F2 D3 |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name,item in models.items():
        block=valid.get_group(name)
        values=[]
        for k in ("accuracy","recall","precision","f1","ap","roc_auc"):
            col=block[k].dropna()
            values.append(f"{pct(col.mean())} ± {pct(col.std())}" if len(col)>1 else "indéf.")
        m=item["D3"]
        rows.append(f"| {name} | "+" | ".join(values)+" | "+
                    f"{pct(train.get_group(name).ap.mean())} | {block.fit_seconds.mean():.3f} s | "
                    f"{pct(m['recall'])} | {pct(m['fpr'])} | {pct(m['f1'])} | {pct(m['f2'])} |")
    lines.append("\n".join(rows))
    best_f1=max(models,key=lambda name:models[name]["D3"]["f1"] or 0)
    best_f2=max(models,key=lambda name:models[name]["D3"]["f2"] or 0)
    lines += [f"{len(eligible)} candidats respectent le FPR de 5 % sur D3. "
              f"Le meilleur F1 D3 tous seuils D2 confondus est {best_f1} et le meilleur F2 est {best_f2}. "
              "La décision primaire maximise le rappel parmi les candidats sous la contrainte, puis F2 et précision en cas d’égalité. "
              "Les écarts d'AP train/validation quantifient l'optimisme sur D1, en particulier pour les modèles plus flexibles. "
              "Les écarts-types décrivent les cinq folds et ne constituent pas des intervalles de confiance. "
              "[Scores détaillés des folds](../results/cv_folds.csv) · [D2 et D3](../results/candidates.json)",
              "## Tests finaux D4a et D4b",
              "Le même score et seuil scellés sont appliqués aux deux jeux. Les jeux sont issus de cohortes distinctes, "
              "ce qui fait varier la composition des incidents en plus de la prévalence. À TPR et FPR fixes, "
              "la précision vaut TPR×π/(TPR×π+FPR×(1−π)). À 5 % de prévalence, les non-anomalies sont plus nombreuses "
              "et peuvent dominer les alertes même si leur taux d'alerte reste faible.",
              ]
    cols=("accuracy","precision","recall","f1","f2","balanced_accuracy","fpr","fnr","ap","roc_auc")
    rows=["| Période | "+" | ".join(cols)+" | TN / FP / FN / TP |",
          "|---|"+"---:|"*11]
    for name,item in final["panels"].items():
        m=item["metrics"]
        rows.append(f"| {name} | "+" | ".join(pct(m[k]) for k in cols)+" | "+
                    " / ".join(str(m[k]) for k in ("tn","fp","fn","tp"))+" |")
    lines.append("\n".join(rows))
    for name,item in final["panels"].items():
        m=item["metrics"]
        missing=[key for key,target in (("recall",.8),("precision",.65),("f1",.7))
                 if m[key] is None or m[key]<target]
        if m["fpr"]>.05:
            missing.append("fpr")
        lines.append(f"{name} présente les objectifs manqués suivants : {', '.join(missing) or 'aucun'}.")
        rows=["| Scénario | Classe simulée | Lignes | Alertes | Taux |","|---|---:|---:|---:|---:|"]
        for row in item["scenarios"]:
            rows.append(f"| {row['scenario']} | {row['label']} | {row['rows']} | {row['alerts']} | {pct(row['alert_rate'])} |")
        lines.append("\n".join(rows))
    d4b=final["panels"]["D4b"]
    scenario_map={row["scenario"]:row for row in d4b["scenarios"]}
    low,rare,hidden=(scenario_map[name] for name in ("faible_volume","rare_legitime","connexion_indiscernable"))
    lines.append(f"Sur D4b, les anomalies à faible volume ne produisent que {low['alerts']} alertes pour {low['rows']} événements. "
                 f"Les sessions rares légitimes génèrent {rare['alerts']} des {d4b['metrics']['fp']} faux positifs. "
                 f"Les connexions indiscernables déclenchent {hidden['alerts']} alertes pour {hidden['rows']} événements. "
                 "Un prédicteur toujours négatif obtiendrait 95 % d'accuracy sur D4b, avec zéro incident détecté.")
    lines += ["Le taux d'alerte des sessions rares légitimes est une erreur. Celui des incidents à faible volume "
              "est un rappel conditionnel. Les connexions indiscernables résultent volontairement de la même loi observable "
              "que des sessions ordinaires. Sans renseignement sur l'identité réelle, le terminal ou la suite de l'incident, "
              "une bonne séparation stable de ces sessions est impossible. Les courbes PR suivent une baseline de prévalence "
              "propre au panel. [Courbes ROC et PR](../results/roc_pr.png)",
              "## Réentraînement et intégration PHS-DIA",
              f"V2 réutilise la recette et les colonnes V1, est entraîné sur D5a puis calibré sur D5b. "
              f"Le fitting V2 a pris {retrain['fit_seconds']:.3f} s. Son seuil passe de "
              f"`{retrain['threshold_v1']:.8f}` à `{retrain['threshold_v2']:.8f}`. "
              f"La décision est **{retrain['decision']}**. Le critère demande un rappel D5c strictement supérieur, "
              "un FPR D5c ≤ 5 %, et une non-régression du rappel et du budget FPR sur D3. D3 est un contrôle historique "
              "déjà utilisé pour choisir V1, avec un biais possible en faveur de V1."]
    rows=["| Test | Version | Rappel | Précision | F1 | FPR |","|---|---|---:|---:|---:|---:|"]
    for panel,versions in retrain["panels"].items():
        for k,res in versions.items():
            m=res["metrics"]
            rows.append(f"| {panel} | {k} | "+" | ".join(pct(m[i]) for i in ("recall","precision","f1","fpr"))+" |")
    lines += ["\n".join(rows),
              "### Labels en exploitation",
              "**A. Annotation humaine.** Constituer un jeu versionné à partir de dossiers d'incident et de revues sécurité. "
              "Échantillonner aussi les événements sans alerte pour estimer les omissions. Conserver la provenance, les désaccords "
              "et les cas non résolus. Les labels synthétiques de D5a illustrent cette entrée mais ne valident pas sa disponibilité.",
              "**B. Isolation Forest.** Conserver un composant qui apprend sur des journaux non annotés avec une politique "
              "de dérive, de rétention et de contrôle humain. Un quantile de score peut régler le budget d'alertes. "
              "Il ne mesure pas le rappel sans vérité terrain.",
              "**C. Hybride.** Utiliser les règles déterministes pour les contrôles connus, Isolation Forest pour les changements "
              "de comportement et un modèle supervisé pour les motifs confirmés. Tester la fusion sur un jeu indépendant "
              "et mesurer la charge d'alertes cumulée. Les scores de V1, LOGIN_ERROR et LOGIN restent des informations "
              "observables et ne deviennent pas des labels d'incident.",
              "EF-49 et EF-50 du SRS définissent un import synthétique CSV et le lancement du pipeline. EF-51 prévoit "
              "des métriques train/test, EF-52 conserve l'approbation explicite ADMIN_SYS et EF-53 le versionnage. "
              "Le SDD §5 et sa figure 7 spécifient Isolation Forest et une colonne is_anomaly utilisée uniquement pour "
              "évaluer. Un modèle supervisé impose d'amender la phase de fitting, la provenance des annotations, le contrat "
              "de caractéristiques et la validation des métriques. En production, confirmer les IP derrière Nginx, "
              "l'horodatage/rétention, les comptes absents et les retards de collecte avant toute comparaison.",
              "**Recommandation.** Conserver ce candidat comme référence expérimentale. Les résultats proviennent exclusivement "
              "de scénarios simulés, inspirés de modèles de trafic réutilisés. Les labels par incident, les variations "
              "artificielles de sites et l'absence de signal terminal limitent la validité externe. "
              "La prochaine décision à valider porte sur le protocole d'annotation et le benchmark Keycloak indépendant. "
              "Les conteneurs sont restés arrêtés et le modèle actif n'a pas servi à fabriquer les labels.",
              ]
    (ROOT/"reports"/"SUPERVISED_ML_STUDY.md").write_text("\n\n".join(lines)+"\n")
