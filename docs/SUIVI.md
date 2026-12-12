# Suivi de la mission finale PHS-DIA

État courant après Lot 7B.2 : nouvelle révision permanente locale `phs-dia-dev-7b2` en fonctionnement sur http://localhost:8080, volume permanent conservé, Keycloak 26.8.2 et Alembic 0009. Aucun modèle actif. Les indications antérieures ci-dessous constituent le suivi historique. Voir [rapport permanent](PERMANENT_DEPLOYMENT_VALIDATION.md).

- [x] Checkpoint du Lot 2 et restauration du frontend dans `e860eaa`.
- [x] Branche d’intégration `feat/complete-business-security-ml`.
- [x] Reconstruction des images Docker et test Keycloak sur une pile isolée.
- [x] Patients, affectations, dossiers médicaux et raccordement des pages existantes.
- [x] Journal métier chaîné, collecte Keycloak, règles et alertes.
- [x] CSV synthétique, Isolation Forest, inférence et décisions sur les versions.
- [x] Documentation, scénario de démonstration et matrice SRS.
- [x] CI GitHub consultée en lecture seule. La PR nº 4 est ouverte et ne présente aucun contrôle pour `161cb5f`.
- [x] Realm permanent : `realm-management/view-events` attribué à `phs-api`, scope kc-admin-api configuré et collecte permanente validée au Lot7B.2.

Les références SRS et SDD ont été relues à partir de leur extraction locale. Le SRS régit les permissions. La validation locale a couvert les quatre rôles, le JWT et le TOTP, les opérations métier et ML, les migrations, les 11 tests frontend et les 6 tests backend.

## Historique — reprise après redémarrage avant finalisation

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
- Arbitrage utilisateur Lot7B.2 : conserver le seuil fixe 10/10 minutes; la règle relative du SDD reste non activée et cet écart est documenté.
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

## Lot 7B.2 — mise en service locale

- [x] Sauvegarde initiale identique au permanent arrêté : 2061 fichiers comparés, empreintes et restauration vérifiées.
- [x] Keycloak 26.8.2, thème, scope administratif et view-events déployés, identité temporaire retirée; credentials originaux inchangés.
- [x] Images backend/frontend validées réutilisées, migration 0009 et Alembic check propres.
- [x] Chromium quatre rôles, MFA, parcours Lot4, RBAC/ABAC et cycle de vie des comptes : succès en 68,02 s. Aucun entraînement.
- [x] Collecte, déduplication, intégrité, alertes par règles et persistance après redémarrage vérifiées.
- [x] Anciens conteneurs et tous les temporaires conservés arrêtés. Seule la nouvelle révision permanente reste active.
- [x] Arbitrage utilisateur appliqué : seuil fixe 10/10 minutes; écart au relatif du SDD documenté.
- [ ] Aucun modèle permanent actif : fonctionnement par règles, décision ML future distincte.
- [ ] HIGH des images/JAR, mitigation JDK provisoire, réconciliation durable et actualisation du statut de collecte restent documentés. Aucune validation d’exposition publique.
- [ ] Revue utilisateur finale puis autorisation du Lot8.

## Lot8A — documentation technique

Lot7B.2 validé par l’utilisatrice au commit `50ad8e1`. README réorganisé, [index documentaire](README.md), [inventaire](DOCUMENTATION_INVENTORY.md) et six guides techniques créés. Les rapports et artefacts historiques sont conservés. Voir [LOT8_CHECKPOINT](../LOT8_CHECKPOINT.md) pour le guide utilisateur, les UML, le dossier scientifique et la démonstration restant à produire. Aucun contrôle applicatif relancé, aucune modification du permanent ni entraînement dans ce lot documentaire.

## Lot8B — spécifications et conception

Lot8A validé au commit `5073aec`. SRS/SDD v2.0 éditables et PDF, 28 sources PlantUML/SVG, 14 fiches UC, dictionnaire des neuf tables et registre d’écarts produits. Les exigences initiales et preuves historiques restent conservées; aucune modification fonctionnelle ou nouvelle validation applicative. Voir [validation de conception](DESIGN_DOCUMENTATION_VALIDATION.md). Les propositions P-01 à P-07 restent à valider.
