# Résumé transmissible pour revue avec ChatGPT

Projet PHS-DIA, branche `experiment/ml-scientific-validation`, base `2c5f9e6`. Le ML applicatif est intact. Rien n’a été déployé. Tous les jeux sont synthétiques, et le réentraînement est une simulation locale.

**À lire ensemble**, dans cet ordre : [rapport](SCIENTIFIC_VALIDATION.md), [configuration](../configs/study.json), [simulation et extraction](../src/events.py), [protocole exécutable](../src/study.py), [matrices et métriques](results/comparison.csv), [erreurs](results/errors.csv) puis notebooks [EDA](../notebooks/03_analyse_exploratoire.ipynb), [comparaison](../notebooks/06_evaluation_comparative.ipynb) et [réentraînement](../notebooks/07_reentrainement.ipynb).

- Baseline directe exacte. Pour les graines 42 et 43, F1 sur le benchmark applicatif de 51,10 % et 53,11 %, rappel de 67,50 % pour les deux, et 116 puis 104 faux positifs.
- Nouveau benchmark événementiel : 1552 lignes, 200 anomalies, SHA-256 `431fa2b54cbad0cf9d819dfc2ef3d258138598d71598badd55afe63040292e5a`. M1 (applicatif) repère 66 anomalies, avec 79 FP et F1 0,383. M2 (simulation, quatre variables) en repère 86, avec 194 FP et F1 0,358. M3 cyclique en repère 76, avec 195 FP et F1 0,323. L’hybride M2/règles en repère 99, avec 355 FP.
- M2 sélectionné parmi M2/M3 sur validation. Recette 100 arbres, 128 observations par arbre, contamination 0,15, graine 42. Recommandation d’exploitation : conserver M1, puis discuter du budget d’alertes avant de valider une expérience en observation.
- M2 détecte 3/30 anomalies à faible volume et signale 81/243 maintenances légitimes sur le benchmark. Sur le test final (1834 événements, 154 anomalies), M1 a un rappel de 33,77 % avec 171 FP, M2 46,10 % avec 332 FP.
- Nouveau mélange de profils et de fréquences : le candidat dérivé passe de 194 à 124 FP et de 43 % à 38 % de rappel. Décision simulée : rejet malgré l’augmentation de F1 et d’exactitude. L’historique des deux versions est conservé dans le rapport de simulation.
- Décisions à valider : budget de fausses alertes et priorité du rappel, réalisme des scénarios et étiquettes, validation indépendante par cohortes, protocole de comparaison à taux de faux positifs fixé, contrat de caractéristiques et stockage des artefacts. Aucun chiffre ne prouve une efficacité hospitalière.
