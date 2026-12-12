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
