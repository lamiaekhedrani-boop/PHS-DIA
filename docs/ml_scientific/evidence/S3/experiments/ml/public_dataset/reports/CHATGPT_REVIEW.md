# Revue scientifique et applicative de l'étude PHS-DIA

Demande de revue : examiner la définition des deux cibles, la causalité des caractéristiques, la portée des poids d'inclusion, le contrôle des IP inconnues, le choix du seuil, la faisabilité du réentraînement et la transférabilité. Les annexes sont dans le même répertoire. Les tableaux ci-dessous sont issus des fichiers calculés disponibles.

## Repères de revue

- Git local : `experiment/ml-public-dataset` depuis `9b61c56`. Étude scientifique antérieure `5f9e1b7`.
- Résultats antérieurs communiqués : M1 rappel 21,06 %, FPR 5,39 %. M6 rappel 22,35 %, FPR 3,42 %.
- Les workflows en ligne utilisent déjà un verrou et une décision ADMIN_SYS. Le CSV actuel exige une cible synthétique pour l'évaluation. Modifier ce flux est une phase applicative ultérieure.
- Les métriques du pilote, les métriques pondérées du développement et les métriques exactes D4 correspondent à des populations différentes. Les seuils sont choisis hors de la population de test.
- D5 calibre avec les annotations disponibles de RBA. En l'absence d'annotation, un seuil par quantile fixe uniquement le taux d'alertes. Le rapport applicatif décrit une estimation future avec revue humaine.
- Vérifier la prévalence par fenêtre et le nombre d'IP positives distinctes avant de conclure à la stabilité. Les points de coupure utilisent le temps et les volumes, les labels guident ensuite la sélection D2/D3.
- La politique interroge le gain du groupe enrichi avant d'envisager une collecte supplémentaire. La sélection V1 est limitée aux variables natives.

## Résultats et décisions à examiner

L'objectif est d'estimer la possibilité de détecter des événements associés à des IP annotées, avec un contrat reconstituable à partir des journaux Keycloak, puis d'étudier un réentraînement temporel sans labels.

RBA v1.0.0, CC BY 4.0, a été resynthétisé à partir du trafic d'un service SSO norvégien. Les auteurs décrivent des IP, des identifiants de navigateur et des horaires artificiels. Les résultats ne décrivent pas une population hospitalière. L'annotation Attack IP est associée à une adresse présente dans une référence d'attaquants. ATO est une annotation de prise de contrôle identifiée par l'équipe de réponse aux incidents. Le groupe sans annotation positive reste de légitimité inconnue. [Dataset officiel](https://zenodo.org/records/6782156) · [Article de Wiefling et al.](https://doi.org/10.1145/3546069)

## Acquisition et qualité

L'archive vérifiée contient 1,093,700,330 octets, téléchargés en 266.38 s. SHA-256 `ca1d974e97aebfb30878a613f4ca5c793860a98ba2acb5185c9bc610d7432a33`.

Le périmètre mesuré contient **31,269,264** événements de 4,304,857 utilisateurs et 3,512,330 IP normalisées, du 2020-02-03T12:43:30.772000+00:00 au 2021-02-28T23:59:58.756000+00:00. Il comprend 12,541,442 succès et 18,727,822 échecs, **3,096,977 Attack IP** et **141 ATO**.

Les annotations positives impliquent 82,975 IP et 742,349 utilisateurs pour Attack IP, et 111 IP et 138 utilisateurs pour ATO. Le profil relève 0 répétitions du quadruplet normalisé sans l'identifiant, et 0 lignes coïncidentes dont les labels diffèrent. Les identifiants source distincts restent distincts. Les coïncidences ne prouvent pas des doublons métier.

Le nombre audité dans le CSV téléchargé est inférieur aux « plus de 33 millions » indiqués sur la fiche Zenodo. Le rapport retient le comptage de l'archive vérifiée.

Les nombres mensuels, les colonnes exactes, les valeurs absentes et la distribution des historiques sont dans le manifeste JSON et dans le notebook 01.

## Partitions

| Rôle | Début UTC inclus | Fin UTC exclue | Lignes | Comptes | Attack IP | ATO |
|---|---|---|---:|---:|---:|---:|
| D1 | 2020-03-04T12:43:30.772000+00:00 | 2020-08-14T16:10:43.575000+00:00 | 11,600,479 | 2,306,704 | 1,096,624 | 70 |
| D2 | 2020-08-14T16:10:43.575000+00:00 | 2020-10-13T10:43:49.342000+00:00 | 4,350,180 | 1,161,032 | 420,908 | 35 |
| D3 | 2020-10-13T10:43:49.342000+00:00 | 2020-11-30T06:47:00.012000+00:00 | 4,350,180 | 943,147 | 392,251 | 14 |
| D4 | 2020-11-30T06:47:00.012000+00:00 | 2021-01-08T06:17:01.419000+00:00 | 4,350,180 | 833,267 | 440,930 | 0 |
| D5a | 2021-01-08T06:17:01.419000+00:00 | 2021-02-01T09:44:46.405000+00:00 | 2,175,090 | 570,804 | 252,870 | 0 |
| D5b | 2021-02-01T09:44:46.405000+00:00 | 2021-02-15T06:52:28.380000+00:00 | 1,087,545 | 341,143 | 136,709 | 0 |
| D5c | 2021-02-15T06:52:28.380000+00:00 | 2021-02-28T23:59:58.757000+00:00 | 1,087,545 | 313,140 | 135,786 | 0 |

L'identifiant le plus fréquent regroupe **14,025,899 événements (44.86 %)**. Sa signification doit être confirmée auprès de la source. Cette concentration limite la généralisation d'une métrique calculée par ligne. Les diagnostics D3 et D4 distinguent cet identifiant des autres comptes.

Une IP concentre jusqu'à 40,188 lignes Attack IP. 0 IP portent les deux valeurs Attack IP. D3 compte 17,944 IP positives distinctes, dont 9,197 déjà présentes dans D1. L'identifiant dominant comporte 4 succès et 1,650,627 lignes Attack IP. Le signal appris peut refléter ce groupe et les adresses réutilisées entre périodes. [Diagnostics d'identité](results/full/cohorts.json)

Le panel de 650 prises de contrôle distinctes n'est pas réalisable dans les périodes suivantes : D1, D2, D3, D4, D5a, D5b, D5c. Attack IP reste la cible principale. ATO est décrit séparément.

Les coupures visent 40/15/15/15/15 % après warm-up, sans diviser un même instant. Le fitting et le sous-échantillonnage interviennent après l'extraction causale. D5 représente 7,5 % de fitting, 3,75 % de calibration et 3,75 % de test sur la population après warm-up. L'indépendance est chronologique. Les utilisateurs et IP peuvent réapparaître entre périodes.

## Caractéristiques et entraînement

Les 24 caractéristiques natives, leurs formules, l'expérience enrichie par appareil et les biais de sélection sont décrits dans [le contrat](FEATURE_SELECTION.md). Les seuils D2 plafonnent le FPR estimé sur les événements sans annotation positive au moyen des budgets de 1, 3, 5 et 10 %. Les panels D2, D3, D5 utilisent l'inverse de la probabilité d'inclusion par strate. Les effectifs pondérés sont des estimations et peuvent différer des effectifs exacts. Le panel D3 équilibré est une analyse de discrimination sur un sous-échantillon fixe. Les fractions de fitting utilisent l'étiquette uniquement pour constituer les panels, en tirant sans remplacement. La campagne distingue 0 % d'IP annotées, plusieurs fractions mixtes et un échantillonnage sans labels.

### Pilote de fitting

| Périmètre | Rappel | Précision | F1 | FPR | AP | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|
| D3 pilote, 0/1320 IP annotées au fitting | 9.23 % | 10.78 % | 9.94 % | 5.06 % | 9.03 % | 6,678 / 356 / 423 / 43 |
| D3 pilote, 66/1320 IP annotées au fitting | 26.61 % | 8.33 % | 12.69 % | 19.41 % | 8.28 % | 5,669 / 1,365 / 342 / 124 |
| D3 pilote, 650/1320 IP annotées au fitting | 22.10 % | 8.71 % | 12.50 % | 15.34 % | 8.70 % | 5,955 / 1,079 / 363 / 103 |

Ce pilote couvre moins d'un jour, avec l'historique disponible sur le préfixe. Ses résultats ne servent pas à sélectionner V1.

### Sélection et benchmark

La campagne a exécuté 28 candidats et enregistré 0 configurations insuffisantes. Les paramètres, seuils D2, métriques complètes, temps, empreintes et résultats D3 équilibrés figurent dans [candidates.json](results/full/candidates.json).

Le candidat gelé est **features_top8_0**, avec hour, time_since_last_attempt, account_activity_days, unique_ips_24h, ip_change, hour_sin, activity_ratio, failure_rate_10min. Il applique le seuil `0.606906613` appris sur D2. L'éligibilité à 5 % est jugée sur D3, puis les candidats éligibles sont triés par rappel, précision et FPR.

V1 utilise 50 arbres, max_samples=256, contamination=auto, graine 42 et n_jobs=1. Le fitting prend 0.118 s sur 1,320 événements.

| Périmètre | Rappel | Précision | F1 | FPR | AP | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|
| D2 calibré | 4.08 % | 8.07 % | 5.42 % | 5.00 % | 8.76 % | 3,731,216 / 196,353 / 405,544 / 17,248 |
| D3 pondéré | 4.36 % | 9.13 % | 5.90 % | 4.35 % | 8.29 % | 3,750,149 / 170,753 / 376,188 / 17,160 |
| D3 équilibré | 4.31 % | 53.85 % | 7.98 % | 3.58 % | 48.15 % | 646 / 24 / 622 / 28 |

Premiers rangs par permutation de la forêt sur D2 : hour, time_since_last_attempt, account_activity_days, unique_ips_24h, ip_change. Voir [l'arbre appris](results/full/arbre.png), [les classements](results/full/feature_ranking.csv), [la comparaison supervisée](results/full/supervised.json) et [les utilisateurs et IP absents de D1](results/full/d3_groups.json).

### Apport du type d'appareil

| Périmètre | Rappel | Précision | F1 | FPR | AP | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|
| natif, fitting 0 % annoté | 26.62 % | 8.32 % | 12.68 % | 29.43 % | 8.64 % | 2,766,852 / 1,154,050 / 288,646 / 104,702 |
| appareil, fitting 0 % annoté | 37.49 % | 8.35 % | 13.66 % | 41.27 % | 7.82 % | 2,302,726 / 1,618,176 / 245,888 / 147,460 |
| natif, fitting 5 % annoté | 23.60 % | 7.99 % | 11.94 % | 27.26 % | 8.48 % | 2,852,101 / 1,068,801 / 300,527 / 92,821 |
| appareil, fitting 5 % annoté | 26.89 % | 6.98 % | 11.08 % | 35.96 % | 7.63 % | 2,511,110 / 1,409,792 / 287,568 / 105,780 |

Le gain doit être lu avec le FPR, la précision et le coût d'une collecte dédiée. L'expérience appareil n'intervient pas dans la sélection V1 et reste à confirmer sur des attributs Keycloak réellement collectés.

## Test final D4

| Périmètre | Rappel | Précision | F1 | FPR | AP | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|
| D4 exhaustif | 3.88 % | 11.32 % | 5.78 % | 3.43 % | 9.78 % | 3,775,174 / 134,076 / 423,813 / 17,117 |

Accuracy 87.18 %, balanced accuracy 50.23 %, F2 4.47 %, FNR 96.12 % et ROC-AUC 48.44 %. L'inférence D4 a pris 26.10 s, le traitement complet 293.35 s, pour un pic RSS de 679.7 Mio.

Objectifs manqués : rappel, précision, F1.

| Groupe D4 | Rappel | FPR | FN | FP |
|---|---:|---:|---:|---:|
| historique_court=0 | 2.66 % | 1.83 % | 286,193 | 51,052 |
| historique_court=1 | 6.34 % | 7.38 % | 137,620 | 83,024 |
| echec_courant=0 | 4.88 % | 5.80 % | 89,939 | 63,932 |
| echec_courant=1 | 3.61 % | 2.50 % | 333,874 | 70,144 |
| ip_inhabituelle=0 | 1.83 % | 1.62 % | 406,010 | 59,264 |
| ip_inhabituelle=1 | 34.89 % | 29.55 % | 17,803 | 74,812 |
| compte_dominant=0 | 9.24 % | 8.51 % | 167,352 | 130,835 |
| compte_dominant=1 | 0.03 % | 0.14 % | 256,461 | 3,241 |

Analyse des erreurs apparentes par échec courant, IP inhabituelle et historique court dans [final.json](results/full/final.json). Le seuil est resté celui figé avant D4.

## Réentraînement

| Périmètre | Rappel | Précision | F1 | FPR | AP | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|
| V1 D3 | 4.36 % | 9.13 % | 5.90 % | 4.35 % | 8.29 % | 3,750,149 / 170,753 / 376,188 / 17,160 |
| V1 D5c | 4.33 % | 12.27 % | 6.40 % | 4.35 % | 11.47 % | 917,760 / 41,728 / 129,143 / 5,838 |
| V2_nouveau D3 | 3.73 % | 8.56 % | 5.20 % | 4.00 % | 8.30 % | 3,763,972 / 156,930 / 378,666 / 14,682 |
| V2_nouveau D5c | 3.31 % | 9.78 % | 4.94 % | 4.30 % | 10.96 % | 918,272 / 41,216 / 130,515 / 4,466 |
| V2_mixte D3 | 5.09 % | 9.36 % | 6.60 % | 4.95 % | 8.48 % | 3,726,852 / 194,050 / 373,307 / 20,041 |
| V2_mixte D5c | 4.75 % | 10.70 % | 6.58 % | 5.58 % | 11.48 % | 905,984 / 53,504 / 128,569 / 6,412 |

Décisions simulées : V2_nouveau rejet_simule, fitting 0.103 s, seuil D5b 0.633125, V2_mixte rejet_simule, fitting 0.112 s, seuil D5b 0.609706. Voir [la dérive et les seuils](results/full/retraining.json).

La préparation complète a pris 2723.44 s, avec un pic de 439.8 Mio et une base SQLite de 4,438,007,808 octets.

Les 9 notebooks ont été exécutés en 27.18 s. Le contenu produit reflète le périmètre calculé au moment de cette exécution.

## Limites et décisions pour PHS-DIA

L'annotation IP dépend de la connaissance d'une adresse, et les observations de la même IP ne constituent pas autant d'incidents indépendants. Les erreurs sont relatives à l'annotation RBA. Une estimation hospitalière exige un benchmark dédié, une revue humaine et des journaux dont la couverture est vérifiée. Les précédents résultats M1/M6 portaient sur des scénarios synthétiques, avec d'autres cibles et d'autres contrats. Ils servent de repères historiques seulement.

Faire valider l'amendement des entrées et métriques d'EF-49 à EF-51, la durée d'historique, la politique de retard et de collecte des IP, le budget d'alertes ainsi que le futur protocole d'annotation. Toute activation exige une décision ADMIN_SYS et un benchmark adapté. [Compatibilité Keycloak](KEYCLOAK_COMPATIBILITY.md) · [Réentraînement](RETRAINING_STRATEGY.md) · [Ressources](RESOURCE_USAGE.md)


## Annexes à joindre si nécessaire

[Formules et théorie](FEATURE_SELECTION.md) · [Keycloak](KEYCLOAK_COMPATIBILITY.md) · [Réentraînement](RETRAINING_STRATEGY.md) · [Mesures](RESOURCE_USAGE.md)
