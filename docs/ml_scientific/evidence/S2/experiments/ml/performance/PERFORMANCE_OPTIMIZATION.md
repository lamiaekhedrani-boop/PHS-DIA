# PHS-DIA — Optimisation expérimentale de la détection

## Décision

M6 est le candidat expérimental retenu **sous contrainte de FPR**. Sur trois cohortes réservées, il fait mieux que M1 en rappel moyen (22,35 % contre 21,06 %) et en FPR moyen (3,42 % contre 5,39 %). Le gain de rappel de 1,29 point est modeste et M6 perd 2,17 points de rappel dans la troisième cohorte. Aucun point d'exploitation étudié ne satisfait simultanément les quatre objectifs. M6 reste destiné à l'expérimentation. La simulation de réentraînement rejette le candidat et ne déclenche aucune activation.

## Diagnostic du benchmark historique

Les recettes de M1, M2 et M3 sont reconstruites depuis les configurations et fonctions de la phase 1. Au seuil d'origine, leurs rappels historiques sont de 33 %, 43 % et 38 %, avec 79, 194 et 195 faux positifs. Leurs ROC-AUC mesurées sont respectivement 0,746, 0,739 et 0,742. Leurs AP valent 0,386, 0,328 et 0,266. La meilleure AP de M1 malgré son rappel plus faible au seuil natif indique une différence de seuil et de qualité du classement dans le haut des scores. Le recouvrement reste important. Pour M1, la moitié centrale des scores normaux est comprise entre −0,137 et −0,057. Celle des anomalies s'étend de −0,095 à 0,011.

Parmi les 79 faux positifs de M1, 44 relèvent de la maintenance légitime et 38 du profil garde. Parmi ses faux négatifs, 28 des 30 événements à faible volume et 52 des 65 événements combinés sont manqués. Le rappel de M1 est de 17 % chez les assistants (6/36) et de 46 % chez les médecins (24/52). Le rôle est tiré indépendamment du profil et reste exclu du modèle. Ces écarts descriptifs sont sensibles à la composition des groupes. Les graphiques de scores et de courbes sont dans [figures](figures/). Les scores, vecteurs et erreurs par scénario, profil et rôle sont dans [historical_scores.csv](results/historical_scores.csv) et [historical_errors.csv](results/historical_errors.csv).

**Conclusion du diagnostic.** Calibrer M1 à 5 % sur la nouvelle validation change peu le compromis. M6 améliore le classement sur les nouvelles cohortes, mais ses scores restent insuffisamment séparés aux faibles FPR. Les étiquettes de scénarios couvrent des événements légitimes en apparence et les attaques à faible volume produisent peu de signal dans les champs simulés. L'essai permet d'attribuer une partie de la limite au chevauchement et aux caractéristiques disponibles. Isoler une limite propre à Isolation Forest exigerait d'autres familles de modèles sur les mêmes partitions, éventuellement avec une borne supervisée étudiée séparément. Cet essai s'est limité à Isolation Forest.

## Protocole et cohortes longitudinales

La version est **ueba-cohorts-v2**. La configuration associe à chaque cohorte une graine, un nombre de comptes, une date de départ, une probabilité d'injection par session et des poids de profils bureau/garde/mobile. Les dates portent sur des périodes disjointes. Les graines sont 901 à 907. Les 100 sujets d'entraînement et les 55 sujets de validation sont différents. Chaque cohorte finale a 55 nouveaux sujets. Les 80 et 45 utilisateurs du scénario de dérive sont distincts du reste. Les taux par événement diffèrent des probabilités par session, notamment parce qu'une rafale crée davantage d'événements.

| Jeu | Graine | Événements d'évaluation | Anomalies | Sessions |
|---|---:|---:|---:|---:|
| Validation | 902 | 3 619 | 387 (10,7 %) | 887 |
| Final A | 903 | 3 225 | 472 (14,6 %) | 901 |
| Final B | 904 | 3 323 | 241 (7,3 %) | 856 |
| Final C | 905 | 3 428 | 690 (20,1 %) | 890 |

Les 21 jours initiaux servent à établir l'historique des utilisateurs de chaque cohorte. Ils sont exclus de l'ajustement et du calcul des métriques. Environ un utilisateur sur neuf démarre sans chauffe. Dans une cohorte, les événements antérieurs, y compris une anomalie passée, restent observables comme ils le seraient dans un flux. La séparation est vérifiée par utilisateur, session et dates. L'empreinte SHA-256 du jeu A est 8db0cef98886482a9c1cd22a4ab7b3a11d3a2e90ffd48f3aa1bc2fea9ce5a405. Le manifeste donne les autres empreintes. La procédure écrit le contrat de sélection, les seuils et les empreintes de calibration avant de créer les cohortes finales. Les excursions F1/F2 et la sensibilité à la prévalence restent des analyses descriptives. [Configuration](config.json), [contrats gelés](results/frozen.json), [manifeste](results/summary.json).

## Générateur comportemental et hypothèses

Chaque utilisateur a un profil tiré selon des poids configurables et un rôle tiré uniformément. Son horaire moyen suit une normale centrée sur 12 h, 2 h ou 16 h selon son profil, avec un écart-type de 1,8 h. L'heure quotidienne est une normale autour de cet horaire avec un écart-type de 2,6 h, arrondie modulo 24. Une minorité avance son planning de deux heures en milieu d'évaluation. La présence quotidienne suit une Bernoulli de paramètre individuel uniforme entre 0,58 et 0,94. Le nombre de tentatives est 1 plus une exponentielle discrétisée de moyenne individuelle uniforme entre 1,8 et 4,5, tronquée à 12 avant les effets de scénario. Les délais entre tentatives sont uniformes entre 12 et 90 secondes.

Chaque tentative échoue avec une probabilité individuelle uniforme entre 0,07 et 0,22 avant effet de scénario. L'alternance entre deux IP de documentation dérive d'une Bernoulli avec paramètre uniforme entre 0,20 et 0,50 chez les mobiles, entre 0,04 et 0,16 ailleurs. La variation légitime, possible dans 13 % des sessions hors injection, change l'horaire de ±4 h, ajoute jusqu'à quatre tentatives, ajoute 0,15 à la probabilité d'échec et utilise une IP rare dans 25 % des cas. Les scénarios anormaux équiprobables génèrent des rafales (+2 à +7 tentatives et +0,16 à +0,52 de probabilité d'échec), des sessions à faible volume (1 à 3 tentatives avec décalage horaire et 24 % d'IP rares), et des combinaisons (décalage −6 à +7 h, +0,25 d'échec et 54 % d'IP rares). Les labels proviennent du scénario de session. Les distributions sont des hypothèses de simulation. [Simulation et extraction](../src/ueba.py).

## Contrat de caractéristiques et causalité

| Groupe | Caractéristiques et calcul | Mise en œuvre et limites |
|---|---|---|
| Local | Échecs F₁₀, tentatives N₁₀, F₁₀/N₁₀. Sinus et cosinus de 2πh/24. log(1 + durée) depuis l'événement précédent, plafonnée à 24 h | Les comptes incluent l'événement courant. L'heure UTC assure la continuité à minuit, sans tenir compte des fuseaux de travail. Les comptes et leur ratio sont dépendants. |
| Volume | Échecs à 1 h et 24 h, tentatives N₂₄ et ratio min(10, N₂₄/(1 + succès historiques / jours observés)) | Le ratio compare une activité de 24 h à un rythme individuel régularisé, approximé à partir des succès. Les volumes à différentes fenêtres sont redondants pour les courtes sessions simulées. |
| Habitudes | Distance angulaire normalisée à l'horaire moyen des succès sur 30 jours, log(1 + nombre de succès), indicateur d'historique inférieur à cinq succès | La distance vaut arccos du produit scalaire entre vecteurs horaires unitaires, divisé par π. Un historique court ou dispersé rend cette référence peu informative. |
| IP | Indicateur d'IP absente des succès précédents parmi les utilisateurs déjà observés et ratio succès avec cette IP / succès historiques | Une IP identifie mal un appareil derrière VPN, NAT ou proxy. La référence dépend des IP présentes dans les journaux. |

Au démarrage à froid, la distance, le ratio de rythme et la fréquence d'IP valent zéro et le marqueur indique leur indisponibilité. M1 à M4 conservent leurs colonnes historiques, y compris l'heure linéaire et l'indicateur d'IP. L'extracteur trie par temps puis identifiant d'événement. Les comptes incluent les événements déjà traités de même horodatage, tandis que la référence horaire et IP exclut toute cette tranche de temps. Il travaille par utilisateur avec files glissantes et compteurs. Après le tri, chaque événement entre et sort au plus une fois par fenêtre. Les identifiants et métadonnées servent à ordonner, constituer l'état et évaluer. Ils ne sont jamais dans la matrice d'entraînement.

## Calibrage, comparaison et ablation

Isolation Forest attribue généralement des chemins plus courts aux points isolables. Le score orienté est −decision_function(x), soit offset − score_samples(x). Le déplacement par l'offset ne change pas l'ordre des scores. Pour chaque budget de FPR, on maximise TP/(TP+FN) parmi les seuils observés qui vérifient FP/(FP+TN) ≤ budget. Les égalités de score partagent le même verdict. Fβ = (1+β²)PR/(β²P+R), avec précision P = TP/(TP+FP) et rappel R. F2 valorise davantage le rappel. AP = somme des précisions pondérées par leurs gains de rappel. L'aire PR trapézoïdale est exportée séparément. [Isolation Forest, scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html), [Average Precision, scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html).

M4 conserve la forêt de M1 et calibre son seuil. M5 apprend les quinze caractéristiques UEBA sur les seuls événements d'entraînement admissibles. M6 retient le meilleur modèle sous FPR de validation ≤5 %, départagé par FPR croissant puis nombre de colonnes. L'ajustement des arbres est non supervisé. La sélection du contrat et des seuils utilise les labels de validation. Les neuf essais couvrent la recette M5 (100 arbres et 256 observations par arbre), trois variations individuelles (128 observations, 60 arbres, graine 73 à la place de 42), quatre suppressions de groupes et le jeu de quatre features. Contamination 0,15 est conservée pour comparabilité, le seuil est recalibré. Un seul worker est utilisé. Le gagnant utilise les quinze variables, 100 arbres, 128 observations, graine 42.

| Configuration | Rappel validation | FPR validation |
|---|---:|---:|
| Complet, M5 | 23,3 % | 4,67 % |
| Complet, M6 | 25,8 % | 4,86 % |
| Sans local | 18,1 % | 4,83 % |
| Sans volume | 24,0 % | 4,86 % |
| Sans habitudes | 24,8 % | 4,95 % |
| Sans IP | 22,2 % | 4,89 % |
| Quatre variables | 25,6 % | 4,70 % |

À paramètres identiques, retirer le groupe local ou IP réduit le rappel de M5. Retirer volume ou habitudes l'augmente légèrement. Le meilleur essai à quatre variables est très proche de M6 en validation. Le protocole ne démontre donc pas un gain robuste attribuable à l'historique seul. Les écarts d'ablation sont conditionnels aux autres groupes.

| Critère de seuil M6 | Rappel / FPR validation | Rappel / FPR final A |
|---|---:|---:|
| 1 % | 10,9 % / 0,8 % | 7,8 % / 0,7 % |
| 3 % | 19,4 % / 3,0 % | 14,2 % / 2,3 % |
| 5 % | 25,8 % / 4,9 % | 18,6 % / 3,6 % |
| 10 % | 37,7 % / 10,0 % | 28,8 % / 8,4 % |
| F1 | 41,6 % / 11,7 % | 32,2 % / 10,7 % |
| F2 | 69,3 % / 35,1 % | 67,2 % / 37,3 % |

[Ablations et durée par fit](results/ablation.csv), [points de fonctionnement des trois modèles calibrés](results/operating_points.csv).

## Résultats indépendants

Toutes les lignes d'une cohorte partagent exactement ses observations de référence. Matrice au format TN, FP, FN, TP.

| Modèle, final A | Rappel | Précision | F1 | FPR | AP | Matrice |
|---|---:|---:|---:|---:|---:|---|
| M1 | 17,2 % | 40,7 % | 24,1 % | 4,3 % | 0,271 | 2635, 118, 391, 81 |
| M2 | 23,3 % | 29,8 % | 26,2 % | 9,4 % | 0,251 | 2494, 259, 362, 110 |
| M3 | 22,5 % | 25,7 % | 24,0 % | 11,2 % | 0,222 | 2446, 307, 366, 106 |
| M4 | 16,9 % | 40,8 % | 24,0 % | 4,2 % | 0,271 | 2637, 116, 392, 80 |
| M5 | 17,6 % | 47,4 % | 25,7 % | 3,3 % | 0,322 | 2661, 92, 389, 83 |
| M6 | 18,6 % | 46,8 % | 26,7 % | 3,6 % | 0,336 | 2653, 100, 384, 88 |
| Règles | 21,4 % | 20,7 % | 21,1 % | 14,0 % | 0,159 | 2367, 386, 371, 101 |
| OR historique | 29,4 % | 22,1 % | 25,3 % | 17,8 % | 0,233 | 2264, 489, 333, 139 |
| Risque | 8,7 % | 25,3 % | 12,9 % | 4,4 % | 0,270 | 2632, 121, 431, 41 |

| M6 au seuil principal | Rappel | Précision | F1 | FPR | Matrice |
|---|---:|---:|---:|---:|---:|
| A | 18,64 % | 46,81 % | 26,67 % | 3,63 % | 2653, 100, 384, 88 |
| B | 24,07 % | 32,58 % | 27,68 % | 3,89 % | 2962, 120, 183, 58 |
| C | 24,35 % | 69,14 % | 36,01 % | 2,74 % | 2663, 75, 522, 168 |
| Moyenne ± écart-type inter-cohortes | 22,35 ± 3,21 pp | 49,51 ± 18,42 pp | 30,12 ± 5,13 pp | 3,42 ± 0,61 pp | |

Sur A, M6 repère 6/79 événements à faible volume, 24/123 combinés et 58/270 de rafale. Les variations légitimes représentent 56/100 faux positifs. Le démarrage à froid représente 30/100 faux positifs mais un seul événement positif. Ces effectifs ne permettent pas d'estimer de façon stable le rappel à froid. Le sous-échantillonnage conditionnel descend à 2 % de prévalence et fait tomber la précision de M6 à 13 %. Vers 20 %, la précision monte à 57 %. Ces mesures dépendent aussi des tirages de sous-échantillons. Pour des taux conditionnels stables, la relation PPV = Rπ / (Rπ + FPR(1−π)) montre pourquoi même un FPR faible peut produire des alertes majoritairement fausses à faible prévalence π. Deux cohortes modifient à la fois les poids de profils et la prévalence. La différence brute entre cohortes ne constitue donc pas une estimation causale de l'effet de prévalence.

[Métriques et matrices](results/metrics.csv), [erreurs par groupe](results/errors.csv), [prévalence](results/prevalence.csv), [courbes ROC et PR](figures/courbes_final_a.png).

## Hybride, corrélation et incidents

Le risque compare le score M6 à la distribution normale empirique de validation. Son percentile q est le rang relatif à cette distribution, sans estimation de probabilité d'attaque. Le score vaut 0,75q + 0,15R + 0,10C + 2K. R correspond au signal nocturne ou IP inhabituelle sur un succès. C vaut un si l'événement précédent du sujet était dans les dix minutes et avait un percentile ≥0,9. K porte les deux règles critiques existantes (cinq échecs en dix minutes avec échec courant, ou dix tentatives). Le seuil, calibré sur validation, est plafonné à 2 pour que ces règles déclenchent toujours un signal. Un FPR critique seul supérieur au budget rendrait ce dernier impossible. Les poids sont des hypothèses explicites fixées pour cet essai, sans recherche sur les jeux finaux.

Deux alertes successives du même utilisateur distantes d'au plus 30 minutes forment un même épisode, avec chaînage. Une session anormale est repérée si un de ses événements déclenche. Un épisode faux ne contient aucun événement positif. La précision par épisode est distincte du rappel par session. Sur A, l'OR repère 46,3 % des incidents et génère 23,29 fausses alertes par jour au niveau événement, ou 7,52 faux épisodes par jour après regroupement. Le risque descend à 2,14 faux épisodes quotidiens mais ne repère que 11,1 % des incidents. M6 seul repère 28,7 % des incidents et génère 2,05 faux épisodes par jour, soit 0,78 faux épisode par utilisateur sur la période. M6 seul ne couvre pas toutes les règles critiques et ne peut pas s'y substituer en production. Le risque étudié n'est pas retenu. [Métriques d'incidents](results/incidents.csv).

## Réentraînement et versionnement

Le candidat réutilise le contrat de M6 et s'entraîne sur une cohorte différente dont les poids bureau/garde/mobile passent de 6/2/2 à 2/4/4 et la probabilité d'injection de 10 à 13 %. Il est calibré sur une autre cohorte de même profil de dérive. La comparaison de décision utilise le final A commun et les deux seuils propres à leurs versions. Le candidat augmente le rappel global (25,0 % contre 18,6 %) et détecte 71 événements de rafale contre 58. Il génère aussi 174 faux positifs contre 100 et franchit le budget (6,32 % contre 3,63 %). Il échoue donc au critère de maintien des faux positifs et au budget. Le rejet simulé conserve le contrat M6. Les deux recettes, colonnes, empreintes et seuils sont versionnés. Les modèles sont reconstruits localement, aucun binaire sérialisé n'est commité.

## Adaptations à valider avant toute intégration

- Confirmer un budget métier en faux épisodes quotidiens et le rappel attendu sur les scénarios critiques. Pour vérifier les gains de rappel et l'apport propre de l'historique, prévoir une nouvelle validation et un test tenu à l'écart, avec plus de scénarios indépendants que les trois simulés ici.
- Les événements collectés portent déjà sujet, type, date et IP quand ces champs sont disponibles. Ajouter une politique pour événements sans sujet ni IP, doublons, arrivées tardives, permutations d'horodatage et période de chauffe. Le SQL actuel compte tous les événements disponibles au même instant dans sa fenêtre de dix minutes. L'extracteur expérimental utilise un ordre de départage causal. Adopter un ordre commun pour l'entraînement et l'inférence, puis vérifier la parité par rejeu.
- Stocker les agrégats strictement nécessaires avec une rétention et des permissions explicites, et versionner l'état des fenêtres avec le schéma des features. Séparer la politique d'alertes critiques obligatoire de la politique expérimentale. Mesurer les coûts PostgreSQL et la latence FastAPI en mode observation après autorisation.
- Le SRS EF-38 à EF-41 privilégie les règles complémentaires, le modèle, l'alerte et l'absence de désactivation automatique. EF-49 à EF-53 couvrent le cycle d'import, le réentraînement, les performances, la décision et l'historique des versions. Le SDD place ces fonctions dans le monolithe. Un score expérimental et des groupes d'incidents ne valent pas validation de ces exigences en production.

## Reproduction et limites

La recette, les commandes et les dépendances versionnées figurent dans le [README expérimental](README.md). Les durées de fit sont de l'ordre de 0,24 à 0,42 seconde. L'essai complet consomme environ deux minutes et 204 Mio de RSS de pointe dans l'environnement utilisé. Les six notebooks exécutent les transformations ou les analyses à partir des tables versionnées. Neuf tests couvrent les routines des deux phases. Les métriques et empreintes sont déterministes dans l'environnement versionné, les durées dépendent de la machine.

La simulation ne modélise guère les longues séries de sessions quotidiennes, les campagnes distribuées ni les données manquantes réelles. Les labels positifs au niveau de la session introduisent des événements observables banals. Le regroupement d'alertes peut aussi fusionner des incidents proches. Pour la soutenance, distinguer le gain de classement (AP), le gain au point de fonctionnement (rappel au budget fixé) et le gain opérationnel (épisodes à examiner). Les performances synthétiques ne démontrent aucune efficacité hospitalière.
