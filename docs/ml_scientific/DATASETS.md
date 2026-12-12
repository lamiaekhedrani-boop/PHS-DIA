# Fiches des datasets et générateurs

Les volumes ci-dessous proviennent des manifestes enregistrés. « Brut » inclut le warm-up lorsqu’il est enregistré; « éligible » est le flux après warm-up; « retenu » peut être un échantillon. ND signifie non enregistré dans ce manifeste, jamais zéro. Les graines ne sont pas des preuves d’indépendance à elles seules : les cohortes, événements, incidents et étapes du protocole doivent aussi être séparés.

## S1

Générateur événementiel phs-events-v1. Trois profils (bureau, garde, mobile) indépendants des quatre rôles; un sujet synthétique par identifiant de panel. Présence journalière Bernoulli(frequency), profil tiré par poids, heure = round(N(μ,σ²)) modulo 24, taille=1+min(10,floor(Exp(1/volume))), erreur par tentative Bernoulli(p). Chaque session porte le même label de scénario. Scénarios positifs : rafale, faible_volume, combine; ordinaires et maintenance sont négatifs. Les intervalles entre événements sont des entiers uniformes 8..75 s. Le faible volume déplace l’heure mais peut rester proche d’une garde légitime. Aucun site n’est modélisé explicitement. La fréquence/anomalie est une probabilité de session, pas la prévalence finale par événement. Le code ne produit pas un label à partir des features calculées.

Paramètres exacts, seeds/périodes et transformations : [configuration](evidence/S1/experiments/ml/configs/study.json), [générateur](evidence/S1/experiments/ml/src/events.py). Le profil bureau utilise μ=12, σ=3, volume=3, p=.12, rotation IP=.10; garde 2/3/3/.18/.15; mobile 16/5/2/.15/.45. Rafale ajoute U_entier(4,8), p=.67; faible volume utilise 1..3 tentatives et décalage +3..7 h; combiné +2..6 h, p=.40 et une autre plage IP. Maintenance ajoute 2..7 tentatives, p=.30 et une IP variable. La maintenance est une source volontaire de faux positifs.

| Panel | Brut | Éligible | Retenu/flux | Négatifs | Positifs | Prévalence | Comptes | Sites | Graine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| train | ND | 3240 | 3240 | 2825 | 415 | 12.81 % | 80 | ND | voir configuration |
| validation | ND | 1357 | 1357 | 1076 | 281 | 20.71 % | 32 | ND | voir configuration |
| benchmark | ND | 1552 | 1552 | 1352 | 200 | 12.89 % | 40 | ND | voir configuration |
| final | ND | 1834 | 1834 | 1680 | 154 | 8.40 % | 40 | ND | voir configuration |
| drift | ND | 3140 | 3140 | 2680 | 460 | 14.65 % | 65 | ND | voir configuration |
| drift_internal | ND | 1425 | 1425 | 1218 | 207 | 14.53 % | 28 | ND | voir configuration |

| Panel | Début UTC enregistré | Fin UTC enregistrée |
| --- | --- | --- |
| train | non enregistré | non enregistré |
| validation | non enregistré | non enregistré |
| benchmark | non enregistré | non enregistré |
| final | non enregistré | non enregistré |
| drift | non enregistré | non enregistré |
| drift_internal | non enregistré | non enregistré |

Pour RBA la fin est exclusive; pour les flux synthétiques, il s’agit des min/max enregistrés. Une période absente du résumé peut être retrouvée dans la configuration, sans la présenter comme un min/max effectivement observé.

Manifeste original : [source](evidence/S1/experiments/ml/reports/results/summary.json). Les empreintes complètes et métadonnées conservées sont accessibles dans le [tableau machine](tables/dataset_panels.json).

## S2

Générateur UEBA, warm-up 21 jours puis 21 jours d’évaluation. Les habitudes individuelles remplacent les moyennes fixes de profil : décalage horaire N(0,1.8²), présence U(.58,.94), intensité U(1.8,4.5), erreur U(.07,.22), mobilité U(.20,.50) pour mobile ou U(.04,.16) sinon. Un compte sur neuf commence au début de l’évaluation. Une session au plus par jour dans ce générateur; taille 1+min(12,floor(Exp(1/pace))). Les rares légitimes (probabilité conditionnelle .13) chevauchent les incidents. Heure arrondie N(shift,2.6²), avec dérive +2 h après dix jours pour certains comptes; gaps 12..90 s. Rafale ajoute 2..7 essais et U(.16,.52) au taux d’erreur; faible volume utilise 1..3 essais, décalage −4..5 h et IP alternative avec probabilité .24; combiné −6..7 h, taux +.25 et alternative .54. Les variables observées restent bruitées et non déterministes.

Les seeds 901..907 et les dates se trouvent dans la [configuration](evidence/S2/experiments/ml/performance/config.json). Les profils de final_b et final_c varient ainsi que la probabilité de session (.05 et .18), contrairement à final_a (.10). L’historique de normalité utilise principalement les réussites des 30 jours antérieurs. [Code UEBA](evidence/S2/experiments/ml/src/ueba.py).

| Panel | Brut | Éligible | Retenu/flux | Négatifs | Positifs | Prévalence | Comptes | Sites | Graine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation | ND | 3619 | 3619 | 3232 | 387 | 10.69 % | 55 | ND | voir configuration |
| final_a | ND | 3225 | 3225 | 2753 | 472 | 14.64 % | 55 | ND | voir configuration |
| final_b | ND | 3323 | 3323 | 3082 | 241 | 7.25 % | 55 | ND | voir configuration |
| final_c | ND | 3428 | 3428 | 2738 | 690 | 20.13 % | 55 | ND | voir configuration |

| Panel | Début UTC enregistré | Fin UTC enregistrée |
| --- | --- | --- |
| validation | non enregistré | non enregistré |
| final_a | non enregistré | non enregistré |
| final_b | non enregistré | non enregistré |
| final_c | non enregistré | non enregistré |

Pour RBA la fin est exclusive; pour les flux synthétiques, il s’agit des min/max enregistrés. Une période absente du résumé peut être retrouvée dans la configuration, sans la présenter comme un min/max effectivement observé.

Manifeste original : [source](evidence/S2/experiments/ml/performance/results/summary.json). Les empreintes complètes et métadonnées conservées sont accessibles dans le [tableau machine](tables/dataset_panels.json).

## S3

Source publique RBA, notice Zenodo 6782156, version 1.0.0 (2022), CC BY 4.0, DOI 10.5281/zenodo.6782156. Données resynthétisées à partir d’une collecte réelle d’authentification norvégienne : ni logs hospitaliers, ni validation clinique. Les auteurs Wiefling, Jørgensen, Thunem et Lo Iacono doivent être cités. [Références R8/R9](REFERENCES.md).

Le comptage enregistré de l’archive étudiée est **31 269 264 événements**, **4 304 857 utilisateurs** et **3 512 330 IP normalisées**, du 2020-02-03T12:43:30.772Z au 2021-02-28T23:59:58.756Z. Réussites : 12 541 442; échecs : 18 727 822. **Is Attack IP : 3 096 977 positifs**, 82 975 IP et 742 349 utilisateurs associés. **Is Account Takeover : 141 positifs**, 111 IP et 138 utilisateurs. Le résumé officiel annonce un autre volume arrondi (>33 millions) : il n’est pas utilisé pour remplacer le comptage du fichier effectivement traité. Aucun site hospitalier n’est renseigné.

Une IP marquée attaque peut émettre des tentatives bloquées sans qu’aucun compte soit compromis. Inversement, non marqué n’est pas une attestation de comportement légitime. Les deux labels ne sont pas fusionnés. La cible ATO ne permet ni 650 positifs distincts par jeu ni des tests ATO indépendants partout : D4 et toutes les sous-partitions D5 en ont zéro. Attack IP devient donc la cible expérimentale principale, avec ses limites.

Archive : 1 093 700 330 octets; CSV annoncé dans l’archive : 9 052 907 531 octets. SHA-256 archive : `ca1d974e97aebfb30878a613f4ca5c793860a98ba2acb5185c9bc610d7432a33`. La lecture/ingestion est progressive, avec traitement sur disque et tri chronologique; warm-up de 30 jours. Les partitions ci-dessous correspondent à l’après-warm-up; leurs SHA sont enregistrés dans le manifeste source. Les données volumineuses RBA ont ensuite été supprimées intentionnellement, avant S4, avec conservation des rapports. Elles ne sont pas restaurées dans ce lot. Les chiffres historiques et les graphiques subsistent, mais une reproduction complète exigerait de retrouver les données autorisées et de contrôler leur hash.

RBA a aussi des champs pays/ASN/navigateur/OS/appareil. Leur présence publique ne prouve pas leur collecte Keycloak. L’étude sépare le noyau compatible et l’enrichissement appareil. Un identifiant concentre 14 025 899 événements (44,86 %); aucune interprétation de son identité réelle n’est déduite. Les IP ont un label Attack IP constant dans le profil enregistré : l’overlap d’IP entre périodes représente un risque de dépendance, même si les IP brutes ne sont pas des features. D3 partage 9 197 de ses 17 944 IP positives avec D1.

| Panel | Brut | Éligible | Retenu/flux | Négatifs | Positifs | Prévalence | Comptes | Sites | Graine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | ND | 11600479 | 11600479 | 10503855 | 1096624 | 9.45 % | 2306704 | ND | voir configuration |
| D2 | ND | 4350180 | 4350180 | 3929272 | 420908 | 9.68 % | 1161032 | ND | voir configuration |
| D3 | ND | 4350180 | 4350180 | 3957929 | 392251 | 9.02 % | 943147 | ND | voir configuration |
| D4 | ND | 4350180 | 4350180 | 3909250 | 440930 | 10.14 % | 833267 | ND | voir configuration |
| D5a | ND | 2175090 | 2175090 | 1922220 | 252870 | 11.63 % | 570804 | ND | voir configuration |
| D5b | ND | 1087545 | 1087545 | 950836 | 136709 | 12.57 % | 341143 | ND | voir configuration |
| D5c | ND | 1087545 | 1087545 | 951759 | 135786 | 12.49 % | 313140 | ND | voir configuration |

| Panel | Début UTC enregistré | Fin UTC enregistrée |
| --- | --- | --- |
| D1 | 2020-03-04T12:43:30.772000+00:00 | 2020-08-14T16:10:43.575000+00:00 |
| D2 | 2020-08-14T16:10:43.575000+00:00 | 2020-10-13T10:43:49.342000+00:00 |
| D3 | 2020-10-13T10:43:49.342000+00:00 | 2020-11-30T06:47:00.012000+00:00 |
| D4 | 2020-11-30T06:47:00.012000+00:00 | 2021-01-08T06:17:01.419000+00:00 |
| D5a | 2021-01-08T06:17:01.419000+00:00 | 2021-02-01T09:44:46.405000+00:00 |
| D5b | 2021-02-01T09:44:46.405000+00:00 | 2021-02-15T06:52:28.380000+00:00 |
| D5c | 2021-02-15T06:52:28.380000+00:00 | 2021-02-28T23:59:58.757000+00:00 |

Pour RBA la fin est exclusive; pour les flux synthétiques, il s’agit des min/max enregistrés. Une période absente du résumé peut être retrouvée dans la configuration, sans la présenter comme un min/max effectivement observé.

Manifeste original : [source](evidence/S3/experiments/ml/public_dataset/reports/results/full/data.json). Les empreintes complètes et métadonnées conservées sont accessibles dans le [tableau machine](tables/dataset_panels.json).

## S4

Simulations de 14 jours de warm-up puis 28 jours évaluables. Historiques issus de UEBA puis transformations : sites de huit utilisateurs, partage NAT par session .23 (D5 : .36), trois profils, rôles indépendants, cinq scénarios positifs et deux normaux. Les cohortes ont des utilisateurs, sites et incidents distincts. L’échantillonnage équilibré a lieu après calcul des historiques; il ne duplique pas les anomalies. D4b retient 3 800 négatifs et 200 positifs (5 %).

Le générateur de base utilise une probabilité de session positive .27; certaines sessions ordinaires post-warm-up deviennent indiscernables (.045 conditionnelle), et 45 % des combinés deviennent activité répartie. Le label correspond au scénario final. Une issue LOGIN peut donc être positive et LOGIN_ERROR négative. Un bruit de remplacement aléatoire des issues est appliqué avec probabilité .10, et .12 supplémentaire aux rares légitimes. Le remplacement choisit uniformément LOGIN/LOGIN_ERROR, ce qui n’équivaut pas à inverser systématiquement le résultat.

Défauts établis dans l’[analyse des données archivée](evidence/S4/experiments/ml/supervised_boosting/reports/DATASET_ANALYSIS.md) : remappage par dernier octet confondant deux IP régulières; moyenne horaire linéaire; une seule session quotidienne héritée; activité « répartie » essentiellement espacée de quelques minutes dans une même session. Ces défauts ne sont pas effacés des résultats historiques. [Spécifications de cohortes et transformations](evidence/S4/experiments/ml/supervised_boosting/src/dataset.py).

| Panel | Brut | Éligible | Retenu/flux | Négatifs | Positifs | Prévalence | Comptes | Sites | Graine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | 29447 | 20847 | 6600 | 3350 | 3250 | 49.24 % | 240 | 30 | 421 |
| D2 | 10454 | 7434 | 1320 | 670 | 650 | 49.24 % | 90 | 12 | 715 |
| D3 | 11724 | 8231 | 1320 | 670 | 650 | 49.24 % | 90 | 12 | 182 |
| D4a | 11180 | 7757 | 1320 | 670 | 650 | 49.24 % | 90 | 12 | 297 |
| D4b | 16116 | 11393 | 4000 | 3800 | 200 | 5.00 % | 130 | 17 | 818 |
| D5a | 10595 | 7283 | 1320 | 670 | 650 | 49.24 % | 90 | 12 | 623 |
| D5b | 8346 | 5817 | 660 | 335 | 325 | 49.24 % | 65 | 9 | 995 |
| D5c | 11171 | 7838 | 1320 | 670 | 650 | 49.24 % | 90 | 12 | 564 |

| Panel | Début UTC enregistré | Fin UTC enregistrée |
| --- | --- | --- |
| D1 | 2023-01-15T00:31:24+00:00 | 2023-02-11T23:45:26+00:00 |
| D2 | 2023-03-15T01:22:43+00:00 | 2023-04-11T23:10:10+00:00 |
| D3 | 2023-05-15T00:15:17+00:00 | 2023-06-11T23:20:15+00:00 |
| D4a | 2023-07-15T00:22:39+00:00 | 2023-08-11T21:35:38+00:00 |
| D4b | 2023-09-15T00:10:53+00:00 | 2023-10-12T23:22:14+00:00 |
| D5a | 2023-11-15T00:18:21+00:00 | 2023-12-12T23:35:22+00:00 |
| D5b | 2024-01-15T00:07:55+00:00 | 2024-02-12T00:09:15+00:00 |
| D5c | 2024-03-15T01:04:17+00:00 | 2024-04-11T22:39:47+00:00 |

Pour RBA la fin est exclusive; pour les flux synthétiques, il s’agit des min/max enregistrés. Une période absente du résumé peut être retrouvée dans la configuration, sans la présenter comme un min/max effectivement observé.

### Répartition sauvegardée par scénario

| Panel | Scénarios : nombres de lignes |
| --- | --- |
| D1 | ordinaire: 2707; rafale: 1814; rare_legitime: 643; faible_volume: 417; combine: 412; activite_repartie: 323; connexion_indiscernable: 284 |
| D2 | ordinaire: 531; rafale: 358; rare_legitime: 139; combine: 105; faible_volume: 84; activite_repartie: 64; connexion_indiscernable: 39 |
| D3 | ordinaire: 531; rafale: 346; rare_legitime: 139; combine: 85; activite_repartie: 82; faible_volume: 81; connexion_indiscernable: 56 |
| D4a | ordinaire: 536; rafale: 383; rare_legitime: 134; faible_volume: 83; activite_repartie: 76; combine: 69; connexion_indiscernable: 39 |
| D4b | ordinaire: 2979; rare_legitime: 821; rafale: 112; faible_volume: 32; activite_repartie: 23; combine: 22; connexion_indiscernable: 11 |
| D5a | ordinaire: 525; rafale: 333; rare_legitime: 145; faible_volume: 97; combine: 87; activite_repartie: 87; connexion_indiscernable: 46 |
| D5b | ordinaire: 288; rafale: 177; rare_legitime: 47; faible_volume: 46; activite_repartie: 41; connexion_indiscernable: 33; combine: 28 |
| D5c | ordinaire: 517; rafale: 357; rare_legitime: 153; combine: 91; faible_volume: 88; activite_repartie: 75; connexion_indiscernable: 39 |

Manifeste original : [source](evidence/S4/experiments/ml/supervised_boosting/results/datasets.json). Les empreintes complètes et métadonnées conservées sont accessibles dans le [tableau machine](tables/dataset_panels.json).

## S5

Générateur corrigé, 30 jours de warm-up et 36 jours planifiés d’évaluation. Un incident réparti peut déborder de 1 à 3 jours : la période effective et les dénominateurs jours ne sont pas toujours 36. Une décision de session positive suit Bernoulli(.01 ou .05); ce n’est pas la prévalence par événement. Les positifs comportent souvent davantage de tentatives, d’où une prévalence observée différente.

Trois profils et quatre rôles indépendants. Paramètres individuels inchangés de S2, avec probabilité de session supplémentaire p~U(.20,.65). Sur un jour actif, N_sessions=1+Bernoulli(p)+Bernoulli(p/3). Les créneaux supplémentaires décalent l’heure de ±3..6 h puis +7..10 h, modulo 24. Une variation légitime survient avec probabilité .13 conditionnellement à une session non positive. Les scénarios positifs sont tirés avec poids (.30,.30,.165,.135,.10) : rafale, faible_volume, combine, activite_repartie, connexion_indiscernable. Ces probabilités portent sur les incidents tirés, pas sur la proportion de lignes finale.

Rafale ajoute 2..7 tentatives et U(.16,.52) au taux d’erreur de base. Faible volume : 1..3 tentatives, décalage −4..5 h, alternative IP .24. Combiné/réparti : décalage −6..7 h, taux +.25, alternative .54. Rare légitime : −4..4 h, +0..4 tentatives, taux +.15, alternative .25. Indiscernable : mêmes tirages observables qu’ordinaire; il reste dans les métriques globales. L’évaluation « observable » est une analyse conditionnelle utilisant la connaissance du scénario, indisponible en exploitation.

Les nouvelles IP régulières conservent deux canaux distincts par personne dans 198.18.site.(10+2×rang_local+canal); NAT intentionnel en .1, alternatives dans 198.19.site.*. Les horaires utilisent la distance circulaire. Les deux bras avant/après utilisent les mêmes événements latents et tirages : ils isolent conjointement remappage et correction horaire, pas chacun séparément. Ils partagent déjà les nouveaux mécanismes multi-sessions/multi-jours; « avant » n’est donc pas un nouvel exemplaire exact de S4.

Bruit configurable, niveaux low=(0,0), reference=(.10,.12), high=(.20,.24). q agit sur tous les événements, r uniquement sur les rares légitimes; probabilité totale de remplacement pour ces derniers q+(1−q)r, et probabilité de changement effectif moitié de cette valeur. Les modèles/seuils sont ajustés au niveau reference; low/high constituent une sensibilité à bruit changé, pas une optimisation du bruit pour obtenir de meilleurs scores. Les bruts conservent incident, scénario, paramètres, IP avant/après, issue de base et tirages. Aucun de ces paramètres cachés n’entre dans les features.

D1 et D5a sont ensuite sous-échantillonnés à environ 670/650 pour les comparaisons supervisées. Les tests et métriques de séquence gardent les flux complets. [Configuration](evidence/S5/experiments/ml/corrected_dataset/config.json), [générateur et correction](evidence/S5/experiments/ml/corrected_dataset/src/generator.py).

| Panel | Brut | Éligible | Retenu/flux | Négatifs | Positifs | Prévalence | Comptes | Sites | Graine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | 51270 | 29598 | 29598 | 27931 | 1667 | 5.63 % | 170 | 22 | 15421 |
| D2 | 23206 | 13451 | 13451 | 12635 | 816 | 6.07 % | 80 | 10 | 15715 |
| D3 | 22416 | 13003 | 13003 | 12296 | 707 | 5.44 % | 80 | 10 | 15182 |
| D4a | 28952 | 16417 | 16417 | 16174 | 243 | 1.48 % | 100 | 13 | 15297 |
| D4b | 30324 | 17644 | 17644 | 16656 | 988 | 5.60 % | 100 | 13 | 15818 |
| D5a | 38276 | 22054 | 22054 | 20763 | 1291 | 5.85 % | 130 | 17 | 15623 |
| D5b | 20757 | 11895 | 11895 | 11210 | 685 | 5.76 % | 70 | 9 | 15995 |
| D5c | 29048 | 16309 | 16309 | 16062 | 247 | 1.51 % | 100 | 13 | 15564 |

| Panel | Début UTC enregistré | Fin UTC enregistrée |
| --- | --- | --- |
| D1 | 2022-01-31T00:07:24+00:00 | 2022-03-08T02:04:26+00:00 |
| D2 | 2022-05-01T00:06:35+00:00 | 2022-06-08T18:18:50+00:00 |
| D3 | 2022-07-31T00:11:32+00:00 | 2022-09-06T16:36:02+00:00 |
| D4a | 2022-10-31T00:28:48+00:00 | 2022-12-05T23:40:29+00:00 |
| D4b | 2023-01-31T00:07:23+00:00 | 2023-03-10T19:14:30+00:00 |
| D5a | 2023-05-01T00:05:59+00:00 | 2023-06-08T12:27:39+00:00 |
| D5b | 2023-07-31T00:02:26+00:00 | 2023-09-05T03:05:40+00:00 |
| D5c | 2023-10-31T00:16:48+00:00 | 2023-12-06T00:16:39+00:00 |

Pour RBA la fin est exclusive; pour les flux synthétiques, il s’agit des min/max enregistrés. Une période absente du résumé peut être retrouvée dans la configuration, sans la présenter comme un min/max effectivement observé.

### Répartition sauvegardée par scénario

| Panel | Scénarios : nombres de lignes |
| --- | --- |
| D1 | ordinaire: 22753; rare_legitime: 5178; rafale: 904; combine: 233; faible_volume: 205; activite_repartie: 184; connexion_indiscernable: 141 |
| D2 | ordinaire: 10351; rare_legitime: 2284; rafale: 452; faible_volume: 115; activite_repartie: 106; combine: 102; connexion_indiscernable: 41 |
| D3 | ordinaire: 10242; rare_legitime: 2054; rafale: 343; combine: 119; faible_volume: 97; activite_repartie: 97; connexion_indiscernable: 51 |
| D4a | ordinaire: 13148; rare_legitime: 3026; rafale: 170; connexion_indiscernable: 21; faible_volume: 19; activite_repartie: 18; combine: 15 |
| D4b | ordinaire: 13553; rare_legitime: 3103; rafale: 606; faible_volume: 124; combine: 102; activite_repartie: 88; connexion_indiscernable: 68 |
| D5a | ordinaire: 16975; rare_legitime: 3788; rafale: 659; faible_volume: 185; combine: 182; activite_repartie: 136; connexion_indiscernable: 129 |
| D5b | ordinaire: 9064; rare_legitime: 2146; rafale: 393; faible_volume: 91; activite_repartie: 83; combine: 73; connexion_indiscernable: 45 |
| D5c | ordinaire: 12983; rare_legitime: 3079; rafale: 162; faible_volume: 35; connexion_indiscernable: 25; combine: 13; activite_repartie: 12 |

Manifeste original : [source](evidence/S5/experiments/ml/corrected_dataset/results/datasets.json). Les empreintes complètes et métadonnées conservées sont accessibles dans le [tableau machine](tables/dataset_panels.json).

## S6

Les flux D1/D2/D3/D5 réutilisent les bruts S5 après contrôle SHA-256, puis ajoutent les regroupements collectifs. **D4a et D4b sont régénérés avec seed +13 000**, soit 28297 et 28818 : il s’agit bien de nouveaux tests finaux, et non des D4 déjà examinés en S5. Aucun équilibrage 50/50; les supervisés utilisent la pondération expérimentale des classes, ou un poids neutre comme ablation XGBoost.

Par site/semaine, des triplets de sessions de comptes distincts partagent une IP NAT et un ancrage à 0..8 minutes. Des sessions ordinaires donnent nat_legitime; des sessions déjà positives donnent collectif_suspect. Les labels restent ceux des incidents sources, sans être définis par des seuils de features. Le mécanisme de partage est le même pour les deux classes. Les quantités dépendent des triplets réellement disponibles : D4a a zéro incident collectif suspect; D4b en a 25, couvrant 335 lignes. Cette faible couverture interdit une conclusion universelle sur les attaques collectives.

Le modèle ne reçoit ni le numéro de site, ni les identifiants d’incident, ni l’IP brute. Le scénario fournit seulement une évaluation a posteriori. Les six autres cohortes réutilisées ne constituent pas six nouvelles réplications indépendantes de S5. [Preuve des nouvelles graines et réutilisations](evidence/S6/experiments/ml/behavioral_features/src/prepare.py), [manifestes](evidence/S6/experiments/ml/behavioral_features/results/datasets.json).

| Panel | Brut | Éligible | Retenu/flux | Négatifs | Positifs | Prévalence | Comptes | Sites | Graine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | 51270 | 29598 | 29598 | 27931 | 1667 | 5.63 % | 170 | 22 | 15421 |
| D2 | 23206 | 13451 | 13451 | 12635 | 816 | 6.07 % | 80 | 10 | 15715 |
| D3 | 22416 | 13003 | 13003 | 12296 | 707 | 5.44 % | 80 | 10 | 15182 |
| D4a | 28758 | 16530 | 16530 | 16336 | 194 | 1.17 % | 100 | 13 | 28297 |
| D4b | 29902 | 17428 | 17428 | 16390 | 1038 | 5.96 % | 100 | 13 | 28818 |
| D5a | 38276 | 22054 | 22054 | 20763 | 1291 | 5.85 % | 130 | 17 | 15623 |
| D5b | 20757 | 11895 | 11895 | 11210 | 685 | 5.76 % | 70 | 9 | 15995 |
| D5c | 29048 | 16309 | 16309 | 16062 | 247 | 1.51 % | 100 | 13 | 15564 |

| Panel | Début UTC enregistré | Fin UTC enregistrée |
| --- | --- | --- |
| D1 | 2022-01-31T00:07:24+00:00 | 2022-03-08T02:04:26+00:00 |
| D2 | 2022-05-01T00:06:35+00:00 | 2022-06-08T18:18:50+00:00 |
| D3 | 2022-07-31T00:11:32+00:00 | 2022-09-06T16:36:02+00:00 |
| D4a | 2022-10-31T00:08:14+00:00 | 2022-12-05T23:36:45+00:00 |
| D4b | 2023-01-31T00:09:18+00:00 | 2023-03-09T01:04:07+00:00 |
| D5a | 2023-05-01T00:05:59+00:00 | 2023-06-08T12:27:39+00:00 |
| D5b | 2023-07-31T00:02:26+00:00 | 2023-09-05T03:05:40+00:00 |
| D5c | 2023-10-31T00:16:48+00:00 | 2023-12-06T00:16:39+00:00 |

Pour RBA la fin est exclusive; pour les flux synthétiques, il s’agit des min/max enregistrés. Une période absente du résumé peut être retrouvée dans la configuration, sans la présenter comme un min/max effectivement observé.

### Répartition sauvegardée par scénario

| Panel | Scénarios : nombres de lignes |
| --- | --- |
| D1 | activite_repartie: 184; collectif_suspect: 545; combine: 122; connexion_indiscernable: 141; faible_volume: 110; nat_legitime: 1131; ordinaire: 21622; rafale: 565; rare_legitime: 5178 |
| D2 | activite_repartie: 106; collectif_suspect: 317; combine: 49; connexion_indiscernable: 41; faible_volume: 57; nat_legitime: 541; ordinaire: 9810; rafale: 246; rare_legitime: 2284 |
| D3 | activite_repartie: 97; collectif_suspect: 238; combine: 76; connexion_indiscernable: 51; faible_volume: 56; nat_legitime: 546; ordinaire: 9696; rafale: 189; rare_legitime: 2054 |
| D4a | activite_repartie: 45; combine: 19; connexion_indiscernable: 33; faible_volume: 21; nat_legitime: 675; ordinaire: 12375; rafale: 76; rare_legitime: 3286 |
| D4b | activite_repartie: 192; collectif_suspect: 335; combine: 65; connexion_indiscernable: 87; faible_volume: 78; nat_legitime: 705; ordinaire: 12445; rafale: 281; rare_legitime: 3240 |
| D5a | activite_repartie: 136; collectif_suspect: 322; combine: 140; connexion_indiscernable: 129; faible_volume: 114; nat_legitime: 843; ordinaire: 16132; rafale: 450; rare_legitime: 3788 |
| D5b | activite_repartie: 83; collectif_suspect: 256; combine: 46; connexion_indiscernable: 45; faible_volume: 48; nat_legitime: 508; ordinaire: 8556; rafale: 207; rare_legitime: 2146 |
| D5c | activite_repartie: 12; collectif_suspect: 16; combine: 13; connexion_indiscernable: 25; faible_volume: 32; nat_legitime: 640; ordinaire: 12343; rafale: 149; rare_legitime: 3079 |

Manifeste original : [source](evidence/S6/experiments/ml/behavioral_features/results/datasets.json). Les empreintes complètes et métadonnées conservées sont accessibles dans le [tableau machine](tables/dataset_panels.json).

## Disponibilité, licence et portée des labels

Les fichiers ignorés présents dans le worktree voisin restent à leur emplacement; aucune ligne n’est modifiée. La copie documentaire contient seulement les rapports, résultats légers, configurations et sources, avec hash par fichier. Les bruts RBA supprimés et les modèles expérimentaux ne sont pas recréés. Les nombres d’IP/sites non enregistrés ne sont pas déduits d’une formule d’adressage. Une collision de vecteurs portant des labels opposés peut être normale si les observations ne suffisent pas à distinguer les causes; elle impose une limite de discrimination, sans prouver une faute du classifieur.

Les annotations synthétiques sont connues par construction et peuvent contenir des incidents indiscernables. Les annotations publiques caractérisent une collecte et une méthode d’étiquetage précises, avec leurs limites. Les futurs logs Keycloak ne sont pas automatiquement annotés; LOGIN/LOGIN_ERROR et prédictions de modèle ne remplacent pas une expertise indépendante.
