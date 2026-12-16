# Validation scientifique du détecteur d’anomalies PHS-DIA

## 1. Résumé

La baseline applicative au commit `2c5f9e6` est reproduite. Une expérimentation distincte compare des modèles sur des séquences d’authentification synthétiques, puis teste un réentraînement avec dérive comportementale. Sur le benchmark événementiel, M2 détecte 20 anomalies supplémentaires par rapport au modèle applicatif M1, au prix de 115 faux positifs supplémentaires. Recommandation : conserver M1 pour l’application et garder M2 comme piste de recherche conditionnelle à un budget d’alertes. Le candidat réentraîné est rejeté lors de la décision simulée.

## 2. Problématique

La génération directe de quatre agrégats suffit-elle à préparer un détecteur pour des événements causalement liés ? L’encodage cyclique et des variables temporelles améliorent-ils le compromis rappel et faux positifs ? L’étude compare ces choix sous un support commun et distingue la validation de la généralisation sur un autre mélange de comportements.

## 3. Architecture

```mermaid
flowchart LR
  A[Générateur applicatif] --> B[Reproduction figée M1]
  C[Chronologies synthétiques] --> D[Extraction causale]
  D --> T[Entraînement M2 et M3]
  T --> V[Validation et choix]
  B --> Q[Benchmark commun]
  V --> Q
  Q --> F[Test final séparé]
  C --> R[Dérive synthétique]
  R --> S[Candidat et décision fictive]
  Q --> S
```

Les modules expérimentaux restent locaux. L’intégration future envisagée reste dans le monolithe FastAPI.

## 4. Implémentation initiale reproduite

Le runner importe directement `synthetic.generate`, `pipeline.estimator`, `metadata`, `comparison` et `metrics`. Les 800 observations par panel direct contiennent 120 anomalies. La recette vérifiée est de 100 arbres, `max_samples=auto`, `contamination=0.15`, `random_state=42`, `n_jobs=1`. Les métriques reproduisent le rapport précédent à son arrondi près.

| Jeu direct | Graine 42 | Graine 43 |
| --- | ---: | ---: |
| Exactitude entraînement interne | 86,62 % | 88,40 % |
| Exactitude test interne | 84,79 % | 86,70 % |
| Benchmark exactitude / rappel / F1 | 80,63 / 67,50 / 51,10 % | 82,13 / 67,50 / 53,11 % |
| Benchmark VN / FP / FN / VP | 564 / 116 / 39 / 81 | 576 / 104 / 39 / 81 |
| Test final exactitude / rappel / F1 | 79,75 / 60,00 / 47,06 % | 81,00 / 61,67 / 49,33 % |
| Test final VN / FP / FN / VP | 566 / 114 / 48 / 72 | 574 / 106 / 46 / 74 |

Les empreintes des panels directs sont identiques à celles du [protocole applicatif](../../../../../../ML_EVALUATION_PROTOCOL.md). Le JSON conserve toutes les métriques avec leurs jeux respectifs. [Reproduction complète](results/baseline.json)

## 5. Limites initiales

La baseline génère les agrégats directement. Elle ne possède ni utilisateur, ni date absolue, ni historique IP, ni identifiant de scénario dans le CSV. L’heure entière crée une discontinuité entre 23 h et minuit. Les chances de défaillance et de mobilité sont choisies pour la simulation. La maintenance rare apparaît surtout dans les panels réservés et peut être appliquée à un indice ensuite étiqueté comme anomalie. Les vecteurs ne documentent pas cette superposition.

## 6. Hypothèses de génération

Rôle et comportement sont indépendants. Un même rôle peut correspondre à un profil bureau, garde ou mobile. L’identité fictive conserve son profil et son IP habituelle. Le scénario est attaché à une session quotidienne, puis transmis à ses événements, y compris ceux qui ressemblent à des tentatives normales. Une garde de nuit est légitime par défaut. La maintenance légitime et les trois familles d’anomalies sont mutuellement exclusives dans la simulation événementielle.

## 7. Distributions et traduction en Python

**Génération directe A.** `Random(seed)` définit une suite pseudo-aléatoire reproductible. `choices` tire jour, garde et mobile avec les poids 5/3/2, 4/4/2 et 3/4/3 selon le panel. `round(gauss(μ,4)) % 24` crée l’heure, pour μ = 13, 4 ou 17. `1 + min(24, int(expovariate(λ)))` produit le volume, avec λ = 0,42 de jour et 0,28 autrement. Une exponentielle a pour fonction de survie exp(−λx). Conditionnellement à A tentatives, la somme de A comparaisons uniformes à p représente une binomiale Bin(A,p), avec p = 0,22 en garde et 0,12 ailleurs. La comparaison à 0,40 ou 0,12 génère le bit IP nouvelle. Dans les panels réservés, les indices multiples de 11 peuvent recevoir un surcroît de maintenance. Les indices sous 120 reçoivent ensuite l’une des trois transformations et l’étiquette 1. `min(attempts, failures)` borne les échecs, puis `shuffle` mélange les lignes. Les graines des panels directs réservés sont 73013 et 92041.

**Simulation B.** La configuration donne les poids catégoriels par cohorte. La présence quotidienne est Bernoulli de paramètre 0,78, 0,90 ou 0,94. À défaut d’anomalie, la maintenance survient avec probabilité conditionnelle 0,08. L’heure normale a pour moyennes 12, 2 et 16, dispersions 3, 3 et 5. Le volume vaut 1 + min(10, plancher Exp(1/v)), avec v = 3, 3 et 2. Les erreurs par tentative sont Bernoulli avec p = 0,12, 0,18 et 0,15. La probabilité de changement d’IP par épisode est 0,10, 0,15 et 0,45. Les intervalles intra-session sont uniformes entiers de 8 à 75 secondes. Les adresses proviennent de trois plages de documentation.

Une rafale ajoute uniformément 4 à 8 tentatives et porte p à 0,67. Le faible volume contient 1 à 3 tentatives avec décalage horaire de 3 à 7 heures. Le scénario combiné décale l’heure de 2 à 6 heures, change l’IP et porte p à 0,40. La maintenance ajoute 2 à 7 tentatives, change l’IP et utilise p = 0,30. Plusieurs distributions produisent donc des valeurs communes et des labels différents. Les paramètres ne sont pas des estimations hospitalières. [Configuration reproductible](../configs/study.json)

## 8. Datasets mesurés

Les six cohortes couvrent chacune 14 jours, sur des fenêtres calendaires séparées. Anomalie est comptée par événement. Le paramètre de génération et son taux observé diffèrent, en partie parce que les rafales contiennent plus d’événements.

| Panel | Graine | Utilisateurs | Sessions | Lignes | Normales | Anomalies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Entraînement | 201 | 80 | 873 | 3240 | 2825 | 415 |
| Validation | 202 | 32 | 347 | 1357 | 1076 | 281 |
| Benchmark | 203 | 40 | 434 | 1552 | 1352 | 200 |
| Test final | 204 | 40 | 499 | 1834 | 1680 | 154 |
| Dérive entraînement | 205 | 65 | 861 | 3140 | 2680 | 460 |
| Dérive test interne | 206 | 28 | 373 | 1425 | 1218 | 207 |

Benchmark événementiel `phs-events-v1`, SHA-256 `431fa2b54cbad0cf9d819dfc2ef3d258138598d71598badd55afe63040292e5a`. Le test final a l’empreinte `1ed6e1130a12b93b32838899fa9e07fa361e675bad41ccbb6d251524ccbc4c3c`. Les empreintes portent sur le CSV des observations et variables calculées, trié par ID, avec LF. Les exports sont locaux et ignorés par Git. [Manifeste des panels](results/summary.json)

## 9. Analyse exploratoire

L’EDA rapporte types, valeurs manquantes, doublons de vecteurs, classes, profils, scénarios et statistiques descriptives. La structure événementielle conserve des identifiants uniques tout en autorisant des caractéristiques identiques. Le premier intervalle par utilisateur est manquant par définition. Les histogrammes sont normalisés séparément par classe. Les distributions horaires et de taux d’échec se chevauchent. Un volume élevé apparaît dans les rafales et la maintenance. La corrélation entre tentatives, échecs et ratio rappelle que ces variables ne fournissent pas trois signaux indépendants. [Planche EDA](figures/03-eda.png)

## 10. Feature engineering et compatibilité

Le collecteur SQL utilise les types LOGIN et LOGIN_ERROR du sujet, dans [t−10 min,t], pendant que les succès antérieurs sur 30 jours définissent l’IP connue. Sans succès antérieur, une IP n’est pas marquée nouvelle. L’heure est UTC. En simulation, les fenêtres glissantes s’appuient sur des files; un événement entre et sort au plus une fois par fenêtre, hors tri O(n log n). Une extraction incrémentale réelle doit traiter les arrivées tardives et les égalités d’horodatage de façon déterministe.

| Variable | Définition et type | Disponibilité, coût et limite |
| --- | --- | --- |
| Tentatives | Compte entier sur 10 min | Type, sujet et date Keycloak. Files ou index. Sensible au débit légitime |
| Échecs | Compte entier LOGIN_ERROR sur la même fenêtre | Idem. Un sujet manquant ne permet pas l’historique individuel |
| Taux d’échec | Échecs / tentatives, flottant | Dérivé O(1). Instable quand une seule tentative est observée |
| Heure | UTC, entier 0–23 | Horodatage normalisé O(1). Frontière de minuit artificielle |
| Sinus/cosinus | sin(2πh/24), cos(2πh/24) | O(1). Continue autour de minuit; deux dimensions peuvent modifier le poids relatif de l’heure |
| Jour | Date UTC, catégorie 0–6 | O(1), étudié mais exclu du fit. Une fenêtre de deux semaines ne suffit pas à caractériser un calendrier |
| IP nouvelle | Succès antérieurs et IP absente des IP de succès sur 30 j, binaire | IP Keycloak, comparaisons glissantes. Proxy partagé, mobilité et fenêtre tronquée |
| Intervalle | Secondes depuis la dernière tentative; log(1+min(Δt,86400)) pour le fit | Sujet et date, un état par sujet. À froid, 86400 est une convention. Les sessions longues deviennent indiscernables au plafond |
| Fréquence 24 h / écart individuel | Comptage supplémentaire et comparaison à une référence passée | Techniquement calculables avec historique, non essayés. Démarrage à froid, coût mémoire et risque si référence calculée avec des événements futurs |

M2 conserve les quatre variables actuelles. M3 utilise tentatives, taux d’échec, sinus, cosinus, IP nouvelle et intervalle compressé. Identités, rôles, scénarios, labels et dates absolues sont exclus des matrices. Pas de normalisation ajustée. Le SDD §5.3 mentionne le user-agent et des fenêtres 24 h; cette étude ne change ni le contrat 10 min ni les spécifications.

## 11. Isolation Forest

Chaque arbre tire des observations, sélectionne aléatoirement une variable et un seuil entre ses valeurs extrêmes et poursuit la partition. Le chemin d’isolation h(x) est court pour certains points éloignés ou rares. Le score original est 2 élevé à −E[h(x)]/c(n), où c(n) normalise par le chemin moyen de référence d’un arbre binaire. La hauteur maximale est plafonnée en fonction de la taille d’échantillon.

Dans Scikit-learn, `score_samples` augmente vers la normalité, `decision_function = score_samples − offset_`, et `predict` renvoie −1 pour décision négative et +1 sinon. Pour les courbes, le score orienté anomalie est l’opposé de la décision. Le seuil de production est zéro. `contamination` déplace l’offset et n’est pas une mesure de la prévalence. Les labels interviennent seulement dans l’évaluation et dans la sélection sur validation. [Documentation Scikit-learn 1.8](https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.IsolationForest.html)

## 12. Protocole

Le split direct groupe les vecteurs exacts, ce qui évite les copies traversant les partitions mais ne protège pas contre la dépendance par utilisateur ou par période. Ici, les identités, sessions et périodes des six panels sont disjointes. Chaque historique est reconstruit au sein de son propre panel et n’utilise aucune donnée du futur. Les premiers événements ont donc un historique incomplet. L’ordre du protocole est entraînement, sélection sur validation, calcul benchmark et mesure séparée sur test final. Les profils du test final et sa fréquence de sessions diffèrent aussi par construction. Aucune décision d’hyperparamètres n’est ajustée à partir du final.

## 13. Hyperparamètres et ressources

20 configurations séquentielles : dix par ensemble de variables. À partir de la recette de référence, on varie un axe à la fois : 50/100/200 arbres, contamination auto/0,05/0,10/0,15, max_samples 128/auto/512 (auto = au plus 256) et graines 17/42/73. Budget d’ajustement 0,14 à 0,61 s par configuration sur cette machine. Les graines alternatives évaluent la stabilité et sont exclues de la sélection. Le F1 de validation départage les modèles, puis le rappel et le taux de faux positifs.

M2 retient 100 arbres et 128 observations par arbre, contamination 0,15 et graine 42. M3 retient 200 arbres et max_samples auto avec les mêmes contamination et graine. Sur la recette de référence, le F1 moyen et l’écart type population sur trois graines sont 0,510 ± 0,006 pour les quatre variables et 0,481 ± 0,009 pour les cycliques. L’expérience avec export a pris 34,80 s de temps mural et 190 916 KiB de RSS maximum. Les durées varient d’une exécution à l’autre. [Résultats par configuration](results/hyperparameters.csv) · [Compromis de validation](figures/05-compromis.png)

## 14. Métriques

Exactitude = (VP+VN)/N, précision = VP/(VP+FP), rappel = VP/(VP+FN), F1 = 2VP/(2VP+FP+FN). FPR = FP/(FP+VN), FNR = FN/(FN+VP), balanced accuracy = (rappel+1−FPR)/2. Une division par zéro est indéfinie; un jeu à classe unique n’a pas de ROC-AUC ni de PR-AUC. La ROC-AUC intègre le rappel selon le FPR en balayant le score. La PR-AUC intègre la précision selon le rappel avec la règle des trapèzes. L’average precision est aussi exportée, comme somme pondérée des précisions aux sauts de rappel. Pour un score constant, la ROC-AUC est 0,5 et l’average precision vaut la prévalence. La PR-AUC trapézoïdale du score constant est artificiellement élevée par le point terminal à rappel zéro et précision 1. Elle ne mesure aucun pouvoir discriminant.

## 15. Comparaison équitable

Toutes les lignes suivantes portent sur les mêmes 1 552 événements du benchmark événementiel. M0 prédit toujours normal. M1 est l’estimateur applicatif figé sur le générateur direct graine 42. M2 et M3 voient les représentations respectives des mêmes événements. Les règles reproduisent les quatre déclencheurs du service réel. L’hybride émet l’union M2/règles; pour les AUC, le classement donne la priorité aux cas signalés par une règle, puis au score M2. Le score des règles seules est binaire.

| Modèle | Exactitude | Précision | Rappel | F1 | Bal. acc. | FPR | PR-AUC | ROC-AUC | VN / FP / FN / VP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| M0 | 87,11 % | — | 0 % | 0 | 0,500 | 0 % | 0,564 | 0,500 | 1352 / 0 / 200 / 0 |
| M1 | 86,28 % | 45,52 % | 33,00 % | 0,383 | 0,636 | 5,84 % | 0,384 | 0,746 | 1273 / 79 / 134 / 66 |
| M2 | 80,15 % | 30,71 % | 43,00 % | 0,358 | 0,643 | 14,35 % | 0,327 | 0,739 | 1158 / 194 / 114 / 86 |
| M3 | 79,45 % | 28,04 % | 38,00 % | 0,323 | 0,618 | 14,42 % | 0,263 | 0,742 | 1157 / 195 / 124 / 76 |
| Règles | 74,10 % | 19,76 % | 33,00 % | 0,247 | 0,566 | 19,82 % | 0,307 | 0,566 | 1084 / 268 / 134 / 66 |
| Hybride | 70,62 % | 21,81 % | 49,50 % | 0,303 | 0,616 | 26,26 % | 0,289 | 0,712 | 997 / 355 / 101 / 99 |

M2 a une exactitude train/validation/test de 82,25/78,48/77,37 %. M3 atteint 81,70/79,44/77,64 %. Sur le test final, M1 obtient un F1 de 0,276 et un rappel de 33,77 %, M2 0,255 et 46,10 %, M3 0,238 et 41,56 %. L’hybride atteint 51,95 % de rappel avec 595 faux positifs. [Tous les jeux, matrices et scores](results/comparison.csv) · [Graphique comparatif](figures/06-comparaison.png)

## 16. Erreurs et sensibilité

M2 repère 56/105 événements de rafale, 27/65 combinaisons et 3/30 anomalies faible volume. Il signale 81/243 maintenances légitimes. Les FPR par profil sont 6,37 % en bureau, 27,17 % en garde et 22,96 % en mobilité. Ces différences agrègent des profils simulés et ne constituent pas une mesure d’équité hospitalière. Le sous-échantillonnage des anomalies du benchmark réduit la précision de 30,47 % à prévalence 12,49 %, à 25,67 % à 9,99 % et 13,00 % à 4,99 %. Le FPR est invariant dans ce test, les normales étant les mêmes. Les variations de rappel viennent du sous-échantillonnage. Le test final combine variation de prévalence et variation de profils, donc son écart ne s’attribue pas à une cause unique. [Erreurs par scénario et profil](results/errors.csv) · [Sensibilité](results/prevalence.csv)

## 17. Réentraînement

La dérive augmente le poids des gardes et mobiles et porte la fréquence quotidienne de 0,78 à 0,94. Le candidat reprend la recette M2 sans la régler à nouveau. Exactitudes dérive train/test interne : 83,03 % et 80,63 %. Sur le benchmark figé, il passe de 194 à 124 faux positifs, avec une baisse de rappel de 43 % à 38 % et une hausse de F1 de 0,358 à 0,380. Son exactitude passe de 80,15 % à 84,02 %. La règle simulée exige F1 strictement supérieur, rappel préservé et FP au plus égaux. Décision : **rejet**, v1 reste actif fictif et v2 demeure dans l’historique. Le seuil de tolérance métier n’est pas établi par cette étude. Une baisse de rappel doit être revue même si les alertes diminuent. Des schémas incompatibles exigent deux projections valides depuis les mêmes événements ou une comparaison impossible. Pour un benchmark devenu insuffisant, publier une version suivante, rescoring des deux modèles dans la même expérience et historique des versions précédentes. [Graphique du réentraînement](figures/07-reentrainement.png)

## 18. Stockage et restitution

Dans l’application, `ml_datasets.samples` conserve des lignes JSONB avec UUID, nom, taille, auteur et date. `ml_models` référence le dataset, garde la version, les exactitudes, `evaluation` JSONB et un statut contraint. Un index unique partiel garantit un seul actif. `load_estimator` vérifie schéma, recette, paramètres, version de Scikit-learn, seuil et SHA-256 pour v2, puis reconstruit le modèle et met en cache quatre objets. Les anciens modèles (legacy) gardent une recette historique. La forêt elle-même n’est pas persistée. Cela évite une désérialisation utilisateur, mais demande de garder le runtime et la recette capables de refaire l’ajustement.

Stratégie proposée : versionner la recette, les transformations, le schéma, la source du dataset, les partitions et les métriques. Conserver le dataset et les artefacts internes hors Git dans un stockage à accès restreint. Signer un manifeste comprenant empreintes, environnement verrouillé et règles de décision. Vérifier le manifeste avant activation et tester les scores connus sur plusieurs observations. Si un format sérialisé est adopté, n’accepter que les artefacts produits et vérifiés par la chaîne interne. Les données et sorties riches de cette étude sont locales et ignorées.

## 19. Recommandation

Garder M1 comme référence applicative. M2 est le choix parmi les deux modèles expérimentaux sur validation et atteint un meilleur rappel sur le benchmark. Il exige ici 5,75 faux positifs supplémentaires par anomalie supplémentaire repérée (115/20). M3 n’apporte pas le gain attendu avec l’encodage cyclique dans ce protocole. Une future version doit fixer un coût acceptable par alerte, comparer le rappel à FPR fixé sur validation et mesurer la robustesse par utilisateur ou session. Ne pas activer le candidat de dérive sur la base de sa seule exactitude.

## 20. Limites scientifiques

Données synthétiques, petites cohortes, étiquettes par épisode, absence de vrais historiques et aucune validation prospective. Le mélange de scénarios peut privilégier certaines variables. Les lignes sont corrélées à l’intérieur d’une session même si les partitions sont indépendantes. Les scores ponctuels ne sont pas des preuves de significativité. Une étude ultérieure pourrait estimer l’incertitude en rééchantillonnant des utilisateurs entiers et tester des profils inconnus. Les résultats ne démontrent aucune efficacité en milieu hospitalier.

## 21. Adaptations pour PHS-DIA

Établir un contrat de caractéristiques versionné et des tests de parité SQL/Python pour les limites de fenêtre et événements simultanés. Prévoir un état de première observation, l’historique d’IP sans export direct de l’adresse et un traitement des arrivées tardives. Ajouter des splits groupés ou temporels si un futur dataset porte des identifiants autorisés. Conserver l’ancienne recette tant que des versions y font référence. Mettre en place une comparaison en observation sans changement de statut utilisateur, revue du budget d’alertes, suivi de nouvelle distribution et validation explicite du propriétaire. L’accès permanent Keycloak relève d’une autre étape; aucun appel réseau applicatif n’a été effectué.

## 22. Soutenance

- **Pourquoi l’exactitude naïve est haute ?** Les anomalies forment une minorité. La précision est indéfinie sans positif prédit et le rappel vaut zéro.
- **Le tuning est-il supervisé ?** Le choix par F1 exploite des labels de validation; le fit des arbres ne reçoit que X.
- **Pourquoi l’IP inconnue n’est pas une preuve ?** Mobilité, garde et maintenance sont aussi simulées avec des changements légitimes.
- **Comment prouver l’absence de futur ?** Tester les caractéristiques d’un préfixe avant et après ajout de la fin de la séquence et séparer les cohortes par période.
- **Pourquoi le candidat est rejeté avec une meilleure exactitude ?** Dix anomalies de plus sont manquées sur le même benchmark, malgré 70 fausses alertes de moins.
- **Qu’est-ce qui changerait la décision ?** Un budget de fausses alertes explicite, une priorité de rappel documentée et une validation prospective sur observations autorisées.

## Vérifications techniques et incidents

Les six tests automatisés couvrent la reproduction de référence, les bornes du générateur, les plages IP fictives, les partitions disjointes par utilisateur et session, la causalité par préfixe, les seuils de fenêtre, l’absence de labels dans le fit et la cohérence des métriques. Deux exécutions ont reproduit à l’identique les résultats numériques et les décisions, hors temps de calcul. Les six fichiers CSV exportés correspondent aux SHA-256 du manifeste.

La première tentative Jupyter dans le bac à sable a échoué à l’ouverture des sockets. Une exécution autorisée a signalé une collision de port de heartbeat, puis a terminé. Le transport IPC essayé en dépannage n’a pas démarré le noyau dans le délai imparti. La relance finale avec le transport TCP local standard a exécuté les sept notebooks. Les sorties de chiffres sont conservées dans les sources livrées et les figures référencées sont versionnées séparément pour éviter de dupliquer leurs images. Les copies exécutées complètes restent locales.
