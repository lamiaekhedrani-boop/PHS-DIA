# Synthèse des six études

**Aucun classement global : les populations, prévalences, labels et seuils diffèrent.** Le tableau décrit le parcours, pas une compétition à données identiques.

| Étude | Référence | Population | Recette | Rappel | FPR | Protocole | Décision/limite |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 5f9e1b7 | Séquences synthétiques, benchmark | M2 | 43,00 % | 14,35 % | 20 configurations, F1 validation | Référence applicative conservée; V2 rejetée |
| S2 | 9b61c56 | Trois cohortes finales; moyenne non pondérée | M6 | 22,35 % | 3,42 % | Seuil FPR validation5 %, 15 UEBA | Gain limité; V2 rejetée |
| S3 | 29c627c | RBA D4 exhaustif; Attack IP | features_top8_0 | 3,88 % | 3,43 % | 28 IF, D2 calibration, D3 sélection | Aucun gain suffisant; ATO distinct et insuffisant |
| S4 | 1efe6a4 | Synthétique D4a équilibré | M4_GB_top10 | 33,38 % | 5,07 % | 11 configurations, cinq folds groupés; budget79 fits | Supervision non qualifiée en réel; V2 rejetée |
| S5 | non committé, base1efe6a4 | Synthétique D4b apparié après | GB_top10 | 27,83 % | 4,63 % | Deux bras, trois recettes, V1/V2; 12 fits | Corrections méthodologiques; pas de promotion |
| S6 | non committé, base1efe6a4 | Nouveau D4b complet, 5,96 % | XGB_neutre_C | 30,35 % | 5,30 % | 13 recettes; 15 fits +1 arbre | Pas de remplacement applicatif; régression V2 |


[Tables détaillées](RESULTS_TABLES.md) · [provenance et SHA](EVIDENCE_INDEX.md) · [fiches des données](DATASETS.md).
