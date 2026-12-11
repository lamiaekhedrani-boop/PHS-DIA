# Traçabilité SRS v1.0

| Exigences | Implémentation | Vérification ou limite |
| --- | --- | --- |
| EF-01 à EF-06 | Realm Keycloak, session React et dépendance JWT FastAPI | Parcours OIDC, MFA, refus JWT et révocation |
| EF-07 à EF-12 | Module comptes et écran ADMIN_SYS | Création, profil, désactivation, déblocage et rôle dans Playwright |
| EF-13 à EF-18 | Routes patients, propriétaire en base, écrans administratifs | Création, lecture et refus dans le scénario métier. Recherche dans la liste autorisée |
| EF-19 à EF-23 | Affectations par service et par médecin, fin logique, historique PostgreSQL | Affectation et retrait dans le scénario métier |
| EF-24 à EF-31 | Routes médicales, contrôles d’affectation et d’auteur | Lecture, création, modification et retrait de l’accès dans le scénario métier |
| EF-32 à EF-33 | Collecte des événements Keycloak | Droit `view-events` requis sur un realm existant. Voir la recette du Lot 1 |
| EF-34 à EF-37 | Journaux filtrés et paginés par PostgreSQL, audit chaîné | Événement ancien retrouvé, filtres combinés et intégrité vérifiés en recette |
| EF-38 à EF-41 | Règles, inférence et génération des alertes | Recette Lot 2. L’écart du seuil de volume avec le SDD reste à arbitrer |
| EF-42 à EF-44 | Liste des alertes filtrée, détail dédié et acquittement atomique | Recette Lot 3. Détail hors page, concurrence, trace unique et refus aux trois autres rôles |
| EF-45 | Dashboard ADMIN_SYS alimenté par des agrégats serveur | Recette Lot 3 sur période de test couvrant plusieurs pages et modèle de test v3 |
| EF-46 à EF-48 | Tableaux de bord hospitaliers et médicaux | Parcours existants. Cette recette ne revalide pas leurs exigences métier |
| EF-49 à EF-53 | CSV numérique synthétique, Isolation Forest, métriques et validation | Import, réentraînement et approbation par API. Les métriques restent propres au dataset synthétique |
