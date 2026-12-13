# PHS-DIA — Notes de livraison finale locale

**Édition Lot8E · 13 décembre 2026 · sans tag ni nouvelle version semver**

La livraison réunit l’application sécurisée locale et ses documents techniques, scientifiques et utilisateur. Elle est préparée sur `feat/application-finalization`; la référence applicative déployée validée est 50ad8e1, révision **phs-dia-dev-7b2**. La documentation Lot8D acceptée est 7f507de; le commit final du Lot8E ajoute de la documentation et de l’hygiène Git uniquement. Aucune publication distante dans ce lot.

## Fonctionnalités livrées

- Quatre espaces connectés, navigation adaptée, thèmes clair/sombre/système, design Digital Health et thème Keycloak.
- Authentification Keycloak OIDC/PKCE S256, TOTP des administrateurs, JWT/session contrôlés, déconnexion et restrictions backend.
- Comptes/rôles, dossiers administratifs, affectations multiples avec historique et retrait logique, clinique partagée avec propriété des modifications.
- Collecte Keycloak/déduplication, audit protégé, recherche/pagination serveur, alertes détaillées/acquittement et agrégats de supervision.
- Import CSV synthétique, candidat Isolation Forest, évaluation sur benchmark commun, décision explicite et archivage de versions. **Aucun actif permanent.**

Le Lot8E ne modifie pas ces fonctionnalités. Il conserve aussi une copie exacte de l’audit initial retrouvé, et protège prospectivement dumps/archives/modèles dans `.gitignore`. Les branches de recherche et les fichiers non suivis expérimentaux restent intacts.

## Versions et configuration de référence

| Élément | Version / état de référence |
| --- | --- |
| Frontend source | React 19.3.1, TypeScript 6.0.3, Vite 8.3.8, adaptateur keycloak-js 26.2.5; paquet 0.0.0 privé |
| Backend source | FastAPI 0.135.1, SQLAlchemy 2.0.48, Scikit-learn 1.8.0, Python 3.12 de l’image |
| Déploiement recetté | Keycloak 26.8.2, PostgreSQL 15.20, Nginx 1.31.4, JVM 21.0.13.1 selon Lot7B |
| Migrations | 0009_security_views, neuf migrations conservées |
| Images applicatives locales | phs-dia-backend:lot7b-7ee8fc9 et phs-dia-frontend:lot7b-7ee8fc9 |
| URL locale | http://localhost:8080; /iam pour l’authentification |
| Modèle | Aucun actif; règles disponibles, contrat quatre features conservé |
| Volume | phs-dia-dev_postgres-data, externe conservé; jamais partager entre deux PostgreSQL actifs |

Ces versions ne sont pas relues sur les conteneurs pendant le lot documentaire. Le Compose générique conserve26.6.4; l’overlay permanent est requis pour reprendre la révision26.8.2. Ne pas démarrer l’ancien projet sur les données migrées. Les sauvegardes restent privées hors Git et les procédures de restauration/rollback sont documentées, pas réexécutées.

## Documents inclus

SRS/SDD v1 conservés et v2 éditables/PDF;28 UML PlantUML/SVG; dictionnaire des données et cas d’utilisation; six guides techniques; rapports des lots; dossier scientifique ML de six études et PDF 51 pages; guide utilisateur/PDF 15 pages; démonstration principale/secours; guide ML manuel avec CSV synthétique léger; sept propositions à valider. Voir l’[inventaire](release/INVENTORY.md) et l’[index](README.md).

## Preuves et tests

Les recettes existantes sont réutilisées : dernier bilan isolé 22 tests backend et 11 frontend, lint/typecheck/builds/Alembic check, puis recette permanente quatre rôles/MFA/ABAC, collecte et persistance. Les validations documentaires des Lots 8B–8D sont conservées. **Aucun test applicatif, entraînement ou scan d’image nouveau au Lot8E**; les seules nouvelles vérifications concernent fichiers, historique, liens, versions, confidentialité et préparation Git.

La branche finale n’étant pas poussée, aucune réussite de CI GitHub sur son commit final n’est annoncée. Le workflow frontend existant pourra s’exécuter lors de la PR autorisée. Aucun workflow backend complet supplémentaire n’est livré.

## Limites connues maintenues

- Aucun modèle actif permanent; l’utilisatrice reste seule à effectuer le cycle manuel si souhaité.
- Sept propositions de conception ouvertes et démonstration personnelle non exécutée.
- ENF à 100 000 événements non entièrement qualifiées; mesure de règles seule non assimilée au batch ML complet.
- Réconciliation IAM/PostgreSQL et couverture de journalisation encore partielles.
- HIGH résiduels, mitigation JVM temporaire, rétention/archivage et administration IAM durable à traiter.
- HTTP loopback local; aucune conformité HTTPS permanente, certification ou aptitude hospitalière réelle revendiquée.
- Données synthétiques/public RBA non hospitalières; reproductibilité limitée des expériences dont les données volumineuses ont été supprimées.
- `FRONTEND_REVIEW.md` non retrouvé; archives scientifiques avec liens historiques vers des données/artefacts absents, conservées sans modification.

Le seuil fixe ≥10 tentatives/10min reste l’arbitrage accepté. Aucun relatif, XGBoost ou modèle de recette n’est activé. Aucun push, merge, suppression de volume ou modification du service permanent. [Checklist de publication](RELEASE_CHECKLIST.md) et [bilan final](FINAL_PROJECT_REPORT.md) à lire avant autorisation GitHub.
