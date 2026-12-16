# Synthèse pour le rapport de stage et la soutenance

PHS-DIA associe contrôles d’accès, audit, règles et un pipeline Isolation Forest. Le travail scientifique a cherché à distinguer des incidents à partir de traces d’authentification, sans confondre anomalie statistique et attaque confirmée. Six études ont progressivement changé le protocole, les données puis la représentation : séquences synthétiques, UEBA, RBA public, supervision/validation croisée, corrections du générateur et historiques utilisateur/IP.

Les chiffres suivants correspondent à des **protocoles différents** et ne constituent pas un classement global :

| Étude / population | Observation principale |
| --- | --- |
| Validation événementielle S1, benchmark | M2 augmente le rappel de 33 à 43 %, mais FPR de 5,84 à 14,35 % |
| Optimisation S2, moyenne de trois cohortes finales | M6 : rappel 22,35 %, FPR 3,42 %; gain limité sur M1 (21,06 %/5,39 %) |
| RBA S3, D4 exhaustif, cible Attack IP | Rappel3,88 %, précision 11,32 %, FPR 3,43 %; 141 ATO dans tout le fichier, cible distincte insuffisante pour le protocole |
| Supervision S4, GB Top10 D4a équilibré | Rappel33,38 %, précision 86,45 %, FPR 5,07 %; D4b 5 % : précision 21,99 % |
| Générateur corrigé S5, même flux D4b apparié | GB rappel 26,62 → 27,83 %, FPR 4,61 → 4,63 %; corrections utiles méthodologiquement, gain limité |
| Comportements IP S6, nouveau D4b 5,96 % | XGB C : rappel 30,35 %, précision 26,60 %, FPR 5,30 %; 24/25 incidents collectifs repérés, mais nombreux faux positifs NAT |

Les éléments importants à défendre sont la causalité des historiques, le calcul avant échantillonnage, la séparation calibration/sélection/test, la sélection dans les folds et la conservation des mauvais résultats. L’analyse a révélé deux défauts du générateur (IP régulières fusionnées et géométrie horaire linéaire), corrigés dans une expérience appariée. Les incidents indiscernables ont été conservés; les métriques observables sont une analyse complémentaire.

L’architecture applicative conserve Isolation Forest pour sa disponibilité sans labels et son intégration, sans affirmer une supériorité universelle sur XGBoost. Aucun modèle n’est actif dans la pile permanente validée. Les labels fiables, la représentativité hospitalière et la qualification opérationnelle restent à construire. Le réentraînement supervisé ne peut pas reposer sur les seules prédictions de l’ancien modèle.

Plan de présentation possible : problème et faux positifs  →  données et protocole  →  corrections révélées par l’analyse  →  apport/limites de la représentation IP  →  décision applicative prudente. Les sources, matrices et conditions sont détaillées dans le [dossier principal](ML_SCIENTIFIC_STUDY.md) et l’[index des preuves](EVIDENCE_INDEX.md).
