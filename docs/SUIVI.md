# Suivi de la mission finale PHS-DIA

- [x] Checkpoint du Lot 2 et restauration du frontend dans `e860eaa`.
- [x] Branche d’intégration `feat/complete-business-security-ml`.
- [x] Reconstruction des images Docker et test Keycloak sur une pile isolée.
- [x] Patients, affectations, dossiers médicaux et raccordement des pages existantes.
- [x] Journal métier chaîné, collecte Keycloak, règles et alertes.
- [x] CSV synthétique, Isolation Forest, inférence et décisions sur les versions.
- [x] Documentation, scénario de démonstration et matrice SRS.
- [x] CI GitHub consultée en lecture seule. La PR nº 4 est ouverte et ne présente aucun contrôle pour `161cb5f`.
- [ ] Realm préexistant `phs-dia-dev`. Attribuer au compte de service de `phs-api` le rôle client `realm-management / view-events`. La pile isolée avec import neuf a validé la collecte.

Les références SRS et SDD ont été relues à partir de leur extraction locale. Le SRS régit les permissions. La validation locale a couvert les quatre rôles, le JWT et le TOTP, les opérations métier et ML, les migrations, les 11 tests frontend et les 6 tests backend.

## Reprise après redémarrage

- Pile permanente saine sur le port 8080 et migration `0007_ml` à la tête.
- Le compte de service existant reçoit toujours HTTP 403 sur la lecture des événements. La commande documentée permet d’attribuer et de vérifier le droit avec un jeton d’administration autorisé.


## Sessions Keycloak

- Le realm permanent est lié au flux `PHS navigateur SSO`. Le flux précédent est conservé.
- Le formulaire conserve le contrôle TOTP des deux rôles administrateurs. Le cookie SSO permet de reprendre l’authentification et la route sans formulaire à chaque rechargement.
- Les jetons restent en mémoire. Le renouvellement est partagé entre les requêtes concurrentes et un onglet laissé inactif ne prolonge pas la session.

## Finalisation de l’application

- Lot 1 · [Validation de la collecte Keycloak](KEYCLOAK_AUDIT_VALIDATION.md).
- Lot 2 · [Validation des règles et d’Isolation Forest](DETECTION_ML_VALIDATION.md) au commit `ba1fb76`.
- Lot 3 · [Validation de l’audit, des alertes et du dashboard ADMIN_SYS](AUDIT_ALERTS_DASHBOARD_VALIDATION.md) sur la pile isolée avec le volume du Lot 2.
- Décision en attente sur la fenêtre et la population de référence du seuil de volume relatif du SDD.
- Lot 4 · [Validation des modules hospitaliers EF-13 à EF-31](BUSINESS_MODULES_VALIDATION.md) sur la pile isolée, avec sept comptes de rôle et données fictives. Aucune migration supplémentaire.
- Lot 5 · [Validation globale de sécurité](SECURITY_VALIDATION.md). Durcissement API, proxy et JWT, corrections ciblées de dépendances et limites avant déploiement.
- Lot 6 · [Interfaces et thème Keycloak validés](UI_UX_FINALIZATION.md) au commit `1a6f028`.
- Lot 7 · [Recette finale isolée, risques et procédure de mise en service](FINAL_ACCEPTANCE_REPORT.md). Projet permanent arrêté et mise à jour soumise à autorisation explicite.

## Lot 7B — reprise contrôlée

- [x] Sauvegarde permanente et restauration de contrôle revalidées par empreintes; base restaurée et contrôles d’intégrité décrits dans [PERMANENT_DEPLOYMENT_VALIDATION.md](PERMANENT_DEPLOYMENT_VALIDATION.md).
- [x] Corrections ciblées de dépendances et demande de scope Keycloak `kc-admin-api` préparées dans le worktree.
- [ ] Gate bloquante : prouver le login OIDC/PKCE avec TOTP et l’accès Admin REST `view-events` sur la copie restaurée. Le navigateur a échoué au TOTP et l’appel `/events` après scope n’a pas été atteint.
- [ ] Aucun changement permanent, migration ou activation modèle effectué. La pile permanente est restée arrêtée.
- [ ] Reprendre la qualification des avis dépendances, puis refaire les gates ci-dessus et une restauration de contrôle fraîche avant toute mise à jour permanente.
- [x] Seuil fixe actuel de 10 tentatives/10 minutes conservé; proposition relative du SDD non activée, arbitrage documenté en attente.

### Lot 7B.1 — contrôles Keycloak résolus sur la copie

- [x] Cause du rejet TOTP corrigée dans l’export de recette (UTF-8 interne → Base32), sans modifier les credentials ni le MFA. Les deux rôles administrateurs passent enrôlement et connexion déjà enrôlée; mauvais codes refusés.
- [x] Scope/audience Admin REST vérifiés : sans scope 401, avec scope 200; opération hors droits 403. Gestion des comptes et collecte réelle vers PostgreSQL/dashboard passent.
- [x] Compte temporaire de récupération supprimé par Admin REST, utilisateurs et sessions master à zéro.
- [ ] Reprise de la mise en service permanente en attente de validation; aucune migration ni modification permanente dans cette intervention.
