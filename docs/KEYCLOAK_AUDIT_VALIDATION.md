# Validation de la collecte Keycloak et de l’audit

## Périmètre et état initial

Recette du 11 décembre 2026 sur `feat/application-finalization`, créée depuis `feat/complete-business-security-ml` à `2c5f9e6`. Le worktree séparé est `/tmp/phs-dia-lot1`. Le répertoire initial reste sur `experiment/ml-behavioral-ip`, avec les rapports et livrables ML non suivis inchangés. Les quatre conteneurs `phs-dia-dev` étaient arrêtés à l’inventaire. Leurs volumes, comptes, mots de passe, MFA, realm et fichiers d’environnement ont été laissés intacts.

Le projet Compose `phs-dia-lot1` utilise le port hôte `127.0.0.1:18881`, les réseaux `phs-dia-lot1_data` et `phs-dia-lot1_edge`. L’adresse du proxy de confiance est `172.29.193.10` sur le réseau `172.29.193.0/24`. Deux volumes ont été conservés, `phs-dia-lot1_postgres-data` et `phs-dia-lot1_retry_postgres-data`. Le second a fourni un realm neuf pour reprendre le parcours d’enrôlement après l’échec d’un sélecteur Chromium. Le premier test a bien produit au moins un échec de connexion, mais l’attente d’un identifiant HTML d’erreur ne convenait pas au thème rendu. Le test attend maintenant la réponse du formulaire, puis contrôle les événements en API.

Au départ, 11 Gio de RAM et 46 Gio de disque étaient disponibles, sur une machine à huit threads logiques. Relevé ponctuel en recette, environ 760 Mio pour Keycloak, 151 Mio pour FastAPI, 60 Mio pour PostgreSQL et 8 Mio pour Nginx. Les bases `phs_app` et `phs_iam` occupaient respectivement environ 8 Mio et 13 Mio. Les images, les deux volumes et les réseaux isolés restent disponibles pour reproduire la recette. Les quatre conteneurs isolés ont été arrêtés en fin de validation. Un inventaire final a confirmé que ceux de `phs-dia-dev` étaient toujours à l’arrêt.

## Corrections et fichiers

- [Collecteur](../backend/app/modules/audit/collector.py) et [route de statut](../backend/app/modules/audit/router.py). Après une collecte échouée, le statut bascule immédiatement à indisponible en conservant l’horodatage de la dernière réussite. Auparavant, le statut reposait uniquement sur cette date et pouvait rester vert jusqu’à trois minutes après un échec. Une réussite vide actualise la date. Une tentative qui n’acquiert pas le verrou reste sans effet sur le résultat publié.
- [Requête d’audit](../backend/app/modules/audit/repository.py). L’API renvoie explicitement le type Keycloak `kind`, en plus du libellé traduit. Aucun champ `details` n’est importé.
- [Client sécurité](../frontend/src/api/securityBackend.ts), [espace connecté](../frontend/src/app/ConnectedWorkspace.tsx) et [tableau de bord](../frontend/src/pages/dashboard/SecurityDashboard.tsx). Affichage de la dernière collecte réussie et actualisation manuelle. L’actualisation n’ajoute pas de renouvellement périodique des jetons en onglet inactif. Dans le périmètre testé, l’indicateur reflète le dernier résultat au chargement ou après l’action d’actualisation.
- [Tests du collecteur](../backend/tests/test_audit_collector.py), [sonde de recette Docker](../backend/tests/audit_stack_probe.py), [parcours Chromium](../frontend/integration/auth.mjs) et [surcharge Compose](../infra/qa/compose.audit.yaml).

## Résultats observés

| Vérification | Résultat |
|---|---|
| Realm et clients | Realm `phs-dia` importé, `phs-web` et `phs-api` résolus, événements utilisateurs activés. Le navigateur a exécuté Authorization Code/PKCE et les parcours TOTP des deux rôles administrateurs. |
| Rôles du service account | Mappings directs `realm-management` : `manage-users`, `view-realm`, `view-events`. Le rôle ajouté par le provisionnement est seulement `view-events`. Aucun `realm-admin` attribué à `phs-api`. |
| Reproduction du 403 | Retrait temporaire de `view-events` sur le compte de service de recette et obtention d’un nouveau jeton. Keycloak retourne 403. Le collecteur remonte 503, marque la collecte indisponible et garde la date précédente. Rétablissement du seul rôle avec le script, vérification HTTP 200 et reprise. Deux appels au provisionnement laissent les mappings identiques. Ce résultat reproduit une cause du 403 documenté, sans diagnostiquer le realm permanent arrêté. |
| IP et trajet navigateur | Les lignes observées depuis le navigateur ont pour IP `172.29.193.1`, le pair du proxy dans cette topologie locale. Nginx transmet l’adresse du pair au Keycloak qui fait confiance au proxy dédié. Cette IP de pont ne représente pas une mesure sur un déploiement externe. |
| Événements | 16 `LOGIN`, 4 `LOGIN_ERROR` et 2 `LOGOUT` en base après le parcours. Les quatre rôles ont un `LOGIN` vérifié par API. Parmi les 4 erreurs, trois sont rattachées au médecin de test et une est anonyme. L’interface affiche les échecs et le dashboard expose la date de réussite. Le test vérifie aussi le refus 403 de l’API d’audit au médecin. |
| Identifiant, horodatage, confidentialité | Valeurs de l’instantané Keycloak identiques aux lignes PostgreSQL sur les six champs normalisés, y compris le sujet absent. Le navigateur a validé ID, date lisible, type, IP présente quand attendue, source `Keycloak` et un schéma limité. La base de collecte possède ID, UTC, sujet, type, IP, code d’erreur et score optionnel. Les mots de passe, valeurs TOTP, jetons et le champ libre `details` sont hors de ce contrat. |
| Recouvrement et déduplication | Au premier instantané réussi, 106 événements source ont été comparés à 107 lignes SQL. Seul un `CLIENT_LOGIN` technique supplémentaire était arrivé. Après la reprise IAM, un instantané de 117 événements a été comparé à 118 lignes SQL. Les totaux utilisateur sont restés 16 connexions, 4 échecs et 2 déconnexions. Sur deux cycles rapprochés, les événements utilisateur sont stables et tous les ID sont distincts. Les demandes de jetons du collecteur produisent elles-mêmes de nouveaux `CLIENT_LOGIN`. Le test distingue ces événements réels d’une réinsertion. |
| Panne et reprise IAM | Arrêt du seul Keycloak de recette. Collecteur 503 et état indisponible. Après redémarrage, le contrôle immédiat a rencontré la phase d’initialisation, puis la sonde a confirmé le retour à HTTP 200. |
| Migrations et intégrité | Tête isolée `0008_ml_evaluation`, `alembic check` sans divergence. Clé primaire d’authentification, unicité événement/règle, unicité de la position d’audit et unique actif vérifiés. Chaîne valide avec 11 écritures, tentative UPDATE rejetée sur la table d’audit et transaction annulée. Les logs d’authentification et le journal métier sont distincts. |

Tests exécutés : **3 tests Python d’audit réussis**, **11 tests frontend réussis**, **1 parcours Chromium connecté réussi** (92 s), build connecté Docker réussi. Le lint a initialement signalé l’usage implicite de `setTimeout` dans le nouveau test. L’attente utilise maintenant l’import explicite de `node:timers/promises`. Le lint et le contrôle TypeScript réussissent après correction. Les suites de fitting et d’approbation ML sont restées désactivées.

## Isolation Forest et limites du lot

**Recette isolée : aucun modèle actif**. Le test SQL a confirmé l’absence de ligne `Actif` dans `ml_models`. Version et dataset associé sont donc sans objet pour cette base. **Permanent : version, dataset et état effectifs inconnus**, la pile n’a pas été démarrée ni interrogée. Les migrations ne créent pas d’actif par défaut.

Le contrat de l’application associe l’ordre `failures, attempts, hour, unusual_ip` au CSV et à la matrice d’inférence. SQL compte les tentatives et échecs sur dix minutes, utilise l’heure UTC, et détermine l’IP inhabituelle à partir des succès strictement antérieurs dans les trente jours précédents. Le CSV préagrégé ne permet pas de vérifier son contenu temporel ligne par ligne. La recette actuelle reconstructible est `unsupervised-v2`, Scikit-learn 1.8.0, 100 arbres, `max_samples=auto`, contamination 0,15, graine 42 et un thread. Une version non migrée au niveau métadonnées peut porter la recette `legacy-v1`. Le score vaut `-decision_function`, alerte si strictement supérieur à 0. Avec l’actif absent, aucun score ML réel ne pouvait être produit en recette. Aucun entraînement ou changement d’actif dans ce lot. [Pipeline](../backend/app/modules/ml/pipeline.py) · [Inférence](../backend/app/modules/ml/service.py) · [Features SQL](../backend/app/modules/detection/service.py)

Une absence totale de nouvelles lignes est testée avec une réponse IAM vide simulée sur PostgreSQL réel. Un cycle réel avec peu d’activité peut ajouter un `CLIENT_LOGIN` de service. Les collectes très tardives, la rotation de pages pendant des écritures concurrentes et le déploiement multi-worker restent hors des preuves de ce lot.

## Reproduction isolée

Depuis le worktree applicatif, préparer un fichier local **hors dépôt**, mode 600, par exemple `/tmp/phs-dia-lot1.env`. Ne pas relire ou copier le `.env` permanent. Définir les valeurs suivantes et générer des secrets distincts avec `openssl rand -hex 24`.

- `POSTGRES_PASSWORD`, `PHS_DB_PASSWORD`, `KEYCLOAK_DB_PASSWORD`, `KEYCLOAK_CLIENT_SECRET`, `PHS_ADMIN_PASSWORD` et `KC_BOOTSTRAP_ADMIN_PASSWORD`.
- `PHS_PUBLIC_ORIGIN=http://localhost:18881`, `PHS_BIND_PORT=18881`, `PHS_ADMIN_USERNAME=lot1-admin`, `PHS_ADMIN_EMAIL=lot1-admin@example.test`, `KC_BOOTSTRAP_ADMIN_USERNAME=lot1-realm-admin`.
- `PHS_LOT1_VOLUME` facultatif. Utiliser un nouveau nom à chaque recette Chromium nécessitant l’enrôlement initial et conserver l’ancien volume.

```sh
lot1() {
  docker compose --env-file /tmp/phs-dia-lot1.env -f compose.yaml \
    -f infra/qa/compose.audit.yaml -p phs-dia-lot1 "$@"
}
lot1 config --quiet
lot1 up --build --wait --wait-timeout 240
lot1 exec -T backend alembic current
lot1 exec -T backend alembic check
(cd frontend && npm ci && npx playwright install --no-shell chromium)
PHS_TEST_AUDIT=1 node --env-file=/tmp/phs-dia-lot1.env --test frontend/integration/auth.mjs
docker cp backend/tests phs-dia-lot1-backend-1:/tmp/lot1-tests
lot1 exec -T backend python -m unittest discover -s /tmp/lot1-tests -p 'test_audit*.py' -v
(
  set -a
  . /tmp/phs-dia-lot1.env
  set +a
  docker cp backend/tests/audit_stack_probe.py phs-dia-lot1-backend-1:/tmp/audit_stack_probe.py
  docker exec -e PYTHONPATH=/srv -e KC_BOOTSTRAP_ADMIN_USERNAME \
    -e KC_BOOTSTRAP_ADMIN_PASSWORD phs-dia-lot1-backend-1 python /tmp/audit_stack_probe.py
)
lot1 stop
lot1 ps -a
```

La sonde retire temporairement le seul droit d’événements puis le rétablit dans un bloc de récupération. Elle refuse une origine ou un compte applicatif différent de la recette ciblée. Elle doit rester sur la pile isolée. La coupure de Keycloak peut être reproduite avec `lot1 stop keycloak`, une vérification du collecteur dans le backend, puis `lot1 up --wait`. Après le redémarrage, attendre une réponse effective 200 de l’API Keycloak et un cycle réussi, car l’état du conteneur seul ne prouve pas la disponibilité IAM.

## Reproduction permanente sans perte de données

Lorsque la pile permanente est déjà en service et qu’une intervention est autorisée, utiliser son répertoire et son fichier d’environnement existants. Relever `docker compose -p phs-dia-dev exec -T backend alembic current` et comparer à `0008_ml_evaluation`. Si le schéma est ancien, traiter la sauvegarde et l’application de la migration dans une opération distincte. Pour connaître l’actif sans exposer le CSV, un opérateur autorisé peut relever en lecture seule `version`, `dataset_id`, statut et métadonnées de recette/contrat/seuil de la ligne `Actif` et les rapprocher du modèle affiché.

Si la lecture d’événements par le service account est effectivement refusée, ouvrir la console d’administration Keycloak avec une session d’administration autorisée. Choisir le realm `phs-dia`, puis **Clients → phs-api → Service account roles → Assign role**. Filtrer les rôles par client, sélectionner **realm-management / view-events** et attribuer uniquement ce rôle. Alternative avec le provisionnement existant et un jeton d’administration autorisé fourni uniquement par stdin :

```sh
read -r -s phs_admin_token
printf '%s\n' "$phs_admin_token" |
  docker compose -p phs-dia-dev exec -T backend python -m app.modules.audit.provision
unset phs_admin_token
```

Attendre un cycle, puis vérifier l’horodatage de collecte et le journal en session ADMIN_SYS. Aucun import de realm, recréation de volume ou changement de MFA n’est requis pour l’attribution du rôle.
