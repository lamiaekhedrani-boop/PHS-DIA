# Étude supervisée PHS-DIA

Le [rapport unique](reports/SUPERVISED_ML_STUDY.md) contient le protocole, les résultats et les décisions. Les données synthétiques et modèles locaux sont ignorés par Git. La liste des fichiers RBA supprimés est [conservée ici](results/rba_cleanup.json).

Depuis ce répertoire, activer l'environnement expérimental existant en Python 3.12. Les versions utilisées sont listées dans [les dépendances de l'étude RBA](../../../../S3/experiments/ml/public_dataset/requirements.txt).

```bash
source /tmp/phs-public-venv/bin/activate
python -m src generate
python -m unittest discover -s tests -v
python -m src compare
python -m src final
python -m src retrain
python -m src notebooks
python -m src report
```

Une reproduction complète doit partir d'une copie de travail distincte dont les résultats générés ont été archivés. La comparaison et le test final refusent de rouvrir une campagne déjà scellée. Les tableaux CSV, JSON et figures permettent de consulter les résultats archivés sans relancer l'entraînement.

Pour restaurer les conditions d'une nouvelle campagne dans une copie séparée où les résultats sont déjà présents, renommer `results` en `results_archive`, recréer `results`, puis recopier `results_archive/rba_cleanup.json` dans `results` avant de suivre les commandes. Cette opération préserve les résultats du premier test.
