# SRS — PHS-DIA v2.0

**Spécification des exigences logicielles — version documentaire soumise à validation**<br>
Porteuse du projet : Lamiae KHEDRANI. Actualisation documentaire : Lot8B, 12 décembre 2026. Référence applicative validée `50ad8e1`; socle documentaire `5073aec`. Cette édition n’autorise aucun changement fonctionnel.

## Historique des révisions

| Version | Origine | Portée |
| --- | --- | --- |
| 1.0 | Document initial conservé | 53 EF, interfaces, ENF et cadrage initial |
| 2.0 | Lot8B | Conservation des identifiants/énoncés initiaux, état observé et critères, écarts/décisions explicites; production documentaire acceptée au commit fd70300; propositions en attente |

## 1. Introduction

### 1.1 Objectif du document

Définir ce que PHS-DIA doit faire et distinguer les exigences de leur réalisation. L’état recetté ne remplace pas une obligation incomplète. « Satisfaite » désigne uniquement les scénarios et environnements locaux des preuves citées. Aucun test applicatif nouveau au Lot8B. Les exigences initiales sont transcrites du PDF v1.0 sans renumérotation; seuls espaces/retours à la ligne et en-têtes de page sont normalisés.

### 1.2 Portée du logiciel

Application de développement hospitalier synthétique : authentification, comptes, administration patient, affectations, dossier clinique, collecte IAM, traçabilité, règles et ML optionnel, alertes et quatre dashboards. Hors périmètre : données réelles, facturation/lits/rendez-vous/stocks, portail patient, module autonome de services, break-glass, désactivation automatique sur anomalie. L’aide à la détection ne certifie ni une attaque ni une conformité RGPD/HDS.

### 1.3 Définitions, acronymes et abréviations

SRS : exigences; SDD : conception; EF/ENF/EI/EA : exigences fonctionnelles/non fonctionnelles/interfaces/autres; MoSCoW : Must/Should/Could/Won’t; OIDC/JWT : identité et jeton signé; MFA/TOTP : second facteur temporel; RBAC/ABAC : rôle et attributs de ressource; ML : apprentissage automatique; IAM : gestion des identités; PKCE : preuve de possession du code; RGPD/HDS : objectifs réglementaires non certifiés ici.

### 1.4 Références

[SRS v1.0](SRS_PHS-DIA_v1.0.pdf), [SDD v1.0](SDD_PHS-DIA_v1.0.pdf), [SDD v2.0](SDD_PHS-DIA_v2.0.md), [guides actuels](../README.md), [recette Lot7](../FINAL_ACCEPTANCE_REPORT.md), [recette permanente](../PERMANENT_DEPLOYMENT_VALIDATION.md), [registre des décisions](../design/DECISIONS_ET_ECARTS.md). Les sources des 53 fiches sont aussi éditables en [JSON](v2/requirements.json).

### 1.5 Vue d’ensemble du document

Description générale, exigences spécifiques identifiées, critères et preuves, puis annexes de cas d’utilisation et modèle de données. Les précisions observées n’annulent jamais silencieusement une obligation initiale. Les propositions P-xx du registre nécessitent une validation distincte.

## 2. Description générale

### 2.1 Perspective du produit

Frontend React et backend monolithique modulaire, IAM externe Keycloak, PostgreSQL et proxy Nginx. La révision locale `phs-dia-dev-7b2` est en HTTP loopback, Keycloak 26.8.2 et Alembic 0009. Les politiques d’authentification sont natives IAM; les données cliniques ne sont accessibles qu’aux médecins affectés. Aucun modèle actif permanent à la référence validée; la capacité ML existe mais les règles seules fonctionnent actuellement.

### 2.2 Fonctions principales du produit

M1 authentification/sessions; M2 comptes/rôles; M3 dossiers administratifs; M4 affectations; M5 dossiers médicaux; M6 journaux/traçabilité; M7 détection; M8 alertes; M9 dashboards; M10 réentraînement encadré. Ces dix modules fonctionnels ne sont pas dix microservices.

### 2.3 Classes d’utilisateurs

| Acteur | Responsabilité | Limites |
| --- | --- | --- |
| ADMIN_SYS | Comptes, sécurité, logs, alertes, décision ML | Pas de dossier administratif ni contenu clinique; MFA obligatoire |
| ADMIN_HOSP | Administration de tous les patients et affectations | Pas de contenu clinique; MFA obligatoire |
| ASSISTANT | Créer et gérer ses dossiers administratifs/affectations | Restriction créateur; pas de clinique |
| MEDECIN | Patients affectés et clinique partagée, éditions personnelles | Affectation active et auteur pour modification |
| Keycloak | Système externe d’authentification, comptes/sessions et événements | Ne remplace pas les contrôles métier ABAC |

Le personnel est la généralisation des quatre rôles; le moteur ML et le planificateur sont internes. Un administrateur IAM d’exploitation est distinct du rôle applicatif ADMIN_SYS.

### 2.4 Environnement d’exploitation

Ubuntu local, Docker/Compose, navigateur récent; un poste de développement, données exclusivement fictives. Seul `127.0.0.1:8080` est publié. Les identités, mots de passe et MFA existants ont été préservés lors de la migration; aucune hypothèse de sécurité Internet ou hospitalière n’est validée.

### 2.5 Contraintes de conception et d’implémentation

CT-01 Keycloak/OIDC; CT-02 Python/FastAPI; CT-03 React; CT-04 PostgreSQL; CT-05 Scikit-learn; CT-06 Compose; CT-07 monolithe modulaire; CT-08 MFA des deux administrateurs; CT-09 absence de break-glass; CT-10 aucune désactivation sur anomalie. Ces contraintes initiales sont conservées. TypeScript strict et CSS Modules restent le socle frontend; aucun remplacement d’Isolation Forest par les modèles expérimentaux.

### 2.6 Hypothèses et dépendances

H-01 IAM configuré; H-02 données synthétiques avant fitting; H-03 import ADMIN_SYS; H-04 services de référence; H-05 navigateur et HTTPS. H-05 est un objectif non réalisé dans la révision HTTP locale. D-01 Admin API IAM, D-02 Scikit-learn, D-03 PostgreSQL, D-04 Docker/Compose restent des dépendances. Les horloges doivent être cohérentes pour TOTP/JWT. Le realm master n’a aucun administrateur permanent : récupération temporaire sauvegardée requise pour configuration IAM privilégiée. Aucune fiabilité des labels ne peut être déduite du seul type LOGIN/LOGIN_ERROR.

## 3. Exigences spécifiques

### 3.1 Exigences fonctionnelles

Légende : **Satisfaite** = couverture locale bornée par la preuve; **Partiellement satisfaite** = capacité présente avec limitation; **Non vérifiée** = absence de preuve suffisante; **Écart accepté** = décision explicite limitée au sujet indiqué. Une proposition ne vaut pas acceptation. Les critères ci-dessous sont vérifiables et ne sont pas des tests nouvellement exécutés.

#### M1 — Authentification et sessions

##### EF-01 — Connexion via Keycloak

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à un utilisateur de se connecter via Keycloak en flux OIDC.

**Entrées initiales :** Identifiants saisis sur la page Keycloak.

**Traitement initial :** Redirection OIDC, authentification par Keycloak, retour avec code d'autorisation, échange contre JWT.

**Sorties initiales :** Session authentifiée, JWT stocké côté client, redirection vers le tableau de bord du rôle.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Code OIDC avec défi S256, retour vers le dashboard du seul rôle; aucune authentification React simulée en production.

**Implémentation et preuve historique :** `auth / session` — C7, requête code et défi S256. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-02 — Déconnexion

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à un utilisateur connecté de se déconnecter et d'invalider sa session.

**Entrées initiales :** Action de déconnexion.

**Traitement initial :** Révocation de la session Keycloak, suppression du JWT côté client.

**Sorties initiales :** Session invalidée, redirection vers la page de connexion.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Logout IAM et nettoyage du client; ancienne session refusée dans deux onglets.

**Implémentation et preuve historique :** `auth / session` — C7, accès protégé dans deux onglets après logout. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-03 — Validation du JWT

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit valider la signature, l'expiration et l'audience du JWT à chaque requête API.

**Entrées initiales :** En-tête Authorization: Bearer `<token>`.

**Traitement initial :** Vérification cryptographique via les clés publiques Keycloak.

**Sorties initiales :** Requête acceptée ou rejetée (401).

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Refuser sans jeton, expiré, mal signé, mauvais issuer/audience/client, rôle ambigu; accepter le jeton de session valide.

**Implémentation et preuve historique :** `core/security` — U7 et C7, JWT invalides refusés. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-04 — MFA pour Admin système et Admin hospitalier

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit exiger un code TOTP (MFA) lors de la connexion des comptes ayant le rôle ADMIN_SYS ou ADMIN_HOSP.

**Entrées initiales :** Identifiants + code TOTP.

**Traitement initial :** Vérification du TOTP par Keycloak.

**Sorties initiales :** Connexion réussie (MFA validée) ou refusée.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Exiger enrôlement/saisie TOTP pour les deux administrateurs; mauvais code refusé, bon code accepté; pas de MFA imposé aux deux autres rôles.

**Implémentation et preuve historique :** `realm Keycloak` — C7 et recette session, enrôlement puis OTP. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-05 — Redirection des utilisateurs non authentifiés

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit rediriger tout utilisateur non authentifié vers la page de connexion Keycloak.

**Entrées initiales :** Requête vers une ressource protégée sans JWT valide.

**Traitement initial :** Détection de l'absence de session valide.

**Sorties initiales :** Redirection vers Keycloak.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Navigation protégée sans session vers Keycloak; API anonyme 401, sans données sensibles.

**Implémentation et preuve historique :** `ConnectedWorkspace` — C7, redirection OIDC et accès anonyme 401. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-06 — Gestion des sessions expirées

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit invalider la session côté client lorsque le JWT a expiré et inviter l'utilisateur à se reconnecter.

**Entrées initiales :** Requête avec JWT expiré.

**Traitement initial :** Détection de l'expiration.

**Sorties initiales :** Message d'expiration, redirection vers Keycloak.

**Statut :** Partiellement satisfaite. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Le JWT expiré est refusé côté API. Le frontend tente un renouvellement autorisé; la reconnexion est présentée si la session ne peut pas être renouvelée. Clarification de rédaction proposée P-02, pas suppression de l’exigence initiale.

**Critère d’acceptation :** Ancien access token expiré refusé; renouvellement valide contrôlé; échec/expiration SSO mène à reconnexion.

**Implémentation et preuve historique :** `auth/session` — Recettes session, expiration, renouvellement et inactivité. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M2 — Gestion des comptes et des rôles

##### EF-07 — Création de compte

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de créer un compte utilisateur (username, email, nom, prénom, rôle).

**Entrées initiales :** Formulaire de création.

**Traitement initial :** Création dans Keycloak + enregistrement métier en base.

**Sorties initiales :** Compte créé, notification de succès.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** ADMIN_SYS obtient 201, compte IAM/app cohérent; doublon refusé, autres rôles 403.

**Implémentation et preuve historique :** `users / Keycloak` — C7, création 201 et première connexion. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-08 — Modification de compte

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de modifier les informations d'un compte.

**Entrées initiales :** Formulaire de modification.

**Traitement initial :** Mise à jour Keycloak + base métier.

**Sorties initiales :** Compte mis à jour.

**Statut :** Partiellement satisfaite. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Les succès sont recettés; une panne entre IAM et PostgreSQL peut nécessiter une réconciliation opérateur. Aucune transaction distribuée ni file durable.

**Critère d’acceptation :** Profil modifié dans IAM/app; panne explicitement signalée et compte non synchronisé inaccessible lorsque l’état peut être écrit.

**Implémentation et preuve historique :** `users/service` — C7 profil et U7 panne de commit. Reprise durable ouverte. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-09 — Désactivation de compte

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de désactiver un compte.

**Entrées initiales :** Identifiant du compte.

**Traitement initial :** Désactivation dans Keycloak.

**Sorties initiales :** Compte désactivé, connexion impossible.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Compte désactivé et session révoquée; prochaine requête avec ancien token refusée.

**Implémentation et preuve historique :** `users/status` — C7, ancien jeton 401. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-10 — Déblocage de compte

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de débloquer un compte précédemment désactivé ou verrouillé.

**Entrées initiales :** Identifiant du compte.

**Traitement initial :** Réactivation dans Keycloak.

**Sorties initiales :** Compte actif.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Réactiver et lever le verrou anti-bruteforce; ne pas rendre valide un ancien token révoqué.

**Implémentation et preuve historique :** `users/status` — C7, compte réactivé et ancien jeton toujours rejeté. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-11 — Attribution de rôle

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système d'attribuer ou de modifier le rôle d'un utilisateur (ADMIN_SYS, ADMIN_HOSP, ASSISTANT, MEDECIN).

**Entrées initiales :** Identifiant utilisateur, nouveau rôle.

**Traitement initial :** Mise à jour du rôle dans Keycloak + base métier.

**Sorties initiales :** Rôle mis à jour, journalisation.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Une seule des quatre fonctions métier; rôle arbitraire refusé; ancienne session refusée après modification.

**Implémentation et preuve historique :** `users / Keycloak` — C7, changement de rôle et refus de la session précédente. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-12 — Consultation des rôles

Priorité initiale : S (Should).

**Énoncé initial :** Le système doit permettre à l'Admin système de consulter la liste des rôles et de leurs permissions.

**Entrées initiales :** Aucune (ou filtre).

**Traitement initial :** Lecture des rôles.

**Sorties initiales :** Liste des rôles avec permissions associées.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Afficher les quatre rôles et leurs périmètres dans l’écran Comptes; aucun éditeur de permission arbitraire.

**Implémentation et preuve historique :** `UsersPage` — Lot 5, rôles affichés et rapprochés du contrôle backend. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M3 — Gestion administrative des patients

##### EF-13 — Création d'un dossier administratif patient

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant de créer un dossier administratif patient (nom, prénom, date de naissance, sexe, informations administratives).

**Entrées initiales :** Formulaire de création.

**Traitement initial :** Enregistrement du patient, association au créateur, journalisation.

**Sorties initiales :** Dossier créé, identifiant patient.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario nominal initial; ADMIN_HOSP sur tous les dossiers, ASSISTANT sur ses créations seulement; recherche/total filtrés avant pagination et contenu clinique absent.

**Implémentation et preuve historique :** `patients` — C7, formulaire assistant et API hospitalière. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-14 — Modification d'un dossier administratif

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier de modifier tout dossier administratif, et à l'Assistant de modifier uniquement les dossiers qu'il a créés.

**Entrées initiales :** Formulaire de modification, identifiant patient.

**Traitement initial :** Vérification des droits (Admin = tous ; Assistant = ses créations), mise à jour, journalisation.

**Sorties initiales :** Dossier mis à jour ou refus (403).

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario nominal initial; ADMIN_HOSP sur tous les dossiers, ASSISTANT sur ses créations seulement; recherche/total filtrés avant pagination et contenu clinique absent.

**Implémentation et preuve historique :** `patients/service` — C7, propriétaire autorisé, refus croisés. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-15 — Consultation des patients (Admin hospitalier)

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier de consulter la liste de tous les patients et de rechercher un patient.

**Entrées initiales :** Critères de recherche (nom, prénom, identifiant).

**Traitement initial :** Requête filtrée.

**Sorties initiales :** Liste des patients correspondants.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario nominal initial; ADMIN_HOSP sur tous les dossiers, ASSISTANT sur ses créations seulement; recherche/total filtrés avant pagination et contenu clinique absent.

**Implémentation et preuve historique :** `patients/repository` — C7, nom, prénom, UUID et neuf résultats paginés. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-16 — Consultation des dossiers créés (Assistant)

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Assistant de consulter la liste des dossiers administratifs qu'il a créés.

**Entrées initiales :** Aucune (filtre par créateur = utilisateur connecté).

**Traitement initial :** Requête filtrée par createdBy = userId.

**Sorties initiales :** Liste de ses dossiers.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario nominal initial; ADMIN_HOSP sur tous les dossiers, ASSISTANT sur ses créations seulement; recherche/total filtrés avant pagination et contenu clinique absent.

**Implémentation et preuve historique :** `patients/service` — C7, deux assistants, périmètres distincts. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-17 — Consultation des informations administratives

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant (sur ses créations) de consulter les informations administratives d'un patient.

**Entrées initiales :** Identifiant patient.

**Traitement initial :** Vérification des droits, lecture.

**Sorties initiales :** Informations administratives (hors contenu médical).

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario nominal initial; ADMIN_HOSP sur tous les dossiers, ASSISTANT sur ses créations seulement; recherche/total filtrés avant pagination et contenu clinique absent.

**Implémentation et preuve historique :** `patients/schemas` — C7, lecture et vérification de projection administrative. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-18 — Consultation des affectations d'un patient

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant (sur ses créations) de consulter les services et les médecins affectés à un patient.

**Entrées initiales :** Identifiant patient.

**Traitement initial :** Lecture des affectations.

**Sorties initiales :** Liste des services et médecins affectés.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario nominal initial; ADMIN_HOSP sur tous les dossiers, ASSISTANT sur ses créations seulement; recherche/total filtrés avant pagination et contenu clinique absent.

**Implémentation et preuve historique :** `assignments` — C7, historique autorisé et refus hors périmètre. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M4 — Gestion des affectations

##### EF-19 — Affectation d'un patient à un ou plusieurs services

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant d'affecter un patient à un ou plusieurs services.

**Entrées initiales :** Identifiant patient, identifiants services.

**Traitement initial :** Vérification des droits, création des liens patient–services, journalisation.

**Sorties initiales :** Affectations créées.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier liens multiples datés, cible existante, absence de doublon actif et retrait logique; ASSISTANT propriétaire seulement, MEDECIN ne s’auto-affecte pas.

**Implémentation et preuve historique :** `assignments/service` — C7, deux services et collision concurrente 201/409. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-20 — Affectation d'un patient à un ou plusieurs médecins

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant d'affecter un patient à un ou plusieurs médecins.

**Entrées initiales :** Identifiant patient, identifiants médecins.

**Traitement initial :** Vérification des droits, création des liens patient–médecins, journalisation.

**Sorties initiales :** Affectations créées.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier liens multiples datés, cible existante, absence de doublon actif et retrait logique; ASSISTANT propriétaire seulement, MEDECIN ne s’auto-affecte pas.

**Implémentation et preuve historique :** `assignments/service` — C7, deux médecins, auto-affectation refusée. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-21 — Modification des affectations

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant (sur ses créations) de modifier les affectations existantes d'un patient.

**Entrées initiales :** Identifiant patient, nouvelles affectations.

**Traitement initial :** Mise à jour des liens, journalisation.

**Sorties initiales :** Affectations mises à jour.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier liens multiples datés, cible existante, absence de doublon actif et retrait logique; ASSISTANT propriétaire seulement, MEDECIN ne s’auto-affecte pas.

**Implémentation et preuve historique :** `assignments/service` — C7, remplacement, rollback du doublon, type invalide. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-22 — Retrait d'une affectation

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin hospitalier et à l'Assistant de retirer une affectation patient–médecin ou patient–service.

**Entrées initiales :** Identifiant patient, identifiant cible (médecin ou service).

**Traitement initial :** Suppression logique du lien, journalisation.

**Sorties initiales :** Affectation retirée.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier liens multiples datés, cible existante, absence de doublon actif et retrait logique; ASSISTANT propriétaire seulement, MEDECIN ne s’auto-affecte pas.

**Implémentation et preuve historique :** `assignments/service` — C7, retrait logique et perte d’accès. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-23 — Historique des affectations

Priorité initiale : S (Should).

**Énoncé initial :** Le système doit conserver l'historique des affectations (date de début, date de fin) pour chaque patient.

**Entrées initiales :** — (traitement système).

**Traitement initial :** Enregistrement horodaté des créations, modifications et retraits.

**Sorties initiales :** Historique consultable.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier liens multiples datés, cible existante, absence de doublon actif et retrait logique; ASSISTANT propriétaire seulement, MEDECIN ne s’auto-affecte pas.

**Implémentation et preuve historique :** `assignments/repository` — C7, début, fin et lien clos consultable. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M5 — Dossiers médicaux

##### EF-24 — Consultation de la liste des patients (Médecin)

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin de consulter la liste des patients qui lui sont affectés, triés par date du plus récent au plus ancien.

**Entrées initiales :** Aucune (filtre = médecin connecté).

**Traitement initial :** Requête filtrée par affectation au médecin, tri par date.

**Sorties initiales :** Liste des patients affectés.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/patients` — C7, tri et retrait immédiat à la requête suivante. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-25 — Consultation d'un dossier médical

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin de consulter le dossier médical d'un patient qui lui est affecté.

**Entrées initiales :** Identifiant patient.

**Traitement initial :** Vérification de l'affectation (patient – médecin connecté), lecture.

**Sorties initiales :** Dossier médical (diagnostics, prescriptions, observations) ou refus (403).

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/service` — C7, deux médecins autorisés et refus tiers. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-26 — Consultation de l'historique médical

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin de consulter l'historique médical complet d'un patient affecté, y compris les informations saisies par d'autres médecins.

**Entrées initiales :** Identifiant patient.

**Traitement initial :** Vérification de l'affectation, lecture de l'historique complet.

**Sorties initiales :** Historique médical.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/repository` — C7, historique partagé conservé après retrait. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-27 — Ajout d'un diagnostic

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin d'ajouter un diagnostic à un patient affecté.

**Entrées initiales :** Identifiant patient, contenu du diagnostic.

**Traitement initial :** Vérification de l'affectation, enregistrement, journalisation.

**Sorties initiales :** Diagnostic enregistré.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/entries` — C7, diagnostic et auteur authentifié. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-28 — Ajout d'une prescription

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin d'ajouter une prescription à un patient affecté.

**Entrées initiales :** Identifiant patient, contenu de la prescription.

**Traitement initial :** Vérification de l'affectation, enregistrement, journalisation.

**Sorties initiales :** Prescription enregistrée.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/entries` — C7, prescription. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-29 — Ajout d'une observation médicale

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin d'ajouter une observation médicale à un patient affecté.

**Entrées initiales :** Identifiant patient, contenu de l'observation.

**Traitement initial :** Vérification de l'affectation, enregistrement, journalisation.

**Sorties initiales :** Observation enregistrée.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/entries` — C7, observation ajoutée depuis le formulaire. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-30 — Modification des données médicales

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre au Médecin de modifier les données médicales qu'il a lui-même saisies.

**Entrées initiales :** Identifiant entrée médicale, nouvelles valeurs.

**Traitement initial :** Vérification de la propriété de l'entrée, mise à jour, journalisation.

**Sorties initiales :** Entrée mise à jour.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/service` — C7, édition personnelle et refus de l’autre auteur. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-31 — Consultation des acteurs de la prise en charge

Priorité initiale : S (Should).

**Énoncé initial :** Le système doit permettre au Médecin de consulter les services et les médecins ayant participé à la prise en charge d'un patient affecté.

**Entrées initiales :** Identifiant patient.

**Traitement initial :** Lecture des affectations et des entrées médicales.

**Sorties initiales :** Liste des services et médecins ayant participé.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier le scénario initial avec affectation active; lecture partagée, édition limitée à l’auteur et type immuable; refus après retrait même avec JWT valide.

**Implémentation et preuve historique :** `records/service` — C7, participants et services historiques. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M6 — Journalisation et traçabilité

##### EF-32 — Collecte des événements Keycloak

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit collecter périodiquement les événements d'authentification issus de Keycloak (connexion, échec, déconnexion, expiration, événements de sécurité).

**Entrées initiales :** API Admin Keycloak.

**Traitement initial :** Requête planifiée, déduplication, enregistrement en base.

**Sorties initiales :** Logs d'authentification stockés.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier événement ancien retrouvé par filtres serveur, rôle ADMIN_SYS et refus des trois autres; préserver minimisation, identifiants uniques et chaîne métier selon le cas.

**Implémentation et preuve historique :** `audit/collector` — U7 collecte réelle isolée, droits de recette. Permanent en attente. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-33 — Journalisation des actions métier sensibles

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit journaliser toute action métier sensible (création/modification patient, consultation dossier médical, modification diagnostic/prescription/observation, affectation, changement de rôle, accès refusé).

**Entrées initiales :** Action utilisateur.

**Traitement initial :** Interception, enregistrement (utilisateur, action, ressource, résultat, horodatage, IP).

**Sorties initiales :** Log de traçabilité stocké.

**Statut :** Partiellement satisfaite. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Les actions sensibles et refus d’identités exploitables sont tracés. Les refus anonymes/JWT invalides et toutes erreurs de validation ne produisent pas systématiquement une trace métier.

**Critère d’acceptation :** Vérifier événement ancien retrouvé par filtres serveur, rôle ADMIN_SYS et refus des trois autres; préserver minimisation, identifiants uniques et chaîne métier selon le cas.

**Implémentation et preuve historique :** `users / user_audit` — C7, écritures, refus et traces retrouvées. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-34 — Consultation des logs d'authentification (Admin système)

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de consulter les logs d'authentification de tous les utilisateurs.

**Entrées initiales :** Filtres (utilisateur, date, résultat).

**Traitement initial :** Requête filtrée.

**Sorties initiales :** Liste des logs.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier événement ancien retrouvé par filtres serveur, rôle ADMIN_SYS et refus des trois autres; préserver minimisation, identifiants uniques et chaîne métier selon le cas.

**Implémentation et preuve historique :** `audit/authentication` — C7, journal, période et pagination. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-35 — Consultation des logs d'un utilisateur particulier

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de consulter les événements d'authentification d'un utilisateur particulier.

**Entrées initiales :** Identifiant utilisateur.

**Traitement initial :** Requête filtrée par utilisateur.

**Sorties initiales :** Liste des événements de cet utilisateur.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier événement ancien retrouvé par filtres serveur, rôle ADMIN_SYS et refus des trois autres; préserver minimisation, identifiants uniques et chaîne métier selon le cas.

**Implémentation et preuve historique :** `audit/authentication` — C7, filtre utilisateur avec événement ancien. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-36 — Consultation de la traçabilité métier

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de consulter la traçabilité détaillée des actions métier.

**Entrées initiales :** Filtres (utilisateur, action, ressource, date).

**Traitement initial :** Requête filtrée.

**Sorties initiales :** Liste des actions tracées.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Vérifier événement ancien retrouvé par filtres serveur, rôle ADMIN_SYS et refus des trois autres; préserver minimisation, identifiants uniques et chaîne métier selon le cas.

**Implémentation et preuve historique :** `audit/business` — C7, action, cible et résultat. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-37 — Intégrité des logs d'audit

Priorité initiale : S (Should).

**Énoncé initial :** Le système doit garantir l'intégrité des logs de traçabilité métier (protection contre la modification non autorisée).

**Entrées initiales :** — (traitement système).

**Traitement initial :** Mécanisme d'intégrité (par exemple, chaînage de hash).

**Sorties initiales :** Logs inviolables.

**Statut :** Partiellement satisfaite. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Chaîne et triggers protègent les écritures ordinaires. Le terme initial « inviolables » ne vaut pas garantie face à un administrateur SQL; absence d’ancrage externe.

**Critère d’acceptation :** Vérifier événement ancien retrouvé par filtres serveur, rôle ADMIN_SYS et refus des trois autres; préserver minimisation, identifiants uniques et chaîne métier selon le cas.

**Implémentation et preuve historique :** `migration 0005 / audit` — C7 chaîne valide. Le propriétaire SQL garde les droits DDL. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M7 — Détection d’anomalies

##### EF-38 — Analyse par règles complémentaires

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit appliquer des règles complémentaires de détection sur les logs d'authentification : échecs répétés, horaires atypiques, multiplication des tentatives, IP inhabituelles.

**Entrées initiales :** Logs d'authentification.

**Traitement initial :** Application des règles.

**Sorties initiales :** Anomalies détectées.

**Statut :** Écart accepté (SDD). **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Quatre signaux présents. Décision D-01 : seuil fixe ≥10/10 min au lieu du relatif du SDD; sévérité Haute au lieu de WARNING pour le volume. Les règles ne sont pas une vérité terrain.

**Critère d’acceptation :** Cinquième échec et dixième tentative sur bornes inclusives; LOGIN hors [08,18[ UTC; IP nouvelle selon succès antérieurs 30j; champs absents traités.

**Implémentation et preuve historique :** `detection/service` — U7, bornes. Le seuil fixe diffère de la règle relative du SDD. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-39 — Application du modèle ML

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit appliquer le modèle de Machine Learning entraîné sur les logs d'authentification pour identifier les comportements suspects.

**Entrées initiales :** Logs d'authentification.

**Traitement initial :** Extraction des caractéristiques, inférence du modèle.

**Sorties initiales :** Score d'anomalie par événement.

**Statut :** Partiellement satisfaite. **Portée :** Recette isolée, capacité non activée sur le permanent.

**Précision v2 / réalisation :** Capacité d’inférence éprouvée avec un modèle de test isolé; aucun modèle permanent actif. Pas de score fictif en l’absence d’actif.

**Critère d’acceptation :** Avec actif compatible, score=-decision_function, version et seuil 0 stockés; score>0 déclenche ML. Sans actif/incompatible, règles conservées et aucun score inventé.

**Implémentation et preuve historique :** `ml/service` — U7, v3 et score de référence, contrat quatre features. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-40 — Génération d'alertes

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit générer une alerte de sécurité lorsqu'une anomalie est détectée (par règle ou par modèle).

**Entrées initiales :** Anomalie détectée.

**Traitement initial :** Création de l'alerte (type, sévérité, utilisateur, description, horodatage).

**Sorties initiales :** Alerte enregistrée et visible par l'Admin système.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Une anomalie peut créer une alerte unique par événement/règle; compte inchangé; les origines règle et ML restent explicables.

**Implémentation et preuve historique :** `detection / alerts` — U7, trois alertes annulées et 21 cas règle seule. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-41 — Absence de désactivation automatique

Priorité initiale : M (Must).

**Énoncé initial :** Le système ne doit pas désactiver automatiquement un compte utilisateur sur la seule base d'une anomalie détectée.

**Entrées initiales :** Anomalie détectée.

**Traitement initial :** Génération d'alerte uniquement, aucune action automatique sur le compte.

**Sorties initiales :** Compte inchangé.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Une anomalie peut créer une alerte unique par événement/règle; compte inchangé; les origines règle et ML restent explicables.

**Implémentation et preuve historique :** `detection/service` — Lot 2, vérification des comptes après détection. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M8 — Gestion des alertes

##### EF-42 — Consultation des alertes (Admin système)

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de consulter la liste des alertes générées.

**Entrées initiales :** Filtres (date, sévérité, type).

**Traitement initial :** Requête filtrée.

**Sorties initiales :** Liste des alertes.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** ADMIN_SYS seul; liste paginée et détail indépendant, données absentes non fabriquées; acquittement concurrent/idempotent sans double trace.

**Implémentation et preuve historique :** `alerts/router` — C7, liste paginée et tests de rôles. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-43 — Consultation du détail d'une alerte

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de consulter le détail d'une alerte (événement source, utilisateur, règle/modèle déclencheur).

**Entrées initiales :** Identifiant alerte.

**Traitement initial :** Lecture du détail.

**Sorties initiales :** Détail de l'alerte.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** ADMIN_SYS seul; liste paginée et détail indépendant, données absentes non fabriquées; acquittement concurrent/idempotent sans double trace.

**Implémentation et preuve historique :** `alerts/repository` — C7, détail hors page avec origine, seuil et version. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-44 — Marquage d'une alerte comme traitée

Priorité initiale : S (Should).

**Énoncé initial :** Le système doit permettre à l'Admin système de marquer une alerte comme traitée (acquittement).

**Entrées initiales :** Identifiant alerte, statut.

**Traitement initial :** Mise à jour du statut, journalisation.

**Sorties initiales :** Alerte marquée traitée.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** ADMIN_SYS seul; liste paginée et détail indépendant, données absentes non fabriquées; acquittement concurrent/idempotent sans double trace.

**Implémentation et preuve historique :** `alerts/acknowledge` — C7, idempotence et audit. Concurrence initiale au Lot 3. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M9 — Tableaux de bord

##### EF-45 — Tableau de bord Admin système

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit fournir à l'Admin système un tableau de bord présentant les statistiques de sécurité et les anomalies détectées.

**Entrées initiales :** — (données agrégées).

**Traitement initial :** Agrégation des logs et alertes.

**Sorties initiales :** Indicateurs (connexions, échecs, alertes, utilisateurs actifs), graphiques.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Dashboard réel du rôle, états chargement/erreur/vide et périmètre autorisé. Les temps à 100000 logs restent une exigence ENF séparée.

**Implémentation et preuve historique :** `audit/summary / frontend` — C7, agrégats sur période et modèle actif. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-46 — Tableau de bord Admin hospitalier

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit fournir à l'Admin hospitalier un tableau de bord présentant la liste des patients et les affectations.

**Entrées initiales :** — (données agrégées).

**Traitement initial :** Lecture des patients et affectations.

**Sorties initiales :** Liste des patients, affectations.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Dashboard réel du rôle, états chargement/erreur/vide et périmètre autorisé. Les temps à 100000 logs restent une exigence ENF séparée.

**Implémentation et preuve historique :** `AdminDashboard` — Lot 6B, dashboard réel et chargement. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-47 — Tableau de bord Assistant

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit fournir à l'Assistant un tableau de bord présentant la liste des dossiers qu'il a créés et les actions possibles (création, modification, affectation).

**Entrées initiales :** — (données filtrées par créateur).

**Traitement initial :** Lecture filtrée.

**Sorties initiales :** Liste de ses dossiers.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Dashboard réel du rôle, états chargement/erreur/vide et périmètre autorisé. Les temps à 100000 logs restent une exigence ENF séparée.

**Implémentation et preuve historique :** `AdminDashboard` — Lot 6B et tests UI, périmètre personnel. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-48 — Tableau de bord Médecin

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit fournir au Médecin un tableau de bord présentant la liste de ses patients (tri par date du plus récent au plus ancien).

**Entrées initiales :** — (données filtrées par affectation).

**Traitement initial :** Lecture filtrée, tri.

**Sorties initiales :** Liste de ses patients.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recettes locales isolées et/ou permanentes citées; pas de validation hospitalière.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Dashboard réel du rôle, états chargement/erreur/vide et périmètre autorisé. Les temps à 100000 logs restent une exigence ENF séparée.

**Implémentation et preuve historique :** `DoctorDashboard` — Lot 6B, dashboard et tests UI des affectations. Voir les rapports référencés et les fiches de cas d’utilisation.

#### M10 — Réentraînement encadré du modèle

##### EF-49 — Import d'un dataset synthétique

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système d'importer un dataset synthétique au format défini (CSV) pour le réentraînement du modèle.

**Entrées initiales :** Fichier CSV.

**Traitement initial :** Validation du format, enregistrement des métadonnées (nom, taille, date, importateur).

**Sorties initiales :** Dataset enregistré, statut « importé ».

**Statut :** Partiellement satisfaite. **Portée :** Recette isolée, capacité non activée sur le permanent.

**Précision v2 / réalisation :** Import et métadonnées persistés. L’état importé est représenté par l’existence du dataset; aucune colonne status ne stocke ce mot (proposition P-03).

**Critère d’acceptation :** Sur isolé seulement : CSV à cinq colonnes, labels exclus des features, fitting réel, métriques par partition/benchmark, décision explicite et au plus un Actif; conserver l’actif en cas d’échec.

**Implémentation et preuve historique :** `ml/datasets` — Lot 2 import valide. C7 et U7 rejettent les entrées invalides. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-50 — Déclenchement du réentraînement

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit permettre à l'Admin système de déclencher un réentraînement du modèle à partir d'un dataset importé.

**Entrées initiales :** Identifiant dataset.

**Traitement initial :** Lancement du pipeline d'entraînement, journalisation.

**Sorties initiales :** Modèle entraîné, statut « entraîné ».

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recette isolée, capacité non activée sur le permanent.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Sur isolé seulement : CSV à cinq colonnes, labels exclus des features, fitting réel, métriques par partition/benchmark, décision explicite et au plus un Actif; conserver l’actif en cas d’échec.

**Implémentation et preuve historique :** `ml/train` — Lot 2, entraînement et benchmark. U7 fit synthétique en mémoire. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-51 — Affichage des indicateurs de performance

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit afficher à l'Admin système les indicateurs de performance du modèle réentraîné (accuracy sur données d'entraînement et sur données de test).

**Entrées initiales :** Identifiant modèle.

**Traitement initial :** Lecture des métriques calculées.

**Sorties initiales :** Accuracy train, accuracy test, autres métriques disponibles.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recette isolée, capacité non activée sur le permanent.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Sur isolé seulement : CSV à cinq colonnes, labels exclus des features, fitting réel, métriques par partition/benchmark, décision explicite et au plus un Actif; conserver l’actif en cas d’échec.

**Implémentation et preuve historique :** `ModelComparison` — Lot 6B, matrices et résultats backend affichés. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-52 — Validation du modèle par l'Admin système

Priorité initiale : M (Must).

**Énoncé initial :** Le système doit exiger une validation explicite de l'Admin système avant de déployer un nouveau modèle en production.

**Entrées initiales :** Identifiant modèle, action de validation.

**Traitement initial :** Mise à jour du statut du modèle, journalisation.

**Sorties initiales :** Modèle déployé ou rejeté.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recette isolée, capacité non activée sur le permanent.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Sur isolé seulement : CSV à cinq colonnes, labels exclus des features, fitting réel, métriques par partition/benchmark, décision explicite et au plus un Actif; conserver l’actif en cas d’échec.

**Implémentation et preuve historique :** `ml/decision` — Lot 2, approbation et rejet explicites, C7 refus non-admin. Voir les rapports référencés et les fiches de cas d’utilisation.

##### EF-53 — Versioning des modèles

Priorité initiale : S (Should).

**Énoncé initial :** Le système doit conserver l'historique des modèles entraînés (version, date, dataset source, métriques, statut).

**Entrées initiales :** — (traitement système).

**Traitement initial :** Enregistrement des versions.

**Sorties initiales :** Historique consultable.

**Statut :** Satisfaite dans le périmètre recetté. **Portée :** Recette isolée, capacité non activée sur le permanent.

**Précision v2 / réalisation :** Comportement initial conservé; les précisions de sécurité et le périmètre de recette bornent la satisfaction.

**Critère d’acceptation :** Sur isolé seulement : CSV à cinq colonnes, labels exclus des features, fitting réel, métriques par partition/benchmark, décision explicite et au plus un Actif; conserver l’actif en cas d’échec.

**Implémentation et preuve historique :** `ml_models` — Lot 2, historique, archivage, version v3 observée dans U7. Voir les rapports référencés et les fiches de cas d’utilisation.

### 3.2 Exigences d’interfaces externes

| ID | Exigence initiale conservée | Priorité | État / critère actuel |
| --- | --- | --- | --- |

| EI-01 | Le système doit fournir une page de connexion redirigeant vers Keycloak. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-02 | Le système doit fournir un tableau de bord Admin système avec indicateurs de sécurité et liste d'alertes. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-03 | Le système doit fournir un écran de gestion des comptes et rôles pour l'Admin système. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-04 | Le système doit fournir un écran de consultation des logs d'authentification et de traçabilité. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-05 | Le système doit fournir un écran de gestion des patients pour l'Admin hospitalier et l'Assistant. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-06 | Le système doit fournir un écran de gestion des affectations. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-07 | Le système doit fournir un écran de consultation du dossier médical pour le Médecin. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-08 | Le système doit fournir un écran d'import de dataset et de suivi du réentraînement pour l'Admin système. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-09 | L'interface doit être en français. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-10 | Le système doit s'interfacer avec Keycloak via OIDC (authentification) et Admin API (gestion comptes, événements). | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-11 | Le système doit exposer une API REST documentée (OpenAPI/Swagger). | M | Partielle : schéma OpenAPI présent, Swagger/ReDoc désactivés |

| EI-12 | Le système doit persister les données dans PostgreSQL. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-13 | Le système doit intégrer un module ML en Python (Scikit-learn) pour l'entraînement et l'inférence. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-14 | Toutes les communications client-serveur doivent utiliser HTTPS. | M | Non satisfaite sur HTTP local; obligation conservée |

| EI-15 | Les échanges API doivent utiliser le format JSON. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

| EI-16 | Les jetons doivent être transmis via l'en-tête Authorization: Bearer. | M | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |



### 3.3 Exigences non fonctionnelles

| ID | Exigence initiale conservée | Priorité | État / critère actuel |
| --- | --- | --- | --- |

| ENF-01 | Le système doit afficher les tableaux de bord en moins de 2 secondes pour un volume de 100 000 logs. | S | Non vérifiée à 100000 logs / rendu complet |

| ENF-02 | L'API doit répondre en moins de 500 ms pour les requêtes CRUD simples. | S | Partielle, quelques lectures locales seulement |

| ENF-03 | L'analyse batch des logs doit s'exécuter en moins de 5 minutes pour 100 000 événements. | S | Partielle : règles 100000 en 169,33s; batch ML complet non qualifié |

| ENF-04 | Les mots de passe doivent être gérés et hashés par Keycloak (aucun stockage en clair côté application). | M | Satisfaite localement : Keycloak |

| ENF-05 | Les JWT doivent être validés (signature, expiration, audience) à chaque requête. | M | Satisfaite dans les cas testés, incluant introspection |

| ENF-06 | Les secrets (clés, identifiants BDD) doivent être externalisés (variables d'environnement ou gestionnaire de secrets). | M | Partielle : fichiers externalisés, pas de coffre éprouvé |

| ENF-07 | Le système doit être protégé contre les vulnérabilités OWASP Top 10 (injection, XSS, CSRF, contrôle d'accès cassé). | M | Partielle : protections et HIGH résiduels |

| ENF-08 | Les logs de traçabilité métier doivent être protégés contre la modification non autorisée. | S | Partielle : protections SQL contournables par privilèges DDL |

| ENF-09 | Le système doit appliquer le principe du moindre privilège pour chaque rôle. | M | Satisfaite pour la matrice recettée |

| ENF-10 | Le dataset d'entraînement du modèle doit être synthétique (aucune donnée patient réelle). | M | Satisfaite sur les datasets contrôlés, origine future à vérifier |

| ENF-11 | Le système doit exposer un endpoint /health retournant l'état des composants. | S | Satisfaite : DB et JWKS, sans promettre tous les sous-systèmes |

| ENF-12 | Le système doit redémarrer proprement via Docker Compose sans perte de données. | M | Satisfaite sur la révision permanente recettée |

| ENF-13 | L'interface doit être utilisable sans formation préalable pour un utilisateur familier d'un navigateur. | S | Partielle : revue UI sans mesure normative d’utilisabilité |

| ENF-14 | Les messages d'erreur doivent être explicites et en français. | M | Partielle : API métier en français, erreurs proxy/IAM non exhaustives |

| ENF-15 | Le code doit être organisé en modules à faible couplage (frontend, backend, ML). | M | Satisfaite dans le périmètre d’architecture inspecté |

| ENF-16 | Le projet doit être déployable via docker compose up. | M | Satisfaite pour la révision existante avec overlay; installation neuve non requalifiée |

| ENF-17 | Le code doit être versionné sur Git avec une stratégie de branches documentée. | M | Satisfaite : branches et commits, pas de publication distante nouvelle |

| ENF-18 | L'architecture doit permettre l'ajout d'un module sans modification majeure des modules existants. | S | Non vérifiée par une extension complète nouvelle |



### 3.4 Autres exigences

| ID | Exigence initiale conservée | Priorité | État / critère actuel |
| --- | --- | --- | --- |

| EA-01 | Le système doit documenter sa politique de conservation des logs (opérationnels, sécurité, audit). | M | Documentée / présente; ne pas confondre politique et automatisation |

| EA-02 | Le système ne doit pas implémenter de suppression automatique des logs sans validation explicite. | M | Documentée / présente; ne pas confondre politique et automatisation |

| EA-03 | Le système doit documenter les mesures RGPD/HDS appliquées (pseudonymisation, minimisation, absence de données réelles). | M | Partielle : mesures documentées, pas de conformité réglementaire revendiquée |

| EA-04 | Le système doit être livré avec un README, un guide de déploiement et une documentation de sécurité. | M | Documentée / présente; ne pas confondre politique et automatisation |

| EA-05 | L'interface et la documentation doivent être en français. | M | Documentée / présente; ne pas confondre politique et automatisation |



## 4. Annexes

### A. Cas d’utilisation et critères transverses

[Fiches descriptives](../design/USE_CASES.md) et [sources/rendus UML](../design/README.md). Tous les scénarios protégés doivent vérifier le rôle backend, puis l’affectation/propriété selon la ressource; une simple interface masquée ne constitue pas un contrôle. Les erreurs ne doivent pas publier de secrets ou contenu clinique.

### B. Règles métier et acceptation de version

Créateur/auteur tirés de l’identité; quatre rôles exclusifs; affectations multiples datées et fin logique; consultation clinique partagée mais édition personnelle; journaux minimisés; acquittement = prise en charge sans diagnostic d’attaque; activation ML explicite avec référence inchangée; au plus un actif mais zéro actif autorisé. Aucun score fictif ni label de vérité terrain déduit d’une prédiction.

Une livraison est acceptée sur un périmètre défini par des tests et preuves conservés. Les validations du Lot7 ne prouvent pas ENF-01 à grande échelle, une sécurité exhaustive ou l’efficacité scientifique réelle. Les limites restent au [registre](../design/DECISIONS_ET_ECARTS.md), même lorsqu’elles sont compatibles avec la démonstration locale.

### C. Modèle et décisions

Le [dictionnaire physique](../design/DATA_DICTIONARY.md) est distinct des exigences. Les décisions historiques sont datées et les propositions P-xx sont à valider; cette SRS v2.0 est une édition documentaire proposée, pas une réduction tacite de la v1.0.
