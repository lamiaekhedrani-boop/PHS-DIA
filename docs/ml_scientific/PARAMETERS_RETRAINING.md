# Paramètres et réentraînement enregistrés

Ces paramètres sont ceux des recettes retenues/comparées, pas une recherche exécutée pendant le Lot8C. Les CSV de recherche S1/S2/S3 conservent les essais non retenus. Les paramètres S5/S6 sont confirmés par les sources archivées `study.py`; leurs JSON de comparaison conservent les tailles/temps/seuils.

## S1 — quatre

```json
{"contamination": 0.15, "max_samples": 128, "n_estimators": 100, "n_jobs": 1, "random_state": 42}
```

Source : [summary.json](evidence/S1/experiments/ml/reports/results/summary.json); code dans l’[index](EVIDENCE_INDEX.md).

## S1 — cyclique

```json
{"contamination": 0.15, "max_samples": "auto", "n_estimators": 200, "n_jobs": 1, "random_state": 42}
```

Source : [summary.json](evidence/S1/experiments/ml/reports/results/summary.json); code dans l’[index](EVIDENCE_INDEX.md).

## S2 — M6

```json
{"contamination": 0.15, "max_samples": 128, "n_estimators": 100, "n_jobs": 1, "random_state": 42}
```

Source : [frozen.json](evidence/S2/experiments/ml/performance/results/frozen.json); code dans l’[index](EVIDENCE_INDEX.md).

## S3 — features_top8_0

```json
{"contamination": "auto", "max_samples": 256, "n_estimators": 50, "random_state": 42}
```

Source : [frozen.json](evidence/S3/experiments/ml/public_dataset/reports/results/full/frozen.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M0_Dummy

```json
{"constant": null, "random_state": null, "strategy": "prior"}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M1_IF_5pct

```json
{"bootstrap": false, "contamination": 0.05, "max_features": 1.0, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M1_IF_50pct

```json
{"bootstrap": false, "contamination": 0.05, "max_features": 1.0, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M2_Arbre

```json
{"ccp_alpha": 0.0, "class_weight": null, "criterion": "gini", "max_depth": 4, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 20, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "monotonic_cst": null, "random_state": 42, "splitter": "best"}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M3_Foret

```json
{"bootstrap": true, "ccp_alpha": 0.0, "class_weight": null, "criterion": "gini", "max_depth": 7, "max_features": "sqrt", "max_leaf_nodes": null, "max_samples": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 12, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "monotonic_cst": null, "n_estimators": 60, "n_jobs": 1, "oob_score": false, "random_state": 42, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M4_GB_historique

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M4_GB_top5

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M4_GB_top10

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M4_GB_toutes

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.1, "loss": "log_loss", "max_depth": 3, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 10, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M4_GB_reg_top10

```json
{"ccp_alpha": 0.0, "criterion": "friedman_mse", "init": null, "learning_rate": 0.05, "loss": "log_loss", "max_depth": 2, "max_features": null, "max_leaf_nodes": null, "min_impurity_decrease": 0.0, "min_samples_leaf": 20, "min_samples_split": 2, "min_weight_fraction_leaf": 0.0, "n_estimators": 100, "n_iter_no_change": null, "random_state": 42, "subsample": 1.0, "tol": 0.0001, "validation_fraction": 0.1, "verbose": 0, "warm_start": false}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S4 — M5_Logistique

```json
{"logistic": {"C": 1.0, "class_weight": null, "dual": false, "fit_intercept": true, "intercept_scaling": 1, "l1_ratio": 0.0, "max_iter": 600, "n_jobs": 1, "penalty": "deprecated", "random_state": 42, "solver": "lbfgs", "tol": 0.0001, "verbose": 0, "warm_start": false}, "scaler": "StandardScaler"}
```

Source : [candidates.json](evidence/S4/experiments/ml/supervised_boosting/results/candidates.json); code dans l’[index](EVIDENCE_INDEX.md).

## S5 — IF_5pct / IF_50pct

```json
{"contamination": 0.05, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42}
```

Source : [comparison.json](evidence/S5/experiments/ml/corrected_dataset/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

## S5 — GB_top10

```json
{"learning_rate": 0.1, "max_depth": 3, "min_samples_leaf": 10, "n_estimators": 100, "random_state": 42}
```

Source : [comparison.json](evidence/S5/experiments/ml/corrected_dataset/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

## S6 — IF

```json
{"contamination": 0.05, "max_samples": 256, "n_estimators": 60, "n_jobs": 1, "random_state": 42}
```

Source : [comparison.json](evidence/S6/experiments/ml/behavioral_features/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

## S6 — GB

```json
{"learning_rate": 0.1, "max_depth": 3, "min_samples_leaf": 10, "n_estimators": 100, "random_state": 42, "sample_weight_positive": "N0/N1"}
```

Source : [comparison.json](evidence/S6/experiments/ml/behavioral_features/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

## S6 — XGB neutre / pondéré

```json
{"device": "cpu", "learning_rate": 0.05, "max_depth": 3, "n_estimators": 100, "n_jobs": 2, "random_state": 42, "scale_pos_weight": "1 ou N0/N1", "tree_method": "hist"}
```

Source : [comparison.json](evidence/S6/experiments/ml/behavioral_features/results/comparison.json); code dans l’[index](EVIDENCE_INDEX.md).

## Comparaisons V1/V2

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
