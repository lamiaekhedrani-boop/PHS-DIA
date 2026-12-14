# Lot 7B — Mise en service permanente locale

Validation technique du 12 décembre 2026, reprise `7ee8fc9`, branche `feat/application-finalization`. Lot 7B.2 réalisé après autorisation explicite. Application disponible sur **http://localhost:8080**, Keycloak sous **http://localhost:8080/iam**. Cette recette concerne exclusivement le développement local synthétique; aucune exposition publique ni validation hospitalière réelle.

## État initial et choix de déploiement

Les quatre anciens conteneurs `phs-dia-dev-*` étaient arrêtés, application Alembic `0007_ml`, Keycloak 26.6.4. La base sauvegardée contenait un compte applicatif, deux identités IAM (dont le service account), un credential password et un OTP, aucun patient, affectation, contenu clinique, dataset ou modèle ML.

La nouvelle révision permanente est le projet Compose **`phs-dia-dev-7b2`**. Elle utilise directement le volume permanent existant **`phs-dia-dev_postgres-data`**, déclaré externe; aucune donnée de la recette n’a été importée. Les anciens conteneurs `phs-dia-dev-*` sont conservés arrêtés. Ce choix évite leur suppression lors d’une recréation Compose et garde leurs images/configurations disponibles pour le rollback. Ne jamais démarrer simultanément les deux PostgreSQL sur ce volume.

Le proxy utilise le sous-réseau `172.30.247.0/24`, Nginx `.247.10`. Le premier choix `.249` était déjà occupé : Docker a refusé avant tout démarrage. Le réseau final libre a été choisi après inventaire. Les configurations Keycloak et Uvicorn font confiance exclusivement au proxy `.247.10`. L’adresse cliente reste limitée par Docker/NAT; aucune localisation réelle n’est déduite des IP de recette.

## Sauvegardes et restaurabilité

Sauvegarde initiale : `/home/monol/.local/state/phs-dia/lot7b-pre-e6471ee`, répertoire 0700, fichiers 0600, hors Git. Elle contient volume PostgreSQL froid, dumps app/IAM, globals, identités et MFA, configuration realm en base IAM, configuration Compose/Nginx, `.env`, images précédentes et inventaire.

Avant mutation, `SHA256SUMS` et `RESTORE.SHA256` ont passé à nouveau. La comparaison SHA-256 en lecture seule des **2 061 fichiers** du volume permanent arrêté avec l’archive froide a passé. Le `.env` permanent correspondait exactement à la copie sauvegardée. Les preuves de restauration demeurent donc applicables à l’état permanent de départ : volume restauré sur `phs-dia-lot7b-restore-data`, dumps restaurés sur des bases distinctes, nombres de lignes par table identiques, `pg_amcheck` et intégrité d’audit réussis. La migration `0007` → `0009` et Keycloak 26.8.2 avaient passé sur cette copie.

Après migration, dumps logiques et inventaire des conteneurs ont aussi été enregistrés dans `/home/monol/.local/state/phs-dia/lot7b-post-7ee8fc9`, avec permissions restrictives et SHA-256 vérifiés. Le catalogue des deux dumps se lit avec `pg_restore -l`. Cette sauvegarde postmigration n’a pas été restaurée dans cette intervention; la restauration complète prouvée reste celle du point initial. Les deux sauvegardes sont préservées et aucune n’est versionnée.

## Opérations effectivement réalisées

1. Réutilisation des images validées, sans téléchargement, rebuild ni nouveau scan.
2. Démarrage permanent PostgreSQL et Keycloak 26.8.2. Migration IAM réussie; le realm existant est conservé (`IGNORE_EXISTING`, import ignoré).
3. Récupération administrative officielle hors ligne, Keycloak arrêté, création de `lot7b2-recovery` avec un mot de passe aléatoire protégé hors Git.
4. Affectation optionnelle du scope intégré `kc-admin-api`, ajout minimal de `view-events` à `phs-api`, sélection du thème `phs-dia` par lecture/modification de la représentation complète du realm.
5. Vérifications Admin REST : audience publique complète et scope présents dans un jeton neuf, événements HTTP 200, création d’un rôle realm refusée 403. Aucun `realm-admin` donné au service account. Les rôles effectifs sont `manage-users`, `view-realm` (préexistants) et `view-events`.
6. Logout de l’identité temporaire, nouveau jeton après logout, suppression Admin REST HTTP 204. Contrôles permanents : zéro utilisateur master, zéro nom de récupération, zéro session master. Aucune table interne IAM modifiée directement.
7. Démarrage backend/frontend validés. Migrations Alembic appliquées jusqu’à **`0009_security_views`**. `alembic check` : aucune opération nouvelle détectée.
8. Comparaison après migration : les **deux credentials et deux identités IAM originaux sont inchangés**, par comparaison exacte en mémoire avec la base source restaurée. Aucun secret affiché.
9. Recette synthétique des quatre rôles, puis arrêt/redémarrage de la nouvelle révision et contrôle de persistance. Aucun entraînement ou activation ML.

## Versions et images

| Composant | Version / image réellement utilisée |
| --- | --- |
| Keycloak | 26.8.2, `sha256:606f606a94c0183c056f491c1c29c14295d5d852fc83160d5f86df39c8594971` |
| PostgreSQL | 15.20, `sha256:6dd85ce89ef213831bb1381f41e31c252e89b98676f33e2dcc1dcb273a2083a5` |
| Backend | `phs-dia-backend:lot7b-7ee8fc9`, `sha256:7db279d2e3b74ade38f707fe38e3222d9bf4ba48fd982f2d3d23ee8af4c6aa55` |
| Frontend / Nginx | 1.31.4, `phs-dia-frontend:lot7b-7ee8fc9`, `sha256:e8e1813257e67931f010aa1060fbeec17e397bc806303f4b7367fe4960fbac01` |
| Scikit-learn | 1.8.0; aucune inférence de modèle actif ni entraînement |
| JVM | OpenJDK 21.0.13.1, `UseBASE64Intrinsics=false` vérifié sur le PID Java 93 |

Le backend déployé contient le correctif de scope du Lot 7B.1; les changements suivants étaient des sondes et de la documentation. L’image scannée avant cet ajout a six couches racines communes sur neuf avec l’image déployée, dont les couches de dépendances. Aucun paquet runtime n’a changé entre ces deux images.

## Recette permanente ciblée

| Contrôle | Résultat observé / preuve |
| --- | --- |
| Health et exposition | Backend/PostgreSQL sains; seul port publié `127.0.0.1:8080→80`. Aucun port PG/Keycloak/backend publié |
| OIDC, PKCE, MFA, thème | Chromium réussit avec ADMIN_SYS d’origine déjà enrôlé et nouvel ADMIN_HOSP synthétique; PKCE S256, thème local, enrollement et login vérifiés. Le refus d’un mauvais OTP pour les deux rôles a déjà passé au Lot 7B.1 |
| Comptes et RBAC | Créations synthétiques, rôle modifié, désactivation/déblocage, révocation et refus API passent |
| Quatre espaces / ABAC clinique | `PHS_TEST_BUSINESS_LOT4=1` : propriété assistant, affectations, trois médecins, contenu partagé, modification personnelle, refus après retrait et accès directs passent |
| Exécution Chromium | `auth.mjs`, un test passé, zéro échec, 68,02 s au total. Log local `/tmp/7b2-browser.log` |
| Collecte et déduplication | Deux cycles réels réussis; mesure intermédiaire 250 lignes / 250 identifiants distincts. Le compteur évolue avec les authentifications, y compris CLIENT_LOGIN du service |
| Journaux | Chaîne valide, 66 entrées au contrôle; aucune donnée clinique ajoutée aux messages du rapport |
| Détection / alertes | 24 alertes à la mesure intermédiaire, 25 après les contrôles suivants. Aucun modèle actif : elles proviennent des règles; aucun blocage automatique |
| Dashboard | Connexion et indicateur réel « Collecte Keycloak disponible. » vérifiés dans Chromium, y compris après redémarrage |
| Migration | `0009_security_views`; Alembic check propre |
| Modèle / dataset | Zéro ligne de modèle et de dataset; `active_row=None`, `infer=None` |
| Persistance | Avant/après stop/up : 9 patients fictifs, 6 affectations, 3 entrées médicales, 8 comptes applicatifs, zéro dataset et modèle; compteurs identiques |
| Contrôle après redémarrage | Collecte disponible, chaîne toujours valide (66), login MFA original et dashboard réussis |
| Temporaires / anciens services | Environnements temporaires arrêtés, volumes conservés; anciens conteneurs permanents conservés arrêtés |

L’option `PHS_TEST_BUSINESS` a été retirée de la recette : elle contient des entraînements et activations ML. Seul le parcours métier `PHS_TEST_BUSINESS_LOT4` a été activé. Aucun modèle de recette transféré et aucun nouvel entraînement.

Un premier contrôle du dashboard après redémarrage a expiré en attendant le libellé de collecte disponible. Le login était réussi; l’écran avait conservé le statut initial de collecte. Après le cycle périodique et rechargement, le contrôle passe. L’écran possède un bouton d’actualisation et ne rafraîchit pas automatiquement cet état. Ce comportement reste une limite ergonomique, sans faux résultat de collecte présenté comme réussi.

## Machine Learning et arbitrage volume

**Aucun modèle actif permanent.** Version, dataset, recette, métriques et seuil de modèle ne sont donc pas applicables. Le contrat applicatif des quatre features et Isolation Forest sont conservés. L’absence de prédiction est réelle (`None`), sans score fictif. Les règles fonctionnent; aucun modèle expérimental n’est activé.

Le seuil fixe reste **10 tentatives sur 10 minutes**, conformément à la décision utilisateur. La règle relative du SDD n’est pas activée. Cet arbitrage constitue un écart documenté, et non une conformité au seuil relatif du SDD. La qualité scientifique en environnement hospitalier reste non démontrée.

## Risques résiduels et portée de l’acceptation

Les scans existants sont réutilisés : frontend 0 CRITICAL/46 HIGH; PostgreSQL 0/14; OS Keycloak 0/4. Le scan de l’image backend précédente sur les mêmes couches de dépendances a 0/99. Ces nombres sont des avis de scanner, pas des vulnérabilités toutes exploitables ou toutes corrigées. Perl et Brotli ont été corrigés dans les images, `pip check` a passé à la construction et pip est absent du runtime.

Keycloak 26.8.2 retire l’avis critique de prise de compte observé sur 26.6.4. L’inventaire OSV Java couvre 288 coordonnées sur 344 JAR et relève encore un HIGH Guava, cinq MODERATE et un LOW. Le HIGH Guava concerne la désérialisation Java native d’un flux malveillant causant un épuisement mémoire. Aucun chemin exposé à ce type de flux n’est identifié dans cette installation; ce n’est pas une preuve générale d’inexploitabilité. [Avis Guava](https://github.com/advisories/GHSA-xxph-c9ww-hj94). Les connecteurs MariaDB signalés ne sont pas la base utilisée (PostgreSQL). Les proxys ne sont accessibles que localement et leurs en-têtes ne sont acceptés que du proxy déclaré.

La mitigation JVM désactive l’intrinsèque Base64 concernée; elle a été vérifiée réellement, et ne constitue pas un correctif complet du JDK. Les HIGH d’images nécessitent une qualification suivie et de futures mises à jour ciblées avant toute exposition. Aucune exposition Internet ou mise en production hospitalière n’est autorisée par cette recette.

La réconciliation IAM/PostgreSQL durable reste partielle : les erreurs connues rendent un compte non synchronisé inaccessible, mais aucune file de réconciliation persistante complète n’est prouvée. Le réenregistrement opérateur reste nécessaire. La rétention/rotation/archivage des journaux et la validation scientifique ML restent ouverts. HTTPS a été testé précédemment sur une pile isolée; l’URL permanente livrée ici est HTTP loopback uniquement, sans revendication de conformité TLS de déploiement réel.

## Commandes d’exploitation

Depuis `/home/monol/Projets/PHS-DIA-app`, le `.env` permanent préexistant est seulement lu :

```bash
PHS_PERMANENT_ENV_FILE=/home/monol/Projets/PHS-DIA/.env
# Démarrage de la nouvelle révision permanente, sans build ni pull.
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml up -d --no-build --pull never
# Arrêt propre, sans suppression de conteneur ou volume.
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml stop
# État.
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml ps
```

Ne pas utiliser l’ancien `docker compose -p phs-dia-dev up` : ses conteneurs visent le même volume, et l’ancien Keycloak n’est pas compatible avec un retour direct sur la base migrée.

Recette effectuée : `PHS_TEST_BUSINESS=0 node --env-file=/tmp/7b2-e2e.env --test frontend/integration/auth.mjs`. Ce fichier est protégé et hors Git; il contient des credentials de test et ne doit pas être affiché. `PHS_TEST_BUSINESS_LOT4=1` y sélectionne le parcours clinique. Toute réexécution ajoute des comptes et patients synthétiques distincts.

## Retour arrière

Aucun rollback nécessaire pendant cette recette. Après migration IAM, **ne pas démarrer 26.6.4 sur le volume migré**. Arrêter la nouvelle révision avec la commande ci-dessus; sauvegarder d’abord les nouvelles écritures éventuelles. La restauration doit viser un nouveau volume, jamais écraser les données courantes.

Exemple de restauration froide du point initial, à exécuter seulement dans une fenêtre de rollback autorisée et avec un nom de volume neuf :

```bash
cd /home/monol/.local/state/phs-dia/lot7b-pre-e6471ee
sha256sum --quiet -c SHA256SUMS
sha256sum --quiet -c RESTORE.SHA256
# Échouer si cette cible existe déjà; ne pas réutiliser une cible inconnue.
if docker volume inspect phs-dia-rollback-pre7b >/dev/null 2>&1; then exit 1; fi
docker volume create phs-dia-rollback-pre7b
docker run --rm -i --network none --mount type=volume,source=phs-dia-rollback-pre7b,target=/restore --entrypoint tar postgres:15-alpine -C /restore -xzf - < postgres-cold.tgz
```

La méthode de restauration a été éprouvée sur le volume distinct de contrôle. Charger les anciennes images depuis `images.tar.gz` seulement si absentes, extraire `config.tgz` dans un répertoire privé neuf et utiliser `compose.env` sauvegardé. Construire un override de rollback qui référence **le nouveau volume restauré**, les identifiants d’images sauvegardés et un réseau libre vérifié; valider `docker compose config --quiet` avant démarrage. Ne pas réutiliser aveuglément le réseau/IP de l’ancien frontend, toujours réservé à ses conteneurs conservés. Refaire contrôles comptes/MFA, migrations, journal, modèle et health avant toute bascule du port local. Les opérations de rollback ne sont pas exécutées dans cette livraison.

## Fichiers et livraison

`infra/deploy/compose.permanent.yaml` décrit la révision locale sans rebuild, le volume externe et le proxy de confiance. Ce rapport, l’[historique de mise en service](DEPLOYMENT_HISTORY.md), `SUIVI.md` et `TRACABILITE.md` regroupent les preuves opératoires. Les scripts et preuves locales sont sous `/tmp/7b2-*`; sauvegardes et secrets restent hors Git. Aucun push, merge, suppression de volume/conteneur permanent ni nouvel entraînement. Seule la nouvelle révision permanente est laissée en fonctionnement pour la revue utilisateur. Lot 8 en attente de validation.
