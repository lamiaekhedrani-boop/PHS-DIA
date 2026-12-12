# Validation de la documentation scientifique ML — Lot8C

## Périmètre et provenance

Branche `feat/application-finalization`, référence documentaire de départ `fd70300`, Lot8B accepté en production documentaire par l’utilisatrice. Les sept propositions de conception restent en attente de validation explicite. Aucune fonctionnalité, pile, donnée ou modèle n’est modifié dans le Lot8C. Aucun entraînement, notebook, scan applicatif, téléchargement de dataset ou test de charge n’est exécuté.

Les sept branches demandées ont été consultées avec Git sans checkout. Références : application initiale2c5f9e6, S1 5f9e1b7, S2 9b61c56, S3 29c627c, S4 1efe6a4. Les branches corrected/behavioral pointent toujours1efe6a4; leurs études se trouvent dans des fichiers **non committés** du worktree expérimental. Les résultats ne sont donc pas attribués à un commit inexistant. Un instantané documentaire de chaque fichier léger possède sa provenance et son SHA-256.

## Livrables

- [Document scientifique autonome](ml_scientific/ML_SCIENTIFIC_STUDY.md) et [PDF professionnel](ml_scientific/ML_SCIENTIFIC_STUDY.pdf), assemblés depuis des sources Markdown éditables.
- Six chapitres distincts avec hypothèses, datasets, features, configurations, protocoles, résultats, erreurs, réentraînement, ressources et décisions; baseline applicative séparée.
- [Fiches des datasets](ml_scientific/DATASETS.md), [dictionnaire des features](ml_scientific/FEATURE_DICTIONARY.md), [guide applicatif](ml_scientific/INTEGRATED_ML_GUIDE.md), [synthèse stage/soutenance](ml_scientific/SYNTHESIS.md).
- [Tableau des études](ml_scientific/EXPERIMENTS_SUMMARY.md), [résultats/matrices](ml_scientific/RESULTS_TABLES.md), [cinq folds](ml_scientific/CROSS_VALIDATION.md), [paramètres et V1/V2](ml_scientific/PARAMETERS_RETRAINING.md).
- Quatre nouvelles figures SVG/PNG, calculées exclusivement à partir de résultats sauvegardés. Figures, courbes, arbres et notebooks d’origine conservés dans les preuves légères.
- [Références vérifiables](ml_scientific/REFERENCES.md), [index des preuves](ml_scientific/EVIDENCE_INDEX.md), [manifeste SHA](ml_scientific/evidence_manifest.json), outils documentaires sous `tools/ml_docs/`.

## Contrôles réellement exécutés

| Contrôle | Résultat / portée |
| --- | --- |
| Fichiers de preuves | 222 instantanés comparés octet par octet à Git ou aux fichiers non committés, empreinte et taille vérifiées |
| Préservation du worktree expérimental | 35 fichiers non suivis : liste et SHA-256 inchangés depuis le relevé initial; aucune écriture dans ce worktree |
| Matrices/métriques | 1 532 enregistrements contrôlés, zéro divergence; des répétitions existent entre sources, ce ne sont pas 1 532 entraînements |
| Tolérance numérique | 10⁻⁸ hors RBA; max(10⁻⁸,2/dénominateur) pour les comptes pondérés arrondis RBA; absence de classe ou d’alertes conservée explicitement |
| Dénominateurs absents | 218 cas signalés par le contrôleur; aucune valeur manquante inventée |
| Balanced accuracy / plages | Recalcul supplémentaire lorsque les deux classes sont présentes; AP/AUC et autres taux vérifiés dans [0,1] |
| Validation croisée | 304 cellules d’agrégats concordent avec le CSV original; cinq folds par modèle/partition; écart-type échantillonnal ddof=1 |
| Datasets | 41 panels documentés, sommes/classes/prévalences cohérentes lorsque les comptes sont enregistrés; warm-up/échantillons/flux distingués |
| Notebooks | 26 fichiers archivés inspectés comme JSON; aucune sortie erreur stockée. Compteurs de cellules conservés dans l’inventaire; aucun notebook réexécuté |
| Contrats | Quatre features et CSV vérifiés contre pipeline/service/detection/routeur réels; contrat25/43 expérimental distinct; convention score applicative explicitée |
| Liens éditoriaux | Contrôlés localement après production de tous les fichiers; rapport machine conserve le nombre et les éventuelles erreurs |
| Secrets | Comparaison locale avec cinq valeurs secrètes du `.env` permanent sans affichage; recherche de JWT complets et clés privées, zéro correspondance dans les fichiers contrôlés |
| PDF | Génération Chromium locale, HTTP bloqué; toutes les images chargées, un titre principal, aucun débordement HTML global; extraction de texte PDF (51 pages avant la correction typographique finale, zéro caractère de remplacement) et inspection visuelle des pages de graphiques, dictionnaire et validation croisée. Deux formules de cardinalité mal interprétées comme séparateurs Markdown ont été corrigées avant le rendu final |
| Git | Diffs et index contrôlés avant commit; seuls documents/preuves légères/outils de documentation ajoutés; aucun push/merge |

Preuves de contrôle : [documentation_checks.json](ml_scientific/tables/documentation_checks.json), [metric_checks.json](ml_scientific/tables/metric_checks.json), [cv_recomputed.csv](ml_scientific/tables/cv_recomputed.csv), [pdf_render_checks.json](ml_scientific/tables/pdf_render_checks.json), [source_inventory.json](ml_scientific/tables/source_inventory.json).

## Erreurs rencontrées et corrections documentaires

Le premier lancement de Chromium a échoué à cause de la sandbox système (Operation not permitted); le rendu local a ensuite été lancé avec l’autorisation d’exécution requise, en gardant les requêtes HTTP bloquées. Des chemins de configuration historiques et la structure de certains JSON ont été corrigés dans les scripts documentaires après inspection des sources. Les premiers contrôles de liens ont signalé le rapport de validation encore absent; les contrôles ont été rejoués après sa création. Ces erreurs ne sont ni masquées ni attribuées à un échec des modèles; aucune preuve source n’a été réécrite.

## Preuves manquantes et reproductibilité limitée

- Les données/artefacts RBA ont été supprimés historiquement. La provenance, licence CC BY4.0, empreinte de l’archive, résultats et graphiques sont conservés. Aucune reproduction complète RBA n’est revendiquée sans ces fichiers.
- Les données et modèles synthétiques ignorés encore présents restent dans le worktree voisin, sans transfert. L’inventaire en vérifie seulement l’existence et la taille, pas un recalcul exhaustif des features ou une nouvelle inférence.
- Les matrices permettent de recalculer les taux au seuil; elles ne permettent pas de reconstruire AP, ROC-AUC ou les courbes sans les scores. Ces valeurs restent des résultats enregistrés avec provenance.
- Les notebooks et anciens tests ne sont pas réexécutés : cela contredirait la contrainte de ne lancer aucune expérience. Leurs compteurs/sorties sont des preuves historiques, pas une nouvelle réussite attestée.
- Les liens des rapports archivés sont conservés à l’identique; certains visent des données supprimées, artefacts ignorés ou anciens chemins. Le contrôle éditorial porte sur les nouveaux documents, pas sur une réécriture de ces archives.
- Les références externes ont été consultées pour les fondements et métadonnées officielles. Aucun téléchargement de données, envoi de code privé ou service de rendu distant n’a été utilisé. La disponibilité future de ces liens ne peut être garantie.
- Les figures ne fournissent pas de comparaison globale valide entre études : protocoles, populations et prévalences diffèrent. Aucun seuil n’a été choisi à partir d’un nouveau test.

## Décisions restant à l’utilisatrice

Validation documentaire du Lot8C, puis autorisation du Lot8D. Aucune activation ML ni modification de feature/règle n’est proposée comme action automatique. Les sept propositions du Lot8B restent en attente. Les limites de labels, représentativité, performances faibles et déploiement strictement local demeurent explicites.

## Reproduction

Voir les [commandes documentaires](ml_scientific/README.md). Elles agrègent les résultats, reconstruisent les figures/PDF localement et contrôlent les fichiers sans exécuter les modules de recherche. Les dépendances du rendu sont séparées des dépendances ML applicatives. Les opérations de recette, Docker, migration et entraînement sont exclues de cette procédure.

## Point de finalisation après alerte de crédits

Les contrôles numériques réussis ne sont pas répétés. Le contrôle de sources figées S4 a également confirmé les six SHA-256 de code attendus. Les trois pages PDF inspectées montrent des graphiques et tableaux lisibles; deux formules de cardinalité du dictionnaire ont nécessité une correction typographique, sans changement de résultat. Le PDF est régénéré depuis ces sources. Les contrôles restants sont limités au rendu, aux fichiers retenus et à Git.

Les six études, annexes et sources sont livrées. Les limites décrites ci-dessus restent : reproduction complète RBA impossible avec les données locales supprimées, AP/AUC conservées sans nouvelle inférence et S5/S6 issues de fichiers initialement non committés. Aucun Lot8D n’a été commencé.

Contrôle Git final : les SVG/CSV dérivés ont été normalisés en fins de ligne LF, sans changement des nombres. Les éventuels espaces/fins de ligne des archives scientifiques restent intacts pour conserver les SHA-256; ils sont exclus du contrôle éditorial de whitespace. Aucun contrôle numérique déjà réussi n’a été répété après l’alerte de crédits. PDF final : 51 pages A4, 501 125 octets au rendu contrôlé; les deux formules corrigées sont présentes dans le texte extrait.
