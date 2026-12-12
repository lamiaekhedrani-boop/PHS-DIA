# Documentation scientifique du Machine Learning de PHS-DIA

**Lot8C — édition scientifique consolidée · 12 décembre 2026**

Sources : six études expérimentales S1–S6, référence applicative initiale `2c5f9e6`, état applicatif documentaire `fd70300`. Branche de rédaction : `feat/application-finalization`. Ce dossier conserve les résultats négatifs et les limites. Il n’exécute aucun entraînement, ne modifie aucun dataset, ne télécharge pas RBA et ne transfère aucun modèle. La livraison permanente validée est locale, sans modèle ML actif. Les sept propositions de conception du Lot8B restent soumises à validation.

## 1. Question de recherche et lecture du parcours

PHS-DIA protège les accès à une plateforme hospitalière au moyen de Keycloak, de contrôles RBAC/ABAC, de journaux, de règles et d’un composant d’anomalie Isolation Forest. La question scientifique est : **dans quelle mesure des traces d’authentification limitées permettent-elles de distinguer des comportements légitimes et des incidents, à un coût de faux positifs acceptable ?** Le projet n’étudie pas un diagnostic médical. Les résultats synthétiques ne démontrent aucune efficacité sur un système hospitalier réel.

Le parcours comporte six étapes : validation événementielle; optimisation et UEBA; données publiques RBA; supervision et validation croisée; corrections du générateur; représentation conjointe compte/IP avec XGBoost. La baseline applicative est un point de départ supplémentaire, pas une septième étude. Les identifiants M1/M6 sont locaux à leurs études; les moyennes ne sont pas reportées d’un protocole à l’autre.

Les preuves ne sont pas toutes de même nature : commits complets pour S1–S4, résultats et sources non committés dans le worktree expérimental pour S5–S6. Le dossier capture ces derniers avec empreintes, sans prétendre que leur branche les contenait déjà. L’[index des preuves](EVIDENCE_INDEX.md) rend cette distinction contrôlable. Les chiffres ci-dessous sont transcrits ou recalculés à partir de fichiers enregistrés, jamais obtenus par un nouveau fitting.

## 2. Anomalie, attaque et règles

Une anomalie est une observation atypique relativement à une référence. Une attaque est une intention ou une action malveillante confirmée par des preuves indépendantes. Une garde nocturne, une IP mobile et des erreurs de saisie peuvent être atypiques sans être malveillantes; un attaquant utilisant un compte et une IP habituels peut sembler ordinaire. L’alerte constitue un signal à examiner, pas une conclusion de sécurité ou une autorisation de bloquer un compte.

Une règle exprime une condition explicite : nombre d’échecs, heure, volume, IP nouvelle. Elle est interprétable et facile à auditer, mais dépend d’un seuil et d’hypothèses métier. Les règles PHS-DIA ne réalisent pas une détection exhaustive des attaques. L’union règle/ML peut augmenter le rappel et les faux positifs; ses effets doivent être mesurés sur les mêmes événements. Ni une règle ni une prédiction ne crée automatiquement un label fiable.

L’apprentissage supervisé ajuste une fonction f(x) à des exemples (x,y) annotés; l’apprentissage non supervisé cherche une structure dans x sans y. La nouveauté ajuste une référence présumée normale puis examine de nouvelles observations. Les expériences dites « fitting normal » utilisent parfois les labels synthétiques pour choisir cette référence : c’est une facilité expérimentale, non une certitude disponible dans les futurs logs.

## 3. Fondements des algorithmes

### Isolation Forest

Un arbre d’isolation choisit aléatoirement une variable et un seuil, puis partitionne l’échantillon. Un point isolé en peu de divisions a un chemin court. Sur un sous-échantillon de taille ψ, la normalisation classique est :

`c(ψ)=2 H(ψ−1)−2(ψ−1)/ψ`, avec H le nombre harmonique;

`s(x)=2^(−E[h(x)]/c(ψ))`.

Une valeur s élevée correspond à une isolation rapide dans cette formulation théorique [R1](REFERENCES.md). Le score exposé par une bibliothèque peut avoir une convention différente. Dans l’application, `a=−decision_function(x)` et anomalie si a>0; dans plusieurs expériences, `a=−score_samples(x)` avec un seuil calibré distinct. Il faut conserver la formule, l’offset et le seuil avec le modèle. **Contamination n’est ni un label ni une estimation démontrée de la prévalence réelle** : elle influence l’offset du détecteur. Changer seulement cet offset ne change pas nécessairement le classement des scores.

Isolation Forest est léger et peut apprendre sans annotations, mais n’optimise pas directement le rappel d’attaques. Une attaque statistiquement ordinaire ou récurrente peut être peu isolée. Des variables redondantes et les échelles de variation des caractéristiques influencent les partitions; davantage de features ne garantit pas un meilleur signal.

### Arbre de décision et Gini

Pour un nœud t où pₖ est la proportion de classe k, l’impureté vaut `G(t)=1−Σₖ pₖ²`. Un nœud moitié normal/moitié anomalie a G=.5; un nœud pur a G=0. Pour une séparation en L et R :

`ΔG=G(t)−(nL/nt)G(L)−(nR/nt)G(R)`.

L’arbre choisit une variable et un seuil parmi les candidats pour maximiser ce gain. Sa profondeur, le minimum d’observations par feuille et la pondération des classes contrôlent une partie du surapprentissage. Un arbre très profond peut mémoriser les tirages du générateur. L’importance Gini normalise les gains pondérés des nœuds utilisant une variable. Elle ne démontre pas une causalité de sécurité et peut favoriser les variables riches en seuils. C’est néanmoins une analyse interprétable correspondant à la recommandation pédagogique du professeur [R5](REFERENCES.md).

### Random Forest

Une petite forêt agrège des arbres entraînés avec aléas d’échantillonnage et de sous-ensembles de variables. Pour la classification, on agrège leurs probabilités ou votes. Cette diversité réduit certaines instabilités d’un arbre unique; elle ne supprime ni les biais du dataset ni les redondances. Elle sert ici de référence supervisée et de contrôle du classement des caractéristiques, avec limites de profondeur/taille et un seul job [R2](REFERENCES.md).

### Gradient Boosting

Le boosting construit des arbres successifs pour améliorer une fonction de prédiction. Sous une perte L, on ajuste hₘ à une direction de descente, puis `Fₘ(x)=Fₘ₋₁(x)+η hₘ(x)`. Pour une sortie logistique binaire, `p(y=1|x)=1/(1+exp(−F(x)))`. Un taux d’apprentissage η réduit l’amplitude de chaque ajout; profondeur, feuilles et nombre d’arbres déterminent la capacité. Cent arbres peu profonds ne garantissent pas la généralisation si les labels sont générés par un monde simplifié [R3](REFERENCES.md).

### XGBoost

XGBoost met en œuvre un boosting d’arbres régularisé, avec approximation par dérivées de la perte. La forme d’objectif usuelle est `Σᵢ L(yᵢ,F(xᵢ))+Σₘ Ω(hₘ)`, où `Ω=γT+(λ/2)Σⱼwⱼ²` pénalise nombre de feuilles et poids. La méthode histogramme regroupe des valeurs pour limiter le coût des séparations. `scale_pos_weight` change le poids de la classe positive; il ne rend pas les probabilités automatiquement calibrées à la prévalence d’exploitation. S6 compare poids 1 et N₀/N₁ calculé sur le fitting uniquement [R4](REFERENCES.md).

### UEBA, représentation et seuils

UEBA désigne une analyse de comportements d’utilisateurs et d’entités, par exemple une IP partagée entre plusieurs comptes. Le projet applique ce principe au moyen d’historiques causaux; il n’intègre pas un produit UEBA externe. L’heure habituelle, la fréquence d’une IP et les rafales multi-comptes ne sont interprétables qu’avec leur contexte [R10](REFERENCES.md).

Pour un score orienté anomalie a(x), la décision est `ŷ=1[a(x)>τ]`. La règle stricte et les ex æquo sont importants : un seuil situé sur une masse de scores ne permet pas tous les FPR possibles. Choisir τ sur le test final constituerait une fuite. Dans les études récentes, D2 calibre τ à un budget de FPR, D3 choisit le candidat figé, D4 évalue. D5b calibre V2, D5c compare. La contrainte validée sur D2 n’est pas une garantie de FPR sur D3/D4.

## 4. Métriques : ce qui est réellement mesuré

| Label réel / décision | Normal prédit | Anomalie prédite |
| --- | --- | --- |
| Normal annoté | TN | FP |
| Anomalie annotée | FN | TP |

Avec N=TN+FP+FN+TP :

| Mesure | Formule | Interprétation et limite |
| --- | --- | --- |
| Accuracy | (TP+TN)/N | Part correcte; un système prédisant toujours normal atteint 99 % si seulement 1 % est positif |
| Precision | TP/(TP+FP) | Part des alertes correspondant aux annotations positives; non calculable si aucune alerte |
| Recall | TP/(TP+FN) | Fraction des positifs repérés; non calculable s’il n’y a aucun positif |
| F1 | 2TP/(2TP+FP+FN) | Compromis précision/rappel au seuil choisi |
| F2 | 5TP/(5TP+4FN+FP) | Donne plus de poids au rappel; pas un substitut à une contrainte FPR |
| FPR | FP/(FP+TN) | Fraction des négatifs annotés signalés; n’est pas 1−precision |
| FNR | FN/(FN+TP) | 1−recall |
| Balanced accuracy | (recall+TN/(TN+FP))/2 | Donne le même poids aux deux classes |
| ROC-AUC | P(a(x⁺)>a(x⁻)) avec demi-crédit aux ex æquo | Classement des scores; peut sembler acceptable malgré une précision insuffisante en faible prévalence |
| AP | Σₖ (Rₖ−Rₖ₋₁)Pₖ | Moyenne de précision pondérée par les gains de rappel; dépend de la prévalence; différente de l’intégration trapézoïdale PR |

Exemple pédagogique indépendant des résultats : sur 10 000 événements, 100 positifs, TP=80 et FP=495 donnent TN=9 405, FN=20; rappel=80 %, FPR=5 %, mais précision=80/575=13,91 %. Avec rappel r, FPR f et prévalence π, `precision = πr / (πr+(1−π)f)` si ces taux restent identiques. Cette relation explique la dégradation de précision sur un flux peu prévalent; elle ne permet pas de remplacer une vraie mesure lorsque les comportements changent aussi.

Les sources S1/S2 enregistrent à la fois `pr_auc` trapézoïdal et `average_precision`; ce dossier n’en fait pas une seule métrique. Les nombres pondérés RBA estiment une population depuis un échantillon; leurs matrices arrondies ne représentent pas le nombre de lignes effectivement scorées. Les mesures D4 RBA sont, au contraire, exhaustives.

### Événements, incidents, délai et épisodes

Le rappel événementiel compte les lignes; un incident de cent tentatives peut dominer cent incidents d’une tentative. Le rappel par incident vaut `incidents avec au moins une alerte / incidents positifs`. Le délai vaut `première alerte sur un événement positif de l’incident − premier événement positif de l’incident`. Médiane/P90 sont calculées sur **les incidents détectés seulement**; les incidents manqués ne doivent pas disparaître du bilan. La proportion détectée en dix minutes garde tous les incidents au dénominateur.

Dans S5/S6, les alertes sont regroupées par utilisateur, avec un nouvel épisode si l’écart dépasse 30 minutes. Un épisode est faux si aucune de ses alertes n’est positive; un mélange vrai/faux devient donc « non faux » selon cette convention. Les faux épisodes par jour utilisent l’étendue des jours calendaires du panel, pas les jours actifs par personne ni des journées de travail. Une mesure de 8 épisodes/jour sur la cohorte n’est pas une mesure par utilisateur. La définition est un choix d’analyse, pas une confirmation clinique ou de sécurité.

## 5. Protocole commun et précautions

Les historiques doivent être calculés avant le rééchantillonnage. Un tirage aléatoire de lignes pour reconstruire les IP habituelles efface le passé et crée de fausses nouveautés. La causalité interdit tout futur dans les moyennes, fréquences et comptes glissants. Les identifiants peuvent contrôler les séparations ou fournir les contextes, jamais être injectés dans les modèles de ces études. Les labels, scénarios et paramètres cachés sont exclus des caractéristiques.

Les jeux de fitting, calibration, sélection, test final et réentraînement ont des responsabilités différentes. Les cohortes synthétiques distinctes évitent le partage de personnes/incidents entre ces jeux; des sites indépendants servent aussi aux folds S4. Le simple mélange stratifié d’événements d’une même session produirait une validation trop optimiste. S4 effectue la sélection dans chaque fold; S6 utilise des groupes de features fixés et un développement chronologique, sans nouvelle CV exhaustive.

La permutation et les importances doivent rester sur le développement. D4 doit être scellé jusqu’au choix du modèle et du seuil; réutiliser D4 pour choisir une correction invaliderait sa fonction finale. S6 crée de nouvelles graines D4 après S5. Cela n’élimine pas les biais partagés par le générateur ni la dépendance des autres panels réutilisés.

Les objectifs rappel≥80 %, précision≥65 %, F1≥70 %, FPR≤5 % sont des objectifs, jamais des critères autorisant à simplifier les anomalies ou retirer les cas indiscernables. Aucun chapitre n’établit leur satisfaction générale. Les moyennes sur trois panels ne sont pas une estimation hospitalière ni un intervalle de confiance. Les campagnes limitées et quelques seeds donnent une étude exploratoire, pas une preuve de robustesse universelle.


<div class="chapter-break"></div>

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


<div class="chapter-break"></div>

## 14. Pourquoi Isolation Forest reste dans l’application

Les expériences ne montrent pas qu’Isolation Forest est systématiquement meilleur que Gradient Boosting ou XGBoost. S6 montre au contraire un gain du groupe IP et de certaines recettes supervisées sur D3. Cette observation reste conditionnelle au générateur, aux annotations et à la prévalence. Elle ne constitue pas une autorisation d’intégration ni une preuve d’efficacité clinique réelle.

Le choix applicatif conserve une architecture déjà intégrée et testée, un coût modéré et la possibilité d’un fitting sans labels. Les futurs logs Keycloak ne fournissent pas de vérités terrain de compromission; un modèle supervisé ne pourrait pas être réentraîné correctement avec eux seuls. La collecte de labels indépendants, les changements de contrat, la calibration et la qualification d’un nouveau modèle exigeraient un chantier distinct. Le contrat actuel de quatre features est aussi une limite : conserver l’algorithme ne signifie pas que cette représentation est suffisante.

Trois dimensions restent donc séparées : **qualité expérimentale**, **faisabilité de l’apprentissage en exploitation**, **décision de mise en service**. Le résultat opérationnel actuel est même plus prudent qu’un maintien de modèle : **aucun modèle actif dans la pile permanente**, fonctionnement par règles, et nécessité d’une activation explicite ADMIN_SYS pour un candidat futur. Le projet ne remplace pas une politique de sécurité ni un analyste.

## 15. Menaces à la validité scientifique

- **Validité de construction.** Une annotation synthétique exprime un scénario; certaines causes malveillantes ne sont pas identifiables dans les quatre champs observés. Attack IP ne signifie pas compte compromis. La précision/FPR RBA sont relatifs à des annotations imparfaites, pas à une expertise indépendante sur chaque ligne.
- **Validité interne.** Les corrections S5 sont conjointes; leur effet individuel n’est pas identifié. Les références IF S6 diffèrent à la fois par taille, features et composition. Le passage S4 → S5 change aussi le générateur; comparer directement leurs scores ne mesure pas un effet algorithmique pur.
- **Dépendance des exemples.** Des événements partagent utilisateur, incident, IP ou site. Les folds groupés et cohortes réduisent certaines fuites; RBA conserve des utilisateurs/IP entre périodes pour simuler l’usage, avec dépendance de label au réseau. Un grand nombre d’événements n’est pas un grand nombre d’incidents indépendants.
- **Sélection et multiplicité.** Tester plusieurs configurations exploite la validation; D3/D4 ont des fonctions distinctes. Les erreurs des tests finaux sont décrites sans modifier les seuils. Les six études forment un parcours adaptatif; elles ne sont pas six réplications indépendantes d’une hypothèse figée initialement.
- **Validité externe.** Les historiques synthétiques ne reproduisent pas les usages hospitaliers, les équipes, incidents réels, équipements, proxies et politiques de saisie. RBA est resynthétisé et issu d’un autre contexte. Aucun score n’est une preuve de généralisation hospitalière.
- **Mesure opérationnelle.** Les médianes de délai ignorent les incidents non détectés; les faux épisodes dépendent de la règle de regroupement et du calendrier. Une précision équilibrée ne représente pas la valeur prédictive sur des incidents rares.
- **Reproductibilité.** Les matrices et les sources légères sont conservées, les données RBA volumineuses ont été supprimées. S5/S6 n’étaient pas committées. Les dépendances, générations pseudo-aléatoires, environnements et historiques doivent être identiques pour espérer retrouver les scores; un hash seul ne remplace pas un fichier.

## 16. Perspectives raisonnables, sans implémentation

1. Constituer un protocole d’annotation d’incidents et de faux positifs indépendant du modèle, avec provenance, incertitude et contrôle humain. Les prédictions et LOGIN_ERROR ne doivent jamais devenir automatiquement la vérité terrain.
2. Évaluer progressivement des logs synthétiques de recette puis, uniquement avec un cadre autorisé et des données protégées, des logs représentatifs. Un futur jeu réel doit traiter confidentialité, anonymisation, conservation et accès; ce dossier ne fournit pas cette autorisation.
3. Conserver les cas faibles volumes/indiscernables et mesurer ce qui est détectable avec le contrat, plutôt que simplifier le générateur pour atteindre un score. Étudier les nouvelles features comme changements versionnés, avec tests causaux et budget mémoire.
4. Séparer fitting non étiqueté, calibration annotée, benchmark gelé et test chronologique renouvelé. Surveiller dérives, volumes d’alertes, distribution des scores et qualité du contexte. Ne pas prétendre mesurer un rappel réel sans annotations.
5. Examiner une architecture hybride où règles et scores complémentaires sont présentés à un analyste; les objectifs de charge d’alertes et les responsabilités de décision doivent être fixés avant toute automatisation. L’extension de collecte User-Agent doit être justifiée et vérifiée, non présumée disponible.
6. Qualifier séparément la reproductibilité logicielle, la stabilité statistique et l’efficacité de sécurité. Une recette de l’application, un test unitaire et une bonne AP synthétique ne sont pas interchangeables.

## 17. Reproduction documentaire et portée de cette livraison

Le présent lot exécute seulement des scripts de lecture/agrégation des résultats sauvegardés et de rendu local. Les fichiers `tools/ml_docs/` ne font aucun import des modules expérimentaux. Ils produisent des tableaux, vérifient les matrices, rendent des figures et assemblent un PDF sans requêtes HTTP du navigateur. Les notebooks historiques sont conservés comme preuves d’origine, pas réexécutés.

Les vérifications numériques contrôlent les métriques calculables depuis les matrices, les cinq folds S4 et les comptes/classes des manifestes. AP et ROC-AUC ne peuvent être recalculées depuis une matrice; seules la provenance et la plage de valeurs sont contrôlées lorsque les scores ne sont pas disponibles. Les fichiers de preuves sont vérifiés par SHA-256 et la préservation du worktree expérimental par comparaison d’empreintes des fichiers non suivis.

Les erreurs de lecture de schéma JSON ou de chemin rencontrées pendant la préparation documentaire ont conduit à corriger les scripts/liaisons, sans modifier les résultats sources. Les contrôles finaux exécutés et leurs limites figurent dans [ML_DOCUMENTATION_VALIDATION](../ML_DOCUMENTATION_VALIDATION.md). Ce dossier n’est ni une certification ni une validation de mise en production hospitalière.


<div class="chapter-break"></div>

## Fiches des datasets et générateurs

Les volumes ci-dessous proviennent des manifestes enregistrés. « Brut » inclut le warm-up lorsqu’il est enregistré; « éligible » est le flux après warm-up; « retenu » peut être un échantillon. ND signifie non enregistré dans ce manifeste, jamais zéro. Les graines ne sont pas des preuves d’indépendance à elles seules : les cohortes, événements, incidents et étapes du protocole doivent aussi être séparés.

### S1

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

### S2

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

### S3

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

### S4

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

#### Répartition sauvegardée par scénario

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

### S5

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

#### Répartition sauvegardée par scénario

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

### S6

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

#### Répartition sauvegardée par scénario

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

### Disponibilité, licence et portée des labels

Les fichiers ignorés présents dans le worktree voisin restent à leur emplacement; aucune ligne n’est modifiée. La copie documentaire contient seulement les rapports, résultats légers, configurations et sources, avec hash par fichier. Les bruts RBA supprimés et les modèles expérimentaux ne sont pas recréés. Les nombres d’IP/sites non enregistrés ne sont pas déduits d’une formule d’adressage. Une collision de vecteurs portant des labels opposés peut être normale si les observations ne suffisent pas à distinguer les causes; elle impose une limite de discrimination, sans prouver une faute du classifieur.

Les annotations synthétiques sont connues par construction et peuvent contenir des incidents indiscernables. Les annotations publiques caractérisent une collecte et une méthode d’étiquetage précises, avec leurs limites. Les futurs logs Keycloak ne sont pas automatiquement annotés; LOGIN/LOGIN_ERROR et prédictions de modèle ne remplacent pas une expertise indépendante.


<div class="chapter-break"></div>

## Dictionnaire des caractéristiques et des conventions

### Notation et causalité

Un événement e=(u, ip, t, r) provient des quatre champs observables `userId`, `ipAddress`, `time`, `type`. r=1 pour LOGIN_ERROR, r=0 pour LOGIN; **r n’est pas le label d’attaque**. Hᵤ(t) représente les événements strictement antérieurs du compte, limités à 30 jours dans l’extracteur natif S3–S6. Wᵤ,Δ contient Hᵤ dont l’horodatage appartient à [t−Δ,t[. Les événements exactement à t sont traités en lot : aucun ne voit les autres de ce lot; chacun peut inclure son propre événement selon la formule. La borne basse est inclusive. Même principe pour les IP. Les historiques sont construits sur les flux complets avant échantillonnage.

Aᵤ,Δ=1+card(Wᵤ,Δ) et Fᵤ,Δ=r+Σrⱼ. Pour un événement à 10:10, les événements de 10:00:00 et 10:09:00 comptent; celui de 09:59:59 ne compte pas. Deux tentatives antérieures, dont un échec, et un succès courant donnent A₁₀=3, F₁₀=1 et taux=1/3. Une quantité « historique » sans inclusion explicite n’utilise jamais le résultat futur d’une authentification.

**Variantes à distinguer :** S1 construit des agrégats courts; S2 utilise notamment les réussites passées pour les habitudes; S3–S4 utilisent une déviation horaire arithmétique; S5–S6 la corrigent circulairement. L’application calcule ses quatre valeurs en SQL sur les événements déjà persistés, incluant ceux au même horodatage; elle n’implémente pas le contrat expérimental complet.

### Quatre caractéristiques applicatives — auth-10m-v1

Ordre immuable du CSV : `failures,attempts,hour,unusual_ip,is_anomaly`. La dernière colonne est une annotation d’évaluation, jamais une entrée de l’estimateur courant.

| Nom / type | Définition exacte à l’inférence | Exemple et limite |
| --- | --- | --- |
| failures / entier | Nombre de LOGIN_ERROR du sujet dans [t−10 min,t], en base | 3 erreurs donnent 3; ne suppose pas une attaque |
| attempts / entier | Nombre de LOGIN ou LOGIN_ERROR du sujet dans [t−10 min,t] | Inclut l’événement collecté; ambiguïtés possibles entre arrivées au même instant |
| hour / entier 0..23 | Heure UTC de t | 23:59 donne 23; écart 23/0 mal représenté sur un axe linéaire |
| unusual_ip / binaire | IP renseignée ET au moins une réussite dans [t−30 j,t[ ET aucune réussite depuis cette IP dans ce même passé | Nouveau compte : 0 faute de référence; NAT, VPN et mobilité limitent l’interprétation |

Source exacte : [detection/service.py](../../backend/app/modules/detection/service.py). Le nom `failures` d’un CSV agrégé ne garantit pas que son producteur ait suivi cette définition : l’import vérifie des bornes et le format, pas la reconstruction d’un historique inexistant dans le CSV.

### Noyau natif expérimental S3–S6 : 24 caractéristiques

Toutes sont numériques, compatibles conceptuellement avec les quatre champs Keycloak; les valeurs marquées manquantes restent une information, pas une preuve de normalité. Les dictionnaires et fenêtres exigent une conservation historique et une politique d’arrivées tardives avant industrialisation.

| Nom / type | Formule et fenêtre | Valeur sans historique, intérêt et limite |
| --- | --- | --- |
| attempts_10min / entier | Aᵤ,10min | 1; activité locale |
| attempts_1h / entier | Aᵤ,60min | 1; rafales étalées |
| attempts_24h / entier | Aᵤ,24h | 1; volume journalier |
| activity_ratio / réel | Aᵤ,10min / Aᵤ,24h | 1 au premier événement; ratio de comptes, sans normalisation par durée |
| failures_10min / entier | Fᵤ,10min | r; erreurs récentes |
| failures_1h / entier | Fᵤ,60min | r; erreurs étalées |
| failures_24h / entier | Fᵤ,24h | r; forte corrélation possible avec les volumes |
| failure_rate_10min / réel [0,1] | Fᵤ,10min / Aᵤ,10min | r; mélange d’erreurs ordinaires et suspectes |
| consecutive_failures / entier | 0 si succès; sinon 1+min(série précédente, taille historique) | r; série interrompue par une réussite, sensible aux événements manquants |
| historical_failure_rate / réel [0,1] | Σrⱼ / card(Hᵤ(t)), sur les 30 jours précédents | 0 si vide; moyenne empirique peu stable en démarrage |
| hour / entier | floor(heure UTC) | Toujours calculable si t valide; valeur discrète |
| day_of_week / entier 0..6 | Jour UTC, lundi=0 | Garde/week-end ne sont pas intrinsèquement anormaux |
| hour_sin / réel | sin(2π hour/24) | Représentation circulaire |
| hour_cos / réel | cos(2π hour/24) | Complément du sinus; seul ne distingue pas toutes les heures |
| time_since_last_attempt / réel s | (t−dernier t antérieur dans Hᵤ)/1000 | 0 si aucun; confond alors nouveau compte et écart nul |
| hour_deviation / réel heures | S3–S4 : abs(hour−moyenne arithmétique); S5–S6 : distance circulaire à la moyenne circulaire de Hᵤ | 0 si vide; voir correction ci-dessous |
| unusual_ip / binaire | IP présente, réussites antérieures >0, aucune depuis cette IP dans Hᵤ | 0 sans référence; historique des réussites uniquement |
| ip_frequency / réel [0,1] | Réussites passées depuis IP / toutes les réussites de Hᵤ | 0 si aucune; le dénominateur inclut les réussites dont l’IP manque |
| ip_change / binaire | IP actuelle et précédente présentes et différentes | 0 si référence absente; changement légitime possible |
| unique_ips_24h / entier | Cardinal des IP connues dans Wᵤ,24h ∪ {IP courante si présente} | 0 si toutes absentes; pas un nombre de machines |
| history_size / entier | card(Hᵤ(t)) | 0; maturité de référence, pas âge global du compte |
| account_activity_days / réel jours | (t−plus ancien événement conservé dans Hᵤ)/86 400 000 | 0; étendue temporelle des 30 derniers jours, pas nombre de jours actifs |
| missing_subject / binaire | 1 si identifiant absent | Ne pas fusionner tous les inconnus en un faux compte |
| missing_ip / binaire | 1 si IP absente | Nécessite une convention de normalisation IPv4/IPv6 |

Source de référence : [extracteur natif archivé](evidence/S3/experiments/ml/public_dataset/src/events.py); [correction circulaire](evidence/S5/experiments/ml/corrected_dataset/src/generator.py). Les minima/maxima/moyennes/médianes et distributions par classe effectivement sauvegardés sont conservés dans les CSV descriptifs de chaque étude, accessibles dans l’[index des preuves](EVIDENCE_INDEX.md). Il n’existe pas de statistiques communes valables pour tous les datasets.

#### Correction circulaire

θⱼ=2πhⱼ/24; S=Σsin θⱼ, C=Σcos θⱼ; μ=atan2(S,C).

`hour_deviation = 24/(2π) × abs(((θ−μ+π) mod 2π)−π)`.

Les historiques 23 h et 1 h ont une moyenne circulaire de 0 h; l’événement à minuit est à distance 0 h, et non 12 h comme avec la moyenne arithmétique. La distance corrigée est entre 0 et 12 h. Si le vecteur moyen est quasi nul (`hypot(S,C) ≤ 10⁻⁹ × n`) ou si n=0, le code rend 0 : convention de repli, pas habitude certaine. Le calcul utilise l’heure entière, pas les minutes. L’expiration retire les contributions anciennes.

### S2 : représentation UEBA de 15 caractéristiques

| Groupe | Variables et particularités |
| --- | --- |
| Local (6) | failures, attempts, failure_rate, hour_sin, hour_cos, log_gap=log(1+min(gap_s,86400)); absence de précédent : gap_s=86400 |
| Volume (4) | failures_1h, failures_24h, attempts_24h, pace_ratio=min(10, attempts_24h/(1+history_size/exposure_days)); 0 si historique froid |
| Habitudes (3) | hour_distance=acos(projection normalisée sur la direction habituelle)/π; history_log=log(1+nombre de réussites historiques); cold=1 si moins de cinq réussites historiques |
| Réseau (2) | unusual_ip, ip_frequency calculées à partir des réussites antérieures |

Ces noms proches ne garantissent pas les mêmes formules que S3–S6. L’[implémentation S2](evidence/S2/experiments/ml/src/ueba.py) fait foi, notamment pour les transformations logarithmiques et la gestion des ex æquo temporels. Le coût est lié aux fenêtres actives et aux historiques de réussites, pas seulement au nombre de features.

### S4–S5 : 25e caractéristique

`users_per_ip_10min` / entier = nombre de sujets distincts vus depuis cette IP dans [t−10 min,t[, plus le sujet courant s’il n’y figure pas. Exemple : trois comptes historiques distincts, dont le compte courant, donnent 3 et non 4. Coût : contexte global par IP, impossible à reconstituer à partir d’un échantillon aléatoire de comptes. Deux comptes partageant un proxy ne constituent pas une preuve de compromission.

### S6 : groupes A, B et C

A = quatre historiques (`failures_10min,attempts_10min,hour,unusual_ip`). B = noyau natif 24 + quatre comptes utilisateur supplémentaires + deux indicateurs = **30**. C = B + users_per_ip_10min + douze comptes/taux IP = **43**. Les fenêtres utilisateur 10 et 60 min déjà disponibles ne sont pas dupliquées dans B.

| Famille | Définition | Exemple, manque et interprétation |
| --- | --- | --- |
| user_attempts_1min, user_attempts_5min | Aᵤ,1min et Aᵤ,5min | Incluent l’événement; 1 au démarrage |
| user_failures_1min, user_failures_5min | Fᵤ,1min et Fᵤ,5min | Incluent son résultat; pas un label d’attaque |
| ip_attempts_1min / 5min / 10min / 60min | 1+nombre d’événements antérieurs de l’IP dans la fenêtre | Le contexte porte sur tous les comptes du flux |
| ip_failures_1min / 5min / 10min / 60min | r+nombre d’erreurs antérieures de l’IP | Un proxy mal configuré peut créer le même signal |
| ip_distinct_users_1min / 5min / 60min | Cardinal des utilisateurs antérieurs ∪ utilisateur courant | La version 10 min est users_per_ip_10min |
| ip_failure_rate | ip_failures_5min / ip_attempts_5min | 0 si IP absente; même niveau de bruit que les événements |
| new_ip_since_success | Dernière réussite du compte ≤30 jours, IP présente et différente de celle de cette réussite | Ce n’est pas une IP jamais vue : une seconde IP régulière suffit |
| failure_then_success | Succès courant ET au moins un échec du compte dans les cinq minutes précédentes | Ne signifie ni séquence immédiatement consécutive, ni attaque confirmée |

Source : [features S6](evidence/S6/experiments/ml/behavioral_features/src/features.py). Les champs sensibles, identifiants, IP brutes, rôles, profils, incidents, scénarios et paramètres cachés servent à l’audit des simulations, jamais à l’entrée des modèles. User-Agent/OS/GeoIP ne sont pas requis dans ces groupes; la collecte applicative ne fournit pas ces enrichissements comme un contrat garanti.

### Sélection et redondances

L’importance Gini additionne la baisse d’impureté pondérée de chaque séparation utilisant une feature. Elle favorise les variables offrant beaucoup de seuils; deux variables corrélées se partagent le crédit de façon instable. La permutation mesure la baisse de l’AP lorsque l’on perturbe une colonne sur une validation distincte; des redondances peuvent masquer son utilité, et une importance négative peut relever du bruit. Une importance supervisée n’établit pas l’utilité pour Isolation Forest.

S3 compare notamment top3/5/8/12 et toutes; S4 compare quatre/top5/top10/toutes, avec sélection dans les folds. S5 conserve le top10 S4 pour isoler les corrections. S6 compare des groupes préétablis A/B/C et produit un classement diagnostique Gini/permutation; il ne faut pas le décrire comme une nouvelle validation croisée de tous les sous-ensembles.

Top10 S4, dans l’ordre du contrat figé : **failure_rate_10min, failures_1h, ip_frequency, time_since_last_attempt, failures_10min, failures_24h, attempts_10min, historical_failure_rate, attempts_1h, unusual_ip**. Les classements réels complets sont dans les CSV `ranking`, `feature_importance` et `feature_ranking`, pas dans un classement universel reconstruit.

### Limites de disponibilité et de coût

Une file temporelle peut traiter les comptes de fenêtres en coût amorti faible, mais les utilisateurs/IP distincts exigent des compteurs avec expiration. La mémoire croît avec les entités et événements dans les fenêtres; elle n’est pas constante à l’échelle d’un hôpital. Les retards, corrections d’horodatage, durées de conservation et redémarrages exigent un état persistant avant déploiement. NAT, DHCP, VPN, IPv6 temporaires, reverse proxies et postes partagés interdisent d’identifier une personne ou une machine par la seule IP. Une IP absente ou nouvelle n’est jamais une preuve autonome d’attaque.


<div class="chapter-break"></div>

## Guide du Machine Learning effectivement intégré à PHS-DIA

Référence de lecture : `fd70300`, branche `feat/application-finalization`, après livraison permanente `50ad8e1`. **La pile permanente ne possède aucun modèle actif** selon la recette validée du Lot7; aucune connexion à la base ni requalification de cet état n’est effectuée au Lot8C. Les paramètres expérimentaux 25/43 features et XGBoost ne sont pas transférés dans l’application.

### Interfaces et permissions

Toutes les routes ci-dessous sont réservées à ADMIN_SYS par la dépendance backend `system_admin`. Elles s’ajoutent au préfixe API configuré dans FastAPI, `/api`. Les contrôles JWT/session/rôle sont indépendants du masquage React.

| Méthode / chemin | Contrat et effet |
| --- | --- |
| GET /api/ml/datasets | Métadonnées des imports, nombre de lignes, date, acteur |
| GET /api/ml/datasets/synthetic.csv | Générateur synthétique historique de démonstration; ne fournit pas de logs Keycloak réels |
| POST /api/ml/datasets | JSON `name`, `content` CSV; champs supplémentaires interdits; création auditée |
| GET /api/ml/models | Versions, statut et évaluation sauvegardée |
| POST /api/ml/datasets/{dataset_id}/train | Candidat Entraîné; jamais activation implicite |
| PUT /api/ml/models/{version}/decision | `approve: true` active explicitement; false rejette; retour 204 |

Source : [router.py](../../backend/app/modules/ml/router.py). Aucun endpoint autonome de comparaison/réentraînement automatique non présent dans le code n’est inventé : la comparaison est sauvegardée lors de l’entraînement et exposée avec les modèles.

### Import et stockage

En-tête **exact**, dans cet ordre :

```csv
failures,attempts,hour,unusual_ip,is_anomaly
```

Toutes les valeurs sont des entiers. Contraintes : 0≤failures≤attempts≤100000; 0≤hour<24; unusual_ip et is_anomaly dans {0,1}. Au plus 20 000 lignes, cinq exemples minimum de chaque classe, au moins quatre vecteurs distincts. Le nom doit finir par `.csv`; le service limite le contenu encodé UTF-8 à 2 000 000 octets. Le corps JSON possède aussi ses limites de schéma et de taille des requêtes. Un BOM initial est retiré. Une erreur de parsing/validation renvoie 422 sans publier le contenu.

Les échantillons complets sont stockés en JSONB dans `ml_datasets.samples` avec nom, taille et acteur. Il n’y a pas de fichier modèle binaire utilisé pour l’inférence : `ml_models` référence le dataset et mémorise recette/paramètres/évaluation. Les sauvegardes PostgreSQL sont donc indispensables à la reconstruction. Les bruts Keycloak sont des `auth_events`, distincts des CSV agrégés importés. L’application n’assemble pas actuellement automatiquement un dataset d’apprentissage à partir de ces nouveaux événements.

`validate_independence` refuse l’égalité du multiensemble complet des vecteurs avec les deux panels réservés. Ce contrôle ne prouve pas l’absence de tout recouvrement partiel, ni une indépendance temporelle ou par utilisateur : le CSV ne contient pas ces identifiants. Cette limite reste explicite.

### Recette courante unsupervised-v2

Contrat de features `auth-10m-v1`, quatre colonnes dans l’ordre indiqué. Aucun scaling ni encodage ajusté; pas de labels parmi les entrées. Les vecteurs identiques, même avec labels opposés, restent dans la même partition interne : tri des vecteurs uniques, mélange `Random(42)`, retenue `ceil(0.25×nombre_vecteurs_uniques)` pour le test. Ce n’est pas nécessairement 25 % des lignes. Le fitting reçoit toutes les classes du sous-ensemble d’apprentissage, sans consulter `is_anomaly`.

Paramètres exacts :

```json
{"n_estimators":100,"max_samples":"auto","contamination":0.15,"random_state":42,"n_jobs":1}
```

La recette `legacy-v1`, réservée à la compatibilité historique, faisait un split stratifié puis ajustait uniquement les lignes étiquetées normales; elle utilisait contamination .10. Il faut donc préciser la recette avant de comparer deux versions. Les métadonnées actuelles enregistrent Scikit-learn, recette, features, paramètres, empreinte du CSV canonique et seuil. La version de bibliothèque doit correspondre exactement lors de la reconstruction (1.8.0 dans l’environnement livré, à confirmer à chaque mise à jour logicielle).

### Évaluation et décision humaine

Les métriques sauvegardées applicatives sont accuracy, precision, recall, F1 et TN/FP/FN/TP sur train/test, plus benchmark commun. Elles peuvent être nulles si le dénominateur est absent. Les métriques AP/ROC-AUC/F2 des études ne sont pas présentées comme disponibles dans toutes les réponses de l’application.

Le benchmark synthétique figé de 800 lignes (120 positives) sert à comparer candidat et actif sur les mêmes observations, avec version/empreinte/deltas. Réutiliser durablement ce benchmark pour les décisions peut créer une adaptation indirecte; il ne remplace pas un nouveau test indépendant. Les résultats synthétiques ne constituent pas une qualification hospitalière.

L’entraînement prend un verrou transactionnel PostgreSQL et crée un statut **Entraîné**. Le modèle actif reste intact si un fitting échoue. L’approbation prend le même verrou, vérifie que la version active de référence n’a pas changé, contrôle la reconstructibilité et archive l’ancien actif dans la même transaction avant d’activer le candidat. Un index unique partiel garantit au plus un Actif. Un candidat déjà décidé ou une référence devenue obsolète entraîne 409. Le rejet conserve la version et ses informations avec statut **Rejeté**. Aucune métrique seule ne déclenche l’activation.

### Reconstruction, cache et reproductibilité

`load_estimator` vérifie `featureVersion`, version Scikit-learn, recette, paramètres, seuil et SHA-256 du dataset canonique. La reconstruction réexécute l’estimateur déterministe sur les échantillons persistés; un cache LRU évite les reconstructions répétées dans le même processus. Un redémarrage ne conserve pas le cache : il faut les mêmes données et dépendances. Ce mécanisme n’est pas un export portable universel entre versions de Scikit-learn. Le Lot8C n’exécute aucune reconstruction ni aucun fitting.

### Inférence et alertes

L’extracteur SQL compte les événements du sujet déjà persistés sur dix minutes; heure UTC; nouveauté IP à partir des réussites strictement antérieures sur 30 jours. Le [dictionnaire](FEATURE_DICTIONARY.md) donne les formules et limites.

Scikit-learn fournit `d=decision_function(x)=score_samples(x)−offset_`. L’application persiste **a=−d** et déclenche l’alerte ML si **a>0**. Un score négatif est donc du côté normal selon ce contrat. Une alerte déterministe peut avoir un score ML négatif sans contradiction : sa cause est la règle, pas le modèle. Le score ne représente pas une probabilité d’attaque. Version et seuil 0 sont enregistrés avec l’événement évalué; l’origine de l’alerte reste traçable. Les autres études utilisent parfois `−score_samples` avec un seuil autour de .5/.6 : ces nombres ne se comparent pas directement aux scores applicatifs.

Sans actif, `infer` renvoie None; aucun score artificiel n’est inventé. Les règles restent : erreurs répétées ≥5/10min sur un échec, tentatives ≥10/10min, succès hors 08–18 h UTC, succès depuis IP inhabituelle. Le seuil fixe de volume a été maintenu par arbitrage; la règle relative du SDD n’est pas mise en service. Aucune désactivation ou sanction automatique n’est produite par une alerte. Une incompatibilité du modèle est journalisée et laisse les règles opérationnelles.

### Réentraînement : réalisé et futur

Aujourd’hui : import explicitement étiqueté → candidat → évaluation sauvegardée sur benchmark commun → décision ADMIN_SYS → archivage/activation transactionnels. Les labels servent à évaluer et sont exigés à l’import, même si Isolation Forest courant peut se fitter sans eux. Le générateur CSV historique demeure dans le code; il ne démontre pas un apprentissage continu réel.

Futur, sans implémentation dans ce lot : séparer logs bruts immuables, fitting non étiqueté, validation annotée et benchmark versionné. Conserver l’historique causal et le contrat avec chaque modèle. Une nouvelle version supervisée Gradient Boosting/XGBoost nécessite des labels indépendants fiables; ni LOGIN_ERROR ni les prédictions de V1 ne peuvent servir de vérité terrain. Une calibration non supervisée par quantile peut fixer un budget de volume d’alertes, mais ne permet pas de mesurer le rappel réel. Réentraîner sur des attaques répétées risque de les intégrer au comportement « normal ».

Une architecture hybride règles + anomalie non supervisée + supervision annotée reste une perspective nécessitant validation fonctionnelle, scientifique et opérationnelle. Aucun des sept arbitrages de conception du Lot8B n’est approuvé par ce guide.

### Sources et preuves applicatives

[Pipeline courant](../../backend/app/modules/ml/pipeline.py), [service](../../backend/app/modules/ml/service.py), [détection](../../backend/app/modules/detection/service.py), [sources archivées au commit de référence](EVIDENCE_INDEX.md), [recette permanente](../PERMANENT_DEPLOYMENT_VALIDATION.md), [validation Lot2](../DETECTION_ML_VALIDATION.md). Les tests historiques sont des preuves de fonctionnement logiciel; ce dossier ne les transforme pas en validation scientifique de détection réelle.


<div class="chapter-break"></div>

## Tableaux des résultats enregistrés

Unités : pourcentages. Chaque bloc constitue une expérience différente; aucun classement entre blocs. CM = (TN, FP, FN, TP). Les modèles homonymes M1/M6 ne désignent pas des recettes universelles.

### S1

| Panel | Modèle | Rappel | Précision | F1 | FPR | AP | ROC-AUC | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| benchmark | M1 | 33.00 % | 45.52 % | 38.26 % | 5.84 % | 38.56 % | 74.64 % | 1273, 79, 134, 66 |
| benchmark | M2 | 43.00 % | 30.71 % | 35.83 % | 14.35 % | 32.85 % | 73.92 % | 1158, 194, 114, 86 |
| benchmark | M3 | 38.00 % | 28.04 % | 32.27 % | 14.42 % | 26.60 % | 74.18 % | 1157, 195, 124, 76 |
| final | M1 | 33.77 % | 23.32 % | 27.59 % | 10.18 % | 23.41 % | 74.11 % | 1509, 171, 102, 52 |
| final | M2 | 46.10 % | 17.62 % | 25.49 % | 19.76 % | 20.70 % | 71.63 % | 1348, 332, 83, 71 |
| final | M3 | 41.56 % | 16.67 % | 23.79 % | 19.05 % | 16.73 % | 70.05 % | 1360, 320, 90, 64 |

### S2

| Panel | Modèle | Rappel | Précision | F1 | FPR | AP | ROC-AUC | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| final_a | M1 | 17.16 % | 40.70 % | 24.14 % | 4.29 % | 27.14 % | 66.33 % | 2635, 118, 391, 81 |
| final_a | M6 | 18.64 % | 46.81 % | 26.67 % | 3.63 % | 33.65 % | 69.18 % | 2653, 100, 384, 88 |
| final_b | M1 | 19.50 % | 17.74 % | 18.58 % | 7.07 % | 19.75 % | 61.70 % | 2864, 218, 194, 47 |
| final_b | M6 | 24.07 % | 32.58 % | 27.68 % | 3.89 % | 25.83 % | 66.44 % | 2962, 120, 183, 58 |
| final_c | M1 | 26.52 % | 58.10 % | 36.42 % | 4.82 % | 45.49 % | 68.69 % | 2606, 132, 507, 183 |
| final_c | M6 | 24.35 % | 69.14 % | 36.01 % | 2.74 % | 50.93 % | 73.46 % | 2663, 75, 522, 168 |

### S3

| Panel | Modèle | Rappel | Précision | F1 | FPR | AP | ROC-AUC | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D4 | features_top8_0 | 3.88 % | 11.32 % | 5.78 % | 3.43 % | 9.78 % | 48.44 % | 3775174, 134076, 423813, 17117 |

### S4

| Panel | Modèle | Rappel | Précision | F1 | FPR | AP | ROC-AUC | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D4a | M4_GB_top10 | 33.38 % | 86.45 % | 48.17 % | 5.07 % | 75.75 % | 73.78 % | 636, 34, 433, 217 |
| D4b | M4_GB_top10 | 37.50 % | 21.99 % | 27.73 % | 7.00 % | 23.47 % | 72.52 % | 3534, 266, 125, 75 |

### S5

| Panel | Modèle | Rappel | Précision | F1 | FPR | AP | ROC-AUC | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D3 | avant_IF_5pct_V1 | 20.79 % | 19.02 % | 19.86 % | 5.09 % | 14.51 % | 69.36 % | 11670, 626, 560, 147 |
| D4a | avant_IF_5pct_V1 | 23.46 % | 6.59 % | 10.29 % | 5.00 % | 4.72 % | 69.48 % | 15366, 808, 186, 57 |
| D4b | avant_IF_5pct_V1 | 21.46 % | 21.61 % | 21.53 % | 4.62 % | 15.74 % | 71.13 % | 15887, 769, 776, 212 |
| D3 | avant_IF_50pct_V1 | 14.43 % | 13.80 % | 14.11 % | 5.18 % | 10.80 % | 65.73 % | 11659, 637, 605, 102 |
| D4a | avant_IF_50pct_V1 | 12.76 % | 3.67 % | 5.70 % | 5.03 % | 2.77 % | 63.40 % | 15361, 813, 212, 31 |
| D4b | avant_IF_50pct_V1 | 16.80 % | 16.84 % | 16.82 % | 4.92 % | 11.74 % | 66.57 % | 15836, 820, 822, 166 |
| D3 | avant_GB_top10_V1 | 24.05 % | 25.37 % | 24.69 % | 4.07 % | 19.36 % | 73.38 % | 11796, 500, 537, 170 |
| D4a | avant_GB_top10_V1 | 32.92 % | 10.51 % | 15.94 % | 4.21 % | 12.96 % | 72.80 % | 15493, 681, 163, 80 |
| D4b | avant_GB_top10_V1 | 26.62 % | 25.51 % | 26.05 % | 4.61 % | 21.14 % | 73.21 % | 15888, 768, 725, 263 |
| D3 | apres_IF_5pct_V1 | 19.09 % | 17.67 % | 18.35 % | 5.12 % | 14.48 % | 68.18 % | 11667, 629, 572, 135 |
| D4a | apres_IF_5pct_V1 | 23.46 % | 6.48 % | 10.15 % | 5.09 % | 5.09 % | 66.99 % | 15351, 823, 186, 57 |
| D4b | apres_IF_5pct_V1 | 22.37 % | 21.50 % | 21.92 % | 4.85 % | 16.49 % | 70.74 % | 15849, 807, 767, 221 |
| D3 | apres_IF_50pct_V1 | 12.73 % | 13.06 % | 12.89 % | 4.87 % | 10.52 % | 65.17 % | 11697, 599, 617, 90 |
| D4a | apres_IF_50pct_V1 | 12.76 % | 3.75 % | 5.80 % | 4.92 % | 2.89 % | 61.98 % | 15379, 795, 212, 31 |
| D4b | apres_IF_50pct_V1 | 16.19 % | 17.17 % | 16.67 % | 4.63 % | 12.01 % | 67.08 % | 15884, 772, 828, 160 |
| D3 | apres_GB_top10_V1 | 22.77 % | 24.58 % | 23.64 % | 4.02 % | 19.80 % | 72.56 % | 11802, 494, 546, 161 |
| D4a | apres_GB_top10_V1 | 31.69 % | 9.62 % | 14.77 % | 4.47 % | 9.62 % | 71.93 % | 15451, 723, 166, 77 |
| D4b | apres_GB_top10_V1 | 27.83 % | 26.29 % | 27.04 % | 4.63 % | 20.92 % | 72.83 % | 15885, 771, 713, 275 |

### S6

| Panel | Modèle | Rappel | Précision | F1 | FPR | AP | ROC-AUC | CM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D3 | IF_A | 18.67 % | 19.38 % | 19.02 % | 4.46 % | 12.02 % | 62.93 % | 11747, 549, 575, 132 |
| D3 | GB_A | 22.07 % | 20.83 % | 21.43 % | 4.82 % | 16.95 % | 69.35 % | 11703, 593, 551, 156 |
| D3 | XGB_neutre_A | 21.92 % | 21.35 % | 21.63 % | 4.64 % | 18.42 % | 71.99 % | 11725, 571, 552, 155 |
| D3 | XGB_pondere_A | 23.62 % | 22.85 % | 23.23 % | 4.59 % | 18.43 % | 70.87 % | 11732, 564, 540, 167 |
| D4a | XGB_pondere_A | 11.86 % | 2.60 % | 4.26 % | 5.28 % | 2.04 % | 65.49 % | 15473, 863, 171, 23 |
| D4b | XGB_pondere_A | 16.67 % | 17.76 % | 17.20 % | 4.89 % | 12.44 % | 66.97 % | 15589, 801, 865, 173 |
| D3 | IF_B | 20.23 % | 19.56 % | 19.89 % | 4.78 % | 16.31 % | 68.91 % | 11708, 588, 564, 143 |
| D4a | IF_B | 8.76 % | 2.02 % | 3.28 % | 5.06 % | 1.74 % | 60.29 % | 15510, 826, 177, 17 |
| D4b | IF_B | 14.84 % | 14.98 % | 14.91 % | 5.33 % | 10.58 % | 65.42 % | 15516, 874, 884, 154 |
| D3 | GB_B | 28.57 % | 23.22 % | 25.62 % | 5.43 % | 17.64 % | 70.48 % | 11628, 668, 505, 202 |
| D3 | XGB_neutre_B | 27.72 % | 23.84 % | 25.64 % | 5.09 % | 18.93 % | 72.74 % | 11670, 626, 511, 196 |
| D3 | XGB_pondere_B | 27.58 % | 23.96 % | 25.64 % | 5.03 % | 18.50 % | 72.69 % | 11677, 619, 512, 195 |
| D3 | IF_C | 35.36 % | 29.07 % | 31.91 % | 4.96 % | 28.51 % | 75.01 % | 11686, 610, 457, 250 |
| D4a | IF_C | 5.15 % | 1.26 % | 2.02 % | 4.81 % | 1.52 % | 58.91 % | 15550, 786, 184, 10 |
| D4b | IF_C | 28.71 % | 26.54 % | 27.58 % | 5.03 % | 18.97 % | 71.30 % | 15565, 825, 740, 298 |
| D3 | GB_C | 35.64 % | 28.60 % | 31.74 % | 5.12 % | 27.07 % | 74.62 % | 11667, 629, 455, 252 |
| D3 | XGB_neutre_C | 38.76 % | 31.57 % | 34.79 % | 4.83 % | 33.90 % | 77.11 % | 11702, 594, 433, 274 |
| D4a | XGB_neutre_C | 10.82 % | 2.51 % | 4.07 % | 5.00 % | 2.21 % | 66.09 % | 15520, 816, 173, 21 |
| D4b | XGB_neutre_C | 30.35 % | 26.60 % | 28.35 % | 5.30 % | 25.99 % | 76.00 % | 15521, 869, 723, 315 |
| D3 | XGB_pondere_C | 38.47 % | 29.37 % | 33.31 % | 5.32 % | 30.89 % | 76.36 % | 11642, 654, 435, 272 |
| D3 | IF_reference | 25.74 % | 23.18 % | 24.40 % | 4.90 % | 19.55 % | 73.94 % | 11693, 603, 525, 182 |

### Provenance

Le CSV [selected_results](tables/selected_results.csv) conserve le chemin de chaque source et le pointeur JSON ou couple panel/modèle. Les 1 532 enregistrements contrôlés dans [verified_metrics](tables/verified_metrics.csv) comportent des répétitions entre fichiers; ils ne représentent pas autant d’essais indépendants.


<div class="chapter-break"></div>

## Validation croisée S4

Cinq folds StratifiedGroupKFold, groupes sites, sélection des caractéristiques dans chaque fitting. Les écarts-types ci-dessous sont des écarts-types échantillonnaux (ddof=1), pas des intervalles de confiance. Les métriques de classe utilisent le seuil de CV, distinct du seuil calibré ensuite sur D2.

| Modèle | Partition | Folds | Accuracy | Précision | Rappel | F1 | AP | ROC-AUC | Fit moyen s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M0_Dummy | train | 5 | 50.76 % ± 0.56 % | ND ± ND | 0.00 % ± 0.00 % | 0.00 % ± 0.00 % | 49.24 % ± 0.56 % | 50.00 % ± 0.00 % | 0.002 |
| M0_Dummy | valid | 5 | 50.78 % ± 2.19 % | ND ± ND | 0.00 % ± 0.00 % | 0.00 % ± 0.00 % | 49.22 % ± 2.19 % | 50.00 % ± 0.00 % | 0.002 |
| M1_IF_50pct | train | 5 | 54.09 % ± 0.46 % | 82.76 % ± 3.21 % | 8.55 % ± 0.34 % | 15.50 % ± 0.58 % | 63.00 % ± 1.17 % | 62.33 % ± 0.73 % | 0.158 |
| M1_IF_50pct | valid | 5 | 54.19 % ± 1.39 % | 81.78 % ± 5.06 % | 8.82 % ± 2.07 % | 15.87 % ± 3.36 % | 62.99 % ± 2.68 % | 62.21 % ± 1.32 % | 0.158 |
| M1_IF_5pct | train | 5 | 57.83 % ± 0.45 % | 80.71 % ± 1.02 % | 18.86 % ± 0.92 % | 30.57 % ± 1.27 % | 67.69 % ± 0.97 % | 67.00 % ± 0.58 % | 0.160 |
| M1_IF_5pct | valid | 5 | 57.71 % ± 1.57 % | 78.89 % ± 2.65 % | 19.14 % ± 2.78 % | 30.74 % ± 3.63 % | 67.02 % ± 2.13 % | 66.43 % ± 0.92 % | 0.160 |
| M2_Arbre | train | 5 | 69.93 % ± 0.49 % | 70.52 % ± 2.03 % | 67.19 % ± 4.16 % | 68.71 % ± 1.49 % | 74.54 % ± 0.87 % | 75.69 % ± 0.62 % | 0.037 |
| M2_Arbre | valid | 5 | 69.22 % ± 2.74 % | 69.94 % ± 4.34 % | 66.01 % ± 6.20 % | 67.74 % ± 3.71 % | 71.61 % ± 3.01 % | 73.73 % ± 2.83 % | 0.037 |
| M3_Foret | train | 5 | 72.84 % ± 0.25 % | 74.80 % ± 0.45 % | 67.61 % ± 1.32 % | 71.02 % ± 0.69 % | 83.82 % ± 0.55 % | 82.65 % ± 0.46 % | 0.604 |
| M3_Foret | valid | 5 | 69.83 % ± 2.02 % | 71.42 % ± 4.23 % | 64.79 % ± 3.43 % | 67.84 % ± 2.43 % | 76.87 % ± 3.07 % | 76.06 % ± 2.44 % | 0.604 |
| M4_GB_historique | train | 5 | 69.83 % ± 0.45 % | 71.47 % ± 0.72 % | 64.47 % ± 1.27 % | 67.78 % ± 0.82 % | 77.70 % ± 0.66 % | 76.87 % ± 0.46 % | 0.419 |
| M4_GB_historique | valid | 5 | 68.20 % ± 1.83 % | 70.07 % ± 4.35 % | 62.37 % ± 5.13 % | 65.79 % ± 2.57 % | 74.36 % ± 2.73 % | 74.37 % ± 2.22 % | 0.419 |
| M4_GB_reg_top10 | train | 5 | 70.72 % ± 0.63 % | 72.07 % ± 0.84 % | 66.15 % ± 1.16 % | 68.98 % ± 0.98 % | 79.20 % ± 0.93 % | 77.93 % ± 0.69 % | 1.045 |
| M4_GB_reg_top10 | valid | 5 | 70.09 % ± 1.79 % | 71.47 % ± 4.28 % | 65.54 % ± 3.33 % | 68.27 % ± 2.34 % | 77.16 % ± 3.11 % | 75.93 % ± 2.31 % | 1.045 |
| M4_GB_top10 | train | 5 | 74.15 % ± 0.88 % | 76.56 % ± 1.14 % | 68.45 % ± 1.60 % | 72.27 % ± 1.27 % | 84.23 % ± 1.09 % | 82.87 % ± 1.03 % | 1.463 |
| M4_GB_top10 | valid | 5 | 69.42 % ± 1.59 % | 71.44 % ± 3.85 % | 63.25 % ± 3.69 % | 67.00 % ± 2.53 % | 77.37 % ± 3.12 % | 75.62 % ± 2.38 % | 1.463 |
| M4_GB_top5 | train | 5 | 72.64 % ± 0.41 % | 74.73 % ± 0.42 % | 67.12 % ± 1.48 % | 70.71 % ± 0.94 % | 82.09 % ± 0.79 % | 80.22 % ± 0.49 % | 0.818 |
| M4_GB_top5 | valid | 5 | 69.89 % ± 2.31 % | 71.81 % ± 5.52 % | 64.34 % ± 2.60 % | 67.75 % ± 2.62 % | 77.51 % ± 3.29 % | 75.71 % ± 2.28 % | 0.818 |
| M4_GB_toutes | train | 5 | 76.24 % ± 0.27 % | 78.74 % ± 0.58 % | 70.89 % ± 0.96 % | 74.61 % ± 0.61 % | 86.13 % ± 0.69 % | 85.11 % ± 0.55 % | 2.565 |
| M4_GB_toutes | valid | 5 | 69.73 % ± 1.73 % | 71.83 % ± 4.33 % | 63.55 % ± 3.61 % | 67.33 % ± 2.54 % | 76.49 % ± 2.79 % | 75.07 % ± 2.40 % | 2.565 |
| M5_Logistique | train | 5 | 69.75 % ± 0.38 % | 72.37 % ± 0.50 % | 62.37 % ± 1.13 % | 67.00 % ± 0.82 % | 77.38 % ± 0.90 % | 76.28 % ± 0.61 % | 0.039 |
| M5_Logistique | valid | 5 | 69.28 % ± 2.03 % | 71.96 % ± 4.23 % | 61.81 % ± 4.00 % | 66.38 % ± 2.71 % | 76.28 % ± 3.20 % | 75.13 % ± 2.74 % | 0.039 |

Scores individuels et temps : [cv_folds.csv](evidence/S4/experiments/ml/supervised_boosting/results/cv_folds.csv). Agrégats recalculés : [CSV](tables/cv_recomputed.csv). Les modèles sélectionnés utilisent ensuite D2, puis D3; D4 n’intervient pas dans la sélection.


<div class="chapter-break"></div>

## Paramètres et réentraînement enregistrés

Ces paramètres sont ceux des recettes retenues/comparées, pas une recherche exécutée pendant le Lot8C. Les CSV de recherche S1/S2/S3 conservent les essais non retenus. Les paramètres S5/S6 sont confirmés par les sources archivées `study.py`; leurs JSON de comparaison conservent les tailles/temps/seuils.

### S1 — quatre

```json
{"contamination": 0.15, "max_samples": 128, "n_estimators": 100, "n_jobs": 1, "random_state": 42}
```

Source : [summary.json](evidence/S1/experiments/ml/reports/results/summary.json); code dans l’[index](EVIDENCE_INDEX.md).

### S1 — cyclique

```json
{"contamination": 0.15, "max_samples": "auto", "n_estimators": 200, "n_jobs": 1, "random_state": 42}
```

Source : [summary.json](evidence/S1/experiments/ml/reports/results/summary.json); code dans l’[index](EVIDENCE_INDEX.md).

### S2 — M6

```json
{"contamination": 0.15, "max_samples": 128, "n_estimators": 100, "n_jobs": 1, "random_state": 42}
```

Source : [frozen.json](evidence/S2/experiments/ml/performance/results/frozen.json); code dans l’[index](EVIDENCE_INDEX.md).

### S3 — features_top8_0

```json
{"contamination": "auto", "max_samples": 256, "n_estimators": 50, "random_state": 42}
```

Source : [frozen.json](evidence/S3/experiments/ml/public_dataset/reports/results/full/frozen.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M0_Dummy

```json
{"constant": null, "random_state": null, "strategy": "prior"}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M1_IF_5pct

```json
{"bootstrap": false, "contamination": 0.05, "max_features": 1.0, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M1_IF_50pct

```json
{"bootstrap": false, "contamination": 0.05, "max_features": 1.0, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M2_Arbre

```json
{"ccp_alpha": 0.0, "class_weight": null, "criterion": "gini", "max_depth": 4, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 20, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "monotonic_cst": null, "random_state": 42, "splitter": "best"}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M3_Foret

```json
{"bootstrap": true, "ccp_alpha": 0.0, "class_weight": null, "criterion": "gini", "max_depth": 7, "max_features": "sqrt", "max_leaf_nodes": null, "max_samples": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 12, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "monotonic_cst": null, "n_estimators": 60, "n_jobs": 1, "oob_score": false, "random_state": 42, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M4_GB_historique

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M4_GB_top5

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M4_GB_top10

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M4_GB_toutes

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M4_GB_reg_top10

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.05, "loss": "log_loss", "max_depth": 2, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 20, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S4 — M5_Logistique

```json
{"logistic": {"C": 1.0, "class_weight": null, "dual": false, "fit_intercept": true, "intercept_scaling": 1, "l1_ratio": 0.0, "max_iter": 600, "n_jobs": 1, "penalty": "deprecated", "random_state": 42, "solver": "lbfgs", "tol": 0.0001, "verbose": 0, "warm_start": false}, "scaler": "StandardScaler"}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

### S5 — IF_5pct / IF_50pct

```json
{"contamination": 0.05, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42}
```

Source : [comparison.json](evidence/S5/experiments/ml/corrected_dataset/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

### S5 — GB_top10

```json
{"learning_rate": 0.1, "max_depth": 3, "min_samples_leaf": 10, "n_estimators": 100, "random_state": 42}
```

Source : [comparison.json](evidence/S5/experiments/ml/corrected_dataset/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

### S6 — IF

```json
{"contamination": 0.05, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42}
```

Source : [comparison.json](evidence/S6/experiments/ml/behavioral_features/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

### S6 — GB

```json
{"learning_rate": 0.1, "max_depth": 3, "min_samples_leaf": 10, "n_estimators": 100, "random_state": 42, "sample_weight_positive": "N0/N1"}
```

Source : [comparison.json](evidence/S6/experiments/ml/behavioral_features/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

### S6 — XGB neutre / pondéré

```json
{"device": "cpu", "learning_rate": 0.05, "max_depth": 3, "n_estimators": 100, "n_jobs": 2, "random_state": 42, "scale_pos_weight": "1 ou N0/N1", "tree_method": "hist"}
```

Source : [comparison.json](evidence/S6/experiments/ml/behavioral_features/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

### Comparaisons V1/V2

Chaque ligne concerne le panel indiqué; les seuils V2 viennent de D5b. S3 utilise une vue pondérée et le budget nominal .05. D3 sert ici de contrôle gelé, pas de nouvelle calibration. Les noms V1/V2 ne désignent pas un même estimateur entre études.

| Étude | Panel | Version/recette | Rappel | Précision | F1 | FPR | CM |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S3 | D3 | V1 | 4.36 % | 9.13 % | 5.90 % | 4.35 % | 3750149, 170753, 376188, 17160 |
| S3 | D5c | V1 | 4.33 % | 12.27 % | 6.40 % | 4.35 % | 917760, 41728, 129143, 5838 |
| S3 | D3 | V2_nouveau | 3.73 % | 8.56 % | 5.20 % | 4.00 % | 3763972, 156930, 378666, 14682 |
| S3 | D5c | V2_nouveau | 3.31 % | 9.78 % | 4.94 % | 4.30 % | 918272, 41216, 130515, 4466 |
| S3 | D3 | V2_mixte | 5.09 % | 9.36 % | 6.60 % | 4.95 % | 3726852, 194050, 373307, 20041 |
| S3 | D5c | V2_mixte | 4.75 % | 10.70 % | 6.58 % | 5.58 % | 905984, 53504, 128569, 6412 |
| S4 | D3 | V1 | 32.62 % | 87.60 % | 47.53 % | 4.48 % | 640, 30, 438, 212 |
| S4 | D3 | V2 | 26.77 % | 80.18 % | 40.14 % | 6.42 % | 627, 43, 476, 174 |
| S4 | D5c | V1 | 37.23 % | 86.74 % | 52.10 % | 5.52 % | 633, 37, 408, 242 |
| S4 | D5c | V2 | 34.92 % | 83.15 % | 49.19 % | 6.87 % | 624, 46, 423, 227 |
| S5 | D3 | apres_IF_5pct_V1 | 19.09 % | 17.67 % | 18.35 % | 5.12 % | 11667, 629, 572, 135 |
| S5 | D5c | apres_IF_5pct_V1 | 20.65 % | 4.97 % | 8.01 % | 6.07 % | 15087, 975, 196, 51 |
| S5 | D3 | apres_IF_5pct_V2 | 19.52 % | 17.02 % | 18.18 % | 5.47 % | 11623, 673, 569, 138 |
| S5 | D5c | apres_IF_5pct_V2 | 21.86 % | 5.30 % | 8.54 % | 6.00 % | 15098, 964, 193, 54 |
| S5 | D3 | apres_IF_50pct_V1 | 12.73 % | 13.06 % | 12.89 % | 4.87 % | 11697, 599, 617, 90 |
| S5 | D5c | apres_IF_50pct_V1 | 17.00 % | 4.38 % | 6.96 % | 5.72 % | 15144, 918, 205, 42 |
| S5 | D3 | apres_IF_50pct_V2 | 16.97 % | 13.97 % | 15.33 % | 6.01 % | 11557, 739, 587, 120 |
| S5 | D5c | apres_IF_50pct_V2 | 17.41 % | 3.90 % | 6.37 % | 6.60 % | 15002, 1060, 204, 43 |
| S5 | D3 | apres_GB_top10_V1 | 22.77 % | 24.58 % | 23.64 % | 4.02 % | 11802, 494, 546, 161 |
| S5 | D5c | apres_GB_top10_V1 | 25.10 % | 7.56 % | 11.62 % | 4.72 % | 15304, 758, 185, 62 |
| S5 | D3 | apres_GB_top10_V2 | 27.02 % | 22.96 % | 24.82 % | 5.21 % | 11655, 641, 516, 191 |
| S5 | D5c | apres_GB_top10_V2 | 23.08 % | 6.46 % | 10.09 % | 5.14 % | 15236, 826, 190, 57 |
| S6 | D3 | XGB_neutre_C_V1 | 38.76 % | 31.57 % | 34.79 % | 4.83 % | 11702, 594, 433, 274 |
| S6 | D3 | XGB_neutre_C_V2 | 39.18 % | 34.11 % | 36.47 % | 4.35 % | 11761, 535, 430, 277 |
| S6 | D5c | XGB_neutre_C_V1 | 25.51 % | 7.46 % | 11.55 % | 4.86 % | 15281, 781, 184, 63 |
| S6 | D5c | XGB_neutre_C_V2 | 21.05 % | 5.98 % | 9.31 % | 5.09 % | 15244, 818, 195, 52 |
| S6 | D3 | IF_C_V1 | 35.36 % | 29.07 % | 31.91 % | 4.96 % | 11686, 610, 457, 250 |
| S6 | D3 | IF_C_V2 | 35.64 % | 30.18 % | 32.68 % | 4.74 % | 11713, 583, 455, 252 |
| S6 | D5c | IF_C_V1 | 21.05 % | 5.67 % | 8.93 % | 5.39 % | 15197, 865, 195, 52 |
| S6 | D5c | IF_C_V2 | 19.03 % | 5.54 % | 8.58 % | 4.99 % | 15260, 802, 200, 47 |

Sources : [S3](evidence/S3/experiments/ml/public_dataset/reports/results/full/retraining.json), [S4](evidence/S4/experiments/ml/supervised_boosting/results/retraining.json), [S5](evidence/S5/experiments/ml/corrected_dataset/results/comparison.json), [S6](evidence/S6/experiments/ml/behavioral_features/results/retraining.json).

Pour S1/S2, voir les objets drift/retrain de leurs résumés et les métriques complémentaires indexées. Aucun candidat de ce tableau n’a été transféré ou activé par ce dossier. Les décisions originales RBA peuvent être consultées dans chaque objet V2; une amélioration ponctuelle ne résout pas le très faible rappel ni le problème des labels.


<div class="chapter-break"></div>

## Références scientifiques et techniques

Consultation documentaire : 12 décembre 2026. Aucun dataset téléchargé. Les liens externes servent à vérifier les concepts et la provenance; les chiffres expérimentaux proviennent des fichiers locaux indexés, et non de ces publications. Titres et identifiants conservés pour retrouver une référence si un site change.

| ID | Référence vérifiable | Usage dans ce dossier |
| --- | --- | --- |
| R1 | F. T. Liu, K. M. Ting et Z.-H. Zhou, *Isolation Forest*, ICDM, 2008. [DOI 10.1109/ICDM.2008.17](https://doi.org/10.1109/ICDM.2008.17); [notice DBLP](https://dblp.dagstuhl.de/rec/conf/icdm/LiuTZ08.html) | Origine de l’isolation aléatoire, longueur de chemin |
| R2 | L. Breiman, *Random Forests*, Machine Learning 45, 2001. [DOI 10.1023/A:1010933404324](https://link.springer.com/article/10.1023/A:1010933404324) | Agrégation d’arbres aléatoires |
| R3 | J. H. Friedman, *Greedy Function Approximation: A Gradient Boosting Machine*, Annals of Statistics, 2001. [DOI 10.1214/aos/1013203451](https://doi.org/10.1214/aos/1013203451) | Boosting par optimisation successive |
| R4 | T. Chen et C. Guestrin, *XGBoost: A Scalable Tree Boosting System*, 2016. [Article arXiv 1603.02754](https://arxiv.org/abs/1603.02754), [DOI 10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785) | Boosting régularisé et implémentation efficace |
| R5 | Scikit-learn 1.8, [Decision Trees](https://scikit-learn.org/1.8/modules/tree.html) | Gini, décisions, importance et risques de surapprentissage |
| R6 | Scikit-learn 1.8, [IsolationForest](https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.IsolationForest.html) | Convention score_samples / decision_function / offset |
| R7 | Scikit-learn 1.8, [average_precision_score](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.average_precision_score.html) | AP et différence avec intégration trapézoïdale PR |
| R8 | S. Wiefling, P. R. Jørgensen, S. Thunem et L. Lo Iacono, *Login Data Set for Risk-Based Authentication*, version 1.0.0, Zenodo, 30 juin 2022. [Notice officielle](https://zenodo.org/records/6782156), DOI [10.5281/zenodo.6782156](https://doi.org/10.5281/zenodo.6782156) | Provenance des données RBA resynthétisées; le volume annoncé dans la notice n’est pas substitué au comptage observé |
| R9 | Équipe DAS, [rba-dataset](https://github.com/das-group/rba-dataset); [licence CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Publication associée DOI [10.1145/3546069](https://doi.org/10.1145/3546069) | Documentation des colonnes et conditions d’utilisation/attribution des données publiques |
| R10 | Microsoft, [Identify advanced threats with UEBA](https://learn.microsoft.com/en-us/azure/sentinel/identify-threats-with-entity-behavior-analytics) | Illustration technique du concept UEBA : comportements d’utilisateurs et d’entités; aucune intégration de ce produit dans PHS-DIA |

Les explications mathématiques de ce dossier sont une synthèse pédagogique. Aucune comparaison de performance de PHS-DIA n’est attribuée aux auteurs de ces références. Les résultats des six études restent liés à leurs jeux, labels, seuils et versions propres.
