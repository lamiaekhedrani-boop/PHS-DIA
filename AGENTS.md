# PHS-DIA — Instructions permanentes pour Codex

## Mission et références

Construire progressivement, à partir de zéro, la Plateforme Hospitalière Sécurisée avec Détection Intelligente des Anomalies (PHS-DIA).
Lire docs/specifications/SRS_PHS-DIA_v1.0.pdf et docs/specifications/SDD_PHS-DIA_v1.0.pdf avant de coder. Si les PDF ne sont pas directement lisibles, utiliser une extraction locale et signaler les figures nécessitant une inspection visuelle. Le SRS définit les comportements et autorisations. Le SDD définit l’architecture et les limites des modules. Signaler les contradictions plutôt que d'inventer des exigences.

## Architecture et développement en phases

- Commencer par le frontend : React, TypeScript strict, Vite, CSS Modules (sans Tailwind/Bootstrap/Material UI).
- Développer une seule phase ou fonctionnalité à la fois; exécuter les vérifications pertinentes, rendre compte puis attendre l'accord explicite de l'utilisatrice avant la suivante.
- Pour le frontend, séparer api/, auth/, components/, pages/, routes/, hooks/, types/, styles/ et les utilitaires. Éviter les composants monolithiques et la duplication de logique.
- Pour le backend futur : Python, FastAPI, PostgreSQL, SQLAlchemy et Alembic. Organiser le projet en monolithe modulaire selon les frontières du SDD, avec `router.py`, `schemas.py`, `service.py`, `repository.py` et `models.py` par domaine. Passer par les interfaces publiques pour les échanges entre modules.
- Confier l’authentification à Keycloak avec OIDC Authorization Code + PKCE.
- Utiliser Scikit-learn et Isolation Forest avec des données synthétiques. Déployer avec Docker Compose.
- Rôles : ADMIN_SYS, ADMIN_HOSP, ASSISTANT, MEDECIN; implémenter leurs permissions exactes selon le SRS. Contrôles RBAC/ABAC systématiques dans le backend; le masquage de boutons frontend n'est pas une autorisation.
- MFA TOTP exigé pour ADMIN_SYS et ADMIN_HOSP seulement. Données exclusivement synthétiques. Aucun break-glass, espace patient, gestion autonome des services, ni désactivation automatique sur anomalie.

## Design system

- Utiliser des variables CSS pour la palette Digital Health. Bleu royal `#1E40AF`, violet `#6D28D9`, turquoise `#0D9488`, fond clair `#F8FAFF` et fond sombre `#111827`.
- Utiliser CSS Modules et prendre en charge les modes clair et sombre via `prefers-color-scheme`. Adapter les interfaces aux tailles d’écran et assurer leur accessibilité, notamment par les contrastes, le clavier et la sémantique HTML. Rédiger l’interface en français.

## Git et GitHub — règles non négociables

- Ne jamais développer ni committer directement sur main.
- Avant toute modification, vérifier git branch --show-current. Si la branche est main, créer une branche dédiée (par exemple chore/project-bootstrap, feat/design-system, feat/patients-management).
- Créer une branche dédiée par fonctionnalité, préfixée par `feat/`, `fix/`, `chore/` ou `test/`. Utiliser Conventional Commits.
- Examiner le statut, les diffs et le contenu de l’index avant chaque commit. Indexer explicitement les fichiers retenus et contrôler la présence de secrets ou d’artefacts générés.
- Ne jamais effectuer de force push. Obtenir un accord explicite avant de fusionner une Pull Request, de supprimer une branche ou d’exécuter `git reset --hard` ou toute autre commande destructive.
- Exécuter tests, lint, typecheck et build pertinents avant de proposer une Pull Request.
- Ne pas pusher, fusionner une PR, réécrire l'historique, forcer un push, supprimer des branches ou fichiers, ou modifier une configuration distante sans validation explicite.
- À la fin de chaque phase, rapporter les fichiers modifiés, la branche, les tests et les risques restants.

## Sécurité et confidentialité

- Ne jamais coder de secrets ni de mots de passe en dur. Ne jamais publier de clés privées ou de jetons. Exclure les données réelles de patients du code, des tests, des prompts, des logs et de Git.
- Les secrets résident dans des fichiers .env locaux ignorés par Git; ne versionner que .env.example sans secret. Vérifier git check-ignore avant commit.
- Ne placer aucun secret dans les variables VITE_*, car elles sont visibles côté navigateur.
- Préférer des permissions restrictives, les mécanismes d'approbation de Codex, et l'accès minimal aux fichiers/services.
- Pas de simulation d'authentification utilisable en production. Les mocks frontend sont strictement pour la démonstration et identifiés comme tels.
- Backend futur : validation JWT (signature, issuer, audience, expiration), moindre privilège, vérification d'affectation/ownership, contrôles OWASP, audit des actions sensibles. Pas de stockage de mot de passe métier, pas de confiance dans les seules vérifications frontend.
- Détecter et signaler les incohérences de sécurité du SRS/SDD sans affaiblir les protections.

## Documentation et qualité

- Appliquer le mode strict de TypeScript. Préférer des composants réutilisables et maintenir des frontières entre interface, logique métier, appels API et modèles de données. Écrire un code lisible, maintenable et modulaire.
- Ajouter des tests adaptés à chaque fonctionnalité. Éviter les dépendances inutiles et exécuter le lint, la vérification du typage et le build.
- Interfaces, messages et documentation en français.
- Garder README.md, .env.example, documentation des commandes et tests à jour.
- Ne déclarer un test « réussi » que s'il a été réellement exécuté. Documenter tout blocage.
- À la fin de la tâche : résumer le travail, donner les commandes de test et d'exécution, indiquer la branche Git courante, puis attendre ma validation.
