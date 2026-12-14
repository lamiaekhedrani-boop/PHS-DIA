# Historique comportemental par utilisateur et par IP

**Sélection D3 : XGB_neutre_C.** Son rappel D3 vaut 38,76 %, son FPR 4,83 %. Sur le flux final D4b, le rappel est 30,35 %, la précision 26,60 % et le FPR 5,30 %. Les seuils sont établis exclusivement sur validation.

## Jeux et interventions

Les six flux D1, D2, D3 et D5a/b/c reprennent les événements corrigés et vérifiés par empreinte. D4a et D4b sont générés avec de nouvelles graines indépendantes et les populations n’interviennent dans aucun fitting ni calcul d’importance. Les préfixes d’identifiants D4 désignent des cohortes et peuvent reprendre la même notation que dans les archives. Les tirages et les événements D4 sont nouveaux. Les comptes, sites et incidents sont séparés entre les huit panneaux de cette étude.

D1 entraîne, D2 calibre et reçoit la permutation de diagnostic, D3 choisit le modèle et la meilleure recette par groupe. D4a et D4b évaluent ces recettes figées. D5a entraîne V2, D5b calibre, D5c compare V1 et V2. Les fenêtres sont remplies sur la séquence entière, warm-up inclus, avant toute opération de fitting. Les panels de validation, benchmark et test conservent tous les événements évaluables.

Deux scénarios complètent le support collectif. Par bloc site et semaine, jusqu’à trois sessions de comptes distincts sont placées autour d’un même instant avec un décalage de 0 à 8 min et la même IP NAT. Des sessions ordinaires donnent `nat_legitime`, des sessions déjà positives de rafale, faible volume ou combinée donnent `collectif_suspect`. Les labels par ligne, issues, durées et volumes de chaque session sont conservés, mais les trois sessions partagent un identifiant d’incident. Les regroupements légitimes et suspects utilisent le même mécanisme temporel et réseau. Leur disponibilité dépend de la rareté et du volume d’origine. Ce scénario couvre des coïncidences multi-comptes, avec une topologie NAT simplifiée. Les rares légitimes, les anomalies indiscernables et les activités réparties des cohortes corrigées sont conservées.

| Flux | Graine | Brut | Évaluable | Positifs | Prévalence | Collectifs suspects (incidents) | NAT légitimes (incidents) |
|---|---|---|---|---|---|---|---|
| D1 | 15421 | 51270 | 29598 | 1667 | 5,63 % | 37 | 106 |
| D2 | 15715 | 23206 | 13451 | 816 | 6,07 % | 22 | 52 |
| D3 | 15182 | 22416 | 13003 | 707 | 5,44 % | 15 | 52 |
| D4a | 28297 | 28758 | 16530 | 194 | 1,17 % | 0 | 65 |
| D4b | 28818 | 29902 | 17428 | 1038 | 5,96 % | 25 | 62 |
| D5a | 15623 | 38276 | 22054 | 1291 | 5,85 % | 27 | 83 |
| D5b | 15995 | 20757 | 11895 | 685 | 5,76 % | 18 | 44 |
| D5c | 15564 | 29048 | 16309 | 247 | 1,51 % | 1 | 61 |

Les hypothèses de 1 % et 5 % portent sur les sessions. Le niveau par événement peut varier sans modification des labels. D4a n’a aucun collectif suspect parce que le tirage rare ne forme pas un triplet positif éligible. Il n’évalue donc que les autres incidents. Les collectifs de D4b restent peu nombreux. [Manifestes et volumes](../results/datasets.json)

## Contrats de caractéristiques

| Groupe | Taille | Contenu |
|---|---|---|
| A | 4 | failures_10min, attempts_10min, hour, unusual_ip |
| B | 30 | A et historique natif du compte, nouveaux compteurs utilisateur et deux indicateurs |
| C | 43 | B et historique global IP, dont users_per_ip_10min |

Le contrat précédent fournit déjà les compteurs utilisateur de 10 et 60 min, de 24 h, les indicateurs historiques par compte et l’écart horaire circulaire. `users_per_ip_10min` vient aussi du contrat corrigé. Les formules du socle et sa gestion des données absentes figurent dans les rapports précédents. [Analyse précédente](../../../../../S4/experiments/ml/supervised_boosting/reports/DATASET_ANALYSIS.md) · [Contrat d’heure circulaire](../../../../../S5/experiments/ml/corrected_dataset/reports/CORRECTED_DATASET_STUDY.md)

Pour une clé compte ou adresse et une fenêtre w de 1, 5, 10 ou 60 min, soit N le nombre de tentatives et F le nombre d’échecs dans [t−w,t). Les compteurs de tentatives valent N+1, les compteurs d’échecs F+e, où e indique LOGIN_ERROR pour l’événement courant. Les instants égaux voient le même passé et sont ajoutés en lot. Les clés absentes donnent zéro pour leurs nouveaux compteurs. Une IP présente sans userId garde ses tentatives, avec un cardinal de comptes qui exclut les identifiants inconnus.

| Ajout | Formule |
|---|---|
| user_attempts_1min, user_failures_1min, user_attempts_5min, user_failures_5min | Compte et fenêtres causales ci-dessus |
| ip_attempts_1min, ip_failures_1min, ip_attempts_5min, ip_failures_5min, ip_attempts_10min, ip_failures_10min, ip_attempts_60min, ip_failures_60min | IP et fenêtres causales ci-dessus |
| ip_distinct_users_1min, ip_distinct_users_5min, ip_distinct_users_60min | Cardinal des comptes connus vus depuis l’IP dans la fenêtre, union avec le compte courant connu |
| ip_failure_rate | ip_failures_5min / ip_attempts_5min, zéro sans IP |
| new_ip_since_success | 1 si l’IP actuelle diffère de celle du dernier succès strictement antérieur (au plus 30 jours) et si les deux sont connues |
| failure_then_success | 1 si la tentative courante réussit et que le compte a un échec dans [t−5 min,t) |

`new_ip_since_success` compare au seul dernier succès. `unusual_ip` teste une absence dans l’ensemble des IP de succès antérieurs. Aucun identifiant, IP brute, scénario, paramètre de génération ou label ne fait partie du vecteur.

Le collecteur persiste subject, ip, occurred_at et kind depuis userId, ipAddress, time et type. Les nouvelles caractéristiques utilisent seulement ces champs et l’historique, après réception de l’issue d’authentification. Le User-Agent n’est pas persisté par ce collecteur. Son exploration demanderait une collecte dédiée et vérifiée avant toute utilisation. GeoIP et Impossible Travel restent hors de ce contrat. [Collecteur](../../../../../APP_DELIVERED/backend/app/modules/audit/collector.py) · [Extracteur](../src/features.py)

## Distributions et classement sur développement

Arbre Gini de profondeur 4 ajusté sur D1, avec classe pondérée et minimum de 25 observations par feuille. La permutation sur D2 mesure la variation d’AP sur trois répétitions. La sélection porte sur les contrats A/B/C préétablis et non sur un sous-ensemble optimisé après les tests. Le découpage chronologique D1/D2 joue le rôle du split interne pour cette analyse. Aucun fold aléatoire n’est utilisé.

| Variable | Gini | Permutation AP | Écart-type |
|---|---|---|---|
| ip_failures_10min | 0.49377 | 0.08625 | 0.00191 |
| ip_distinct_users_60min | 0.06461 | 0.07560 | 0.00487 |
| ip_failure_rate | 0.00439 | 0.03021 | 0.00208 |
| failure_rate_10min | 0.17783 | 0.02654 | 0.00427 |
| ip_frequency | 0.11835 | 0.01738 | 0.00083 |
| time_since_last_attempt | 0.02247 | 0.00376 | 0.00060 |
| hour_deviation | 0.06561 | 0.00069 | 0.00212 |
| attempts_10min | 0.00000 | 0.00000 | 0.00000 |
| attempts_1h | 0.00000 | 0.00000 | 0.00000 |
| attempts_24h | 0.00000 | 0.00000 | 0.00000 |
| activity_ratio | 0.00000 | 0.00000 | 0.00000 |
| failures_10min | 0.00000 | 0.00000 | 0.00000 |

| Variable D1 | Classe | Moyenne | Médiane | Q75 | Max | Distinctes |
|---|---|---|---|---|---|---|
| ip_attempts_1min | 0 | 1,56 | 1,00 | 2,00 | 6,00 | 6 |
| ip_attempts_1min | 1 | 1,75 | 2,00 | 2,00 | 7,00 | 7 |
| ip_attempts_5min | 0 | 3,40 | 3,00 | 5,00 | 15,00 | 15 |
| ip_attempts_5min | 1 | 4,49 | 4,00 | 6,00 | 17,00 | 17 |
| ip_failures_5min | 0 | 0,73 | 0,00 | 1,00 | 6,00 | 7 |
| ip_failures_5min | 1 | 2,01 | 1,00 | 3,00 | 10,00 | 11 |
| ip_failure_rate | 0 | 0,21 | 0,00 | 0,33 | 1,00 | 40 |
| ip_failure_rate | 1 | 0,42 | 0,43 | 0,62 | 1,00 | 51 |
| ip_distinct_users_5min | 0 | 1,05 | 1,00 | 1,00 | 4,00 | 4 |
| ip_distinct_users_5min | 1 | 1,34 | 1,00 | 1,00 | 3,00 | 3 |
| user_failures_5min | 0 | 0,71 | 0,00 | 1,00 | 6,00 | 7 |
| user_failures_5min | 1 | 1,57 | 1,00 | 2,00 | 9,00 | 10 |
| new_ip_since_success | 0 | 0,16 | 0,00 | 0,00 | 1,00 | 2 |
| new_ip_since_success | 1 | 0,22 | 0,00 | 0,00 | 1,00 | 2 |
| failure_then_success | 0 | 0,27 | 0,00 | 1,00 | 1,00 | 2 |
| failure_then_success | 1 | 0,30 | 0,00 | 1,00 | 1,00 | 2 |

Les statistiques détaillées séparent les classes. Parmi les constantes D1 figurent missing_subject, missing_ip. Spearman D1 entre ip_failures_5min et user_failures_5min vaut 0,98. Des compteurs temporels emboîtés peuvent partager le même signal. Une faible importance en permutation n’exclut pas l’existence d’une variable substituable. [Distributions](../results/distributions_d1.csv) · [Classements](../results/ranking.csv) · [Corrélations](../results/correlations_d1.csv)

## Comparaison D3 et tests indépendants

Pour chaque A/B/C, quatre recettes couvrent trois algorithmes. Gradient Boosting reçoit un poids positif N0/N1. XGB compare le poids 1 au poids N0/N1, calculé sur le fitting seulement. Configuration XGB fixée à 100 arbres, profondeur 3, learning_rate 0,05, hist, device cpu, n_jobs 2 et graine 42. Isolation Forest privilégie un tirage de 12 000 normales présumées sans remplacement. Sa référence utilise les 25 features corrigées et environ 5 % de positifs dans un fitting de taille inférieure. La référence compare une recette complète, avec un effet de taille de fitting en plus de la composition.

Tous les seuils V1 respectent le budget 5 % sur D2. Le classement D3 privilégie les candidats sous 5 % de FPR, puis le rappel et l’AP. Parmi les candidats hors contrainte, le dépassement minimal passe en premier. La même règle est appliquée à chaque groupe pour déterminer les représentants testés. D4 reçoit les modèles et seuils figés. Les épisodes regroupent les alertes d’un même compte à au plus 30 min. Un faux épisode n’a aucune alerte positive. Le délai est mesuré de la première tentative de l’incident à la première alerte positive, parmi les incidents détectés. Un incident collectif compte une fois même s’il couvre trois comptes.

| Recette | Panel | AP | Rappel | Précision | F1 | F2 | FPR | Rappel incidents | Délai médian s | Délai P90 s | Faux épisodes/j | TN / FP / FN / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IF_A | D3 | 12,02 % | 18,67 % | 19,38 % | 19,02 % | 18,81 % | 4,46 % | 33,85 % | 80,50 | 374,00 | 6,53 | 11747 / 549 / 575 / 132 |
| GB_A | D3 | 16,95 % | 22,07 % | 20,83 % | 21,43 % | 21,81 % | 4,82 % | 30,00 % | 71,00 | 219,60 | 6,37 | 11703 / 593 / 551 / 156 |
| XGB_neutre_A | D3 | 18,42 % | 21,92 % | 21,35 % | 21,63 % | 21,81 % | 4,64 % | 28,46 % | 86,00 | 343,20 | 5,55 | 11725 / 571 / 552 / 155 |
| XGB_pondere_A | D3 | 18,43 % | 23,62 % | 22,85 % | 23,23 % | 23,46 % | 4,59 % | 32,31 % | 90,00 | 362,60 | 5,74 | 11732 / 564 / 540 / 167 |
| IF_B | D3 | 16,31 % | 20,23 % | 19,56 % | 19,89 % | 20,09 % | 4,78 % | 32,31 % | 36,50 | 410,80 | 8,08 | 11708 / 588 / 564 / 143 |
| GB_B | D3 | 17,64 % | 28,57 % | 23,22 % | 25,62 % | 27,31 % | 5,43 % | 29,23 % | 0,00 | 149,80 | 6,63 | 11628 / 668 / 505 / 202 |
| XGB_neutre_B | D3 | 18,93 % | 27,72 % | 23,84 % | 25,64 % | 26,85 % | 5,09 % | 29,23 % | 6,00 | 235,60 | 6,11 | 11670 / 626 / 511 / 196 |
| XGB_pondere_B | D3 | 18,50 % | 27,58 % | 23,96 % | 25,64 % | 26,77 % | 5,03 % | 31,54 % | 0,00 | 254,00 | 6,03 | 11677 / 619 / 512 / 195 |
| IF_C | D3 | 28,51 % | 35,36 % | 29,07 % | 31,91 % | 33,89 % | 4,96 % | 26,92 % | 120,00 | 375,00 | 6,58 | 11686 / 610 / 457 / 250 |
| GB_C | D3 | 27,07 % | 35,64 % | 28,60 % | 31,74 % | 33,97 % | 5,12 % | 33,08 % | 0,00 | 400,80 | 7,34 | 11667 / 629 / 455 / 252 |
| XGB_neutre_C | D3 | 33,90 % | 38,76 % | 31,57 % | 34,79 % | 37,07 % | 4,83 % | 30,77 % | 43,00 | 281,90 | 6,50 | 11702 / 594 / 433 / 274 |
| XGB_pondere_C | D3 | 30,89 % | 38,47 % | 29,37 % | 33,31 % | 36,23 % | 5,32 % | 33,08 % | 0,00 | 343,60 | 7,21 | 11642 / 654 / 435 / 272 |
| IF_reference | D3 | 19,55 % | 25,74 % | 23,18 % | 24,40 % | 25,19 % | 4,90 % | 40,77 % | 0,00 | 349,00 | 8,89 | 11693 / 603 / 525 / 182 |

| Recette | Panel | AP | Rappel | Précision | F1 | F2 | FPR | Rappel incidents | Délai médian s | Délai P90 s | Faux épisodes/j | TN / FP / FN / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGB_pondere_A | D4a | 2,04 % | 11,86 % | 2,60 % | 4,26 % | 6,92 % | 5,28 % | 27,27 % | 80,00 | 538,50 | 8,69 | 15473 / 863 / 171 / 23 |
| XGB_pondere_A | D4b | 12,44 % | 16,67 % | 17,76 % | 17,20 % | 16,87 % | 4,89 % | 25,41 % | 127,00 | 625,40 | 7,61 | 15589 / 801 / 865 / 173 |
| IF_B | D4a | 1,74 % | 8,76 % | 2,02 % | 3,28 % | 5,25 % | 5,06 % | 22,73 % | 0,00 | 103909,70 | 11,25 | 15510 / 826 / 177 / 17 |
| IF_B | D4b | 10,58 % | 14,84 % | 14,98 % | 14,91 % | 14,86 % | 5,33 % | 37,30 % | 45,00 | 612,40 | 10,50 | 15516 / 874 / 884 / 154 |
| IF_C | D4a | 1,52 % | 5,15 % | 1,26 % | 2,02 % | 3,18 % | 4,81 % | 11,36 % | 318,00 | 52107,60 | 8,92 | 15550 / 786 / 184 / 10 |
| IF_C | D4b | 18,97 % | 28,71 % | 26,54 % | 27,58 % | 28,25 % | 5,03 % | 28,65 % | 180,00 | 529,40 | 8,39 | 15565 / 825 / 740 / 298 |
| XGB_neutre_C | D4a | 2,21 % | 10,82 % | 2,51 % | 4,07 % | 6,51 % | 5,00 % | 22,73 % | 0,00 | 95255,10 | 9,44 | 15520 / 816 / 173 / 21 |
| XGB_neutre_C | D4b | 25,99 % | 30,35 % | 26,60 % | 28,35 % | 29,52 % | 5,30 % | 37,84 % | 85,50 | 575,00 | 8,97 | 15521 / 869 / 723 / 315 |

La courbe PR montre le compromis à tous les seuils. La référence horizontale est la prévalence de chaque panel. Les métriques du tableau utilisent uniquement les seuils établis sur D2.

![Courbes précision-rappel sur les flux indépendants](../results/precision_recall.png)

| Test | Scénario V1 | Lignes | Positives | Alertes | Taux d’alerte | Incidents détectés / total (positifs) |
|---|---|---|---|---|---|---|
| D4a | activite_repartie | 45 | 45 | 9 | 20,00 % | 6 / 11 |
| D4a | combine | 19 | 19 | 0 | 0,00 % | 0 / 5 |
| D4a | connexion_indiscernable | 33 | 33 | 0 | 0,00 % | 0 / 7 |
| D4a | faible_volume | 21 | 21 | 1 | 4,76 % | 1 / 10 |
| D4a | nat_legitime | 675 | 0 | 142 | 21,04 % | — |
| D4a | ordinaire | 12375 | 0 | 269 | 2,17 % | — |
| D4a | rafale | 76 | 76 | 11 | 14,47 % | 3 / 11 |
| D4a | rare_legitime | 3286 | 0 | 405 | 12,33 % | — |
| D4b | activite_repartie | 192 | 192 | 17 | 8,85 % | 11 / 42 |
| D4b | collectif_suspect | 335 | 335 | 206 | 61,49 % | 24 / 25 |
| D4b | combine | 65 | 65 | 19 | 29,23 % | 7 / 25 |
| D4b | connexion_indiscernable | 87 | 87 | 2 | 2,30 % | 1 / 18 |
| D4b | faible_volume | 78 | 78 | 9 | 11,54 % | 6 / 40 |
| D4b | nat_legitime | 705 | 0 | 221 | 31,35 % | — |
| D4b | ordinaire | 12445 | 0 | 260 | 2,09 % | — |
| D4b | rafale | 281 | 281 | 62 | 22,06 % | 21 / 35 |
| D4b | rare_legitime | 3240 | 0 | 388 | 11,98 % | — |

À recette XGB neutre constante, le passage de A à B puis C fait évoluer l’AP D3 de 18,42 % à 18,93 % puis 33,90 %. Le rappel D3 passe de 21,92 % à 27,72 % puis 38,76 %. Le surplus de signal IP est mesurable sur D3. Le FPR de 5,30 % sur D4b dépasse néanmoins le budget. Sur D4b, V1 détecte 24 des 25 collectifs suspects, tout en signalant 221 événements NAT légitimes sur 705. Ce compromis montre que le partage d’une IP est informatif dans cette simulation et reste ambigu en exploitation.

Les alertes de `nat_legitime` et `rare_legitime` sont des erreurs. Les scénarios indiscernables restent dans les résultats principaux. Les métriques séparées des anomalies observables, les matrices et les détails par scénario sont dans [comparison.json](../results/comparison.json).

## Réentraînement

La recette D3 sélectionnée et la meilleure recette IF sur normales présumées sont reproduites sur D5a. Le fitting V2 d’Isolation Forest reçoit un tirage du flux complet sans utiliser les labels. Les modèles supervisés ont besoin de labels fiables. Les labels de simulation servent à leur fitting V2. D5b reste annoté pour calibrer et D5c pour évaluer. Les issues LOGIN_ERROR, les scores du modèle actif et les décisions automatiques ne sont pas utilisés comme vérité terrain.

| Recette | Panel | AP | Rappel | Précision | F1 | F2 | FPR | Rappel incidents | Délai médian s | Délai P90 s | Faux épisodes/j | TN / FP / FN / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGB_neutre_C V1 | D3 | 33,90 % | 38,76 % | 31,57 % | 34,79 % | 37,07 % | 4,83 % | 30,77 % | 43,00 | 281,90 | 6,50 | 11702 / 594 / 433 / 274 |
| XGB_neutre_C V2 | D3 | 35,30 % | 39,18 % | 34,11 % | 36,47 % | 38,05 % | 4,35 % | 30,00 % | 60,00 | 196,40 | 5,66 | 11761 / 535 / 430 / 277 |
| XGB_neutre_C V1 | D5c | 9,23 % | 25,51 % | 7,46 % | 11,55 % | 17,19 % | 4,86 % | 25,93 % | 75,00 | 318,10 | 9,27 | 15281 / 781 / 184 / 63 |
| XGB_neutre_C V2 | D5c | 6,07 % | 21,05 % | 5,98 % | 9,31 % | 13,99 % | 5,09 % | 22,22 % | 214,00 | 348,60 | 8,81 | 15244 / 818 / 195 / 52 |
| IF_C V1 | D3 | 28,51 % | 35,36 % | 29,07 % | 31,91 % | 33,89 % | 4,96 % | 26,92 % | 120,00 | 375,00 | 6,58 | 11686 / 610 / 457 / 250 |
| IF_C V2 | D3 | 28,95 % | 35,64 % | 30,18 % | 32,68 % | 34,40 % | 4,74 % | 28,46 % | 136,00 | 374,00 | 6,47 | 11713 / 583 / 455 / 252 |
| IF_C V1 | D5c | 4,41 % | 21,05 % | 5,67 % | 8,93 % | 13,65 % | 5,39 % | 25,93 % | 198,00 | 456,90 | 9,57 | 15197 / 865 / 195 / 52 |
| IF_C V2 | D5c | 5,48 % | 19,03 % | 5,54 % | 8,58 % | 12,79 % | 4,99 % | 20,37 % | 271,00 | 438,00 | 8,73 | 15260 / 802 / 200 / 47 |

XGB V2 régresse sur D5c et dépasse le plafond de faux positifs. IF V2 ramène son FPR de 5,39 % à 4,99 %, mais son rappel baisse de 21,05 % à 19,03 % et son rappel par incident de 25,93 % à 20,37 %. Aucun de ces deux candidats ne justifie une activation selon une exigence combinant hausse du rappel et FPR au plus égal à 5 %.

## Ressources et limites

Préparation 50,14 s, pic RSS 202,37 Mio. Comparaison 50,40 s, 54,05 s CPU, pic 313,36 Mio. 15 fits de modèles et 1 arbre diagnostique. XGBoost 3.4.1, version CPU. Un fitting à la fois, deux threads numériques au maximum, budget 1 Gio. L’ancien environnement /tmp avait disparu. Un environnement expérimental local a été créé. [Installation CPU officielle](https://xgboost.readthedocs.io/en/stable/install.html)

La construction des regroupements repose sur une topologie simplifiée et la sélection de sessions par semaine. Le signal réseau peut refléter la recette du simulateur, et les répétitions d’une session sont dépendantes. Les faibles effectifs collectifs et l’absence de collectif positif sur D4a limitent les conclusions. Le temps d’événement ne modélise pas le retard de collecte. Le SRS EF-32 et EF-52 et le SDD §5 doivent encadrer la validation des futurs contrats et la décision ADMIN_SYS. Cette étude recommande de conserver les résultats comme comparaison expérimentale, puis de vérifier le signal IP et le coût des faux épisodes sur un benchmark Keycloak annoté.

Reproduction depuis ce répertoire après installation de `requirements.txt`. Les traces de l’étude corrigée doivent être disponibles localement.

```bash
python -m src.prepare
python -m unittest discover -s tests -v
python -m src.study
python -m src.report
```
