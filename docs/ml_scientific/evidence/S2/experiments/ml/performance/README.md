# PHS-DIA — Étude de performances, phase 2

Le [rapport](PERFORMANCE_OPTIMIZATION.md) présente les résultats, les décisions, les formules et le protocole. L'expérience se lance depuis la racine de PHS-DIA, avec Python et les dépendances de la phase 1. Réutiliser leur environnement virtuel s'il est disponible.

```bash
python -m pip install -r experiments/ml/requirements.lock.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python experiments/ml/src/optimize.py --output /tmp/phs-performance-replay
python -m unittest discover -s experiments/ml/tests -v
MPLBACKEND=module://matplotlib_inline.backend_inline python experiments/ml/performance/run_notebooks.py
```

Sans argument, le script réécrit les résultats sous `performance/results`. Les notebooks relisent ces résultats versionnés et régénèrent les figures PNG. Les variantes de paramètres se font idéalement sur une copie du protocole, puis avec de nouveaux jeux réservés. Les temps d'exécution ne participent pas aux critères de sélection.

- [Configuration et graines](config.json)
- [Notebooks 01 à 06](notebooks/)
- [Courbes et graphiques](figures/)
- [Résultats CSV, manifestes et contrats de caractéristiques](results/)
- [Génération et extraction causale](../src/ueba.py)
- [Calibration, évaluation et décision simulée](../src/optimize.py)
- [Tests de la phase 2](../../../../../supplements/test_performance.py)

Tout le travail s'effectue sur des événements synthétiques locaux.
