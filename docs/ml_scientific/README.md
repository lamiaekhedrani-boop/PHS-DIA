# Dossier scientifique Machine Learning — Lot8C

[Document autonome éditable](ML_SCIENTIFIC_STUDY.md) · [PDF](ML_SCIENTIFIC_STUDY.pdf) · [Synthèse stage/soutenance](SYNTHESIS.md)

Ce dossier consolide six études, leurs résultats négatifs et leurs limites à partir de preuves existantes. Aucun entraînement, expérimentation, téléchargement de dataset, déploiement ou activation n’est effectué. L’application permanente validée reste sans modèle actif. Les propositions de conception du Lot8B ne sont pas approuvées par cette documentation.

| Lecture | Contenu |
| --- | --- |
| [Fondements](01_FOUNDATIONS.md) | Problématique, théorie, formules, métriques et protocole |
| [Six études](02_EXPERIMENTS.md) | Données, hypothèses, réglages, résultats, erreurs et transitions |
| [Discussion](03_DISCUSSION.md) | Choix applicatif, validité et perspectives |
| [Synthèse des expériences](EXPERIMENTS_SUMMARY.md) | Parcours sans classement trompeur entre datasets |
| [Fiches des datasets](DATASETS.md) | Manifestes, volumes, prévalences, scénarios, distributions et seeds |
| [Dictionnaire des features](FEATURE_DICTIONARY.md) | Formules, fenêtres, causalité, variantes, exemples et limites |
| [Tableaux détaillés](RESULTS_TABLES.md) | Résultats sélectionnés et matrices de confusion |
| [Validation croisée](CROSS_VALIDATION.md) | Moyennes/écarts-types recalculés et cinq scores d’origine |
| [Paramètres/réentraînement](PARAMETERS_RETRAINING.md) | Configurations et comparaisons V1/V2 sur panels communs |
| [ML intégré](INTEGRATED_ML_GUIDE.md) | Contrat applicatif réel, reconstruction, scores et approbation |
| [Références](REFERENCES.md) | Publications et sources officielles vérifiables |
| [Index des preuves](EVIDENCE_INDEX.md) | Fichiers d’origine, références Git et statut non committé |
| [Validation de livraison](../ML_DOCUMENTATION_VALIDATION.md) | Contrôles exécutés, erreurs corrigées et preuves manquantes |

## Conservation et reproductibilité

`evidence/` contient des copies exactes de sources/rapports/notebooks/résultats légers, avec [manifeste SHA-256](evidence_manifest.json). S5 et S6 provenaient de fichiers non committés dans le worktree voisin; les branches correspondantes pointent encore sur la base1efe6a4. Les snapshots rendent leur provenance explicite sans toucher aux originaux. Les bruts, datasets et modèles ignorés ne sont pas transférés. RBA volumineux supprimé historiquement n’est pas restauré.

`tables/` contient les résultats vérifiés, métadonnées et contrôles. `figures/` contient quatre graphiques descriptifs SVG/PNG fondés sur des résultats déjà enregistrés. Les courbes et images originales restent sous evidence. AP/AUC ne sont pas recalculées à partir des matrices. Les liens périmés des rapports historiques ne sont pas corrigés silencieusement : leur contenu est conservé à l’identique.

## Reproduction documentaire locale

Utiliser Python3 avec les deux paquets de [requirements](../../tools/ml_docs/requirements.txt) et les dépendances Playwright déjà installées dans frontend. Les commandes ci-dessous **ne réentraînent aucun modèle**; elles lisent les copies légères. Le navigateur imprime seulement des fichiers locaux et bloque HTTP. La création d’un nouvel environnement ou l’installation d’un paquet n’est pas nécessaire si ces outils existent déjà.

```bash
python3 tools/ml_docs/aggregate.py
python3 tools/ml_docs/tables.py
python3 tools/ml_docs/datasets.py
python3 tools/ml_docs/details.py
python3 tools/ml_docs/inventory.py
python3 tools/ml_docs/validate.py
```

Pour les figures et le PDF, utiliser le Python de l’environnement documentaire (`/tmp/phs-docs-venv/bin/python` pendant cette livraison) :

```bash
/tmp/phs-docs-venv/bin/python tools/ml_docs/plots.py
python3 tools/ml_docs/compile.py
/tmp/phs-docs-venv/bin/python tools/ml_docs/render.py
node tools/ml_docs/print.mjs
pdftotext -layout docs/ml_scientific/ML_SCIENTIFIC_STUDY.pdf /tmp/phs-ml-pdf.txt
pdfinfo docs/ml_scientific/ML_SCIENTIFIC_STUDY.pdf
python3 tools/ml_docs/validate.py
git diff --check
```

Le contrôle différentiel de préservation exploite le manifeste initial temporaire lorsqu’il existe; les empreintes pérennes des snapshots restent disponibles. `inventory.py` vérifie les fichiers par stat uniquement. Les commandes d’entraînement présentes dans les rapports archivés sont historiques et ne font pas partie de cette procédure.
