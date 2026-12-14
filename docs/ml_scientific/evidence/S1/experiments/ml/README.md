# Étude locale Isolation Forest

Branche expérimentale issue de `2c5f9e6`. Le backend applicatif sert de bibliothèque pour reproduire la référence. Les événements de l’étude sont générés localement. Aucun service n’est requis.

## Exécuter

Depuis la racine du dépôt, utiliser Python 3.12 et l’environnement expérimental. Le verrou relève de la plateforme Linux x86-64 utilisée pour la mesure.

```sh
python3.12 -m venv experiments/ml/.venv
. experiments/ml/.venv/bin/activate
python -m pip install -r experiments/ml/requirements.lock.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python experiments/ml/src/study.py --data experiments/ml/data
PYTHONPATH=experiments/ml/src python -m unittest discover -s experiments/ml/tests -v
MPLBACKEND=module://matplotlib_inline.backend_inline python experiments/ml/src/run_notebooks.py
```

Le runner exécute d’abord la reproduction applicative et s’arrête si les contrôles de référence échouent. `--config` permet de changer les scénarios dans un fichier distinct. Utiliser `--output /tmp/mon-essai` pour préserver les chiffres de référence lors d’un nouvel essai. Les sockets ouvertes par Jupyter restent sur la boucle locale. Dans un environnement qui les interdit, exécuter le runner hors de ce bac à sable. Les copies de notebooks exécutées se trouvent dans `artifacts/executed/`. Un serveur Jupyter facultatif peut ouvrir les sources, de 01 à 07, avec le noyau de l’environnement expérimental.

## Fichiers et résultats

| Emplacement | Contenu |
| --- | --- |
| `configs/study.json` | Cohortes, graines, profils et paramètres des scénarios |
| `src/events.py` | Simulation d’événements, caractéristiques causales et réplique des règles |
| `src/study.py` | Baseline, entraînement, validation, comparaison et décision simulée |
| `src/run_notebooks.py` | Exécution séquentielle Jupyter |
| `notebooks/` | Sept notebooks pédagogiques |
| `reports/results/` | CSV et JSON de référence, hyperparamètres, erreurs et empreintes |
| `reports/figures/` | Sept figures compactes |
| `data/` et `artifacts/` | Exports synthétiques et copies exécutées, ignorés par Git |

[Rapport scientifique](reports/SCIENTIFIC_VALIDATION.md) · [Synthèse scientifique](reports/HANDOFF_CHATGPT.md)

Les commandes d’étude ne commencent aucun service et ne contactent ni Keycloak ni PostgreSQL. Les graines ne sont pas des secrets. Les CSV synthétiques peuvent être régénérés; seuls les petits résultats agrégés et graphiques sont versionnés.
