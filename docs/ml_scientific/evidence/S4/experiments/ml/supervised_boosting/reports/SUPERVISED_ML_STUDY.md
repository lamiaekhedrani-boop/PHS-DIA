# Étude supervisée PHS-DIA

Le protocole a retenu **M4_GB_top10** sur le benchmark D3. Le seuil figé de V1 vaut `0.73020035`. Le test final porte exclusivement sur V1.

## Nettoyage et ressources

Le commit local `29c627c` conserve 58 fichiers légers RBA, dont les rapports et résultats défavorables. Le nettoyage ciblé a retiré 98 fichiers générés, libérant 5,838,245,888 octets alloués. Le [manifeste des chemins](../results/rba_cleanup.json) recense l'archive rba-dataset.zip, les deux bases et les CSV intermédiaires D1 à D5, les scores D4, les modèles locaux, le cache RBA et la base de vérification temporaire. L'étude lisait le CSV brut dans le ZIP. L'environnement Python est réutilisé.

Le poste dispose de 14 Gio de RAM, 10 Gio disponibles avant lancement, de 4 Gio de swap inutilisé et d'un Intel i5-1145G7 à 4 cœurs et 8 threads. Le disque du projet est passé de 41 à 47 Gio disponibles. L'étude utilise Python 3.12.3, Scikit-learn 1.8.0, NumPy 2.5.5, pandas 2.3.3 et Matplotlib 3.10.8. Les bibliothèques numériques sont limitées à deux threads. Les fits sont séquentiels.

Génération 49.32 s, pic RSS 138.8 Mio. Comparaison 59.02 s, temps CPU 59.68 s, pic RSS 216.2 Mio sur un budget de 1024 Mio. Pic D4 185.1 Mio et pic D5 182.0 Mio.

## Génération et partitions

Le générateur UEBA précédent est réutilisé avec des profils bureau, garde et mobile, et quatre rôles tirés séparément. Les anciens scénarios liaient parfois trop fortement les tentatives, l'heure ou l'IP à la classe. Le rendu ajoute un bruit commun sur le résultat, réutilise les mêmes mécanismes IP dans les deux classes et étire une partie des sessions combinées sur plusieurs fenêtres. Les incidents indiscernables sont échantillonnés parmi les sessions ordinaires, avec la même loi d'observables. Leur statut relève du scénario et reste inaccessible au modèle. Les sessions rares légitimes peuvent cumuler des erreurs, des rotations ou des horaires inhabituels. Les scénarios de faible volume restent proches de l'activité ordinaire. Les variations D5 favorisent les profils de garde et mobiles, augmentent le partage NAT et décalent les profils mobiles d'une heure.

Chaque cohorte a un préfixe de 14 jours et 28 jours évaluables. Les historiques sont établis avant tirage sans remplacement. Les comptes, incidents et événements sont séparés entre cohortes. Les périodes ne se chevauchent pas. Les espaces IP réapparaissent dans plusieurs cohortes indépendantes, sans transport de contexte. Dans une cohorte, les sites ont des espaces IP distincts. Les rôles, sites, profils et identifiants servent aux contrôles et diagnostics. Le modèle reçoit uniquement des caractéristiques numériques. Les annotations sont attribuées aux événements d'un incident simulé. Plusieurs événements du même incident restent dépendants.

Les quatre notebooks ont été exécutés en 11.28 s. Cinq tests techniques vérifient la causalité, les groupes, les empreintes de données, le budget mémoire et de fits, la calibration et le gel du test.

| Jeu | Graine | Normales | Anomalies | Comptes | Incidents | Sites | Période UTC |
|---|---:|---:|---:|---:|---:|---:|---|
| D1 | 421 | 3350 | 3250 | 240 | 3249 | 30 | 2023-01-15 — 2023-02-11 |
| D2 | 715 | 670 | 650 | 90 | 863 | 12 | 2023-03-15 — 2023-04-11 |
| D3 | 182 | 670 | 650 | 90 | 828 | 12 | 2023-05-15 — 2023-06-11 |
| D4a | 297 | 670 | 650 | 90 | 834 | 12 | 2023-07-15 — 2023-08-11 |
| D4b | 818 | 3800 | 200 | 130 | 1720 | 17 | 2023-09-15 — 2023-10-12 |
| D5a | 623 | 670 | 650 | 90 | 845 | 12 | 2023-11-15 — 2023-12-12 |
| D5b | 995 | 335 | 325 | 65 | 489 | 9 | 2024-01-15 — 2024-02-12 |
| D5c | 564 | 670 | 650 | 90 | 843 | 12 | 2024-03-15 — 2024-04-11 |

Statistiques par scénario, rôle, profil, médianes et SHA-256 dans [datasets.json](../results/datasets.json). Les [statistiques D1](../results/descriptive_d1.csv) décrivent les lignes après tirage stratifié.

## Contrat et sélection de caractéristiques

Le contrat causal disponible après authentification réutilise l'extracteur RBA. Soit H(w) l'historique du compte dans [t−w,t), A le nombre de lignes, F le nombre d'échecs et e l'indicatrice d'échec courant. Les événements qui partagent le même instant voient le même historique. L'événement courant contribue uniquement selon les termes explicites ci-dessous. L'horodatage est UTC.

| Famille | Définition |
|---|---|
| Tentatives et échecs | A(w)+1 et F(w)+e pour 10 min, 1 h et 24 h. |
| Ratios et série | failure_rate_10min = (F(10 min)+e)/(A(10 min)+1). activity_ratio = (A(10 min)+1)/(A(24 h)+1). consecutive_failures compte la suite récente d'échecs sur 30 jours, courant inclus. historical_failure_rate = F(30 j)/A(30 j) sans l'événement courant. |
| Horloge | Heure UTC h, jour de semaine, sinus et cosinus de 2πh/24, écart absolu à l'heure moyenne des 30 derniers jours. |
| Historique | Âge de l'événement précédent en secondes, nombre de lignes et durée entre t et le plus ancien événement disponible sur 30 jours. |
| IP du compte | unusual_ip signale une IP absente des succès antérieurs sur 30 j si des succès existent. ip_frequency est la fraction de ces succès depuis l'IP courante. ip_change compare à la dernière tentative. unique_ips_24h compte l'union des IP des 24 h antérieures et de l'IP courante. |
| Contexte réseau | users_per_ip_10min compte les comptes distincts vus à la même IP dans [t−10 min,t), plus le compte courant s'il est disponible. Les sites rendent ce contexte indépendant entre folds. |
| Valeurs absentes | Les deux indicateurs signalent l'absence du compte ou de l'IP. Un compte inconnu ne partage pas une histoire commune. Sans historique ou IP, les ratios, durées et signaux dépendants reçoivent zéro lorsque non définis. |

L'arbre utilise l'impureté Gini G = 1 − Σ p². La baisse d'impureté pondérée choisit le seuil et contribue à l'importance. La profondeur maximale vaut 4 et une feuille a au moins 20 lignes. La forêt et deux permutations par variable sur un sous-pli groupé contrôlent le classement. L'importance Gini peut favoriser les variables ayant de nombreux seuils. La permutation peut sous-estimer des variables substituables.

Chaque fold externe calcule son classement sur le seul entraînement. Le rang agrège l'arbre, la forêt et deux fois le rang de permutation, avec des rangs moyens en cas d'égalité. Le modèle D1 utilise le classement moyen des cinq folds, puis la liste de variables est figée. L'arbre visualisé est un ajustement de diagnostic sur un sous-pli distinct extrait de D1.

Variables de tête du consensus : failure_rate_10min, failures_1h, ip_frequency, time_since_last_attempt, failures_10min, failures_24h, attempts_10min, historical_failure_rate, attempts_1h, unusual_ip. Les variables effectivement retenues pour V1 sont failure_rate_10min, failures_1h, ip_frequency, time_since_last_attempt, failures_10min, failures_24h, attempts_10min, historical_failure_rate, attempts_1h, unusual_ip. [Arbre Gini](../results/arbre.png) · [Classement et stabilité](../results/ranking.csv) · [Corrélations de Spearman](../results/correlations.png) · [Importances D1](../results/feature_importance_d1.csv)

## Cross-validation et benchmark

Les cinq folds StratifiedGroupKFold isolent les sites, donc aussi les comptes, incidents et contextes IP qui leur appartiennent. Les validations contiennent 1275, 1395, 1366, 1257, 1307 lignes. La CV mesure un transfert entre sites issus de la même période synthétique. Les cohortes ultérieures mesurent le transfert chronologique. Le seuil CV vaut 0,5 pour les probabilités et celui de l'offset de contamination pour Isolation Forest. Les candidats réajustés sur D1 sont ensuite calibrés exclusivement sur D2. Le seuil strict conserve les égalités du côté sans alerte lorsque leur inclusion ferait dépasser le budget. La standardisation logistique est ajustée dans chaque fold.

Budget appliqué de **79 fits**. 55 fits candidats et 10 fits de sélection sur les folds, 11 fits candidats et 2 diagnostics sur D1, puis 1 fit V2. Isolation Forest reçoit deux panels de même taille au sein de chaque fold ou phase, avec 5 % et 50 % d'anomalies synthétiques sélectionnées sans remplacement. Les labels servent seulement à former ces deux panels. Les métriques train de ces références portent sur tout le train externe, dont une partie n'a pas servi au fit.

| Candidat | Accuracy CV | Rappel CV | Précision CV | F1 CV | AP CV | ROC-AUC CV | AP train | Fit CV moyen | Rappel D3 | FPR D3 | F1 D3 | F2 D3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M0_Dummy | 50,78 % ± 2,19 % | 0,00 % ± 0,00 % | indéf. | 0,00 % ± 0,00 % | 49,22 % ± 2,19 % | 50,00 % ± 0,00 % | 49,24 % | 0.002 s | 0,00 % | 0,00 % | 0,00 % | 0,00 % |
| M1_IF_5pct | 57,71 % ± 1,57 % | 19,14 % ± 2,78 % | 78,89 % ± 2,65 % | 30,74 % ± 3,63 % | 67,02 % ± 2,13 % | 66,43 % ± 0,92 % | 67,69 % | 0.160 s | 19,23 % | 5,82 % | 30,71 % | 22,61 % |
| M1_IF_50pct | 54,19 % ± 1,39 % | 8,82 % ± 2,07 % | 81,78 % ± 5,06 % | 15,87 % ± 3,36 % | 62,99 % ± 2,68 % | 62,21 % ± 1,32 % | 63,00 % | 0.158 s | 15,69 % | 4,78 % | 26,02 % | 18,65 % |
| M2_Arbre | 69,22 % ± 2,74 % | 66,01 % ± 6,20 % | 69,94 % ± 4,34 % | 67,74 % ± 3,71 % | 71,61 % ± 3,01 % | 73,73 % ± 2,83 % | 74,54 % | 0.037 s | 13,38 % | 1,49 % | 23,29 % | 16,13 % |
| M3_Foret | 69,83 % ± 2,02 % | 64,79 % ± 3,43 % | 71,42 % ± 4,23 % | 67,84 % ± 2,43 % | 76,87 % ± 3,07 % | 76,06 % ± 2,44 % | 83,82 % | 0.604 s | 29,08 % | 5,37 % | 43,20 % | 33,45 % |
| M4_GB_historique | 68,20 % ± 1,83 % | 62,37 % ± 5,13 % | 70,07 % ± 4,35 % | 65,79 % ± 2,57 % | 74,36 % ± 2,73 % | 74,37 % ± 2,22 % | 77,70 % | 0.419 s | 25,69 % | 5,67 % | 39,06 % | 29,77 % |
| M4_GB_top5 | 69,89 % ± 2,31 % | 64,34 % ± 2,60 % | 71,81 % ± 5,52 % | 67,75 % ± 2,62 % | 77,51 % ± 3,29 % | 75,71 % ± 2,28 % | 82,09 % | 0.818 s | 32,62 % | 4,93 % | 47,37 % | 37,26 % |
| M4_GB_top10 | 69,42 % ± 1,59 % | 63,25 % ± 3,69 % | 71,44 % ± 3,85 % | 67,00 % ± 2,53 % | 77,37 % ± 3,12 % | 75,62 % ± 2,38 % | 84,23 % | 1.463 s | 32,62 % | 4,48 % | 47,53 % | 37,30 % |
| M4_GB_toutes | 69,73 % ± 1,73 % | 63,55 % ± 3,61 % | 71,83 % ± 4,33 % | 67,33 % ± 2,54 % | 76,49 % ± 2,79 % | 75,07 % ± 2,40 % | 86,13 % | 2.565 s | 35,08 % | 6,57 % | 49,46 % | 39,69 % |
| M4_GB_reg_top10 | 70,09 % ± 1,79 % | 65,54 % ± 3,33 % | 71,47 % ± 4,28 % | 68,27 % ± 2,34 % | 77,16 % ± 3,11 % | 75,93 % ± 2,31 % | 79,20 % | 1.045 s | 31,23 % | 5,07 % | 45,77 % | 35,78 % |
| M5_Logistique | 69,28 % ± 2,03 % | 61,81 % ± 4,00 % | 71,96 % ± 4,23 % | 66,38 % ± 2,71 % | 76,28 % ± 3,20 % | 75,13 % ± 2,74 % | 77,38 % | 0.039 s | 30,46 % | 6,27 % | 44,49 % | 34,86 % |

5 candidats respectent le FPR de 5 % sur D3. Le meilleur F1 D3 tous seuils D2 confondus est M4_GB_toutes et le meilleur F2 est M4_GB_toutes. La décision primaire maximise le rappel parmi les candidats sous la contrainte, puis F2 et précision en cas d’égalité. Les écarts d'AP train/validation quantifient l'optimisme sur D1, en particulier pour les modèles plus flexibles. Les écarts-types décrivent les cinq folds et ne constituent pas des intervalles de confiance. [Scores détaillés des folds](../results/cv_folds.csv) · [D2 et D3](../results/candidates.json)

## Tests finaux D4a et D4b

Le même score et seuil scellés sont appliqués aux deux jeux. Les jeux sont issus de cohortes distinctes, ce qui fait varier la composition des incidents en plus de la prévalence. À TPR et FPR fixes, la précision vaut TPR×π/(TPR×π+FPR×(1−π)). À 5 % de prévalence, les non-anomalies sont plus nombreuses et peuvent dominer les alertes même si leur taux d'alerte reste faible.

| Période | accuracy | precision | recall | f1 | f2 | balanced_accuracy | fpr | fnr | ap | roc_auc | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D4a | 64,62 % | 86,45 % | 33,38 % | 48,17 % | 38,06 % | 64,15 % | 5,07 % | 66,62 % | 75,75 % | 73,78 % | 636 / 34 / 433 / 217 |
| D4b | 90,22 % | 21,99 % | 37,50 % | 27,73 % | 32,87 % | 65,25 % | 7,00 % | 62,50 % | 23,47 % | 72,52 % | 3534 / 266 / 125 / 75 |

D4a présente les objectifs manqués suivants : recall, f1, fpr.

| Scénario | Classe simulée | Lignes | Alertes | Taux |
|---|---:|---:|---:|---:|
| activite_repartie | 1 | 76 | 69 | 90,79 % |
| combine | 1 | 69 | 15 | 21,74 % |
| connexion_indiscernable | 1 | 39 | 1 | 2,56 % |
| faible_volume | 1 | 83 | 9 | 10,84 % |
| ordinaire | 0 | 536 | 20 | 3,73 % |
| rafale | 1 | 383 | 123 | 32,11 % |
| rare_legitime | 0 | 134 | 14 | 10,45 % |

D4b présente les objectifs manqués suivants : recall, precision, f1, fpr.

| Scénario | Classe simulée | Lignes | Alertes | Taux |
|---|---:|---:|---:|---:|
| activite_repartie | 1 | 23 | 18 | 78,26 % |
| combine | 1 | 22 | 9 | 40,91 % |
| connexion_indiscernable | 1 | 11 | 0 | 0,00 % |
| faible_volume | 1 | 32 | 5 | 15,62 % |
| ordinaire | 0 | 2979 | 109 | 3,66 % |
| rafale | 1 | 112 | 43 | 38,39 % |
| rare_legitime | 0 | 821 | 157 | 19,12 % |

Sur D4b, les anomalies à faible volume ne produisent que 5 alertes pour 32 événements. Les sessions rares légitimes génèrent 157 des 266 faux positifs. Les connexions indiscernables déclenchent 0 alertes pour 11 événements. Un prédicteur toujours négatif obtiendrait 95 % d'accuracy sur D4b, avec zéro incident détecté.

Le taux d'alerte des sessions rares légitimes est une erreur. Celui des incidents à faible volume est un rappel conditionnel. Les connexions indiscernables résultent volontairement de la même loi observable que des sessions ordinaires. Sans renseignement sur l'identité réelle, le terminal ou la suite de l'incident, une bonne séparation stable de ces sessions est impossible. Les courbes PR suivent une baseline de prévalence propre au panel. [Courbes ROC et PR](../results/roc_pr.png)

## Réentraînement et intégration PHS-DIA

V2 réutilise la recette et les colonnes V1, est entraîné sur D5a puis calibré sur D5b. Le fitting V2 a pris 0.403 s. Son seuil passe de `0.73020035` à `0.76045525`. La décision est **rejet simulé**. Le critère demande un rappel D5c strictement supérieur, un FPR D5c ≤ 5 %, et une non-régression du rappel et du budget FPR sur D3. D3 est un contrôle historique déjà utilisé pour choisir V1, avec un biais possible en faveur de V1.

| Test | Version | Rappel | Précision | F1 | FPR |
|---|---|---:|---:|---:|---:|
| D3 | V1 | 32,62 % | 87,60 % | 47,53 % | 4,48 % |
| D3 | V2 | 26,77 % | 80,18 % | 40,14 % | 6,42 % |
| D5c | V1 | 37,23 % | 86,74 % | 52,10 % | 5,52 % |
| D5c | V2 | 34,92 % | 83,15 % | 49,19 % | 6,87 % |

### Labels en exploitation

**A. Annotation humaine.** Constituer un jeu versionné à partir de dossiers d'incident et de revues sécurité. Échantillonner aussi les événements sans alerte pour estimer les omissions. Conserver la provenance, les désaccords et les cas non résolus. Les labels synthétiques de D5a illustrent cette entrée mais ne valident pas sa disponibilité.

**B. Isolation Forest.** Conserver un composant qui apprend sur des journaux non annotés avec une politique de dérive, de rétention et de contrôle humain. Un quantile de score peut régler le budget d'alertes. Il ne mesure pas le rappel sans vérité terrain.

**C. Hybride.** Utiliser les règles déterministes pour les contrôles connus, Isolation Forest pour les changements de comportement et un modèle supervisé pour les motifs confirmés. Tester la fusion sur un jeu indépendant et mesurer la charge d'alertes cumulée. Les scores de V1, LOGIN_ERROR et LOGIN restent des informations observables et ne deviennent pas des labels d'incident.

EF-49 et EF-50 du SRS définissent un import synthétique CSV et le lancement du pipeline. EF-51 prévoit des métriques train/test, EF-52 conserve l'approbation explicite ADMIN_SYS et EF-53 le versionnage. Le SDD §5 et sa figure 7 spécifient Isolation Forest et une colonne is_anomaly utilisée uniquement pour évaluer. Un modèle supervisé impose d'amender la phase de fitting, la provenance des annotations, le contrat de caractéristiques et la validation des métriques. En production, confirmer les IP derrière Nginx, l'horodatage/rétention, les comptes absents et les retards de collecte avant toute comparaison.

**Recommandation.** Conserver ce candidat comme référence expérimentale. Les résultats proviennent exclusivement de scénarios simulés, inspirés de modèles de trafic réutilisés. Les labels par incident, les variations artificielles de sites et l'absence de signal terminal limitent la validité externe. La prochaine décision à valider porte sur le protocole d'annotation et le benchmark Keycloak indépendant. Les conteneurs sont restés arrêtés et le modèle actif n'a pas servi à fabriquer les labels.
