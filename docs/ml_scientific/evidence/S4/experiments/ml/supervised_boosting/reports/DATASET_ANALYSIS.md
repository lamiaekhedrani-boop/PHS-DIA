# Analyse des données de l’étude supervisée PHS-DIA

**Périmètre.** Étude `experiment/ml-supervised-boosting`, commit `1efe6a4`. Lecture des huit CSV locaux, du manifeste, du code et des résultats archivés. Chacune des huit empreintes SHA-256 concorde avec le manifeste. Les statistiques sont descriptives. L’analyse n’exécute ni le générateur, ni l’extracteur, ni un modèle. Les chiffres de l’étude restent ceux du commit d’origine.

## 1. Population, volumes et traçabilité

| Étape | Lignes | Normales | Anormales | Précision |
|---|---|---|---|---|
| Événements rendus, warm-up inclus | 109 033 | 83 375 | 25 658 | Total du manifeste, classes déduites du warm-up entièrement normal |
| Warm-up, historique seulement | 32 433 | 32 433 | 0 | Déduit des effectifs et des règles de scénario |
| Après extraction, avant tirage | 76 600 | 50 942 | 25 658 | 33,50 % de positifs |
| CSV retenus | 17 860 | 10 835 | 7 025 | 9 671 incidents distincts |

Les **885 comptes configurés** et les **116 sites définis** sont tous représentés dans les CSV retenus. Les trois profils comportementaux sont bureau, garde et mobile. Les quatre rôles sont des métadonnées et ne gouvernent pas les tirages. On observe **deux scénarios normaux** et **cinq scénarios anormaux**. Un site désigne un bloc d'au plus huit comptes dans une cohorte. Deux cohortes peuvent employer les mêmes adresses synthétiques, mais leur nom de site, leur période et leur état d’historique sont distincts.

**Nombre d’IP.** Le générateur produit des IPv4 de la forme `198.18.site.hôte`. Les CSV ne conservent ni l’adresse ni le type brut d’événement. Le manifeste n’enregistre aucun décompte d’IP. Le nombre distinct d’adresses observées, tant en brut qu’après échantillonnage, est donc **indisponible**. Les caractéristiques `unique_ips_24h` et `users_per_ip_10min` sont des agrégats qui ne permettent pas de reconstruire cette cardinalité. Le nombre d’utilisateurs et de sites est vérifié sur les CSV, et le nombre d’événements bruts et le nombre de lignes avant tirage proviennent du manifeste. [Manifeste](../results/datasets.json) · [Écriture des CSV et des métadonnées](../src/dataset.py#L112)

## 2. Génération statistique, du profil à l’événement

### Tirages communs

Notation. `U[a,b]` est l’uniforme continue, `Ud{a..b}` la discrète inclusive, `N(μ,σ²)` la normale et `Bern(p)` la Bernoulli. Les profils sont tirés une fois par compte, les scénarios et la mobilité une fois par session, les incréments de temps et l’issue une fois par événement. Lorsque le code ne donne pas de justification empirique pour un paramètre, le rôle expliqué ci-dessous est celui qu’il joue dans la simulation. Les valeurs n’ont pas été estimées sur des logs hospitaliers.

| Variable ou mécanisme | Loi, formule et paramètres exacts | Rôle dans la simulation |
|---|---|---|
| Profil | Catégorielle bureau/garde/mobile. Poids D1/D2 5/3/2, D3 4/4/2, D4a/b 4/3/3, D5a/b/c 2/4/4. Les poids sont divisés par 10. | Représenter plusieurs rythmes et modifier leur composition entre cohortes. |
| Rôle | Uniforme sur ADMIN_SYS, ADMIN_HOSP, ASSISTANT et MEDECIN, soit 25 % chacun. Tirage séparé. | Documenter la population simulée. Aucun effet dans la génération conditionnellement aux autres tirages. |
| Heure habituelle `shift` | `μ_profil + N(0,1,8²)`, avec μ = 12 h, 2 h et 16 h respectivement. Support théorique non borné avant réduction modulo 24. | Donner un rythme propre au compte et représenter des gardes légitimes de nuit. |
| Activité individuelle A et session journalière | `A ~ U[0,58;0,94]`. Pour chaque jour accessible, `I_actif ~ Bern(A)`. Au plus une session de base par compte et par jour nominal. | Introduire des jours sans événement et une fréquence hétérogène entre comptes. |
| Entrée dans le calendrier | Comptes d'indice divisible par 9 à partir du jour 14. Autres à partir du jour 0. Jours nominaux jusqu’à 41 inclus. | Créer des comptes sans historique initial. Les 14 premiers jours des autres comptes alimentent l’historique. |
| Cadence P et taille ordinaire B | `P ~ U[1,8;4,5]` par compte. `X | P ~ Exp(taux 1/P)`. `B = 1 + min(12, floor(X))`, soit 1–13. `P(B=k | P)=exp(-(k-1)/P)-exp(-k/P)` pour k=1…12, masse `exp(-12/P)` en 13. | Des sessions courtes fréquentes et une queue tronquée. Les scénarios modifient ensuite B. |
| Heure de session | `H = round(N(shift + d,2,6²)) mod 24`. `d=2` si jour nominal ≥ 24 et indice du compte divisible par 5, sinon 0. Puis décalage de scénario et modulo 24. | Bruit horaire et dérive partielle du planning. Le modulo replie l’heure sur le même jour nominal. |
| Minute et intervalles | `M ~ Ud{0..39}`. `t_j = début UTC + jour + H heures + M minutes + Σ(k=0..j) Δ_k`, avec `Δ_k ~ Ud{12..90}` secondes. Le premier événement a déjà un incrément. | Éviter la simultanéité systématique sans imposer une durée fixe à la session. |
| Mobilité et IP de base | `Q ~ U[0,20;0,50]` pour mobile, `U[0,04;0,16]` sinon. `R ~ Bern(Q)`. IP de base `192.0.2.(i+1)` si R=0, `198.51.100.(i+1)` sinon, avant l’exception éventuelle de scénario. | Créer des variations réseau de base. **La rotation seule disparaît au remappage**, car les deux préfixes ont le même dernier octet. |
| IP ponctuelle de scénario | Si le scénario déclenche le changement, dernier octet `J ~ Ud{1..240}`, préfixe intermédiaire `203.0.113`. Probabilités par scénario dans le tableau suivant. | Ajouter des changements d’adresse qui peuvent toucher une session normale ou anormale. Des collisions restent possibles. |
| Site et adresse finale | Site numérique `floor(i/8)`, site enregistré `cohorte-site`. Par session `NAT ~ Bern(0,23)` hors D5, `Bern(0,36)` en D5. Hôte 1 si NAT, sinon `10 + (dernier_octet % 220)`, support de la formule 10–229. | Introduire le partage interne à un site et rendre les contextes IP séparables dans les folds. Le modulo peut réunir des origines différentes dans un site. |
| Échec de base et issue | `F ~ U[0,07;0,22]` une fois par compte. Par événement, `échec_initial ~ Bern(p)`, avec p calculé à partir de F et du scénario. Issue `LOGIN_ERROR` en cas d’échec, `LOGIN` sinon. | Donner des erreurs ordinaires et une propension persistante propre au compte. |
| Bruit de l’issue finale | Remplacement par un tirage uniforme LOGIN/LOGIN_ERROR avec probabilité `q=0,10`. Pour rare légitime, `q=1−0,90×0,88=0,208`. Donc `P(LOGIN_ERROR | p, scénario)=(1−q)p+q/2`. | Augmenter le chevauchement. Un remplacement peut laisser l’issue identique. La classe ne change pas. |
| Variation D5 et calendrier final | Ajout de +3 600 000 ms pour les comptes mobiles en D5. En activité répartie, ajout de `j × S` secondes, avec `S ~ Ud{110..550}` tiré une fois par session et j à partir de zéro. | Modifier la temporalité entre périodes et répartir certaines tentatives sur plusieurs fenêtres. Des événements peuvent franchir minuit. |
| Identifiants et heure sérialisée | `user = cohorte + indice`, `incident = user + jour nominal`, `event_id = incident + indice de tentative`, `time = int(timestamp UTC × 1000)` avant les décalages du rendu. | Garantir l’identité et permettre le tri. Ces champs et la catégorie de scénario ne sont pas remis au modèle. |

Les paramètres persistants sont tirés par le PRNG de la graine de cohorte. Le rendu utilise une seconde graine, `graine + 1000`. L’échantillonnage utilise `graine + classe` dans pandas. Extraits du code effectivement lu :

```python
shift = {"bureau": 12, "garde": 2, "mobile": 16}[profile] + rng.gauss(0, 1.8)
activity = rng.uniform(0.58, 0.94)
pace = rng.uniform(1.8, 4.5)
fail = rng.uniform(0.07, 0.22)
size = 1 + min(12, int(rng.expovariate(1 / pace)))
```

```python
shared = rng.random() < (.36 if name.startswith("D5") else .23)
spread = rng.randint(110, 550) if episode == "activite_repartie" else 0
host = 1 if shared else (10 + old_octet % 220)
if rng.random() < .10 or (episode == "rare_legitime" and rng.random() < .12):
    kind = rng.choice(("LOGIN", "LOGIN_ERROR"))
```

[Générateur statistique UEBA](../../src/ueba.py#L21) · [Rendu vers le format Keycloak](../src/dataset.py#L29)

### Scénarios et labels

Les probabilités suivantes s’appliquent à une **session active après warm-up**, avant tout tirage de lignes. Le générateur choisit une anomalie de base avec probabilité 27 %, répartie à parts égales entre rafale, faible volume et combinée. Sinon il choisit une variation légitime avec probabilité 13 % conditionnelle. Le rendu change 45 % des combinées en activité répartie et 4,5 % des sessions ordinaires en connexions indiscernables. Durant le warm-up, il n’y a que des sessions ordinaires (87 %) ou rares légitimes (13 %). Un scénario avec des sessions plus longues génère davantage de lignes par session. Le tableau distingue donc probabilité théorique de session et effectif observé **après échantillonnage**.

| Scénario | Classe | Description | Paramètres | Variables modifiées | Lignes retenues | P(session active) |
|---|---|---|---|---|---|---|
| `ordinaire` | Normale | Activité habituelle du profil | B = 1–13, p=F. Saison horaire et NAT communs. | Aucune modification propre au scénario | 8 614 | 60,65205 % |
| `rare_legitime` | Normale | Variation légitime, dont erreurs ordinaires et changements réseau | Heure +Ud{−4..4}, B+Ud{0..4} (1–17), p=F+0,15 (0,22–0,37). IP ponctuelle à 25 %, q=20,8 %. | Heure, volume, issue, IP | 2 221 | 9,49 % |
| `rafale` | Anormale | Rafale de tentatives | B+Ud{2..7} (3–20), p=F+U[0,16;0,52] (0,23–0,74). | Volume, issue | 3 880 | 9 % |
| `faible_volume` | Anormale | Tentatives peu nombreuses | Ud{1..3} remplace B, heure +Ud{−4..5}, p=F. IP ponctuelle à 24 %. | Volume, heure, IP | 928 | 9 % |
| `combine` | Anormale | Signaux combinés sur une session | B inchangé, heure +Ud{−6..7}, p=F+0,25 (0,32–0,47). IP ponctuelle à 54 %. | Heure, issue, IP | 899 | 4,95 % |
| `activite_repartie` | Anormale | Combinée étalée dans le temps | Même paramètres que combinée, plus j×Ud{110..550} secondes avec un tirage commun à la session. | Temporalité, heure, issue, IP | 771 | 4,05 % |
| `connexion_indiscernable` | Anormale | Session ordinaire reclassée par le simulateur | Paramètres ordinaires inchangés. 4,5 % des sessions de base ordinaires hors warm-up sont reclassées. | Label uniquement | 547 | 2,85795 % |

```python
if day >= warmup and rng.random() < anomaly_rate:
    scenario = rng.choice(("rafale", "faible_volume", "combine"))
elif rng.random() < 0.13:
    scenario = "variation_legitime"
```

```python
label = int(episode in ("rafale", "faible_volume", "combine", "activite_repartie",
                        "connexion_indiscernable"))
```

Le **label final appartient à l’incident simulé**. Toutes ses tentatives héritent de ce label, quelle que soit leur issue. Une tentative réussie peut donc être positive et une tentative échouée négative. La somme théorique des probabilités positives de session après warm-up est **29,85795 %**. La classe n’est pas définie par un seuil de caractéristiques. Les effets conditionnels du scénario sur ces caractéristiques existent néanmoins par construction. [Attribution dans le générateur](../../src/ueba.py#L43) · [Attribution finale](../src/dataset.py#L38)

## 3. Partitions et équilibre

| Jeu | Rôle | Dimensions | Normales | Anormales | Comptes | Sites | Graine | CSV |
|---|---|---|---|---|---|---|---|---|
| D1 | Fitting et CV | 6 600 × 34 | 3 350 | 3 250 | 240 | 30 | 421 | D1.csv (`../data/D1.csv`, CSV local non livré) |
| D2 | Calibration du seuil | 1 320 × 34 | 670 | 650 | 90 | 12 | 715 | D2.csv (`../data/D2.csv`, CSV local non livré) |
| D3 | Sélection du modèle | 1 320 × 34 | 670 | 650 | 90 | 12 | 182 | D3.csv (`../data/D3.csv`, CSV local non livré) |
| D4a | Test final équilibré | 1 320 × 34 | 670 | 650 | 90 | 12 | 297 | D4a.csv (`../data/D4a.csv`, CSV local non livré) |
| D4b | Test final à 5 % | 4 000 × 34 | 3 800 | 200 | 130 | 17 | 818 | D4b.csv (`../data/D4b.csv`, CSV local non livré) |
| D5a | Fitting V2 | 1 320 × 34 | 670 | 650 | 90 | 12 | 623 | D5a.csv (`../data/D5a.csv`, CSV local non livré) |
| D5b | Calibration V2 | 660 × 34 | 335 | 325 | 65 | 9 | 995 | D5b.csv (`../data/D5b.csv`, CSV local non livré) |
| D5c | Test V2 | 1 320 × 34 | 670 | 650 | 90 | 12 | 564 | D5c.csv (`../data/D5c.csv`, CSV local non livré) |

| Jeu | Début du calendrier brut UTC | Première ligne retenue UTC | Dernière ligne retenue UTC | Brut | Avant tirage |
|---|---|---|---|---|---|
| D1 | 2023-01-01 | 2023-01-15 00:31:24 | 2023-02-11 23:45:26 | 29 447 | 20 847 |
| D2 | 2023-03-01 | 2023-03-15 01:22:43 | 2023-04-11 23:10:10 | 10 454 | 7 434 |
| D3 | 2023-05-01 | 2023-05-15 00:15:17 | 2023-06-11 23:20:15 | 11 724 | 8 231 |
| D4a | 2023-07-01 | 2023-07-15 00:22:39 | 2023-08-11 21:35:38 | 11 180 | 7 757 |
| D4b | 2023-09-01 | 2023-09-15 00:10:53 | 2023-10-12 23:22:14 | 16 116 | 11 393 |
| D5a | 2023-11-01 | 2023-11-15 00:18:21 | 2023-12-12 23:35:22 | 10 595 | 7 283 |
| D5b | 2024-01-01 | 2024-01-15 00:07:55 | 2024-02-12 00:09:15 | 8 346 | 5 817 |
| D5c | 2024-03-01 | 2024-03-15 01:04:17 | 2024-04-11 22:39:47 | 11 171 | 7 838 |

| Scénario | D1 | D2 | D3 | D4a | D4b | D5a | D5b | D5c | Total |
|---|---|---|---|---|---|---|---|---|---|
| `ordinaire` | 2 707 | 531 | 531 | 536 | 2 979 | 525 | 288 | 517 | 8 614 |
| `rare_legitime` | 643 | 139 | 139 | 134 | 821 | 145 | 47 | 153 | 2 221 |
| `rafale` | 1 814 | 358 | 346 | 383 | 112 | 333 | 177 | 357 | 3 880 |
| `faible_volume` | 417 | 84 | 81 | 83 | 32 | 97 | 46 | 88 | 928 |
| `combine` | 412 | 105 | 85 | 69 | 22 | 87 | 28 | 91 | 899 |
| `activite_repartie` | 323 | 64 | 82 | 76 | 23 | 87 | 41 | 75 | 771 |
| `connexion_indiscernable` | 284 | 39 | 56 | 39 | 11 | 46 | 33 | 39 | 547 |

Les caractéristiques sont calculées à partir des événements complets de chaque cohorte. Les lignes de warm-up ne sont pas écrites. Ensuite, `DataFrame.sample` tire séparément les classes sans remplacement à la taille prescrite et les remet en ordre par instant et identifiant. D4b cible 5 % de positifs. Les autres jeux ciblent 650/1 320 ou la proportion équivalente de D1 et D5b. Les huit CSV n’ont aucun compte, incident ou événement en commun. Les cinq folds D1 sont stratifiés et groupés par site. L’historique réseau est donc isolé entre folds par construction du namespace IP. Dans un panel, plusieurs lignes d’un incident sont possibles. Les effectifs en lignes ne sont pas autant d’incidents indépendants. [Spécifications, extraction et tirage](../src/dataset.py#L14) · [Contrôle des groupes](../src/study.py#L80)

## 4. Caractéristiques, formules et importance

Les CSV contiennent **34 colonnes** : neuf métadonnées et **25 caractéristiques**. Les dix retenues figurent ci-dessous en gras. Dans les formules, `H_w = [t−w,t)` est l’historique du même compte, `A_w` sa taille, `F_w` son nombre d’échecs, `e=1` pour un échec courant, `h` l’heure UTC, `S` le nombre de succès de `H_30j`, `S_i` ceux depuis l’IP courante. `IP_w` est l’ensemble des IP connues dans `H_w`. Les égalités temporelles voient le même passé avant la mise à jour. Les ratios historiques, écarts et durées sans historique valide valent zéro. Les IP absentes sont omises et les comptes absents ne partagent pas d’état.

| Variable | Type | Formule | Contexte Keycloak |
|---|---|---|---|
| **`attempts_10min`** | entier | A_10min + 1 | Compte |
| **`attempts_1h`** | entier | A_1h + 1 | Compte |
| `attempts_24h` | entier | A_24h + 1 | Compte |
| `activity_ratio` | réel | (A_10min + 1)/(A_24h + 1) | Compte |
| **`failures_10min`** | entier | F_10min + e | Compte |
| **`failures_1h`** | entier | F_1h + e | Compte |
| **`failures_24h`** | entier | F_24h + e | Compte |
| **`failure_rate_10min`** | réel | (F_10min + e)/(A_10min + 1) | Compte |
| `consecutive_failures` | entier | 0 si succès, sinon 1 + longueur de la suite finale d’échecs dans H_30j | Compte |
| **`historical_failure_rate`** | réel | F_30j/A_30j, ou 0 si A=0 | Compte |
| `hour` | entier | heure UTC 0–23 | Temps |
| `day_of_week` | entier | jour UTC 0–6, lundi=0 | Temps |
| `hour_sin` | réel | sin(2πh/24) | Temps |
| `hour_cos` | réel | cos(2πh/24) | Temps |
| **`time_since_last_attempt`** | réel | (t − dernier H_30j)/1 000 en secondes, ou 0 | Compte |
| `hour_deviation` | réel | distance absolue entre h et la moyenne arithmétique des heures de H_30j, ou 0. Distance non circulaire. | Compte |
| **`unusual_ip`** | binaire | 1 si IP disponible, S>0 et S_i=0 | IP+C |
| **`ip_frequency`** | réel | S_i/S si S>0 et IP disponible, sinon 0 | IP+C |
| `ip_change` | binaire | 1 si la dernière tentative de H_30j a une IP connue différente de l’IP courante connue | IP+C |
| `unique_ips_24h` | entier | cardinal de l’union de IP_24h et de l’IP courante si connue | IP+C |
| `history_size` | entier | A_30j | Compte |
| `account_activity_days` | réel | (t−premier H_30j)/86 400 000, ou 0 | Compte |
| `missing_subject` | binaire | 1 si userId absent | Compte |
| `missing_ip` | binaire | 1 si IP absente ou invalide après normalisation | IP |
| `users_per_ip_10min` | entier | nombre de comptes distincts à cette IP dans [t−10 min,t), union avec le compte courant si connu. 0 sans IP. | IP globale |

**Compatibilité Keycloak.** Les 25 variables sont calculables en différé à partir de `userId`, `ipAddress`, `time` et du type LOGIN/LOGIN_ERROR. Les horaires seuls n’exigent que `time`. Les signaux `IP+C` exigent un contexte par compte et une IP exploitable. Le signal `IP globale` exige aussi toutes les tentatives sur l’adresse pendant la fenêtre, avec déduplication et politique de retard. Les champs nécessaires existent dans le contrat de collecte, mais cela n’atteste pas le calcul applicatif de ces 25 features. L’inférence courante applique un autre contrat de quatre variables. [Extracteur causal historique](../../public_dataset/src/events.py#L89) · [Fenêtre réseau globale](../src/dataset.py#L70) · [Collecteur Keycloak](../../../../../APP_DELIVERED/backend/app/modules/audit/collector.py)

### Statistiques réelles sur les CSV conservés

Les tableaux agrègent les huit CSV retenus. Les écarts-types sont ceux de l’échantillon (`ddof=1`). Les moyennes globales combinent des cohortes et des proportions de classes imposées, dont D4b. Elles ne mesurent pas une population naturelle. Les statistiques D1 originales restent accessibles à part. [Distribution D1 originale](../results/descriptive_d1.csv)

#### Toutes les lignes — 17 860 observations

| Feature | Min. | Max. | Moy. | Médiane | Écart-type | Manquantes |
|---|---|---|---|---|---|---|
| `attempts_10min` | 1 | 16 | 3,8281 | 3 | 2,9219 | 0 |
| `attempts_1h` | 1 | 20 | 3,9508 | 3 | 3,0972 | 0 |
| `attempts_24h` | 1 | 32 | 5,6249 | 4 | 4,3546 | 0 |
| `activity_ratio` | 0,047619 | 1 | 0,78585 | 1 | 0,29127 | 0 |
| `failures_10min` | 0 | 11 | 1,1662 | 1 | 1,4801 | 0 |
| `failures_1h` | 0 | 13 | 1,217 | 1 | 1,5708 | 0 |
| `failures_24h` | 0 | 16 | 1,6683 | 1 | 1,9743 | 0 |
| `failure_rate_10min` | 0 | 1 | 0,2846 | 0,2 | 0,3169 | 0 |
| `consecutive_failures` | 0 | 13 | 0,44222 | 0 | 0,89287 | 0 |
| `historical_failure_rate` | 0 | 1 | 0,24479 | 0,24038 | 0,082768 | 0 |
| `hour` | 0 | 23 | 11,444 | 12 | 6,4667 | 0 |
| `day_of_week` | 0 | 6 | 3,0319 | 3 | 2,0093 | 0 |
| `hour_sin` | -1 | 1 | -0,035901 | 0 | 0,68173 | 0 |
| `hour_cos` | -1 | 1 | -0,1189 | -0,25882 | 0,72103 | 0 |
| `time_since_last_attempt` | 0 | 1,1161e+06 | 27646 | 65 | 58978 | 0 |
| `hour_deviation` | 0 | 22 | 3,8209 | 2,7027 | 3,7653 | 0 |
| `unusual_ip` | 0 | 1 | 0,027436 | 0 | 0,16335 | 0 |
| `ip_frequency` | 0 | 1 | 0,55944 | 0,63043 | 0,27384 | 0 |
| `ip_change` | 0 | 1 | 0,11551 | 0 | 0,31964 | 0 |
| `unique_ips_24h` | 1 | 2 | 1,1939 | 1 | 0,39536 | 0 |
| `history_size` | 0 | 204 | 77,435 | 76 | 31,572 | 0 |
| `account_activity_days` | 0 | 30 | 23,239 | 25,225 | 6,7987 | 0 |
| `missing_subject` | 0 | 0 | 0 | 0 | 0 | 0 |
| `missing_ip` | 0 | 0 | 0 | 0 | 0 | 0 |
| `users_per_ip_10min` | 1 | 2 | 1,0036 | 1 | 0,060219 | 0 |

#### Classe normale (0) — 10 835 observations

| Feature | Min. | Max. | Moy. | Médiane | Écart-type | Manquantes |
|---|---|---|---|---|---|---|
| `attempts_10min` | 1 | 16 | 3,6779 | 3 | 2,7869 | 0 |
| `attempts_1h` | 1 | 17 | 3,7084 | 3 | 2,8667 | 0 |
| `attempts_24h` | 1 | 26 | 5,3859 | 4 | 4,1489 | 0 |
| `activity_ratio` | 0,052632 | 1 | 0,78981 | 1 | 0,29168 | 0 |
| `failures_10min` | 0 | 8 | 0,78071 | 0 | 1,0382 | 0 |
| `failures_1h` | 0 | 9 | 0,79206 | 0 | 1,0696 | 0 |
| `failures_24h` | 0 | 12 | 1,2281 | 1 | 1,534 | 0 |
| `failure_rate_10min` | 0 | 1 | 0,20787 | 0 | 0,28078 | 0 |
| `consecutive_failures` | 0 | 7 | 0,28251 | 0 | 0,6455 | 0 |
| `historical_failure_rate` | 0 | 1 | 0,239 | 0,23478 | 0,080412 | 0 |
| `hour` | 0 | 23 | 11,437 | 12 | 6,4553 | 0 |
| `day_of_week` | 0 | 6 | 3,0585 | 3 | 2,0003 | 0 |
| `hour_sin` | -1 | 1 | -0,045988 | 0 | 0,67479 | 0 |
| `hour_cos` | -1 | 1 | -0,12396 | -0,25882 | 0,72614 | 0 |
| `time_since_last_attempt` | 0 | 1,1161e+06 | 29134 | 64 | 60082 | 0 |
| `hour_deviation` | 0 | 22 | 3,7063 | 2,6087 | 3,7078 | 0 |
| `unusual_ip` | 0 | 1 | 0,010337 | 0 | 0,10115 | 0 |
| `ip_frequency` | 0 | 1 | 0,58197 | 0,64634 | 0,26108 | 0 |
| `ip_change` | 0 | 1 | 0,11417 | 0 | 0,31803 | 0 |
| `unique_ips_24h` | 1 | 2 | 1,1847 | 1 | 0,38806 | 0 |
| `history_size` | 0 | 186 | 77,427 | 76 | 31,89 | 0 |
| `account_activity_days` | 0 | 30 | 23,228 | 25,251 | 6,8392 | 0 |
| `missing_subject` | 0 | 0 | 0 | 0 | 0 | 0 |
| `missing_ip` | 0 | 0 | 0 | 0 | 0 | 0 |
| `users_per_ip_10min` | 1 | 2 | 1,0045 | 1 | 0,0671 | 0 |

#### Classe anormale (1) — 7 025 observations

| Feature | Min. | Max. | Moy. | Médiane | Écart-type | Manquantes |
|---|---|---|---|---|---|---|
| `attempts_10min` | 1 | 16 | 4,0598 | 3 | 3,1046 | 0 |
| `attempts_1h` | 1 | 20 | 4,3248 | 3 | 3,3888 | 0 |
| `attempts_24h` | 1 | 32 | 5,9935 | 5 | 4,6302 | 0 |
| `activity_ratio` | 0,047619 | 1 | 0,77974 | 1 | 0,29056 | 0 |
| `failures_10min` | 0 | 11 | 1,7607 | 1 | 1,8234 | 0 |
| `failures_1h` | 0 | 13 | 1,8725 | 1 | 1,9495 | 0 |
| `failures_24h` | 0 | 16 | 2,3473 | 2 | 2,3497 | 0 |
| `failure_rate_10min` | 0 | 1 | 0,40295 | 0,4 | 0,33264 | 0 |
| `consecutive_failures` | 0 | 13 | 0,68854 | 0 | 1,1332 | 0 |
| `historical_failure_rate` | 0 | 1 | 0,25372 | 0,25 | 0,085516 | 0 |
| `hour` | 0 | 23 | 11,455 | 12 | 6,4848 | 0 |
| `day_of_week` | 0 | 6 | 2,9907 | 3 | 2,0225 | 0 |
| `hour_sin` | -1 | 1 | -0,020343 | 0 | 0,69205 | 0 |
| `hour_cos` | -1 | 1 | -0,1111 | -0,25882 | 0,71305 | 0 |
| `time_since_last_attempt` | 0 | 7,0589e+05 | 25352 | 68 | 57162 | 0 |
| `hour_deviation` | 0 | 22 | 3,9976 | 2,8372 | 3,8459 | 0 |
| `unusual_ip` | 0 | 1 | 0,053808 | 0 | 0,22565 | 0 |
| `ip_frequency` | 0 | 1 | 0,52468 | 0,6 | 0,28902 | 0 |
| `ip_change` | 0 | 1 | 0,11758 | 0 | 0,32213 | 0 |
| `unique_ips_24h` | 1 | 2 | 1,2081 | 1 | 0,40599 | 0 |
| `history_size` | 0 | 204 | 77,448 | 76 | 31,077 | 0 |
| `account_activity_days` | 0 | 30 | 23,257 | 25,174 | 6,7363 | 0 |
| `missing_subject` | 0 | 0 | 0 | 0 | 0 | 0 |
| `missing_ip` | 0 | 0 | 0 | 0 | 0 | 0 |
| `users_per_ip_10min` | 1 | 2 | 1,0023 | 1 | 0,047673 | 0 |

### Importances archivées sur le développement

Les deux colonnes Gini sont les `feature_importances_` du diagnostic D1 arbre et forêt, et la permutation est la baisse d’Average Precision sur un sous-pli D1 séparé, avec deux répétitions. Une baisse négative signifie que le mélange a amélioré le score sur ce sous-pli. Le classement retenu vient du rang moyen agrégé sur cinq folds. Les valeurs D1 ne sont pas les importances propres du Gradient Boosting final.

| Feature | Gini arbre | Gini forêt | Permutation AP | Écart-type permutation | Rang moyen CV | V1 |
|---|---|---|---|---|---|---|
| `failure_rate_10min` | 0,55244 | 0,17876 | 0,050362 | 0,0088486 | 1 | oui |
| `failures_1h` | 0,13382 | 0,14636 | 0,033685 | 0,011158 | 2,35 | oui |
| `ip_frequency` | 0,17898 | 0,10638 | 0,026237 | 0,00034129 | 2,95 | oui |
| `time_since_last_attempt` | 0,10652 | 0,041778 | 0,014885 | 0,00012557 | 5,25 | oui |
| `failures_10min` | 0 | 0,1017 | 0,011571 | 0,005985 | 7,2 | oui |
| `failures_24h` | 0 | 0,068761 | 0,010499 | 0,0037896 | 7,625 | oui |
| `attempts_10min` | 0 | 0,034405 | 0,0067279 | 0,00060296 | 9,4 | oui |
| `historical_failure_rate` | 0,013552 | 0,032511 | 0,00027897 | 0,00096723 | 10,525 | oui |
| `attempts_1h` | 0 | 0,034036 | -0,00096656 | 0,00033249 | 12,1 | oui |
| `unusual_ip` | 0 | 0,030869 | 0,0022265 | 0,0006287 | 12,2 | oui |
| `activity_ratio` | 0 | 0,015389 | 0,0020415 | 0,00025124 | 12,75 |  |
| `account_activity_days` | 0,009854 | 0,030958 | -0,0015776 | 0,00036526 | 13,225 |  |
| `hour_deviation` | 0 | 0,038484 | -0,0014175 | 0,00057362 | 13,725 |  |
| `history_size` | 0,0048234 | 0,024363 | 0,0016835 | 7,9963e-05 | 15,2 |  |
| `day_of_week` | 0 | 0,016703 | 0,00068116 | 0,00032758 | 15,65 |  |
| `consecutive_failures` | 0 | 0,029132 | 0,00080318 | 0,00012715 | 15,8 |  |
| `hour_sin` | 0 | 0,015437 | 0,0013392 | 0,00016812 | 16,25 |  |
| `hour` | 0 | 0,017705 | 0,00086406 | 0,00097313 | 16,95 |  |
| `attempts_24h` | 0 | 0,015549 | 0,00071402 | 0,0010059 | 18,35 |  |
| `ip_change` | 0 | 0,0015504 | 0,00014863 | 0,00011719 | 18,8 |  |
| `missing_ip` | 0 | 0 | 0 | 0 | 19,5 |  |
| `missing_subject` | 0 | 0 | 0 | 0 | 19,5 |  |
| `users_per_ip_10min` | 0 | 0 | 0 | 0 | 19,5 |  |
| `hour_cos` | 0 | 0,016083 | -0,0030037 | 0,00048638 | 19,55 |  |
| `unique_ips_24h` | 0 | 0,0030901 | 0,00050775 | 4,3587e-05 | 19,65 |  |

[Importances diagnostiques archivées](../results/feature_importance_d1.csv) · [Importances par fold](../results/feature_importance_folds.csv) · [Consensus](../results/ranking.csv) · [Variables figées de V1](../results/frozen.json)

## 5. Exemples vérifiables

Vingt lignes véritables de D1, choisies dans l’ordre du CSV à l’intérieur de chaque classe. Les tableaux sont des projections des mêmes lignes. L’identifiant de l’incident correspond à l’identifiant d’événement sans son dernier segment. Le CSV indiqué contient les valeurs exactes et les autres colonnes. D1.csv (`../data/D1.csv`, CSV local non livré)

| Événement | Classe | Scénario | Profil | Rôle | Site | Instant UTC |
|---|---|---|---|---|---|---|
| `D1-173-14-00` | 0 | `ordinaire` | garde | ADMIN_HOSP | D1-21 | 2023-01-15 00:31:24 |
| `D1-220-14-00` | 0 | `ordinaire` | garde | ADMIN_HOSP | D1-27 | 2023-01-15 01:04:10 |
| `D1-119-14-00` | 0 | `ordinaire` | garde | ADMIN_SYS | D1-14 | 2023-01-15 01:08:16 |
| `D1-119-14-02` | 0 | `ordinaire` | garde | ADMIN_SYS | D1-14 | 2023-01-15 01:10:16 |
| `D1-119-14-03` | 0 | `ordinaire` | garde | ADMIN_SYS | D1-14 | 2023-01-15 01:10:28 |
| `D1-186-14-01` | 0 | `rare_legitime` | garde | MEDECIN | D1-23 | 2023-01-15 01:17:03 |
| `D1-186-14-02` | 0 | `rare_legitime` | garde | MEDECIN | D1-23 | 2023-01-15 01:18:21 |
| `D1-186-14-04` | 0 | `rare_legitime` | garde | MEDECIN | D1-23 | 2023-01-15 01:20:19 |
| `D1-186-14-05` | 0 | `rare_legitime` | garde | MEDECIN | D1-23 | 2023-01-15 01:20:44 |
| `D1-126-14-01` | 0 | `ordinaire` | garde | MEDECIN | D1-15 | 2023-01-15 01:21:14 |
| `D1-167-14-00` | 1 | `rafale` | garde | ADMIN_HOSP | D1-20 | 2023-01-15 01:20:13 |
| `D1-167-14-02` | 1 | `rafale` | garde | ADMIN_HOSP | D1-20 | 2023-01-15 01:22:09 |
| `D1-167-14-04` | 1 | `rafale` | garde | ADMIN_HOSP | D1-20 | 2023-01-15 01:23:24 |
| `D1-167-14-06` | 1 | `rafale` | garde | ADMIN_HOSP | D1-20 | 2023-01-15 01:24:33 |
| `D1-167-14-07` | 1 | `rafale` | garde | ADMIN_HOSP | D1-20 | 2023-01-15 01:25:58 |
| `D1-026-14-00` | 1 | `faible_volume` | garde | ADMIN_SYS | D1-03 | 2023-01-15 02:05:45 |
| `D1-045-14-01` | 1 | `rafale` | garde | ADMIN_SYS | D1-05 | 2023-01-15 02:33:44 |
| `D1-045-14-03` | 1 | `rafale` | garde | ADMIN_SYS | D1-05 | 2023-01-15 02:36:16 |
| `D1-129-14-00` | 1 | `faible_volume` | garde | ASSISTANT | D1-16 | 2023-01-15 03:02:11 |
| `D1-237-14-00` | 1 | `faible_volume` | garde | ADMIN_HOSP | D1-29 | 2023-01-15 03:29:10 |

**Dix caractéristiques V1**

| Événement | `failure_rate_10min` | `failures_1h` | `ip_frequency` | `time_since_last_attempt` | `failures_10min` | `failures_24h` | `attempts_10min` | `historical_failure_rate` | `attempts_1h` | `unusual_ip` |
|---|---|---|---|---|---|---|---|---|---|---|
| `D1-173-14-00` | 1 | 1 | 0,71429 | 1,1207e+05 | 1 | 1 | 1 | 0,44 | 1 | 0 |
| `D1-220-14-00` | 0 | 0 | 0,875 | 69926 | 0 | 1 | 1 | 0,2 | 1 | 0 |
| `D1-119-14-00` | 0 | 0 | 0,80645 | 84302 | 0 | 5 | 1 | 0,2439 | 1 | 0 |
| `D1-119-14-02` | 0 | 0 | 0,81818 | 85 | 0 | 5 | 3 | 0,23256 | 3 | 0 |
| `D1-119-14-03` | 0,25 | 1 | 0,82353 | 12 | 1 | 6 | 4 | 0,22727 | 4 | 0 |
| `D1-186-14-01` | 0 | 0 | 0,97059 | 81 | 0 | 0 | 2 | 0,26087 | 2 | 0 |
| `D1-186-14-02` | 0,33333 | 1 | 0,97143 | 78 | 1 | 1 | 3 | 0,25532 | 3 | 0 |
| `D1-186-14-04` | 0,2 | 1 | 0,97222 | 56 | 1 | 1 | 5 | 0,26531 | 5 | 0 |
| `D1-186-14-05` | 0,33333 | 2 | 0,97297 | 25 | 2 | 2 | 6 | 0,26 | 6 | 0 |
| `D1-126-14-01` | 0 | 0 | 1 | 58 | 0 | 0 | 2 | 0 | 2 | 0 |
| `D1-167-14-00` | 1 | 1 | 0,5 | 2,6653e+05 | 1 | 1 | 1 | 0,2 | 1 | 0 |
| `D1-167-14-02` | 0,66667 | 2 | 0,5 | 29 | 2 | 2 | 3 | 0,25926 | 3 | 0 |
| `D1-167-14-04` | 0,6 | 3 | 0,54545 | 63 | 3 | 3 | 5 | 0,24138 | 5 | 0 |
| `D1-167-14-06` | 0,57143 | 4 | 0,56522 | 56 | 4 | 4 | 7 | 0,25806 | 7 | 0 |
| `D1-167-14-07` | 0,5 | 4 | 0,56522 | 85 | 4 | 4 | 8 | 0,28125 | 8 | 0 |
| `D1-026-14-00` | 0 | 0 | 0 | 22961 | 0 | 1 | 1 | 0,16883 | 1 | 1 |
| `D1-045-14-01` | 0,5 | 1 | 1 | 64 | 1 | 1 | 2 | 0 | 2 | 0 |
| `D1-045-14-03` | 0,5 | 2 | 1 | 89 | 2 | 2 | 4 | 0,66667 | 4 | 0 |
| `D1-129-14-00` | 0 | 0 | 0,77778 | 91848 | 0 | 0 | 1 | 0,2 | 1 | 0 |
| `D1-237-14-00` | 0 | 0 | 0 | 4,2198e+05 | 0 | 0 | 1 | 0,27586 | 1 | 1 |

**Autres caractéristiques candidates**

| Événement | `attempts_24h` | `activity_ratio` | `consecutive_failures` | `hour` | `day_of_week` | `hour_sin` | `hour_cos` | `hour_deviation` | `ip_change` | `unique_ips_24h` | `history_size` | `account_activity_days` | `missing_subject` | `missing_ip` | `users_per_ip_10min` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `D1-173-14-00` | 1 | 1 | 3 | 0 | 6 | 0 | 1 | 8,96 | 0 | 1 | 25 | 14,015 | 0 | 0 | 1 |
| `D1-220-14-00` | 10 | 0,1 | 0 | 1 | 6 | 0,25882 | 0,96593 | 6,875 | 0 | 1 | 80 | 13,738 | 0 | 0 | 1 |
| `D1-119-14-00` | 7 | 0,14286 | 0 | 1 | 6 | 0,25882 | 0,96593 | 7 | 1 | 2 | 41 | 12,984 | 0 | 0 | 1 |
| `D1-119-14-02` | 9 | 0,33333 | 0 | 1 | 6 | 0,25882 | 0,96593 | 6,6744 | 0 | 2 | 43 | 12,985 | 0 | 0 | 1 |
| `D1-119-14-03` | 10 | 0,4 | 1 | 1 | 6 | 0,25882 | 0,96593 | 6,5227 | 0 | 2 | 44 | 12,985 | 0 | 0 | 1 |
| `D1-186-14-01` | 2 | 1 | 0 | 1 | 6 | 0,25882 | 0,96593 | 9,087 | 0 | 1 | 46 | 14,037 | 0 | 0 | 1 |
| `D1-186-14-02` | 3 | 1 | 1 | 1 | 6 | 0,25882 | 0,96593 | 8,8936 | 0 | 1 | 47 | 14,038 | 0 | 0 | 1 |
| `D1-186-14-04` | 5 | 1 | 0 | 1 | 6 | 0,25882 | 0,96593 | 8,5306 | 0 | 1 | 49 | 14,039 | 0 | 0 | 1 |
| `D1-186-14-05` | 6 | 1 | 1 | 1 | 6 | 0,25882 | 0,96593 | 8,36 | 0 | 1 | 50 | 14,039 | 0 | 0 | 1 |
| `D1-126-14-01` | 2 | 1 | 0 | 1 | 6 | 0,25882 | 0,96593 | 0 | 0 | 1 | 1 | 0,0006713 | 0 | 0 | 1 |
| `D1-167-14-00` | 1 | 1 | 1 | 1 | 6 | 0,25882 | 0,96593 | 0,96 | 0 | 1 | 25 | 11,048 | 0 | 0 | 1 |
| `D1-167-14-02` | 3 | 1 | 0 | 1 | 6 | 0,25882 | 0,96593 | 0,88889 | 0 | 1 | 27 | 11,049 | 0 | 0 | 1 |
| `D1-167-14-04` | 5 | 1 | 1 | 1 | 6 | 0,25882 | 0,96593 | 0,82759 | 0 | 1 | 29 | 11,05 | 0 | 0 | 1 |
| `D1-167-14-06` | 7 | 1 | 1 | 1 | 6 | 0,25882 | 0,96593 | 0,77419 | 0 | 1 | 31 | 11,051 | 0 | 0 | 1 |
| `D1-167-14-07` | 8 | 1 | 0 | 1 | 6 | 0,25882 | 0,96593 | 0,75 | 0 | 1 | 32 | 11,052 | 0 | 0 | 1 |
| `D1-026-14-00` | 5 | 0,2 | 0 | 2 | 6 | 0,5 | 0,86603 | 2,013 | 1 | 2 | 77 | 14,077 | 0 | 0 | 1 |
| `D1-045-14-01` | 2 | 1 | 1 | 2 | 6 | 0,5 | 0,86603 | 0 | 0 | 1 | 1 | 0,00074074 | 0 | 0 | 1 |
| `D1-045-14-03` | 4 | 1 | 0 | 2 | 6 | 0,5 | 0,86603 | 0 | 0 | 1 | 3 | 0,0025 | 0 | 0 | 1 |
| `D1-129-14-00` | 1 | 1 | 0 | 3 | 6 | 0,70711 | 0,70711 | 8,3778 | 0 | 1 | 45 | 13,916 | 0 | 0 | 1 |
| `D1-237-14-00` | 1 | 1 | 0 | 3 | 6 | 0,70711 | 0,70711 | 0,82759 | 1 | 1 | 29 | 14,041 | 0 | 0 | 1 |

### Du format d’événement aux features

L’événement brut complet et l’historique qui a servi à l’extraction ne sont pas conservés. Il est toutefois possible de lire trois champs authentiques à partir des lignes retenues : `userId=user`, `time=time` et l’issue finale, identifiable exactement grâce à `consecutive_failures` (0 équivaut à LOGIN, une valeur positive à LOGIN_ERROR dans cet extracteur). L’IP est **indisponible**, même si `missing_ip=0` atteste qu’elle était présente au calcul. Exemples partiels ancrés dans les CSV, sans reconstruction d’adresse ou de lignes antérieures :

| Événement | userId | time (ms) | Type déduit | Historique agrégé déduit | Features conservées |
|---|---|---|---|---|---|
| `D1-173-14-00` | `D1-173` | 1673742684000 | LOGIN_ERROR | A_10min = 0, F_10min = 0 | attempts_10min = 1, failures_10min = 1, failure_rate_10min = 1 |
| `D1-220-14-00` | `D1-220` | 1673744650000 | LOGIN | A_10min = 0, F_10min = 0 | attempts_10min = 1, failures_10min = 0, failure_rate_10min = 0 |
| `D1-167-14-00` | `D1-167` | 1673745613000 | LOGIN_ERROR | A_10min = 0, F_10min = 0 | attempts_10min = 1, failures_10min = 1, failure_rate_10min = 1 |
| `D1-167-14-02` | `D1-167` | 1673745729000 | LOGIN | A_10min = 2, F_10min = 2 | attempts_10min = 3, failures_10min = 2, failure_rate_10min = 0,66667 |

[Construction de l’événement](../src/dataset.py#L51) · [Conversion du type et calcul causal](../../public_dataset/src/events.py#L59)

## 6. Graphiques et chevauchement

- **Matrice de Spearman D1** déjà produite. Les cases grises correspondent aux corrélations indéfinies avec les colonnes constantes. Les compteurs emboîtés et les transformations horaires partagent de l’information.
- **Distribution des scénarios** déjà tracée dans le notebook 01. Il s’agit d’un histogramme en barres empilées des effectifs par scénario et cohorte, pas d’un histogramme numérique des features. La distribution des classes se lit en regroupant les scénarios du tableau. [Graphique existant des scénarios](../notebooks/01_dataset_and_features.ipynb)
- **Histogrammes numériques, boxplots et graphique comparatif normal/anormal** : aucun de ces trois types de graphiques n’a été archivé pour cette étude. Les graphiques d’une étude précédente décriraient d’autres données. Les classements descriptifs ci-dessous et les tableaux par classe permettent la comparaison sur les bons CSV.

![Matrice de corrélation de Spearman sur D1](../results/correlations.png)

Le coefficient ci-dessous est la somme des minima des fréquences normalisées par classe. Il utilise les valeurs exactes pour ≤30 valeurs distinctes et jusqu’à 20 classes quantiles communes pour les autres. Un coefficient de 100 % indique des distributions marginales identiques au niveau de discrétisation utilisé. Ce diagnostic descriptif n’est ni une mesure causale ni une borne de performance multivariée. Les constantes sont signalées séparément. Un chevauchement élevé ne préjuge pas de l’utilité d’une interaction.

| Feature | Recouvrement des 8 CSV | Recouvrement D1 | Constante |
|---|---|---|---|
| `missing_subject` | 100,00 % | 100,00 % | oui |
| `missing_ip` | 100,00 % | 100,00 % | oui |
| `users_per_ip_10min` | 99,78 % | 99,94 % |  |
| `ip_change` | 99,66 % | 99,45 % |  |
| `unique_ips_24h` | 97,66 % | 94,86 % |  |
| `history_size` | 96,71 % | 94,57 % |  |
| `activity_ratio` | 96,56 % | 93,79 % |  |
| `day_of_week` | 95,86 % | 93,04 % |  |
| `unusual_ip` | 95,65 % | 95,20 % |  |
| `hour_deviation` | 94,54 % | 93,42 % |  |
| `account_activity_days` | 94,23 % | 92,45 % |  |
| `attempts_24h` | 93,86 % | 91,03 % |  |
| `hour_sin` | 92,70 % | 89,81 % |  |
| `time_since_last_attempt` | 92,54 % | 90,26 % |  |
| `hour_cos` | 92,41 % | 89,40 % |  |
| `hour` | 92,41 % | 89,40 % |  |
| `historical_failure_rate` | 91,93 % | 93,39 % |  |
| `attempts_10min` | 91,68 % | 90,82 % |  |
| `attempts_1h` | 91,66 % | 90,60 % |  |
| `ip_frequency` | 90,54 % | 89,37 % |  |
| `consecutive_failures` | 80,86 % | 80,38 % |  |
| `failures_24h` | 76,33 % | 73,86 % |  |
| `failures_10min` | 75,42 % | 74,27 % |  |
| `failures_1h` | 73,06 % | 71,90 % |  |
| `failure_rate_10min` | 68,16 % | 65,74 % |  |

## 7. Critique de la discriminabilité

- **Le signal le plus net est partiellement injecté.** La part d’échecs courants observée vaut 48,89 % en rafale contre 17,97 % en ordinaire. Elle atteint aussi 32,01 % pour les rares légitimes. Le scénario change directement le volume et la probabilité d’échec. Les features qui y répondent mesurent en partie la recette du générateur.
- **Le chevauchement marginal est marqué.** `users_per_ip_10min` 99,78 %, `ip_change` 99,66 %, `unique_ips_24h` 97,66 %, `history_size` 96,71 %, `activity_ratio` 96,56 %, `day_of_week` 95,86 %, `unusual_ip` 95,65 %, `hour_deviation` 94,54 %, `account_activity_days` 94,23 %, `attempts_24h` 93,86 %, `hour_sin` 92,70 %, `time_since_last_attempt` 92,54 %, `hour_cos` 92,41 %, `hour` 92,41 %, `historical_failure_rate` 91,93 %, `attempts_10min` 91,68 %, `attempts_1h` 91,66 %, `ip_frequency` 90,54 %. La corrélation Spearman D1 entre `attempts_10min` et `attempts_1h` vaut 0,982. Plusieurs signaux du top 10 sont des agrégats des mêmes événements. Les deux indicateurs de manque sont constants à zéro.
- **Les anomalies indiscernables manquent d’un signal de scénario propre.** Le label est le seul changement explicite par rapport à une session ordinaire. Des différences d’échantillonnage ou d’historique peuvent apparaître par hasard. On observe aussi 2 lignes de labels opposés pour un même vecteur complet de 25 caractéristiques (`D1-234-14-00`, `D1-225-14-00`). Une décision déterministe sur ce vecteur ne peut pas séparer ces lignes.
- **Les cas rares et les faibles volumes se confondent.** Sur D4b, 5/32 événements positifs à faible volume sont signalés, contre 157/821 rares légitimes signalés à tort. Les connexions indiscernables déclenchent 0/11 alertes. Le V1 figé obtient 37,50 % de rappel pour 7,00 % de FPR sur D4b. Les données contiennent donc un signal discriminant partiel, trop irrégulier pour les objectifs fixés.
- **La mobilité nominale n’a pas l’effet annoncé par le paramètre.** Les deux IP régulières du même compte ont le même octet final. Le remappage supprime le préfixe et donc le choix selon le taux de mobilité. Les changements restant observables viennent du NAT et des exceptions de scénario. L’heure d’entrée et le warm-up sont définis par le jour nominal. Le décalage D5 et les intervalles peuvent faire franchir minuit, comme le dernier instant effectivement retenu de D5b. Le tri causal utilise bien les timestamps finaux.

**Portée des preuves.** Le contexte intersite disjoint et les cohortes chronologiques protègent contre la réutilisation directe d’utilisateurs et d’incidents. Ils partagent néanmoins les mêmes mécanismes de scénario, espaces IP remappés et formes de lois. Les profils artificiels, la contrainte d’une session de base par jour et l’équilibrage par événements limitent la transposition. Il manque des cas de comptes inconnus, d’IP absentes, une véritable mobilité des IP régulières, des activités de terminaux et des preuves d’incident indépendantes. Le scénario réparti étale une session sur plusieurs fenêtres, sans constituer une campagne sur plusieurs jours. Les remplacements de l’issue et le NAT diluent des signaux, sans modéliser fidèlement la charge ou l’infrastructure d’un déploiement Keycloak. Aucun des chiffres présentés ne démontre une discrimination en exploitation.


> Note de diffusion : les huit CSV D1 à D5c cités ici existent localement sous `/home/monol/Projets/PHS-DIA/experiments/ml/supervised_boosting/data/`, mais ne sont pas livrés dans Git. Leurs chemins relatifs historiques restent indiqués comme texte. Le lien du collecteur vise l’instantané applicatif de référence conservé, sans prétendre reconstituer une source absente.
