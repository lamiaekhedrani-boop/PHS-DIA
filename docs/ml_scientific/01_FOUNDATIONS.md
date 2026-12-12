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
