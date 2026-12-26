# PHS-DIA

### Plateforme Hospitalière Sécurisée avec Détection Intelligente des Anomalies

\<p align="center">   \*\*Sécurisation des systèmes d'information hospitaliers grâce au contrôle des accès, à la traçabilité et à la détection intelligente des anomalies.\*\* \</p>

---

## Présentation du projet

**PHS-DIA** est une plateforme hospitalière conçue pour renforcer la sécurité des systèmes d'information médicaux en combinant la gestion des dossiers patients, le contrôle des accès et la supervision des événements de sécurité.

Dans un environnement hospitalier, les informations administratives et médicales sont particulièrement sensibles. Leur protection nécessite une gestion rigoureuse des autorisations, une traçabilité des opérations et des mécanismes permettant d'identifier les comportements inhabituels.

PHS-DIA répond à ces enjeux à travers une architecture modulaire qui distingue les responsabilités des utilisateurs et applique les règles d'autorisation directement au niveau du backend.

Le projet intègre également un module de détection d'anomalies destiné à analyser les événements d'authentification et à identifier les comportements potentiellement suspects.

**Nature du projet :** Projet académique individuel réalisé dans le cadre d'un stage professionnel.

## Objectifs

- Sécuriser l'accès aux informations hospitalières selon les rôles et les responsabilités.
- Séparer les données administratives des informations médicales.
- Mettre en place une gestion centralisée des identités et des autorisations.
- Assurer la traçabilité des événements d'authentification et des opérations sensibles.
- Détecter les comportements inhabituels à partir des journaux de sécurité.
- Explorer l'utilisation du Machine Learning pour améliorer la détection des anomalies.

## Fonctionnalités principales

| Module                   | Fonctionnalités                                                        |
| ------------------------ | ---------------------------------------------------------------------- |
| Authentification         | Authentification centralisée avec Keycloak et OpenID Connect           |
| Gestion des utilisateurs | Gestion des comptes et des rôles                                       |
| Gestion administrative   | Création et gestion des dossiers administratifs des patients           |
| Gestion médicale         | Consultation des patients affectés et suivi des informations médicales |
| Gestion des affectations | Affectation des médecins et suivi de l'historique                      |
| Journalisation           | Collecte des événements d'authentification et des actions applicatives |
| Supervision              | Consultation des journaux et gestion des alertes                       |
| Détection d'anomalies    | Analyse des événements par règles déterministes et expérimentation ML  |

## Gestion des rôles et des permissions

La plateforme distingue quatre rôles principaux :

| Rôle           | Responsabilités                                                                                          |
| -------------- | -------------------------------------------------------------------------------------------------------- |
| **ADMIN_SYS**  | Administration des comptes, supervision de la sécurité, consultation des journaux et gestion des alertes |
| **ADMIN_HOSP** | Gestion des dossiers administratifs des patients et des affectations                                     |
| **ASSISTANT**  | Création et gestion des dossiers administratifs qu'il a créés                                            |
| **MEDECIN**    | Consultation des patients affectés et gestion des informations médicales autorisées                      |

Les autorisations sont vérifiées côté backend. Elles prennent en compte le rôle de l'utilisateur, l'identité de l'auteur et les affectations actives.

Les informations médicales ne sont pas accessibles aux rôles administratifs.

## Architecture et technologies

PHS-DIA repose sur une architecture de monolithe modulaire séparant les responsabilités frontend, backend, gestion des identités et persistance des données.

### Stack technique

| Composant                     | Technologies                        |
| ----------------------------- | ----------------------------------- |
| Frontend                      | React 19, TypeScript, Vite 8        |
| Interface                     | CSS Modules, thèmes clair et sombre |
| Backend                       | Python, FastAPI                     |
| ORM et migrations             | SQLAlchemy, Alembic                 |
| Base de données               | PostgreSQL 15                       |
| Gestion des identités         | Keycloak 26                         |
| Protocoles d'authentification | OAuth 2.0, OpenID Connect, PKCE     |
| Sécurité                      | RBAC, ABAC, MFA TOTP                |
| Machine Learning              | Scikit-learn, Isolation Forest      |
| Conteneurisation              | Docker, Docker Compose              |
| Reverse proxy                 | Nginx                               |
| Tests                         | Pytest, tests frontend et Chromium  |
| Gestion de versions           | Git, GitHub Actions                 |

### Vue d'ensemble de l'architecture

```mermaid
flowchart TB
    U[Utilisateurs]
    FE[Frontend React / TypeScript]
    API[Backend FastAPI]
    IAM[Keycloak]
    DB[(PostgreSQL)]
    LOG[Journalisation et audit]
    DET[Détection des anomalies]

    U --> FE
    FE --> API
    FE <--> IAM
    API <--> IAM
    API <--> DB
    API --> LOG
    LOG --> DET
    DET --> API
```

Le backend constitue le point central de contrôle des autorisations et de traitement des opérations métier.

Les bases applicative et IAM sont logiquement séparées.

## Sécurité et gestion des accès

La sécurité constitue un élément central de la conception.

Les principaux mécanismes intégrés sont :

- Authentification centralisée via Keycloak.
- OpenID Connect avec Authorization Code Flow et PKCE S256.
- Authentification multifacteur TOTP obligatoire pour les rôles administrateurs.
- Contrôle d'accès basé sur les rôles (RBAC).
- Contrôle d'accès basé sur les attributs (ABAC).
- Vérification des affectations actives.
- Journalisation des événements d'authentification et des opérations sensibles.
- Séparation des responsabilités administratives et médicales.

## Détection intelligente des anomalies

Le module de détection vise à identifier des comportements inhabituels dans les événements d'authentification.

Deux approches complémentaires ont été étudiées :

**1. Détection par règles déterministes**

Un mécanisme basé sur des règles permet de signaler certaines activités suspectes, notamment les tentatives répétées de connexion.

Le seuil applicatif actuel est fixé à 10 tentatives sur une fenêtre de 10 minutes.

**2. Approche basée sur le Machine Learning**

Des expérimentations ont été menées avec plusieurs algorithmes :

- Isolation Forest.
- Decision Tree.
- Random Forest.
- Gradient Boosting.
- XGBoost.

Les travaux ont notamment porté sur la construction des datasets, l'ingénierie des caractéristiques, la comparaison des modèles et l'analyse des faux positifs et faux négatifs.

Isolation Forest a été retenu dans le contrat applicatif du module ML.

**État actuel :** le mécanisme déterministe est opérationnel dans l'application. Les expérimentations ML sont documentées et conservées séparément. Aucun modèle ML n'est actuellement actif dans l'environnement permanent de référence.

Les résultats expérimentaux ne constituent pas une preuve de détection fiable d'attaques réelles.

## Structure du dépôt

```text
PHS-DIA/
│
├── frontend/             # Application React et TypeScript
│
├── backend/              # API FastAPI et logique métier
│
├── infra/                # Configuration Docker et Keycloak
│
├── docs/
│   ├── guides/            # Documentation technique
│   ├── specifications/    # SRS et SDD
│   ├── design/            # Diagrammes UML et conception
│   ├── ml_scientific/     # Études scientifiques ML
│   └── ...                # Guides, rapports et validation
│
├── compose.yaml
├── .env.example
└── README.md
```

## Installation et démarrage

### Prérequis

- Git
- Docker Engine
- Docker Compose v2
- Node.js et npm pour le développement frontend
- Python 3.12 pour le développement backend

### Récupération du projet

```bash
git clone https://github.com/lamiaekhedrani-boop/PHS-DIA.git
cd PHS-DIA
```

### Configuration

Les fichiers `.env.example` fournissent les variables de configuration nécessaires.

```bash
cp .env.example .env
```

Configurer les variables d'environnement conformément à la documentation d'installation.

Ne jamais utiliser de véritables données médicales ou de secrets dans un environnement de démonstration.

### Lancement

Les instructions de démarrage Docker, d'initialisation de Keycloak et de configuration de PostgreSQL sont détaillées dans :

[Guide d'installation et de déploiement](docs/guides/INSTALLATION_DEPLOIEMENT.md)

Pour le développement frontend :

```bash
cd frontend
npm ci
npm run dev
```

Pour les commandes de tests et de validation :

```bash
npm run lint
npm run typecheck
npm test
npm run build
```

La configuration du backend et les procédures de tests sont détaillées dans le [guide de développement et de tests](docs/guides/DEVELOPPEMENT_TESTS.md).

## Tests et validation

Le projet comprend plusieurs niveaux de validation :

- Tests unitaires et fonctionnels du backend.
- Tests du frontend.
- Vérification des types TypeScript.
- Analyse statique du code.
- Construction de l'application.
- Audit des dépendances.
- Vérifications d'intégration et de sécurité.

La dernière intégration validée sur `main` a passé les contrôles CI, notamment les tests frontend, le lint, TypeScript, le build et l'audit npm.

Les résultats des différentes campagnes et leurs limites sont présentés dans la documentation du projet.

## Documentation

La documentation complète est disponible dans le répertoire [`docs/`](docs/README.md).

| Document                                                     | Description                                            |
| ------------------------------------------------------------ | ------------------------------------------------------ |
| [Architecture](docs/guides/ARCHITECTURE.md)                  | Architecture logicielle et organisation des composants |
| [Permissions API](docs/guides/API_PERMISSIONS.md)            | Règles d'autorisation et contrôle des accès            |
| [Sécurité](docs/guides/SECURITE.md)                          | Mécanismes de sécurité et limites identifiées          |
| [Installation](docs/guides/INSTALLATION_DEPLOIEMENT.md)      | Installation et déploiement                            |
| [Développement et tests](docs/guides/DEVELOPPEMENT_TESTS.md) | Environnement de développement et validation           |
| [Spécifications](docs/specifications/)                       | Cahier des exigences et conception logicielle          |
| [Diagrammes UML](docs/design/README.md)                      | Modélisation et conception                             |
| [Étude scientifique ML](docs/ml_scientific/README.md)        | Expérimentations et résultats du Machine Learning      |

## Limites et perspectives

PHS-DIA constitue un prototype académique et technique.

Plusieurs aspects nécessitent des travaux complémentaires avant toute utilisation opérationnelle :

- Qualification complète des performances à grande échelle.
- Renforcement de la réconciliation entre Keycloak et PostgreSQL.
- Amélioration de la gestion de la rétention et de l'archivage des journaux.
- Résolution des vulnérabilités résiduelles et finalisation des mesures de sécurité.
- Mise en place d'un environnement de déploiement HTTPS adapté.
- Qualification et activation éventuelle d'un modèle ML dans un environnement contrôlé.
- Validation approfondie avec des données représentatives et des scénarios de sécurité réalistes.

**PHS-DIA n'est ni un dispositif médical, ni un système certifié, ni une solution qualifiée pour une exploitation hospitalière réelle.**

Toutes les données patients utilisées dans l'application sont fictives.

## Confidentialité et sécurité

Ce dépôt ne doit contenir aucune donnée médicale réelle, aucun identifiant personnel sensible et aucun secret d'authentification.

Les utilisateurs doivent configurer leurs propres secrets localement et ne jamais publier leurs fichiers `.env`.

Pour signaler une vulnérabilité, privilégier un canal de signalement privé plutôt que de publier des détails exploitables dans une issue publique.

## À propos du projet

PHS-DIA a été réalisé individuellement dans le cadre d'un stage professionnel au sein du département Système d'Information de la Fondation Cheikh Zaïd, à Rabat.

**Projet académique — Année universitaire 2026–2027.**

Développé par **Lamiae KHEDRANI**, étudiante ingénieure en informatique à l'EIA-UIASS.

---

*Ce projet illustre l'intégration du développement logiciel, de la cybersécurité et du Machine Learning dans un contexte hospitalier.*
