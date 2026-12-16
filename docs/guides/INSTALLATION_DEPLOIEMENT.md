# Installation et déploiement local

[Documentation](../README.md) · [Maintenance](MAINTENANCE.md)

## Configuration de référence

La livraison validée est le commit `50ad8e1` (Lot7), projet `phs-dia-dev-7b2`, et non les anciens projets de recette. Keycloak 26.8.2, PostgreSQL 15.20, Nginx 1.31.4, Scikit-learn 1.8.0, tête Alembic `0009_security_views` ont été observés. Les identifiants exacts d’images sont dans le [rapport permanent](../PERMANENT_DEPLOYMENT_VALIDATION.md). Les guides du Lot8 ne déploient aucune nouvelle version.

| Élément | Fichier ou valeur |
| --- | --- |
| Compose de base | [compose.yaml](../../compose.yaml) |
| Overlay obligatoire pour la livraison existante | [compose.permanent.yaml](../../infra/deploy/compose.permanent.yaml) |
| Volume externe existant | `phs-dia-dev_postgres-data` |
| Configuration locale existante | `/home/monol/Projets/PHS-DIA/.env`, seulement lue depuis le worktree applicatif |
| Origine / port publié | `http://localhost:8080`, liaison `127.0.0.1:8080` |
| Proxy de confiance | `172.30.247.10`, réseau edge `172.30.247.0/24` |
| Realm / clients | `phs-dia`, frontend `phs-web`, service `phs-api` |
| Thème | [phs-dia](../../infra/keycloak/themes/phs-dia/login/theme.properties), montage en lecture seule |

Les anciens conteneurs `phs-dia-dev-*` restent arrêtés, mais référencent le même volume. Ne jamais démarrer deux PostgreSQL sur ce volume. Ne pas lancer l’ancien Keycloak 26.6.4 sur la base migrée. Le Compose générique contient cette ancienne version; seul l’overlay décrit ici fixe 26.8.2. Les images applicatives de l’overlay sont des tags locaux validés; elles ne sont pas publiées dans un registre.

## Reprendre une installation existante

Ces commandes sont documentées pour une opération volontaire; le Lot8A ne les exécute pas :

```bash
cd /home/monol/Projets/PHS-DIA-app
PHS_PERMANENT_ENV_FILE=/home/monol/Projets/PHS-DIA/.env
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml config --quiet
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml up -d --no-build --pull never
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml ps
curl --fail http://localhost:8080/health
```

`/health` vérifie PostgreSQL et la disponibilité des clés JWKS Keycloak; il ne prouve pas la permission de collecte ou l’activation d’un modèle. Le statut de collecte est distinct dans le dashboard ADMIN_SYS. La collecte tente immédiatement au démarrage, puis toutes les 60 secondes; après une erreur initiale, attendre le cycle suivant et actualiser l’écran.

Pour arrêter sans supprimer :

```bash
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml stop
```

## Configuration et initialisation sur un autre poste

Prérequis : Docker Engine/Compose, espace pour images et sauvegardes, ports et sous-réseaux libres. Pour construire : Dockerfiles backend/frontend, accès aux dépendances publiques; aucun GPU requis. Mesurer les ressources avant de lancer une pile; les mesures du poste de recette ne constituent pas une configuration minimale garantie.

L’overlay permanent ne constitue pas un installeur neuf : il attend le volume et les images locales existants. Sur un autre poste, préparer une configuration **isolée** avec nom de projet, volume, réseau et port propres; sélectionner explicitement Keycloak 26.8.2 et aligner `KC_PROXY_TRUSTED_ADDRESSES`, `FORWARDED_ALLOW_IPS` et l’IP du proxy. Le fichier [infra/qa/compose.audit.yaml](../../infra/qa/compose.audit.yaml) est un exemple historique de surcharge, à adapter après inventaire, pas une commande de livraison universelle. Une nouvelle procédure automatique complète de premier démarrage 26.8.2 n’a pas été recettée dans le Lot8A.

Sur une installation réellement neuve uniquement, copier [.env.example](../../.env.example) vers un fichier local protégé et renseigner les valeurs distinctes : trois credentials PostgreSQL, secret client Keycloak et mot de passe d’amorçage. Les mots de passe PostgreSQL hexadécimaux évitent les problèmes d’encodage d’URL. Régler ensemble l’origine publique et le port. Ne jamais écraser une configuration existante.

Le script [10-databases.sh](../../infra/postgres/10-databases.sh) initialise les deux bases et leurs rôles sur un volume neuf. L’import [phs-dia-realm.json](../../infra/keycloak/phs-dia-realm.json) amorce le realm et le compte synthétique initial; un realm existant n’est pas réimporté. L’amorçage attend changement du mot de passe et MFA. `PHS_ADMIN_PASSWORD` ne change pas le mot de passe d’un compte existant.

L’image backend exécute `alembic upgrade head` avant Uvicorn. Sauvegarder et éprouver chaque nouvelle migration sur une copie avant un démarrage de mise à jour. L’initialisation neuve doit aussi affecter `kc-admin-api` à `phs-api` et `view-events` à son service account; l’import historique ne garantit pas cette affectation du scope apparu après sa création. Voir [sécurité](SECURITE.md). Ne pas considérer un health 200 comme preuve de cette étape.

## Thème et HTTPS

Le thème étend `keycloak.v2`, garde les templates natifs et charge les ressources locales. Pour un realm existant, le montage ne suffit pas : sélectionner `loginTheme=phs-dia` via une administration autorisée. Le proxy bloque la console et l’Admin REST publics; ne pas les ouvrir pour contourner cette restriction. Keycloak suit la préférence système; le choix manuel de thème React n’est pas transmis au login.

[compose.tls.yaml](../../compose.tls.yaml) prévoit une origine TLS, un certificat et sa clé, et nécessite Compose ≥2.24.4 pour `!override`. Il a servi à des tests isolés. Ce n’est pas la configuration permanente HTTP loopback livrée. Une bascule TLS nécessite une validation distincte de l’origine, des redirections, des certificats et du proxy; aucune commande de bascule ne doit être appliquée au permanent dans ce lot.
