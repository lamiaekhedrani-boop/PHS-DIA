# PHS-DIA — Documentation

Bienvenue dans la documentation technique du projet **PHS-DIA** (*Plateforme Hospitalière Sécurisée avec Détection Intelligente des Anomalies*).

Cette documentation présente les exigences, l'architecture, les mécanismes de sécurité, les fonctionnalités et les choix techniques de la plateforme.

PHS-DIA est un projet académique de démonstration portant sur la sécurisation des accès et la surveillance des événements d'authentification dans un environnement hospitalier simulé.

> **Note :** ce projet est un prototype à vocation académique et pédagogique. Il n'est pas destiné à être utilisé directement dans un environnement hospitalier réel. Les démonstrations reposent sur des données fictives.

---

## 1. Présentation du projet

PHS-DIA vise à proposer une plateforme permettant de :

- Gérer les utilisateurs et leurs rôles.
- Sécuriser l'authentification et le contrôle d'accès.
- Appliquer des permissions selon les rôles et les attributs.
- Consulter et tracer les événements liés à la sécurité.
- Détecter des comportements d'authentification potentiellement anormaux.
- Centraliser les alertes de sécurité dans une interface dédiée.

## 2. Architecture et conception

Cette section présente les principaux éléments de conception :

- Architecture générale de la plateforme.
- Organisation des composants frontend et backend.
- Modèle de données.
- Interfaces de communication et API.
- Diagrammes UML et scénarios d'utilisation.
- Choix technologiques et justifications.

## 3. Exigences fonctionnelles et non fonctionnelles

Les documents de spécification décrivent :

- Les fonctionnalités attendues.
- Les acteurs et leurs responsabilités.
- Les règles de gestion des accès.
- Les exigences de sécurité.
- Les contraintes techniques et opérationnelles.

## 4. Sécurité et gestion des accès

La plateforme s'appuie notamment sur :

- **Keycloak** pour la gestion des identités et des sessions.
- **OpenID Connect (OIDC)** et **Authorization Code Flow avec PKCE** pour l'authentification.
- **TOTP** pour l'authentification multifacteur des comptes administrateurs.
- **RBAC et ABAC** pour le contrôle des autorisations.
- La journalisation des événements de sécurité et des opérations sensibles.

Les contrôles d'autorisation sont appliqués côté backend.

## 5. Détection des anomalies

Le projet explore deux approches complémentaires :

- Des règles déterministes permettant d'identifier certains comportements suspects.
- Des expérimentations de Machine Learning, notamment avec Isolation Forest et des algorithmes supervisés.

Les expérimentations ML sont distinctes du mécanisme opérationnel de détection. Aucun modèle ML n'est présenté ici comme actif dans l'environnement permanent de l'application.

La documentation associée décrit les jeux de données expérimentaux, les protocoles d'évaluation, les résultats et les limites observées.

## 6. Installation et développement

La documentation technique couvre les sujets suivants :

- Prérequis et configuration de l'environnement.
- Installation des dépendances.
- Configuration des services.
- Démarrage de l'application.
- Organisation du code source.
- Exécution des tests.

Les informations sensibles et les configurations propres à un environnement local ne sont pas incluses dans la documentation publique.

## 7. Guides d'utilisation

Des guides peuvent accompagner la prise en main de la plateforme :

- Authentification et connexion.
- Utilisation des fonctionnalités selon le rôle.
- Consultation des journaux et des alertes.
- Présentation des fonctionnalités de détection.
- Scénarios de démonstration avec des données fictives.

## 8. Limites du projet

PHS-DIA est un prototype académique. Il ne constitue pas une solution certifiée pour le traitement de données médicales réelles.

Les expérimentations de détection reposent sur des jeux de données synthétiques ou publics et présentent des limites de représentativité.

Une validation supplémentaire, des tests de sécurité approfondis et une adaptation aux exigences réglementaires seraient nécessaires avant tout déploiement réel.

---

## 9. Technologies principales

| Composant | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Base de données | PostgreSQL |
| Gestion des identités | Keycloak |
| Machine Learning | Scikit-learn |
| Conteneurisation | Docker, Docker Compose |
| Reverse proxy | Nginx |

---

*PHS-DIA — Projet académique de développement logiciel et de cybersécurité.*
