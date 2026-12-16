# Protocole d’évaluation d’Isolation Forest

## Question et jeux de données

Une exactitude calculée sur un CSV ne départage pas deux modèles évalués sur des CSV différents. Même un classifieur qui prédit toujours « normal » obtient 85 % d’exactitude sur le benchmark décrit ici. Il détecte zéro anomalie.

| Jeu | Provenance | Usage |
| --- | --- | --- |
| Entraînement | Partition de 75 % des vecteurs distincts du CSV importé | Ajustement de la forêt sans labels |
| Validation | Aucune partition dédiée dans cette version | Recette et seuil fixés avant la comparaison. Si on les ajuste, réserver un troisième jeu issu du CSV |
| Test interne | Reste des vecteurs distincts du même CSV | Mesure par modèle. Les lignes de deux imports différents donnent des tests internes différents |
| Benchmark commun | `auth-benchmark-v1`, graine 73013, 800 fenêtres indépendantes, 120 anomalies | Comparaison appariée. Chaque modèle prédit les mêmes 800 lignes |
| Test final | `auth-holdout-v1`, graine 92041, 800 fenêtres indépendantes, 120 anomalies | Revue séparée, après décision et gel de la recette. Absent de l’écran de réglage |

SHA-256 benchmark : `16acd2e0aa363e45d17804359516414d9f355946a1f84b79eca8f741f1f53356`.

SHA-256 test final : `b6cb3d72f6c65a970d74da45edc183eadaf8c9b24921de9c6393bf48e2b9e20d`.

Le SHA-256 utilise le CSV canonique UTF-8 avec en-tête fixe et fins de ligne LF. Le contrôle d’import refuse aussi les multiensembles complets de vecteurs réservés même réordonnés ou réétiquetés. Quelques vecteurs peuvent coïncider indépendamment dans ce domaine discret. Ce contrôle ne reconnaît pas toutes les copies partielles ou transformées. Garder les jeux réservés à l’évaluation fait partie du protocole d’exploitation.

## Séparation et recette

`internal_split` trie les vecteurs distincts puis mélange les groupes avec la graine 42. Toutes les occurrences d’un même vecteur vont dans la même partition, indépendamment de leur annotation. La proportion de lignes peut donc différer de 75/25. Les CSV opérationnels ne contiennent ni identifiant d’utilisateur, ni session, ni horodatage absolu. Le regroupement par vecteur ne permet pas de garantir l’indépendance par utilisateur ou par temps pour un CSV produit à partir d’historiques. Pour ces données, former les lots d’amont par utilisateur ou par période, sans chevauchement, puis calculer les variables temporelles sans utiliser le futur. Dans le générateur, une ligne représente une fenêtre d’un profil tiré indépendamment.

`unsupervised-v2` utilise 100 arbres, `max_samples=auto` (au plus 256 par arbre), `contamination=0.15`, `random_state=42`, `n_jobs=1`, Scikit-learn 1.8.0. Le budget de contamination est un choix de démonstration, distinct des labels effectivement fournis. Il ne constitue ni une estimation de la fréquence réelle des attaques ni une garantie. Aucun réglage ne s’appuie sur le benchmark ou le test final. Le v1 reste reconstructible avec sa recette initiale et utilise les labels pour sélectionner son sous-ensemble normal.

## Métriques et décision

Isolation Forest prédit `-1` pour une anomalie et `+1` pour une observation normale. La comparaison convertit `predict(X) == -1` en étiquette positive `1`. La matrice suit l’ordre réel puis prédit, lignes et colonnes normales avant anomalies : `[[VN, FP], [FN, VP]]`.

- Exactitude = (VP + VN) / N.
- Précision = VP / (VP + FP).
- Rappel = VP / (VP + FN).
- F1 = 2 VP / (2 VP + FP + FN).
- Un dénominateur nul donne « Indéfinie ». Les écarts sont en points de pourcentage.

Une baisse de rappel se traduit par des anomalies supplémentaires manquées sur le benchmark. L’écran signale toute baisse, sans seuil de sécurité arbitraire. Un F1 en hausse avec rappel stable ou meilleur justifie une revue du candidat, avec vérification des faux positifs. L’administrateur décide. Si le modèle actif a changé depuis l’évaluation, l’API refuse l’activation afin d’exiger une nouvelle comparaison. Les performances restent propres au panel et à son taux d’anomalies.

## Résultats mesurés

Deux recettes v2, référence entraînée sur la génération 42 et candidat sur 43. Chaque CSV contient 680 normales et 120 anomalies. Les deux tests internes servent à décrire chaque entraînement séparément.

| Jeu | Version | Exactitude | Précision | Rappel | F1 | VN / FP / FN / VP |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Entraînement | Référence | 86,62 % | 57,95 % | 55,43 % | 56,67 % | 454 / 37 / 41 / 51 |
| Test interne | Référence | 84,79 % | 42,86 % | 53,57 % | 47,62 % | 169 / 20 / 13 / 15 |
| Entraînement | Candidat | 88,40 % | 61,96 % | 61,29 % | 61,62 % | 484 / 35 / 36 / 57 |
| Test interne | Candidat | 86,70 % | 53,13 % | 62,96 % | 57,63 % | 146 / 15 / 10 / 17 |
| Benchmark | Référence | 80,63 % | 41,12 % | 67,50 % | 51,10 % | 564 / 116 / 39 / 81 |
| Benchmark | Candidat | 82,13 % | 43,78 % | 67,50 % | 53,11 % | 576 / 104 / 39 / 81 |
| Test final | Référence | 79,75 % | 38,71 % | 60,00 % | 47,06 % | 566 / 114 / 48 / 72 |
| Test final | Candidat | 81,00 % | 41,11 % | 61,67 % | 49,33 % | 574 / 106 / 46 / 74 |

Sur le benchmark, la référence et le candidat détectent 81 anomalies sur 120. Le candidat génère 12 faux positifs de moins. Écarts candidat moins référence : exactitude +1,50 point, précision +2,67 points, rappel 0, F1 +2,01 points. Le test final montre une baisse du rappel par rapport au benchmark pour les deux modèles. Ces chiffres ne mesurent pas une efficacité hospitalière.

[IsolationForest dans Scikit-learn](https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.IsolationForest.html)
