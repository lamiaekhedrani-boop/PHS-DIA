# Traçabilité SRS v1.0

| Exigences | Implémentation | Vérification ou limite |
| --- | --- | --- |
| EF-01 à EF-06 | Realm Keycloak, session React et dépendance JWT FastAPI | Parcours OIDC, MFA, refus JWT et révocation |
| EF-07 à EF-12 | Module comptes et écran ADMIN_SYS | Création, profil, désactivation, déblocage et rôle dans Playwright |
| EF-13 à EF-18 | Routes patients, propriétaire en base, écrans administratifs | Création, lecture et refus dans le scénario métier. Recherche dans la liste autorisée |
| EF-19 à EF-23 | Affectations par service et par médecin, fin logique, historique PostgreSQL | Affectation et retrait dans le scénario métier |
| EF-24 à EF-31 | Routes médicales, contrôles d’affectation et d’auteur | Lecture, création, modification et retrait de l’accès dans le scénario métier |
| EF-32 à EF-37 | Collecte Keycloak, journal PostgreSQL et chaînage | Droit `view-events` requis sur un realm existant. Vérification d’intégrité par API |
| EF-38 à EF-44 | Règles, inférence, scores, alertes et acquittement | Analyse des nouveaux événements. Aucun changement automatique de compte |
| EF-45 à EF-48 | Tableaux de bord existants alimentés par les services API | Quatre rôles dans Playwright. Le journal de sécurité est limité au dernier lot chargé |
| EF-49 à EF-53 | CSV numérique synthétique, Isolation Forest, métriques et validation | Import, réentraînement et approbation par API. Les métriques restent propres au dataset synthétique |
