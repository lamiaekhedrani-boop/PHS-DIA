## 6. Point de départ applicatif, avant les six études

Le générateur direct produit 800 agrégats par panel, dont 120 étiquetés anomalies (15 %). Il ne simule pas un historique complet de logs. Le benchmark et le test final utilisent des graines réservées (73013 et 92041); la recette courante Isolation Forest a 100 arbres, contamination .15, max_samples auto, seed42. Les distributions varient par profil (bureau/garde/mobile) et les premières lignes dédiées aux anomalies sont transformées par scénarios. L’ordre de génération contient donc une structure artificielle, à ne pas interpréter comme un flux réel.

La reproduction enregistrée de la seed42 donne, sur le benchmark, TN=564, FP=116, FN=39, TP=81 : rappel 67,50 %, précision 41,12 %, F1 51,10 %. Sur le test final : TN=566, FP=114, FN=48, TP=72, rappel 60,00 %, F1 47,06 %. Ces résultats sont sensiblement différents de ceux obtenus ensuite sur des séquences événementielles : le changement de dataset empêche d’attribuer l’écart au seul algorithme. [Preuve baseline](evidence/S1/experiments/ml/reports/results/baseline.json).

## 7. S1 — Validation scientifique événementielle

### Objectif, hypothèse et données

Vérifier si la performance sur agrégats se maintient lorsque les features sont extraites de véritables séquences synthétiques. Hypothèse : une représentation horaire circulaire et un meilleur réglage pourraient améliorer la discrimination. Les panels utilisent les graines 201..206 et des cohortes indépendantes. Train : 3 240 événements/80 utilisateurs, dont 415 positifs; validation : 1 357/32, dont 281; benchmark : 1 552/40, dont 200; final : 1 834/40, dont 154. Ces nombres sont des événements, pas des incidents indépendants. Les scénarios sont rafale, faible volume et combiné; maintenance reste légitime.

### Modèles et protocole

M1 est la référence applicative conservée. M2 utilise les quatre variables et retient 100 arbres/max_samples128/contamination.15/seed42. M3 utilise tentatives, taux d’échec, sinus/cosinus de l’heure, nouveauté IP et log_gap; il retient 200 arbres/max_samplesauto/.15/42. Vingt configurations font varier un axe à la fois, sans produit cartésien exhaustif; les seeds alternatives servent à la stabilité et sont exclues du choix principal. La sélection repose sur F1 de validation, puis rappel/FPR, **pas encore sur la contrainte de FPR fixe des études suivantes**. Les règles et un hybride sont aussi enregistrés.

### Résultats et erreurs

Sur benchmark commun, M1 : rappel 33,00 %, précision 45,52 %, FPR 5,84 %, CM=(1273,79,134,66). M2 : rappel 43,00 %, précision 30,71 %, FPR 14,35 %, CM=(1158,194,114,86). M3 : rappel 38,00 %, FPR 14,42 %. M2 détecte 20 positifs supplémentaires au prix de 115 faux positifs supplémentaires : 5,75 faux positifs par positif supplémentaire repéré. Sur final, le rappel M2 atteint46,10 %, mais FPR 19,76 % et précision 17,62 %. Le rappel seul masquerait donc une forte charge d’alertes.

Les activités légitimes nocturnes/mobiles chevauchent les scénarios; les petites tentatives suspectes ressemblent aux erreurs ordinaires. Le benchmark ne suffit pas à affirmer que l’encodage cyclique améliore Isolation Forest : M3 ne domine pas M2. Le budget d’optimisation limité ne prouve pas qu’aucun meilleur paramétrage n’existe, mais montre que la piste n’a pas résolu le problème dans cette étude.

### Réentraînement, ressources et décision

La simulation de dérive rejette le candidat : sur le même benchmark, rappel 43 → 38 %, FPR 14,35 → 9,17 %. Une baisse de faux positifs ne justifie pas à elle seule la perte de détection. L’étude rapporte 34,80 s de temps mural et RSS maximal190 916 KiB pour l’exécution avec exports. Il s’agit d’une mesure historique, non rejouée ici. Décision : conserver la référence applicative, poursuivre l’analyse des seuils et de la représentation comportementale plutôt qu’activer M2 sur son seul rappel.

Sources : [rapport](evidence/S1/experiments/ml/reports/SCIENTIFIC_VALIDATION.md), [comparaisons](evidence/S1/experiments/ml/reports/results/comparison.csv), [hyperparamètres](evidence/S1/experiments/ml/reports/results/hyperparameters.csv), [erreurs](evidence/S1/experiments/ml/reports/results/errors.csv), [résumé et dérive](evidence/S1/experiments/ml/reports/results/summary.json). Graphiques et notebooks exécutés historiques : [index](EVIDENCE_INDEX.md).

## 8. S2 — Optimisation de performance, seuils et UEBA

### Objectif, hypothèse et protocole

Déterminer si les limites de S1 proviennent des seuils et d’une représentation trop locale. Le générateur conserve un chevauchement réaliste, ajoute des habitudes par compte, un warm-up21 jours et trois tests finaux à profils/prévalences distincts. M4 calibre la forêt M1; M5 ajuste les quinze caractéristiques UEBA; M6 est le candidat sélectionné sous FPR de validation≤5 %. Les seuils 1/3/5/10 %, ainsi que les compromis F1/F2, sont déterminés sur validation. Neuf essais de sélection et des ablations examinent des groupes, sans déclarer chaque ablation comme une nouvelle étude indépendante.

M6 figé : 100 arbres, max_samples128, contamination.15, seed42, n_jobs1; quinze variables; seuil orienté anomalie .051932188920895794 dans sa convention de score. L’historique froid exige au moins cinq réussites avant d’utiliser certaines habitudes.

### Résultats

Sur les trois cohortes finales, les **moyennes arithmétiques de panels**, et non les taux d’une matrice fusionnée, sont :

| Modèle | Rappel moyen | FPR moyen |
| --- | --- | --- |
| M1 | 21,06 % | 5,39 % |
| M6 | 22,35 % | 3,42 % |

Sur final_a, M6 a CM=(2653,100,384,88), rappel 18,64 %, précision 46,81 %, AP 33,65 %. Sur final_b, rappel 24,07 % et FPR 3,89 %; sur final_c, rappel 24,35 % et FPR 2,74 %. M1 a rappel 26,52 % sur final_c : M6 y perd 2,17 points. Le gain moyen de rappel est seulement1,29 point. Une moyenne ne représente donc pas une amélioration dans chaque environnement.

L’ablation montre que certaines caractéristiques de volume/habitude peuvent peu aider ou même gêner conditionnellement aux autres. Un résultat ne permet pas d’attribuer à l’historique seul le gain global. Les anomalies à faible volume restent proches des comportements ordinaires. Aucun point étudié ne satisfait les quatre objectifs simultanément. La simulation V2 est rejetée, même si certains incidents de rafale sont mieux repérés. Durée historique globale :130,20 s.

### Décision et transition

L’optimisation supplémentaire n’a pas apporté un saut suffisant. La transition vers RBA vise une source différente des mêmes hypothèses de génération, sans prétendre que RBA constitue un équivalent hospitalier. Sources : [rapport](evidence/S2/experiments/ml/performance/PERFORMANCE_OPTIMIZATION.md), [métriques](evidence/S2/experiments/ml/performance/results/metrics.csv), [contrats et seuils figés](evidence/S2/experiments/ml/performance/results/frozen.json), [ablation](evidence/S2/experiments/ml/performance/results/ablation.csv), [incidents](evidence/S2/experiments/ml/performance/results/incidents.csv), [réentraînement](evidence/S2/experiments/ml/performance/results/summary.json).

## 9. S3 — Dataset public RBA et sélection par arbres

### Objectif et données

Étudier une source publique d’authentification, analyser les features par arbre Gini, petite Random Forest et permutation, puis vérifier leur utilité pour Isolation Forest. Le fichier observé contient31 269 264 événements et3 096 977 annotations Attack IP, mais seulement141 prises de contrôle. Les labels sont étudiés séparément : ATO est insuffisant pour le protocole équilibré et absent de D4/D5. Le chapitre expérimental principal porte donc sur Attack IP. Le nombre d’alertes « vraies » est relatif à cette annotation, pas à une expertise de compromission.

Les 30 premiers jours servent au warm-up. Les événements suivants sont séparés chronologiquement D1..D5. La préparation est sur disque et progressive; les historiques ne viennent pas d’un échantillon aléatoire. Les évaluations D2/D3 utilisent un échantillonnage documenté avec pondérations inverses des probabilités de sélection. Les matrices de ces vues sont des estimations de population avec comptes arrondis. D4 est ensuite évalué exhaustivement.

### Modèles, features et paramètres

Vingt-huit candidats Isolation Forest comparent sous-ensembles historiques/top3/top5/top8/top12/toutes, compositions de fitting présumées normales ou mixtes (dont0/1/5/10/15/50 % selon disponibilité) et quelques paramètres. Il ne s’agit pas d’un produit exhaustif. Les références supervisées et l’enrichissement appareil sont séparés de la recommandation native. La nouveauté IP et les fréquences sont causales; IP/userId bruts et labels ne sont jamais des colonnes de fitting IF.

Le candidat figé `features_top8_0` ajuste **1 320 observations présumées normales**, avec50 arbres, max_samples256, contaminationauto, seed42. Features : hour, time_since_last_attempt, account_activity_days, unique_ips_24h, ip_change, hour_sin, activity_ratio, failure_rate_10min. Le seuil 5 % calibré sur D2 est **.6069066128250574**, avec score `−score_samples`. Une importance d’arbre ne garantit pas que ce contrat isole les vrais positifs.

### Test final et analyse

D4 contient4 350 180 événements, dont440 930 Attack IP. Matrice exhaustive :

| Réel / prédit | Normal | Anomalie |
| --- | --- | --- |
| Négatif annoté | 3 775 174 | 134 076 |
| Positif Attack IP | 423 813 | 17 117 |

Rappel3,88 %, précision 11,32 %, F1 5,78 %, FPR 3,43 %, AP 9,78 %, ROC-AUC48,44 %. Une accuracy87,18 % masque ici la quasi-absence de détection. Aucune correction du modèle n’est effectuée à partir de D4.

L’identité d’IP peut être fortement liée au label public : toutes les lignes d’une IP ont le même Attack IP dans le profil observé. Les IP partagées entre D1/D3 créent une dépendance; ne pas fournir l’IP brute évite une mémorisation directe, pas toutes les dépendances comportementales. Un utilisateur concentre44,86 % du fichier. Le rapport sauvegarde des analyses hors ce compte et selon historique court/nouveauté IP : elles ne doivent pas servir à choisir rétrospectivement un sous-test favorable. Aucune attaque hospitalière n’est déduite du label.

### Réentraînement et limites de reproduction

V2 sur nouveaux logs seulement et V2 mixte historique/nouveau utilisent des labels masqués pendant le fitting IF. La calibration D5b utilise toutefois les annotations publiques dans la simulation : elle n’est pas disponible telle quelle pour des logs réels non annotés. Les décisions et matrices de D3/D5c restent dans [retraining.json](evidence/S3/experiments/ml/public_dataset/reports/results/full/retraining.json). Les shifts de médianes et distances de distributions sont conservés; aucun réentraînement n’est automatiquement activé.

Téléchargement historique266,38 s; préparation 2723,44 s et pic 439,8 MiB rapportés; test final total293,35 s dont26,10 s d’inférence, pic 679,69 MiB. Les données RBA et intermédiaires volumineux ont ensuite été supprimés; l’audit de nettoyage conservé indique5 838 019 915 octets libérés. Ni le téléchargement ni les expériences n’ont été rejoués au Lot8C. Le volume décompressé de l’archive n’est pas assimilé à l’espace effectivement conservé/supprimé.

Décision : les performances ne suffisent pas; conserver cette preuve négative et étudier une borne supervisée sur des simulations explicites. Sources : [rapport RBA](evidence/S3/experiments/ml/public_dataset/reports/PUBLIC_DATASET_STUDY.md), [manifeste](evidence/S3/experiments/ml/public_dataset/reports/results/full/data.json), [sélection figée](evidence/S3/experiments/ml/public_dataset/reports/results/full/frozen.json), [final](evidence/S3/experiments/ml/public_dataset/reports/results/full/final.json), [nettoyage](evidence/S4/experiments/ml/supervised_boosting/results/rba_cleanup.json).

## 10. S4 — Supervision, Gradient Boosting et validation croisée

### Hypothèse et plan

Tester si un modèle supervisé peut mieux utiliser les signaux disponibles qu’un détecteur non supervisé, sans définir les labels par des seuils de features. D1 contient6 600 lignes retenues (3350/3250), après29 447 événements bruts et20 847 éligibles;240 utilisateurs/30 sites. D2/D3/D4a sont1320 lignes (670/650), D4b 4000 (3800/200), D5a1320, D5b660, D5c 1320. Les historiques sont complets avant échantillonnage; les sujets/sites/incidents sont distincts entre panels.

Les cinq folds StratifiedGroupKFold séparent les sites. La sélection Gini/forêt/permutation et le scaling éventuel de la régression logistique restent dans les folds. Onze configurations principales comparent Dummy, IF5/50 %, arbre, forêt, quatre variantes/sous-ensembles GB et logistique; le budget enregistré est79 fits, y compris sélections et étapes finales. L’IF utilise60 arbres, max_samples256, contamination.05; GB100 arbres, learning_rate.1, profondeur3, min_samples_leaf10, seed42. Une variante régularisée est distincte. Le registre des configurations sauvegardé conserve les autres paramètres, sans nouvelle recherche.

### Sélection et résultats

`M4_GB_top10` est retenu après D2/D3 : seuil **.7302003542200565**. D2 : rappel 33,69 %, FPR 4,93 %. D3 : rappel 32,62 %, précision 87,60 %, F1 47,53 %, FPR 4,48 %, AP 77,00 %. Les dix features figurent dans le dictionnaire; hour_deviation n’en fait pas partie.

La CV de ce modèle au seuil standard donne rappel moyen63,25 % (écart-type3,69 points), précision 71,44 % (3,85), F1 67,00 % (2,53), AP 77,37 % (3,12), ROC-AUC75,62 % (2,38). L’AP moyenne en fitting est84,23 %. Le rappel CV63 % n’est pas le rappel au seuil calibré .73 : l’écart ne peut être présenté comme une baisse inexplicable entre deux mesures identiques. Les cinq scores individuels, train/valid et temps figurent dans l’annexe CV.

![S4 : AP sur fitting et validation groupée](figures/s4_cv.svg)

Final équilibré D4a : CM=(636,34,433,217), rappel 33,38 %, précision 86,45 %, F1 48,17 %, FPR 5,07 %, AP 75,75 %. Final5 % D4b : CM=(3534,266,125,75), rappel 37,50 %, précision 21,99 %, F1 27,73 %, FPR 7,00 %, AP 23,47 %. La dégradation de précision combine prévalence plus faible et shift de comportements; il ne faut pas supposer les FPR/rappels constants. Les objectifs ne sont pas atteints simultanément.

D4a : faibles volumes9/83 détectés; indiscernables1/39. D4b :5/32 faibles volumes,0/11 indiscernables;157 des266 faux positifs sont rares légitimes (157/821). Les erreurs montrent un problème de signal et de définition des scénarios, pas simplement de choix d’hyperparamètres.

### Réentraînement et diagnostic ultérieur

V2 conserve le contrat, ajuste1320 nouvelles lignes en .403 s et calibre le seuil .7604552488982237 sur D5b. Sur D5c, V1 rappel 37,23 %/FPR 5,52 %, V2 rappel 34,92 %/FPR 6,87 % : candidat rejeté. D3 confirme une régression : rappel 32,62 → 26,77 %, FPR 4,48 → 6,42 %. Le fitting initial figé a pris 1,69 s; ces temps sont ceux des artefacts d’origine.

L’analyse postérieure `DATASET_ANALYSIS.md` révèle les défauts de remappage IP et de distance horaire ainsi que l’activité répartie sur un temps trop court. Ces constats ne permettent pas de réécrire les performances S4 : ils motivent une nouvelle comparaison appariée S5. Sources : [rapport](evidence/S4/experiments/ml/supervised_boosting/reports/SUPERVISED_ML_STUDY.md), [CV](CROSS_VALIDATION.md), [contrat figé](evidence/S4/experiments/ml/supervised_boosting/results/frozen.json), [final](evidence/S4/experiments/ml/supervised_boosting/results/final.json), [réentraînement](evidence/S4/experiments/ml/supervised_boosting/results/retraining.json).

## 11. S5 — Correction ciblée du générateur et comparaison appariée

### Intervention et limites d’attribution

Les données ajoutent plusieurs sessions légitimes par jour, des incidents sur plusieurs jours, des hypothèses de prévalence de session1/5 %, une conservation des bruts/paramètres/incidents, et un bruit configurable. Les deux bras partagent ces mécanismes et les mêmes événements latents; le bras après corrige simultanément la distinction des deux IP régulières et la distance horaire circulaire. **L’expérience ne sépare pas l’effet causal de chacune des deux corrections** et ne compare pas exactement l’ancien monde S4 au nouveau. Le top10 GB n’utilise pas hour_deviation : son effet direct relève ici des variables IP conservées.

Les244 249 événements bruts deviennent140 371 évaluables. D1 compte29 598 lignes et1667 positifs (5,63 %) avant le sous-échantillonnage670/650. D4a comporte16 417 lignes/243 positifs (1,48 %), D4b 17 644/988 (5,60 %). Les probabilités1/5 % sont des hypothèses par session et non des prévalences imposées par ligne. Les bruts permettent de vérifier les futures features; ils ne sont pas copiés dans ce dossier documentaire.

### Configurations et résultats contrôlés

Douze fits : deux bras × trois recettes × V1/V2. IF5 % et IF50 % ajustent705 lignes selon la composition expérimentale; GB Top10 ajuste1320 lignes. Hyperparamètres conservés de S4, sans optimisation supplémentaire : IF60 arbres/256/.05/seed42/n_jobs1; GB100/.1/profondeur3/feuille10/seed42. Les seuils V1 viennent de D2, ceux de V2 de D5b; les panels D3/D4/D5c conservent les flux complets.

| D4b, mêmes événements latents | Rappel avant  →  après | FPR avant  →  après |
| --- | --- | --- |
| IF fitting5 % | 21,46  →  22,37 % | 4,62  →  4,85 % |
| IF fitting50 % | 16,80  →  16,19 % | 4,92  →  4,63 % |
| GB Top10 | 26,62  →  27,83 % | 4,61  →  4,63 % |

![S5 : comparaison appariée sur D4b](figures/s5_paired.svg)

Les corrections rendent les mécanismes plus cohérents, sans créer un gain spectaculaire ni uniformément positif. GB après D4b : CM=(15885,771,713,275), précision 26,29 %, rappel 27,83 %, F1 27,04 %. Sur D4a, son rappel passe32,92 → 31,69 % et FPR 4,21 → 4,47 %. Les incidences, faux épisodes et délais sont sauvegardés; pour GB après D4b, rappel incident 33,48 %, médiane136 s sur détectés, P90 364,7 s et8,05 faux épisodes/jour.

### Distributions et sensibilité au bruit

La déviation horaire D1 passe de moyenne 4,22 h/max 20 h à3,35 h/max 11,98 h; cela corrige une géométrie, pas une séparation de classes démontrée. Le chevauchement estimé de cette feature reste élevé (89,20 → 86,03 % selon le diagnostic enregistré). `missing_subject` et `missing_ip` sont constantes dans ces cohortes; trois paires dépassent |ρ|≥.90. D4b conserve un vecteur de features présent dans les deux classes (deux lignes), aussi en top10. Aucun modèle déterministe fondé uniquement sur ce vecteur ne peut satisfaire les deux labels simultanément.

Les bruits low/reference/high sont fixés comme hypothèses. GB après D4b low donne rappel 26,42 %/FPR 3,42 %, reference 27,83 %/4,63 %, high25,61 %/5,86 %. Les seuils n’ont pas été retouchés sur ces tests. Ce n’est pas une preuve que low serait le bruit « vrai » ou qu’il faudrait le sélectionner pour améliorer les scores. Les incidents indiscernables restent dans l’évaluation globale; l’évaluation observable est présentée séparément et ne filtre pas les alertes en exploitation.

### Réentraînement, provenance et transition

Les résultats V1/V2 par bras et scénario sont conservés sans promotion applicative. Ils doivent être lus sur D5c et sur le contrôle D3, sans réutiliser D3 pour ajuster V2. La comparaison a pris 16,82 s/pic 293,50 MiB; préparation 80,81 s/pic 215,54 MiB, selon les preuves historiques. La branche corrigée pointe encore vers 1efe6a4 : les sources/résultats étaient non committés dans le worktree expérimental, et sont capturés ici par hash. Ils ne deviennent pas une validation hospitalière du fait de leur archivage.

Le contexte `users_per_ip_10min` varie très peu; les scénarios ne couvrent pas suffisamment les comportements multi-comptes. Cela motive S6 et non une nouvelle recherche exhaustive. Sources : [rapport corrigé](evidence/S5/experiments/ml/corrected_dataset/reports/CORRECTED_DATASET_STUDY.md), [configuration](evidence/S5/experiments/ml/corrected_dataset/config.json), [comparaisons, sensibilité et V2](evidence/S5/experiments/ml/corrected_dataset/results/comparison.json), [distributions](evidence/S5/experiments/ml/corrected_dataset/results/distributions.csv), [collisions](evidence/S5/experiments/ml/corrected_dataset/results/collisions.csv).

## 12. S6 — Historiques utilisateur/IP et XGBoost

### Hypothèse, nouveaux scénarios et protocole

Les agrégats réseau multi-comptes apportent-ils un signal au-delà du compte isolé ? Groupes A=4 caractéristiques historiques, B=30 comportementales utilisateur, C=43 utilisateur+IP. Douze configurations couvrent IF, GB pondéré, XGB poids1 et XGB poidsN₀/N₁ dans chaque groupe; une référence IF mixte antérieure s’ajoute. Quinze fits de modèles et un arbre diagnostique sont rapportés, sans GridSearch. Les données restent à faible prévalence et les historiques complets précèdent tout sous-échantillonnage.

D1/D2/D3/D5 reprennent les bruts S5 vérifiés puis ajoutent collectifs suspects et NAT légitimes. D4 utilise de nouvelles graines28297/28818; ni importance ni calibration ne consulte ces nouveaux tests. Les trois comptes d’un regroupement partagent un créneau et une IP avec le même mécanisme pour les deux classes. D4a ne contient aucun collectif suspect; D4b en contient25. L’étude ne valide donc pas les collectifs sur tous les niveaux de prévalence.

IF est ajusté sur au plus12 000 événements présumés normaux grâce aux labels disponibles de simulation; la référence ajuste2850/150 lignes mixtes et un contrat différent. Cette différence de taille/contrat interdit d’attribuer tout écart à la seule composition. GB utilise100 arbres/.1/profondeur3/feuille10; XGB100/profondeur3/learning_rate.05/hist/devicecpu/n_jobs2/seed42. Poids calculés sur le fitting concerné seulement. L’arbre de diagnostic Gini est de profondeur4, feuille25, classes pondérées; la permutation AP sur D2 a trois répétitions. Les groupes préétablis, et non un nouveau top optimisé sur D4, sont comparés.

### Résultats de développement et sélection

Sur D3, XGB neutre A : AP 18,42 %, rappel 21,92 %, FPR 4,64 %. XGB neutre B : AP 18,93 %, rappel 27,72 %, FPR 5,09 %. XGB neutre C : AP 33,90 %, rappel 38,76 %, précision 31,57 %, F1 34,79 %, FPR 4,83 %. IF C atteint AP 28,51 %, rappel 35,36 %, FPR 4,96 %; GB C rappel 35,64 % mais FPR 5,12 %. XGB pondéré C rappel 38,47 % mais FPR 5,32 %. Le gain du groupe C est mesuré sur les mêmes événements D3; il ne prouve pas une supériorité de XGBoost dans toute situation.

`XGB_neutre_C` est choisi, seuilD2 **.11573369801044464**. IF_C, seuil .54441670396336, reste référence non supervisée. L’arbre attribue Gini .49377 à ip_failures_10min; la permutation donne .08625. ip_distinct_users_60min a une permutation .07560 malgré Gini .06461. Ces classements se lisent avec les redondances : corrélation Spearman .98 entre ip_failures_5min et user_failures_5min dans D1. Les flags manquants sont constants dans ces simulations; leur importance nulle ne signifie pas qu’ils seraient inutiles sur les vrais logs.

![S6 : comparaison des trois groupes sur D3](figures/s6_groups.svg)

### Nouveaux tests finaux et erreurs

| XGB neutre C | D4a faible prévalence | D4b faible prévalence |
| --- | --- | --- |
| Événements / positifs | 16 530 / 194 (1,17 %) | 17 428 / 1 038 (5,96 %) |
| CM (TN, FP, FN, TP) | 15520,816,173,21 | 15521,869,723,315 |
| Rappel / précision | 10,82 % / 2,51 % | 30,35 % / 26,60 % |
| F1 / FPR | 4,07 % / 5,00 % | 28,35 % / 5,30 % |
| AP | 2,21 % | 25,99 % |
| Rappel incident | 22,73 % | 37,84 % |
| Médiane délai détectés | 0 s | 85,5 s |
| Faux épisodes/jour | 9,44 | 8,97 |

D4b IF C : rappel 28,71 %, FPR 5,03 %. Le léger gain de rappel XGB s’accompagne d’un FPR supérieur à5 %. Aucun seuil n’est recalibré sur D4 pour arranger cette contrainte. XGB repère24/25 incidents collectifs suspects et206/335 événements associés, mais signale aussi221/705 événements NAT légitimes (31,35 %) et388/3240 rares légitimes (11,98 %). Faibles volumes :9/78; indiscernables :2/87. Le signal IP est utile pour certains collectifs tout en créant des faux positifs sur les usages partagés.

### Réentraînement, ressources et décision

XGB V2 utilise les labels synthétiques de D5a; IF V2 peut se fitter sur le flux non étiqueté. Les deux seuils utilisent les annotations D5b dans la simulation. Sur D5c, XGB V1 rappel 25,51 %/FPR 4,86 %/AP 9,23 %, V2 rappel 21,05 %/FPR 5,09 %/AP 6,07 % : régression et rejet proposé. Sur contrôle D3, V2 est légèrement meilleur en rappel 39,18 %/FPR 4,35 %; cela n’annule pas la perte sur la nouvelle période. IF V2 réduit FPR 5,39 → 4,99 %, mais rappel 21,05 → 19,03 % : aucun remplacement automatique recommandé.

Préparation50,14 s/pic 202,37 MiB; campagne50,40 s murales,54,05 s CPU/pic 313,36 MiB; XGBoost3.4.1 CPU selon les métadonnées historiques. Ces valeurs n’incluent pas une nouvelle exécution documentaire. La branche comportementale est aussi restée sur1efe6a4; les fichiers source et preuves non committés sont capturés avec leur SHA.

Sources : [rapport](evidence/S6/experiments/ml/behavioral_features/reports/BEHAVIORAL_FEATURE_STUDY.md), [préparation et nouveaux D4](evidence/S6/experiments/ml/behavioral_features/src/prepare.py), [classement](evidence/S6/experiments/ml/behavioral_features/results/ranking.csv), [comparaison](evidence/S6/experiments/ml/behavioral_features/results/comparison.json), [contrats/seuils figés](evidence/S6/experiments/ml/behavioral_features/results/frozen.json), [réentraînement](evidence/S6/experiments/ml/behavioral_features/results/retraining.json), [courbe PR historique](evidence/S6/experiments/ml/behavioral_features/results/precision_recall.png).

## 13. Lecture visuelle des résultats enregistrés

![Matrices de confusion : trois populations explicitement distinctes](figures/confusions.svg)

Chaque matrice porte son étude et son panel; les nombres bruts ne sont pas comparables sans les tailles/prévalences. Ces figures sont nouvellement rendues à partir des nombres archivés; aucune prédiction n’est recalculée. Les tableaux annexes reprennent aussi AP/ROC-AUC, qui ne se déduisent pas des quatre cases.

![Arbre Gini de S4, rendu historique](evidence/S4/experiments/ml/supervised_boosting/results/arbre.png)

L’arbre est une référence supervisée explicative. Ses seuils dépendent du dataset; il n’est pas devenu une règle de sécurité applicative.

![Courbes ROC/PR S4, rendu historique](evidence/S4/experiments/ml/supervised_boosting/results/roc_pr.png)

Ces courbes historiques décrivent les panels du protocole S4. Elles ne sont pas reconstruites à partir des seules matrices et ne valent pas courbes d’exploitation hospitalière.
