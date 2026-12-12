# Traçabilité SRS v1.0

| Exigences | Implémentation | Vérification ou limite |
| --- | --- | --- |
| EF-01 à EF-06 | Realm Keycloak, session React et dépendance JWT FastAPI | Lot 5. Quatre rôles, PKCE, MFA, refus JWT, déconnexion et révocation. Lot 7. Jeton expiré, renouvellement, inactivité, durée maximale, OTP déjà enrôlé et rotation observés sur la pile isolée |
| EF-07 à EF-12 | Module comptes et écran ADMIN_SYS | Lot 5. Parcours connecté, conflits, rôles invalides et refus. Lot 7. Pannes simulées, statut à réconcilier et compensation. Réconciliation durable ouverte |
| EF-13 à EF-18 | Dossiers administratifs, propriété backend, recherche et pagination | Recette Lot 4 avec deux assistants, création par les deux rôles autorisés, tests croisés et champs administratifs vérifiés |
| EF-19 à EF-23 | Affectations multiples, remplacement transactionnel, fin logique et historique | Recette Lot 4. Concurrence, rollback sur doublon et retrait sans perte de données |
| EF-24 à EF-31 | Dossier clinique, historique partagé, auteur et affectation active | Recette Lot 4 avec trois médecins. Tri, trois types d’entrée, modification personnelle et refus après retrait avec JWT valide |
| EF-32 à EF-33 | Collecte des événements Keycloak | Droit `view-events` requis sur un realm existant. Voir la recette du Lot 1 |
| EF-34 à EF-37 | Journaux filtrés et paginés par PostgreSQL, audit chaîné | Événement ancien retrouvé, filtres combinés et intégrité vérifiés en recette |
| EF-38 à EF-41 | Règles, inférence et génération des alertes | Recette Lot 2. Arbitrage utilisateur Lot7B.2 : seuil fixe 10/10 minutes conservé, écart au relatif du SDD documenté |
| EF-42 à EF-44 | Liste des alertes filtrée, détail dédié et acquittement atomique | Recette Lot 3. Détail hors page, concurrence, trace unique et refus aux trois autres rôles |
| EF-45 | Dashboard ADMIN_SYS alimenté par des agrégats serveur | Recette Lot 3 sur période de test couvrant plusieurs pages et modèle de test v3 |
| EF-46 à EF-48 | Tableaux de bord hospitaliers et médicaux | Parcours existants. Cette recette ne revalide pas leurs exigences métier |
| EF-49 à EF-53 | CSV numérique synthétique, Isolation Forest, métriques et validation | Import, réentraînement et approbation par API. Les métriques restent propres au dataset synthétique |

Le [rapport du Lot 7](FINAL_ACCEPTANCE_REPORT.md#traçabilité-des-53-exigences-fonctionnelles) détaille chaque EF-01 à EF-53, les preuves rejouées, les preuves historiques et la couverture ENF.

## État de préparation permanente — Lot 7B

La restauration vérifiée, la migration de copie `0007_ml` vers `0009_security_views` et le contrôle `alembic check` ne valent pas recette permanente. Le login administrateur TOTP n’a pas été validé sur la copie lors de la reprise, et l’accès Admin REST après scope `kc-admin-api` n’a pas été confirmé. En conséquence EF-01 à EF-06 (authentification/session/MFA) et EF-32 à EF-33 (collecte Keycloak sur le realm cloné) restent des gates non validées pour la nouvelle version permanente. Aucune migration permanente n’a été lancée. Voir [PERMANENT_DEPLOYMENT_VALIDATION.md](PERMANENT_DEPLOYMENT_VALIDATION.md).

Actualisation Lot 7B.1 : les gates Keycloak de la copie sont désormais vérifiées par `frontend/integration/keycloak-lot7b.mjs` (enrôlement et MFA existant des deux rôles administrateurs, refus OTP, opérations comptes, révocation et collecte disponible), sondes Admin REST 401/200/403 et contrôle du retrait des identités temporaires. Les anciennes observations d’échec sont conservées comme historique; elles ont été levées sur la copie. Cela ne constitue pas une recette permanente des EF-01 à EF-12 ni EF-32 à EF-33.

## Recette permanente locale — Lot 7B.2

| Périmètre | Preuve permanente | Limite |
| --- | --- | --- |
| EF-01 à EF-12 | `auth.mjs`, quatre rôles, OIDC/PKCE, MFA et cycle de vie des comptes; identités/credentials initiaux inchangés | Réconciliation durable ouverte; matrice exhaustive des sessions conservée dans preuves isolées Lot7 |
| EF-13 à EF-31 | Scénario `PHS_TEST_BUSINESS_LOT4=1`, 1 test réussi sans échec; création/propriété/affectations/contenu partagé/retrait et refus | Données synthétiques locales uniquement |
| EF-32 à EF-37 | view-events + audience/scope; collecte réelle, IDs distincts, intégrité valide avant/après redémarrage | Rétention/archivage non nouvellement validés |
| EF-38 à EF-45 | Alertes par règles et dashboard réels; statut collecte disponible dans Chromium | Aucun modèle actif; règle fixe 10/10 minutes conservée par décision utilisateur, écart SDD |
| EF-46 à EF-48 | Quatre espaces ouverts par le scénario connecté | Ergonomie normative non mesurée |
| EF-49 à EF-53 | Zéro modèle/dataset permanent vérifié, absence de score fictif | Cycle ML déjà validé sur isolé; aucun entraînement/activation permanent dans ce lot |
| ENF persistance/déploiement | stop/up sans perte : 9 patients fictifs, 6 affectations, 3 entrées médicales, 8 comptes; 0009, health sains | HTTP loopback uniquement; HIGH et mesure JVM résiduels |

Le [rapport permanent](PERMANENT_DEPLOYMENT_VALIDATION.md) remplace l’état « migration non commencée » des checkpoints historiques. La pile de recette ne fournit aucune donnée à la base permanente. La conformité hospitalière réelle et l’exposition publique ne sont pas établies.

## Lot8A — documentation

Les [guides techniques](README.md) relient les contrats et permissions actuels aux sources et aux preuves de recette existantes. L’[inventaire](DOCUMENTATION_INVENTORY.md) signale les divergences SRS/SDD et documents historiques. Cette réorganisation documentaire n’ajoute aucune validation d’exigence fonctionnelle ou non fonctionnelle.

## Lot8B — correspondance individuelle SRS v2.0

Les statuts ci-dessous qualifient les preuves locales existantes. Ils ne constituent pas une nouvelle recette, et les critères v2/clarifications proposées restent soumis à validation documentaire. Les champs initiaux sont conservés dans la [SRS éditable](specifications/SRS_PHS-DIA_v2.0.md) et son [JSON](specifications/v2/requirements.json). Les [fiches UC](design/USE_CASES.md) et le [registre](design/DECISIONS_ET_ECARTS.md) donnent les limites; les lignes de preuve historiques ci-dessus restent intactes.

| ID et objet initial | État documentaire | Source/preuve historique |
| --- | --- | --- |
| EF-01 — Connexion via Keycloak | Satisfaite dans le périmètre recetté | `auth / session` — C7, requête code et défi S256 |
| EF-02 — Déconnexion | Satisfaite dans le périmètre recetté | `auth / session` — C7, accès protégé dans deux onglets après logout |
| EF-03 — Validation du JWT | Satisfaite dans le périmètre recetté | `core/security` — U7 et C7, JWT invalides refusés |
| EF-04 — MFA pour Admin système et Admin hospitalier | Satisfaite dans le périmètre recetté | `realm Keycloak` — C7 et recette session, enrôlement puis OTP |
| EF-05 — Redirection des utilisateurs non authentifiés | Satisfaite dans le périmètre recetté | `ConnectedWorkspace` — C7, redirection OIDC et accès anonyme 401 |
| EF-06 — Gestion des sessions expirées | Partiellement satisfaite | `auth/session` — Recettes session, expiration, renouvellement et inactivité |
| EF-07 — Création de compte | Satisfaite dans le périmètre recetté | `users / Keycloak` — C7, création 201 et première connexion |
| EF-08 — Modification de compte | Partiellement satisfaite | `users/service` — C7 profil et U7 panne de commit. Reprise durable ouverte |
| EF-09 — Désactivation de compte | Satisfaite dans le périmètre recetté | `users/status` — C7, ancien jeton 401 |
| EF-10 — Déblocage de compte | Satisfaite dans le périmètre recetté | `users/status` — C7, compte réactivé et ancien jeton toujours rejeté |
| EF-11 — Attribution de rôle | Satisfaite dans le périmètre recetté | `users / Keycloak` — C7, changement de rôle et refus de la session précédente |
| EF-12 — Consultation des rôles | Satisfaite dans le périmètre recetté | `UsersPage` — Lot 5, rôles affichés et rapprochés du contrôle backend |
| EF-13 — Création d'un dossier administratif patient | Satisfaite dans le périmètre recetté | `patients` — C7, formulaire assistant et API hospitalière |
| EF-14 — Modification d'un dossier administratif | Satisfaite dans le périmètre recetté | `patients/service` — C7, propriétaire autorisé, refus croisés |
| EF-15 — Consultation des patients (Admin hospitalier) | Satisfaite dans le périmètre recetté | `patients/repository` — C7, nom, prénom, UUID et neuf résultats paginés |
| EF-16 — Consultation des dossiers créés (Assistant) | Satisfaite dans le périmètre recetté | `patients/service` — C7, deux assistants, périmètres distincts |
| EF-17 — Consultation des informations administratives | Satisfaite dans le périmètre recetté | `patients/schemas` — C7, lecture et vérification de projection administrative |
| EF-18 — Consultation des affectations d'un patient | Satisfaite dans le périmètre recetté | `assignments` — C7, historique autorisé et refus hors périmètre |
| EF-19 — Affectation d'un patient à un ou plusieurs services | Satisfaite dans le périmètre recetté | `assignments/service` — C7, deux services et collision concurrente 201/409 |
| EF-20 — Affectation d'un patient à un ou plusieurs médecins | Satisfaite dans le périmètre recetté | `assignments/service` — C7, deux médecins, auto-affectation refusée |
| EF-21 — Modification des affectations | Satisfaite dans le périmètre recetté | `assignments/service` — C7, remplacement, rollback du doublon, type invalide |
| EF-22 — Retrait d'une affectation | Satisfaite dans le périmètre recetté | `assignments/service` — C7, retrait logique et perte d’accès |
| EF-23 — Historique des affectations | Satisfaite dans le périmètre recetté | `assignments/repository` — C7, début, fin et lien clos consultable |
| EF-24 — Consultation de la liste des patients (Médecin) | Satisfaite dans le périmètre recetté | `records/patients` — C7, tri et retrait immédiat à la requête suivante |
| EF-25 — Consultation d'un dossier médical | Satisfaite dans le périmètre recetté | `records/service` — C7, deux médecins autorisés et refus tiers |
| EF-26 — Consultation de l'historique médical | Satisfaite dans le périmètre recetté | `records/repository` — C7, historique partagé conservé après retrait |
| EF-27 — Ajout d'un diagnostic | Satisfaite dans le périmètre recetté | `records/entries` — C7, diagnostic et auteur authentifié |
| EF-28 — Ajout d'une prescription | Satisfaite dans le périmètre recetté | `records/entries` — C7, prescription |
| EF-29 — Ajout d'une observation médicale | Satisfaite dans le périmètre recetté | `records/entries` — C7, observation ajoutée depuis le formulaire |
| EF-30 — Modification des données médicales | Satisfaite dans le périmètre recetté | `records/service` — C7, édition personnelle et refus de l’autre auteur |
| EF-31 — Consultation des acteurs de la prise en charge | Satisfaite dans le périmètre recetté | `records/service` — C7, participants et services historiques |
| EF-32 — Collecte des événements Keycloak | Satisfaite dans le périmètre recetté | `audit/collector` — U7 collecte réelle isolée, droits de recette. Permanent en attente |
| EF-33 — Journalisation des actions métier sensibles | Partiellement satisfaite | `users / user_audit` — C7, écritures, refus et traces retrouvées |
| EF-34 — Consultation des logs d'authentification (Admin système) | Satisfaite dans le périmètre recetté | `audit/authentication` — C7, journal, période et pagination |
| EF-35 — Consultation des logs d'un utilisateur particulier | Satisfaite dans le périmètre recetté | `audit/authentication` — C7, filtre utilisateur avec événement ancien |
| EF-36 — Consultation de la traçabilité métier | Satisfaite dans le périmètre recetté | `audit/business` — C7, action, cible et résultat |
| EF-37 — Intégrité des logs d'audit | Partiellement satisfaite | `migration 0005 / audit` — C7 chaîne valide. Le propriétaire SQL garde les droits DDL |
| EF-38 — Analyse par règles complémentaires | Écart accepté (SDD) | `detection/service` — U7, bornes. Le seuil fixe diffère de la règle relative du SDD |
| EF-39 — Application du modèle ML | Partiellement satisfaite | `ml/service` — U7, v3 et score de référence, contrat quatre features |
| EF-40 — Génération d'alertes | Satisfaite dans le périmètre recetté | `detection / alerts` — U7, trois alertes annulées et 21 cas règle seule |
| EF-41 — Absence de désactivation automatique | Satisfaite dans le périmètre recetté | `detection/service` — Lot 2, vérification des comptes après détection |
| EF-42 — Consultation des alertes (Admin système) | Satisfaite dans le périmètre recetté | `alerts/router` — C7, liste paginée et tests de rôles |
| EF-43 — Consultation du détail d'une alerte | Satisfaite dans le périmètre recetté | `alerts/repository` — C7, détail hors page avec origine, seuil et version |
| EF-44 — Marquage d'une alerte comme traitée | Satisfaite dans le périmètre recetté | `alerts/acknowledge` — C7, idempotence et audit. Concurrence initiale au Lot 3 |
| EF-45 — Tableau de bord Admin système | Satisfaite dans le périmètre recetté | `audit/summary / frontend` — C7, agrégats sur période et modèle actif |
| EF-46 — Tableau de bord Admin hospitalier | Satisfaite dans le périmètre recetté | `AdminDashboard` — Lot 6B, dashboard réel et chargement |
| EF-47 — Tableau de bord Assistant | Satisfaite dans le périmètre recetté | `AdminDashboard` — Lot 6B et tests UI, périmètre personnel |
| EF-48 — Tableau de bord Médecin | Satisfaite dans le périmètre recetté | `DoctorDashboard` — Lot 6B, dashboard et tests UI des affectations |
| EF-49 — Import d'un dataset synthétique | Partiellement satisfaite | `ml/datasets` — Lot 2 import valide. C7 et U7 rejettent les entrées invalides |
| EF-50 — Déclenchement du réentraînement | Satisfaite dans le périmètre recetté | `ml/train` — Lot 2, entraînement et benchmark. U7 fit synthétique en mémoire |
| EF-51 — Affichage des indicateurs de performance | Satisfaite dans le périmètre recetté | `ModelComparison` — Lot 6B, matrices et résultats backend affichés |
| EF-52 — Validation du modèle par l'Admin système | Satisfaite dans le périmètre recetté | `ml/decision` — Lot 2, approbation et rejet explicites, C7 refus non-admin |
| EF-53 — Versioning des modèles | Satisfaite dans le périmètre recetté | `ml_models` — Lot 2, historique, archivage, version v3 observée dans U7 |
