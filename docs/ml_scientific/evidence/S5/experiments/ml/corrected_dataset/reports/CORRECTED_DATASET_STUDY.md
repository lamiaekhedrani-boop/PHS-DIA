# Correction ciblée du générateur synthétique PHS-DIA

Branche `experiment/ml-corrected-dataset`, base `1efe6a4`. Analyse initiale dans [DATASET_ANALYSIS.md](../../../../../S4/experiments/ml/supervised_boosting/reports/DATASET_ANALYSIS.md). Les anciennes études, leurs données, leurs modèles et leurs résultats ont été conservés. Les nouveaux artefacts expérimentaux sont dans ce répertoire.

## Protocole contrôlé

**L’expérience appariée isole l’effet conjoint des deux corrections de caractéristiques.** Le bras avant conserve le remappage IP et la distance horaire linéaire de 1efe6a4. Le bras après utilise le nouveau remappage et la distance circulaire. Les deux bras observent les mêmes événements, utilisateurs, incidents, statuts, instants, scénarios, bruit, prévalences et identifiants d’échantillonnage. Les nouveautés de simulation sont communes. Ce protocole ne mesure ni l’effet isolé de chaque correctif ni celui de chaque modification du générateur. L’étude archivée est présentée séparément comme repère, car elle n’a ni ces cohortes ni cette calibration ni ces flux complets.

Les sites sont disjoints au sein d’une cohorte. Les cohortes couvrent des périodes distinctes et utilisent des comptes et incidents distincts. Les IP numériques peuvent être réutilisées entre cohortes. Il n’y a aucun état d’historique transféré entre elles. Chaque cohorte possède 30 jours nominaux de warm-up et 36 jours nominaux évaluables, avec des débordements temporels autorisés jusqu’à la dernière tentative d’un incident. Les historiques et fenêtres sont calculés avant tirage. D1 fournit le fitting V1 et D2 le seuil V1. D3 est le benchmark historique. D4a et D4b sont deux tests complets indépendants. D5a fournit le fitting V2, D5b le seuil V2 et D5c le test de réentraînement. Les alertes D3, D4 et D5c sont calculées à partir de seuils déjà fixés. Le budget cible de validation est de 5 % de FPR, avec score strictement supérieur au seuil.

## Corrections et paramètres

1. **IP.** Le remappage corrigé utilise `198.18.site.(10+2×rang_local+canal)` pour les deux IP régulières, avec rang local 0–7 et canal 0 ou 1. Les IP ponctuelles utilisent `198.19.site.octet`. Le NAT volontaire utilise `198.18.site.1`. La probabilité de NAT par session reste 23 %, puis 36 % en D5. Le bras avant conserve `198.18.site.(10+dernier_octet modulo 220)` hors NAT, ce qui effaçait le canal régulier.

2. **Heure.** Le contrat après utilise les heures UTC des événements antérieurs dans [t−30 j,t). Pour chaque heure h, θ = 2πh/24. La moyenne circulaire vaut atan2(Σ sin θ, Σ cos θ). La distance est la valeur absolue de la différence angulaire ramenée dans [−π,π), puis convertie en heures. Elle est nulle lorsque l’historique est vide ou le vecteur moyen presque nul. L’exemple 23 h, 1 h, puis 0 h donne une distance de 0 h en circulaire et de 12 h en linéaire. Les heures restent discrètes comme dans la recette d’origine.

3. **Bruit.** L’issue est remplacée par un tirage uniforme LOGIN ou LOGIN_ERROR avec une probabilité de base q et une seconde chance r réservée aux sessions rares légitimes. Pour ce scénario la probabilité totale de remplacement vaut q+(1−q)r. Un remplacement ne change pas forcément l’issue. Les niveaux fixés sont bas (0 %, 0 %), référence (10 %, 12 %, issus de 1efe6a4), haut (20 %, 24 %). Les tirages sont appariés. Les modèles et seuils sont entraînés seulement au niveau référence. La sensibilité mesure un changement de bruit à l’évaluation, sans choisir un niveau sur les performances. Elle n’estime pas la robustesse à un réentraînement avec chaque bruit.

4. **Sessions.** Le rythme reste fondé sur bureau, garde, mobile, la propension d’activité U[0,58 ; 0,94], la cadence U[1,8 ; 4,5] et la propension d’échec U[0,07 ; 0,22]. Le nombre de sessions d’un jour actif est 1 + Bernoulli(p) + Bernoulli(p/3), avec p individuel U[0,20 ; 0,65]. La deuxième session est décalée de ±3 à ±6 heures, la troisième de +7 à +10 heures sur l’horloge nominale. La réduction modulo 24 peut changer leur ordre effectif. Les intervalles ordinaires restent uniformes de 12 à 90 s. Les rôles restent descriptifs.

5. **Incidents.** Chaque session éligible a une probabilité nominale positive de 1 % ou 5 % selon la cohorte. Après ce tirage, les poids rafale / faible volume / combinée / répartie / indiscernable sont 30 / 30 / 16,5 / 13,5 / 10 %. Les paramètres de volume, d’heure, de risque d’échec et d’IP ponctuelle des scénarios précédents sont repris. L’activité répartie comporte au moins deux tentatives et s’étend sur 1 à 3 jours de décalage, sous le même identifiant d’incident. Une session indiscernable garde le mécanisme observable de l’ordinaire. Les labels proviennent des scénarios. La classe observable exclut les indiscernables.

6. **Audit.** Les fichiers `data/D*_raw.csv.gz` conservent les identifiants d’événement, d’incident et de compte synthétique, site, IP avant et après, temps, scénario, label, warm-up, NAT, canal, probabilités et tirages d’issue, ainsi que les types LOGIN/LOGIN_ERROR pour chaque bruit. Les CSV dérivés conservent les 25 caractéristiques et les mêmes identifiants. Le manifeste enregistre paramètres et empreintes des données brutes et des dérivées. Ces fichiers locaux sont ignorés par Git. [Configuration](../config.json) · [Manifeste](../results/datasets.json) · [Générateur et extracteur](../src/generator.py)

## Prévalence avant échantillonnage

244,249 événements bruts et 140,371 événements après warm-up ont été conservés. La probabilité nominale concerne les sessions. La prévalence par événement est différente, notamment parce que les rafales produisent davantage de tentatives et que les incidents durent parfois plusieurs jours.

| Jeu | Graine | IP uniques avant → après | Bruts | Comptes | Sites | Évaluables | Nominal sessions | Positifs | Prévalence événements | Incidents positifs | Prévalence incidents | Positifs observables |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 15421 | 565 → 749 | 51270 | 170 | 22 | 29598 | 5,00 % | 1667 | 5,63 % | 353 | 4,76 % | 1526 |
| D2 | 15715 | 242 → 333 | 23206 | 80 | 10 | 13451 | 5,00 % | 816 | 6,07 % | 179 | 5,22 % | 775 |
| D3 | 15182 | 244 → 329 | 22416 | 80 | 10 | 13003 | 5,00 % | 707 | 5,44 % | 160 | 4,73 % | 656 |
| D4a | 15297 | 282 → 387 | 28952 | 100 | 13 | 16417 | 1,00 % | 243 | 1,48 % | 42 | 1,00 % | 222 |
| D4b | 15818 | 321 → 427 | 30324 | 100 | 13 | 17644 | 5,00 % | 988 | 5,60 % | 221 | 4,90 % | 920 |
| D5a | 15623 | 365 → 495 | 38276 | 130 | 17 | 22054 | 5,00 % | 1291 | 5,85 % | 291 | 5,06 % | 1162 |
| D5b | 15995 | 206 → 281 | 20757 | 70 | 9 | 11895 | 5,00 % | 685 | 5,76 % | 155 | 5,16 % | 640 |
| D5c | 15564 | 283 → 390 | 29048 | 100 | 13 | 16309 | 1,00 % | 247 | 1,51 % | 56 | 1,33 % | 222 |

Les 670 normales et 650 anomalies de D1 et D5a ont été obtenues sans duplication, après calcul de toutes les features. Isolation Forest applique ensuite le même sous-échantillonnage de recette que l’ancienne étude, sur 705 lignes par fit, avec 5 % ou 50 % d’anomalies désignées pour former le panel. L’ajustement ne reçoit pas les labels. Gradient Boosting utilise les 1 320 lignes et les dix variables déjà retenues sur 1efe6a4, dont ni hour_deviation ni users_per_ip_10min. L’effet direct de la circularité ne concerne donc que les Isolation Forest dans cette comparaison. Gradient Boosting peut être affecté par les variables IP conservées. Hyperparamètres réutilisés : Isolation Forest 60 arbres, max_samples=256, contamination=0,05, n_jobs=1. Gradient Boosting 100 arbres, learning_rate=0,1, max_depth=3, min_samples_leaf=10. Graine 42.

## Distributions, constantes et collisions

| Panel | Bras | Constantes | Paires avec ρ absolu ≥ 0,90 | Collisions 25 features | Collisions top 10 |
|---|---|---|---|---|---|
| D1 | apres | missing_subject, missing_ip | 3 | 0 (0 lignes) | 0 (0 lignes) |
| D1 | avant | missing_subject, missing_ip | 3 | 0 (0 lignes) | 0 (0 lignes) |
| D4a | apres | missing_subject, missing_ip | 3 | 0 (0 lignes) | 0 (0 lignes) |
| D4a | avant | missing_subject, missing_ip | 3 | 0 (0 lignes) | 0 (0 lignes) |
| D4b | apres | missing_subject, missing_ip | 3 | 1 (2 lignes) | 1 (2 lignes) |
| D4b | avant | missing_subject, missing_ip | 3 | 1 (2 lignes) | 1 (2 lignes) |

Une collision signifie qu’un vecteur float32 identique contient des labels opposés. L’intersection des distributions par caractéristique est estimée sur les fréquences discrètes ou sur au plus 20 classes de quantiles communs. Ce chevauchement est marginal. [Distributions complètes](../results/distributions.csv) · [Paires redondantes](../results/redundancies.csv) · [Collisions](../results/collisions.csv)

| Feature D1 | Bras | Moyenne | Max. | Médiane normale | Médiane anormale | Chevauchement |
|---|---|---|---|---|---|---|
| hour_deviation | avant | 4,22 | 20,00 | 3,28 | 3,81 | 89,20 % |
| hour_deviation | apres | 3,35 | 11,98 | 2,69 | 3,22 | 86,03 % |
| ip_change | avant | 0,10 | 1,00 | 0,00 | 0,00 | 96,72 % |
| ip_change | apres | 0,13 | 1,00 | 0,00 | 0,00 | 96,66 % |
| ip_frequency | avant | 0,60 | 1,00 | 0,70 | 0,67 | 82,57 % |
| ip_frequency | apres | 0,48 | 1,00 | 0,55 | 0,36 | 82,42 % |
| unusual_ip | avant | 0,01 | 1,00 | 0,00 | 0,00 | 95,41 % |
| unusual_ip | apres | 0,01 | 1,00 | 0,00 | 0,00 | 95,27 % |
| users_per_ip_10min | avant | 1,01 | 2,00 | 1,00 | 1,00 | 99,97 % |
| users_per_ip_10min | apres | 1,01 | 2,00 | 1,00 | 1,00 | 99,97 % |
| failure_rate_10min | avant | 0,22 | 1,00 | 0,00 | 0,43 | 68,34 % |
| failure_rate_10min | apres | 0,22 | 1,00 | 0,00 | 0,43 | 68,34 % |

## Résultats V1 sur séquences complètes

On distingue métriques par événement et par incident. Un incident est détecté dès sa première tentative alertée. Le délai est mesuré depuis sa première tentative enregistrée dans le flux jusqu’à l’alerte, et résumé parmi les incidents détectés. La proportion détectée en dix minutes, calculée en incluant les non-détectés via le dénominateur complet, est dans les résultats détaillés. Pour les épisodes, les alertes d’un même compte distantes d’au plus 30 minutes sont regroupées transitivement. Un faux épisode ne contient aucune alerte sur une tentative réellement positive. Le dénominateur est le nombre de jours calendaires UTC couverts par le flux.

| Recette et bras | Panel | Rappel événements tous | Rappel événements observables | Précision | FPR | AP | Rappel incidents tous | Rappel incidents observables | Délai médian s | Délai P90 s | Faux épisodes/j |
|---|---|---|---|---|---|---|---|---|---|---|---|
| avant_IF_5pct | D3 | 20,79 % | 22,10 % | 19,02 % | 5,09 % | 14,51 % | 38,12 % | 41,84 % | 0,00 | 264,00 | 10,55 |
| avant_IF_5pct | D4a | 23,46 % | 25,68 % | 6,59 % | 5,00 % | 4,72 % | 40,48 % | 45,95 % | 152,00 | 334,20 | 15,33 |
| avant_IF_5pct | D4b | 21,46 % | 22,61 % | 21,61 % | 4,62 % | 15,74 % | 36,20 % | 38,81 % | 0,00 | 332,10 | 13,08 |
| avant_IF_50pct | D3 | 14,43 % | 15,09 % | 13,80 % | 5,18 % | 10,80 % | 36,25 % | 39,01 % | 0,00 | 289,40 | 12,08 |
| avant_IF_50pct | D4a | 12,76 % | 13,96 % | 3,67 % | 5,03 % | 2,77 % | 35,71 % | 40,54 % | 0,00 | 447,60 | 16,58 |
| avant_IF_50pct | D4b | 16,80 % | 17,50 % | 16,84 % | 4,92 % | 11,74 % | 37,56 % | 40,30 % | 0,00 | 475,20 | 15,21 |
| avant_GB_top10 | D3 | 24,05 % | 25,91 % | 25,37 % | 4,07 % | 19,36 % | 35,00 % | 39,72 % | 0,00 | 271,00 | 5,68 |
| avant_GB_top10 | D4a | 32,92 % | 36,04 % | 10,51 % | 4,21 % | 12,96 % | 45,24 % | 51,35 % | 170,00 | 329,40 | 7,92 |
| avant_GB_top10 | D4b | 26,62 % | 28,59 % | 25,51 % | 4,61 % | 21,14 % | 33,03 % | 36,32 % | 111,00 | 318,00 | 7,95 |
| apres_IF_5pct | D3 | 19,09 % | 20,43 % | 17,67 % | 5,12 % | 14,48 % | 36,25 % | 40,43 % | 0,00 | 414,80 | 10,79 |
| apres_IF_5pct | D4a | 23,46 % | 25,68 % | 6,48 % | 5,09 % | 5,09 % | 40,48 % | 45,95 % | 170,00 | 391,40 | 14,81 |
| apres_IF_5pct | D4b | 22,37 % | 23,91 % | 21,50 % | 4,85 % | 16,49 % | 36,65 % | 39,80 % | 0,00 | 358,00 | 12,74 |
| apres_IF_50pct | D3 | 12,73 % | 13,57 % | 13,06 % | 4,87 % | 10,52 % | 32,50 % | 36,17 % | 0,00 | 267,90 | 12,05 |
| apres_IF_50pct | D4a | 12,76 % | 13,96 % | 3,75 % | 4,92 % | 2,89 % | 35,71 % | 40,54 % | 0,00 | 385,00 | 17,08 |
| apres_IF_50pct | D4b | 16,19 % | 16,74 % | 17,17 % | 4,63 % | 12,01 % | 35,75 % | 37,81 % | 0,00 | 433,80 | 14,92 |
| apres_GB_top10 | D3 | 22,77 % | 24,54 % | 24,58 % | 4,02 % | 19,80 % | 35,62 % | 40,43 % | 83,00 | 299,40 | 5,76 |
| apres_GB_top10 | D4a | 31,69 % | 34,68 % | 9,62 % | 4,47 % | 9,62 % | 40,48 % | 45,95 % | 175,00 | 335,80 | 8,61 |
| apres_GB_top10 | D4b | 27,83 % | 29,89 % | 26,29 % | 4,63 % | 20,92 % | 33,48 % | 36,82 % | 136,00 | 364,70 | 8,05 |

L’évaluation des événements observables retire les positifs indiscernables de son dénominateur et ne les requalifie pas en normales. Le seuil est le même pour les deux vues. Le rappel par incident est calculé sans dupliquer les tentatives. Les détails des matrices, courbes résumées par AP et AUC, scénarios, délais et seuils de validation sont dans [comparison.json](../results/comparison.json).

Pour Gradient Boosting Top 10, le bras corrigé perd 1,23 point de rappel événementiel et 4,76 points de rappel par incident sur D4a. Il gagne 1,21 point de rappel événementiel et 0,45 point de rappel par incident sur D4b. Les faux épisodes passent de 7,92 à 8,61 par jour sur D4a et de 7,95 à 8,05 sur D4b. Les corrections rétablissent la sémantique des caractéristiques, avec des effets de performance mixtes. Isolation Forest à 5 % garde le même rappel événementiel D4a et dépasse légèrement le budget de FPR après correction.

### Comparaison avec l’archive 1efe6a4

| Recette historique | Panel archivé | Rappel | Précision | FPR |
|---|---|---|---|---|
| M1_IF_5pct | D3 équilibré | 19,23 % | 76,22 % | 5,82 % |
| M1_IF_50pct | D3 équilibré | 15,69 % | 76,12 % | 4,78 % |
| M4_GB_top10 | D3 équilibré | 32,62 % | 87,60 % | 4,48 % |
| M4_GB_top10 | D4b à 5 % échantillonné | 37,50 % | 21,99 % | 7,00 % |

L’archive n’a testé que le Gradient Boosting choisi sur D4b. Elle ne donne aucun rappel par incident, délai ou faux épisode sur une séquence complète comparable. Les chiffres historiques ne sont pas une estimation de l’effet causal de la correction. [Archive supervisée](../../../../../S4/experiments/ml/supervised_boosting/reports/SUPERVISED_ML_STUDY.md)

### Sensibilité au bruit, seuils de référence inchangés

| Recette corrigée | Panel | Bruit | Rappel événements | FPR | Rappel incidents | Faux épisodes/j |
|---|---|---|---|---|---|---|
| IF_5pct | D4a | low | 24,28 % | 4,22 % | 40,48 % | 13,36 |
| IF_5pct | D4a | reference | 23,46 % | 5,09 % | 40,48 % | 14,81 |
| IF_5pct | D4a | high | 23,05 % | 6,81 % | 40,48 % | 17,75 |
| IF_5pct | D4b | low | 21,66 % | 4,07 % | 36,65 % | 11,26 |
| IF_5pct | D4b | reference | 22,37 % | 4,85 % | 36,65 % | 12,74 |
| IF_5pct | D4b | high | 22,98 % | 6,11 % | 36,65 % | 14,97 |
| IF_50pct | D4a | low | 13,17 % | 4,76 % | 33,33 % | 17,11 |
| IF_50pct | D4a | reference | 12,76 % | 4,92 % | 35,71 % | 17,08 |
| IF_50pct | D4a | high | 12,76 % | 5,69 % | 35,71 % | 18,31 |
| IF_50pct | D4b | low | 15,59 % | 4,59 % | 34,84 % | 15,13 |
| IF_50pct | D4b | reference | 16,19 % | 4,63 % | 35,75 % | 14,92 |
| IF_50pct | D4b | high | 17,71 % | 5,17 % | 36,20 % | 15,97 |
| GB_top10 | D4a | low | 33,74 % | 3,43 % | 40,48 % | 7,08 |
| GB_top10 | D4a | reference | 31,69 % | 4,47 % | 40,48 % | 8,61 |
| GB_top10 | D4a | high | 25,51 % | 6,18 % | 35,71 % | 10,97 |
| GB_top10 | D4b | low | 26,42 % | 3,42 % | 32,58 % | 6,85 |
| GB_top10 | D4b | reference | 27,83 % | 4,63 % | 33,48 % | 8,05 |
| GB_top10 | D4b | high | 25,61 % | 5,86 % | 33,48 % | 10,03 |

| Flux | Bruit | Échecs observés | Issues effectivement modifiées par le bruit |
|---|---|---|---|
| D4a | low | 17,88 % | 0,00 % |
| D4a | reference | 21,39 % | 5,88 % |
| D4a | high | 25,45 % | 11,93 % |
| D4b | low | 17,65 % | 0,00 % |
| D4b | reference | 21,61 % | 5,84 % |
| D4b | high | 25,11 % | 11,60 % |

Sur D4a avec Gradient Boosting corrigé, le FPR passe de 3,43 % à 4,47 %, puis à 6,18 % du niveau bas au niveau haut. Le rappel événementiel descend de 33,74 % à 25,51 %. Le taux réalisé de changement d’issue augmente de 0 % à 11,93 %. Le niveau de référence reste celui du protocole initial malgré les écarts mesurés.

## Réentraînement sur D5

| Recette | Test | Rappel événements | Précision | F1 | FPR | Rappel incidents | Faux épisodes/j |
|---|---|---|---|---|---|---|---|
| avant_IF_5pct_V1 | D3 | 20,79 % | 19,02 % | 19,86 % | 5,09 % | 38,12 % | 10,55 |
| avant_IF_5pct_V1 | D5c | 20,24 % | 4,57 % | 7,46 % | 6,50 % | 41,07 % | 18,65 |
| avant_IF_5pct_V2 | D3 | 21,07 % | 17,59 % | 19,18 % | 5,68 % | 38,75 % | 11,61 |
| avant_IF_5pct_V2 | D5c | 19,03 % | 4,42 % | 7,17 % | 6,33 % | 39,29 % | 16,41 |
| avant_IF_50pct_V1 | D3 | 14,43 % | 13,80 % | 14,11 % | 5,18 % | 36,25 % | 12,08 |
| avant_IF_50pct_V1 | D5c | 16,60 % | 3,60 % | 5,92 % | 6,84 % | 35,71 % | 20,27 |
| avant_IF_50pct_V2 | D3 | 16,55 % | 13,56 % | 14,90 % | 6,07 % | 40,00 % | 12,76 |
| avant_IF_50pct_V2 | D5c | 17,81 % | 4,18 % | 6,77 % | 6,28 % | 35,71 % | 17,32 |
| avant_GB_top10_V1 | D3 | 24,05 % | 25,37 % | 24,69 % | 4,07 % | 35,00 % | 5,68 |
| avant_GB_top10_V1 | D5c | 26,32 % | 8,22 % | 12,52 % | 4,52 % | 32,14 % | 8,38 |
| avant_GB_top10_V2 | D3 | 28,57 % | 21,63 % | 24,62 % | 5,95 % | 43,75 % | 9,24 |
| avant_GB_top10_V2 | D5c | 23,89 % | 6,43 % | 10,14 % | 5,34 % | 32,14 % | 10,05 |
| apres_IF_5pct_V1 | D3 | 19,09 % | 17,67 % | 18,35 % | 5,12 % | 36,25 % | 10,79 |
| apres_IF_5pct_V1 | D5c | 20,65 % | 4,97 % | 8,01 % | 6,07 % | 37,50 % | 16,35 |
| apres_IF_5pct_V2 | D3 | 19,52 % | 17,02 % | 18,18 % | 5,47 % | 36,25 % | 10,68 |
| apres_IF_5pct_V2 | D5c | 21,86 % | 5,30 % | 8,54 % | 6,00 % | 39,29 % | 14,95 |
| apres_IF_50pct_V1 | D3 | 12,73 % | 13,06 % | 12,89 % | 4,87 % | 32,50 % | 12,05 |
| apres_IF_50pct_V1 | D5c | 17,00 % | 4,38 % | 6,96 % | 5,72 % | 33,93 % | 17,46 |
| apres_IF_50pct_V2 | D3 | 16,97 % | 13,97 % | 15,33 % | 6,01 % | 38,75 % | 12,42 |
| apres_IF_50pct_V2 | D5c | 17,41 % | 3,90 % | 6,37 % | 6,60 % | 33,93 % | 17,78 |
| apres_GB_top10_V1 | D3 | 22,77 % | 24,58 % | 23,64 % | 4,02 % | 35,62 % | 5,76 |
| apres_GB_top10_V1 | D5c | 25,10 % | 7,56 % | 11,62 % | 4,72 % | 28,57 % | 9,11 |
| apres_GB_top10_V2 | D3 | 27,02 % | 22,96 % | 24,82 % | 5,21 % | 40,62 % | 8,68 |
| apres_GB_top10_V2 | D5c | 23,08 % | 6,46 % | 10,09 % | 5,14 % | 25,00 % | 11,11 |

Aucun V2 n’est retenu sous le budget D5c de FPR ≤ 5 %. Le Gradient Boosting corrigé passe de 25,10 % à 23,08 % de rappel événementiel et de 4,72 % à 5,14 % de FPR. V2 est une simulation. Le Gradient Boosting utilise les labels synthétiques D5a. Les journaux Keycloak seuls ne fournissent pas ces labels. Le calibrage D5b s’appuie également sur la vérité synthétique disponible. Il faut des annotations indépendantes pour mesurer le rappel en exploitation.

## Ressources, tests et limites

Machine i5-1145G7, quatre cœurs, huit threads et 14 Gio de RAM totale. Environ 9 Gio étaient disponibles au départ. Le budget était de 1024 Mio. La génération et l’extraction ont pris 80,81 s avec 215,54 Mio de pic RSS. La comparaison a pris 16,82 s, dont 16,80 s CPU, avec 293,50 Mio de pic RSS et 12 fits séquentiels. Les données compressées occupent 28,21 Mio. Aucun Docker, aucune activation et aucun accès au modèle applicatif.

Sept tests vérifient le remappage et le NAT intentionnel, le passage de minuit et l’expiration, le contrôle du bruit, les sessions multiples et les incidents multijours, l’isolement des partitions et les tailles équilibrées, la reproduction des features depuis les traces sauvegardées, le délai et les épisodes, ainsi que les empreintes des huit anciens CSV et de l’artefact V1 historique. [Tests](../tests/test_corrected.py) · [Mesures](../results/resources.json)

Les sites sont simulés, les classes viennent de règles de génération et des scénarios restent observationnellement incompatibles avec une séparation parfaite. Les seuils dépendent du changement de population entre fenêtres. Les métriques de délai sont censurées pour les incidents non détectés, et une médiane faible n’implique pas une couverture élevée. Le calcul d’épisodes dépend du regroupement choisi. Les proportions observées sont propres à deux graines de test et à leurs durées, sans intervalle de confiance. Les indicateurs d’IP et de sujet absents demeurent constants parce que cette simulation ne cible pas les journaux partiels. L’évaluation mesure un post-traitement causal par temps d’événement, sans simuler les retards d’ingestion. Le SDD §5 et EF-52 du SRS restent à respecter avant toute modification du pipeline applicatif.

Commandes, depuis ce répertoire avec l’environnement Python 3.12 de l’étude précédente :

```bash
source /tmp/phs-public-venv/bin/activate
python -c 'from src.generator import generate; generate()'
python -m unittest discover -s tests -v
python -c 'from src.study import controlled, diagnostics; controlled(); diagnostics()'
python -m src.report
```
