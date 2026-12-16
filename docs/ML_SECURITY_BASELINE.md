# État initial au commit 738ece5

| Module | État initial | Éléments vérifiés |
| --- | --- | --- |
| Générateur et CSV | Implémenté, données synthétiques | Graine 42, 160 normales et 40 anomalies, classes séparées par chacune des quatre variables |
| Entraînement | Réel, testé | Split stratifié par ligne, entraînement réservé aux lignes étiquetées normales. Les étiquettes influencent donc la sélection. Deux exactitudes sur le CSV source |
| Comparaison et artefacts | Partiel | Aucun benchmark commun ni métrique de classe. Version persistée avec dataset et statut. Reconstruction déterministe par recette implicite. Activation transactionnelle |
| Collecte Keycloak | Implémentée, testée sur une pile isolée | Collecte toutes les 60 s et déduplication. Realm permanent bloqué par HTTP 403 |
| Règles et inférence | Implémentées, testées avec des événements synthétiques | Quatre règles et score calculé sur le modèle actif. Les utilisateurs ne sont jamais désactivés automatiquement |
| Alertes | Implémentées | Routes réservées à ADMIN_SYS, modèle d’état et acquittement, audit |
| Traçabilité | Implémentée, intégrité testée | Journal PostgreSQL chaîné SHA-256 et ajout seul. Autorisations refusées avec identité connue partiellement couvertes |
| Démonstration frontend | Simulée | Des scores prédéfinis sont utilisés uniquement par les mocks Vite de développement |

Sources inspectées : `backend/app/modules/ml`, `detection`, `audit`, `alerts`, migrations 0005 à 0007, adaptateurs React, test de provisioning et scénario Playwright. Le SDD indique que les labels servent uniquement à l’évaluation et propose un ensemble de caractéristiques plus large que les quatre colonnes opérationnelles.
