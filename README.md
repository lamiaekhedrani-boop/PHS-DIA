# PHS-DIA

Plateforme Hospitalière Sécurisée avec Détection Intelligente des Anomalies. PHS-DIA sépare la gestion administrative des patients, la prise en charge médicale et la supervision de sécurité, avec des autorisations contrôlées par le backend et un journal d’audit.

Le projet répond au besoin de protéger les dossiers selon le rôle, l’auteur et les affectations actives, tout en rapprochant les événements d’authentification et les actions sensibles. L’application locale utilise uniquement des données patients fictives et des comptes de développement. Les études scientifiques, séparées de l’application, comprennent aussi RBA public resynthétisé; elles ne sont pas des données hospitalières réelles. Il n’est ni certifié ni qualifié pour une exploitation hospitalière réelle.

## État livré

Le Lot 7 a été validé au commit `50ad8e1` sur `feat/application-finalization`. Révision permanente locale **`phs-dia-dev-7b2`**, application **http://localhost:8080**, Keycloak **26.8.2**, migration **`0009_security_views`**. Aucun modèle ML actif : les règles déterministes fonctionnent seules. Les études ML sont conservées dans des branches/worktrees indépendants.

## Fonctionnalités et rôles

| Rôle | Périmètre autorisé |
| --- | --- |
| ADMIN_SYS | Comptes, journaux Keycloak et applicatifs, alertes, dashboard de sécurité et cycle de vie ML. Aucun contenu clinique ni accès administratif patient |
| ADMIN_HOSP | Dossiers administratifs de tous les patients et leurs affectations; aucun contenu clinique |
| ASSISTANT | Dossiers administratifs qu’il a créés et leurs affectations; aucun contenu clinique |
| MEDECIN | Patients actuellement affectés, historique clinique partagé, ajout d’entrées et modification de ses propres entrées tant que l’affectation reste active |

Les affectations multiples aux services et médecins conservent leur historique. Le retrait d’une affectation coupe l’accès aux prochaines requêtes. L’auteur et le créateur proviennent de l’identité authentifiée. Il n’existe pas de suppression définitive de patient ou d’entrée médicale, de portail patient ni de désactivation automatique sur anomalie. Les services sont des références préchargées.

## Stack et architecture

- React 19, TypeScript strict, Vite 8, CSS Modules; identité Digital Health, thèmes clair/sombre/système.
- FastAPI, SQLAlchemy, Alembic, PostgreSQL 15.
- Keycloak : OIDC Authorization Code avec PKCE S256; TOTP obligatoire pour les deux rôles administrateurs.
- Scikit-learn 1.8.0 et Isolation Forest; contrat applicatif de quatre caractéristiques, distinct des expérimentations.
- Docker Compose et Nginx : navigateur → proxy → React, `/api` FastAPI et endpoints OIDC `/iam`. Bases applicative et IAM distinctes, dans un même service PostgreSQL.

Voir [l’architecture réelle](docs/guides/ARCHITECTURE.md) et [les permissions API](docs/guides/API_PERMISSIONS.md).

## Organisation

| Chemin | Contenu |
| --- | --- |
| [frontend](frontend/) | Pages, composants, API, authentification, thèmes, tests Chromium |
| [backend](backend/) | Monolithe modulaire, migrations et tests |
| [infra](infra/) | Initialisation PostgreSQL, realm et thème Keycloak, overlays de déploiement/recette |
| [docs](docs/README.md) | Guides actuels, spécifications, rapports historiques, captures et notebooks |
| [AGENTS.md](AGENTS.md) | Règles de travail, sécurité et Git |
| [LOT7B_CHECKPOINT.md](LOT7B_CHECKPOINT.md) | Historique opératoire de la mise en service |
| [LOT8_CHECKPOINT.md](LOT8_CHECKPOINT.md) | Avancement documentaire et livraison restante |

## Prérequis et démarrage rapide

Docker Engine et Compose v2 sont nécessaires à l’exploitation. Compose ≥2.24.4 est requis pour les overlays qui utilisent `!override`. Le poste livré possède déjà ses images et son volume; **ne pas réinitialiser ce volume ni recopier `.env.example` par-dessus son `.env`**.

Depuis `/home/monol/Projets/PHS-DIA-app`, pour la révision permanente existante :

```bash
PHS_PERMANENT_ENV_FILE=/home/monol/Projets/PHS-DIA/.env
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml ps
# Seulement si un démarrage est nécessaire :
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml up -d --no-build --pull never
# Arrêt propre, sans suppression :
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml stop
```

Ouvrir exactement http://localhost:8080 avec son compte existant et son MFA. Ne jamais démarrer l’ancien projet `phs-dia-dev` en parallèle : il référence le même volume. Ne pas utiliser `docker compose up` seul pour retrouver la livraison : le Compose générique référence encore Keycloak 26.6.4; l’overlay permanent sélectionne 26.8.2. Pour un autre poste, suivre le [guide d’installation](docs/guides/INSTALLATION_DEPLOIEMENT.md), qui distingue reprise existante et initialisation neuve.

## Configuration

[.env.example](.env.example) et [frontend/.env.example](frontend/.env.example) décrivent les clés sans secrets. Les mots de passe et secrets restent dans des fichiers locaux ignorés et protégés. Aucun secret dans `VITE_*` : ces valeurs sont publiques. Une modification de `.env` ne fait pas tourner les credentials déjà enregistrés dans un volume. `PHS_ADMIN_PASSWORD` n’amorce que le compte initial; ce n’est pas un mécanisme de réinitialisation.

La pile actuelle publie uniquement `127.0.0.1:8080`; Keycloak Admin REST et la console ne sont pas publiés par Nginx. Le realm `master` ne contient aucun administrateur permanent. La [procédure de récupération](docs/guides/SECURITE.md) nécessite une intervention administrative encadrée.

## Développement et tests

Pour le frontend local, Node.js compatible avec [package.json](frontend/package.json) et npm sont nécessaires (Node 24 utilisé en CI). Python 3.12 et un environnement virtuel isolé sont utilisés pour le backend.

```bash
cd frontend
npm ci
npm run dev
# Dans un autre terminal, depuis frontend/ :
npm run lint
npm run typecheck
npm test
npm run build
```

Le serveur Vite de développement sur `127.0.0.1:5173` propose une démonstration identifiée, avec données en mémoire. Ce mode ne remplace pas l’application connectée. Docker construit avec `VITE_AUTH_ENABLED=true`; les mocks ne sont pas inclus dans le build de production. Le [guide développement/tests](docs/guides/DEVELOPPEMENT_TESTS.md) détaille installation de Chromium, tests backend et précautions : certaines recettes créent des comptes ou entraînent des modèles et doivent rester isolées.

## Documentation et limites

L’[index documentaire](docs/README.md) oriente vers les six guides, les [spécifications SRS/SDD](docs/specifications/), le [suivi](docs/SUIVI.md), la [traçabilité](docs/TRACABILITE.md), la [recette permanente](docs/PERMANENT_DEPLOYMENT_VALIDATION.md) et l’[inventaire critique](docs/DOCUMENTATION_INVENTORY.md). Les anciens rapports sont conservés comme preuves datées; leurs ports, versions et états ne constituent pas les instructions actuelles.

Limites explicites : avis HIGH résiduels, mitigation JVM provisoire, réconciliation IAM/PostgreSQL partielle, rétention/archivage non automatisés et performances SRS incomplètement qualifiées. Le seuil reste fixe à 10 tentatives/10 minutes, écart arbitré au volume relatif du SDD. Les scores synthétiques ne prouvent pas une efficacité réelle; aucun modèle permanent n’est actif. HTTP loopback est un compromis local; il ne satisfait pas l’exigence générale HTTPS d’un déploiement réel. Voir [sécurité et écarts](docs/guides/SECURITE.md).

Les [spécifications et UML v2.0](docs/design/README.md) du Lot8B décrivent la conception réalisée et les écarts à valider; les PDF v1.0 restent conservés.

## Livraison académique finale — Lot8E

Le dossier de livraison rassemble le [bilan global et les exigences](docs/FINAL_PROJECT_REPORT.md), la [checklist](docs/RELEASE_CHECKLIST.md), les [notes de livraison](docs/RELEASE_NOTES.md) et la [proposition de Pull Request](docs/PULL_REQUEST_FINAL.md). L’[inventaire final](docs/release/INVENTORY.md) précise emplacements, versions et niveaux de preuve. Les rapports d’audit sont des contrôles datés, pas une certification.

Le [guide utilisateur/PDF](docs/GUIDE_UTILISATEUR.md), le [scénario principal et de secours](docs/GUIDE_DEMONSTRATION.md) et le [cycle ML manuel](docs/GUIDE_ACTIVATION_ML.md) sont prêts. La démonstration personnelle reste à effectuer et les [sept propositions](docs/DECISIONS_A_VALIDER.md) restent à arbitrer. Le CSV léger prêt à sélectionner provient des cinq colonnes déjà calculées du train S1, sans nouvelle génération ni entraînement.

La dernière recette permanente conserve zéro modèle actif, le seuil fixe de 10 tentatives/10 minutes et le périmètre local. Performance à grande échelle, cohérence IAM durable et risques résiduels restent ouverts. Aucune conformité totale ou aptitude hospitalière n’est revendiquée. Aucun push/merge n’a été effectué pendant la finalisation documentaire; toute publication GitHub attend une autorisation explicite.
