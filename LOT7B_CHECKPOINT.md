# Lot 7B — Point de reprise

Dernière mise à jour le 12 décembre 2026. Branche `feat/application-finalization`, HEAD `e6471ee`. Le dépôt expérimental `/home/monol/Projets/PHS-DIA` n’a pas été modifié. Le worktree applicatif a été recréé dans `/home/monol/Projets/PHS-DIA-app` après disparition de l’ancien worktree temporaire.

## Étapes achevées

- Inventaire local et ressources vérifiés. 14 Gio RAM, 8 processeurs logiques, swap inutilisé au contrôle et environ 40 Gio disponibles sur le disque du projet.
- Les quatre conteneurs permanents `phs-dia-dev` sont arrêtés. Aucun démarrage, aucune migration, aucune modification de leur volume ou realm n’a eu lieu.
- Sauvegarde à froid du volume permanent PostgreSQL effectuée en lecture seule. Archives protégées sous `/home/monol/.local/state/phs-dia/lot7b-pre-e6471ee`, mode 0700, fichiers mode 0600. SHA-256 contrôlés. Elle inclut les bases app et IAM, les globals PostgreSQL, le volume froid, le `.env`, les configurations, la configuration Nginx extraite de l’image et les images Docker préexistantes. Les sauvegardes ne sont pas dans Git.
- Restauration du volume froid sur `phs-dia-lot7b-restore-data` réussie dans un conteneur PostgreSQL isolé sans réseau. Dumps logiques des deux bases restaurés sur des bases de vérification neuves. Listes de lignes par table identiques aux bases restaurées depuis l’archive. `pg_amcheck` passe. L’intégrité de chaîne de l’audit applicatif passe. Les dumps de contrôle et empreintes sont conservés avec la sauvegarde.
- État permanent sauvegardé observé sur la copie : Alembic `0007_ml`, aucune ligne de modèle ni dataset, un compte applicatif, deux comptes IAM dans le realm `phs-dia`, zéro dans `master`, un credential OTP et un credential password. L’archive IAM et la restauration ont des empreintes de comptes/credentials identiques.
- Images backend et frontend de `e6471ee` reconstruites une fois. Les Dockerfiles ont des changements non commités qui mettent à niveau Perl et Brotli vulnérables, font `pip check`, puis enlèvent pip de l’image d’exécution.
- Vérification de l’API Python vers Keycloak 26.8.2 sur la copie : discovery OIDC concordant. La mesure `-XX:-UseBASE64Intrinsics` est active avec OpenJDK 21.0.13. Ce contournement désactive seulement l’intrinsèque Base64 touchée et ne remplace pas la mise à jour du JDK.
- Tests backend sur image corrigée : 22 tests réussis. Images corrigées reconstruites. Le premier scan des images précédentes trouve 3 avis CRITICAL backend, 1 frontend, aucun PostgreSQL, aucun critique OS Keycloak. Les avis critiques confirmés pour Perl et Brotli sont corrigés dans les Dockerfiles. Les images corrigées ont 99 HIGH backend et 46 HIGH frontend dans Trivy. La remédiation n’a pas encore été déployée au permanent.
- Audit OSV des JAR : 344 JAR, 288 coordonnées Maven recensées. Keycloak 26.6.4 a un avis CRITICAL de prise de contrôle de compte `CVE-2026-18963`. Keycloak 26.8.2 a éliminé cet avis critique, aucun CRITICAL, un avis HIGH Guava `CVE-2026-102554`, 5 MODERATE et 1 LOW sur les coordonnées recensées. L’API de détails OSV a échoué pour des requêtes isolées, puis les données batch ont permis de compléter la classification. Il reste à documenter les avis Java avec prudence, car seulement 288 coordonnées ont été extraites des 344 JAR.
- Test de performance synthétique sur la base applicative vérifiée et isolée : insertion de 100 000 événements en 2,96 s, agrégat dashboard SQL n=20 p50 464,52 ms, p95 482,45 ms, max 487,46 ms. La boucle de règles a analysé les 100 000 en 169,33 s, sous cinq minutes, avec 50 769 alertes dans la transaction ensuite annulée. Aucun modèle actif n’a été utilisé. Cette sonde ne mesure pas la latence HTTP du dashboard, l’inférence ML ni un scénario hospitalier réel.
- Thème et permission `view-events` testés dans le realm IAM candidat, avec création temporaire officiellement autorisée d’un administrateur. L’identité temporaire a été retirée. Le thème a été configuré. Le rôle figure dans le jeton. L’appel Admin REST reçoit toujours 401 car Keycloak 26.8.2 exige le scope d’audience `kc-admin-api`. Cette incompatibilité du provisionnement doit être corrigée et retestée sur la copie avant d’envisager le permanent.
- Le fichier de sauvegarde et restauration est vérifié, mais la mise à jour permanente n’a pas commencé.

## Modifications non commitées

- `backend/Dockerfile` met à niveau `perl-base` au correctif Debian confirmé, vérifie la version, exécute `pip check` puis désinstalle pip.
- `frontend/Dockerfile` met à niveau `brotli-libs` au correctif Alpine confirmé.

Les builds des deux images ont réussi. La suite backend sur l’image corrigée a réussi. Les scans Trivy finaux ont trouvé zéro CRITICAL pour backend et frontend, avec les alertes HIGH restantes à trier.

## Échecs et blocages techniques

- Premier script de comparaison de table a produit une erreur SQL de séparateur. Script corrigé puis comparaison exacte exécutée avec succès.
- Une requête de détail OSV a échoué par `RemoteDisconnected`. La consultation a été reprise. Une seule coordination HIGH à surveiller sur les JAR Keycloak 26.8.2.
- Première tentative de validation des événements Keycloak 26.8.2 a reçu 401. Le diagnostic a montré que le jeton service n’inclut pas `kc-admin-api`. `view-events` seul ne suffit pas avec cette version. Ne pas désactiver le contrôle d’audience.
- Les compteurs de tables du snapshot IAM sont conservés. Les requêtes de diagnostic n’affichent pas de contenu utilisateur, mot de passe ni secret.
- La pile permanente reste `0007_ml`. La restauration prouve que `0009` n’a pas été appliquée à cette sauvegarde. La compatibilité de migration permanente doit encore être testée sur une copie complète, puis la procédure de migration reste à exécuter après qualification de Keycloak et permission.

## État Docker et bases au dernier contrôle

- `phs-dia-dev-postgres-1`, `keycloak-1`, `backend-1`, `frontend-1` arrêtés.
- `phs-dia-lot7b-control`, `phs-dia-lot7b-patched`, `phs-dia-lot7b-diagnose`, `phs-dia-lot7b-iam` arrêtés après qualification. Les conteneurs et volumes sont conservés.
- `phs-dia-lot7b-restore-data` contient la restauration permanente de contrôle. Le conteneur `phs-dia-lot7b-control` est arrêté mais conservé.
- Volume permanent `phs-dia-dev_postgres-data` intact. Aucun volume supprimé.

## Prochaines étapes

1. Corriger l’acquisition de jeton de service pour inclure l’audience `kc-admin-api` puis éprouver sur la copie que l’Admin REST accepte `view-events` sans rôle `realm-admin`. Rejouer `frontend/integration` OIDC/TOTP sur la copie Keycloak 26.8.2 en conservant les comptes, OTP, politiques et données clonés. Confirmer PKCE et thème PHS-DIA. Si les tests échouent, suspendre le déploiement.
2. Exécuter les scans Trivy Keycloak 26.8.2 et images corrigées avec la base déjà téléchargée. Vérifier le niveau de l’avis Guava. Ne pas refaire le téléchargement de la base.
3. Sur la copie restaurée, restaurer les globals et répéter `0007_ml` vers `0009_security_views`, puis `alembic check`. Documenter que la base réelle ne contient pas de modèle actif.
4. Vérifier la configuration compose permanente et les références de compte. Une migration permanente doit rester conditionnée aux gates précédentes.
5. Si aucune vulnérabilité critique exploitable ne reste et que le test OIDC/Admin REST passe, préparer la sauvegarde finale, appliquer la migration, reconstruire et recette permanente. Conserver le seuil fixe de 10 tentatives.
6. Compléter `docs/PERMANENT_DEPLOYMENT_VALIDATION.md`, `docs/SUIVI.md`, `docs/TRACABILITE.md`, puis mettre à jour ce checkpoint et effectuer des commits locaux.

## Reprise reproductible

```bash
cd /home/monol/Projets/PHS-DIA-app
git status -sb
sha256sum --quiet -c /home/monol/.local/state/phs-dia/lot7b-pre-e6471ee/SHA256SUMS
sha256sum --quiet -c /home/monol/.local/state/phs-dia/lot7b-pre-e6471ee/RESTORE.SHA256
docker ps -a --format '{{.Names}} {{.Status}} {{.Ports}}'
```

Les scripts temporaires de restauration, contrôle, de scan, de diagnostic et de provisionnement sont sous `/tmp/7b-*`. L’archive permanente est restreinte et ne doit pas être copiée dans le dépôt ou affichée.

## Reprise du 12 décembre 2026

- Branche et base vérifiées : `feat/application-finalization`, HEAD `e6471ee`; aucune opération permanente n’a été observée. Les conteneurs `phs-dia-dev-*` sont arrêtés.
- Docker était inaccessible au premier contrôle sandboxé; la lecture de l’état a ensuite été autorisée. La pile clone `phs-dia-lot7b-app-*` est active, avec son frontend lié uniquement à `127.0.0.1:8080`. Aucun volume n’a été supprimé.
- Empreintes des sauvegardes revalidées depuis le répertoire protégé : `SHA256SUMS` et `RESTORE.SHA256` passent.
- Une tentative additionnelle de découverte des tests a visé `/app/tests`, chemin absent dans l’image. Ce n’est pas un échec de test applicatif. La suite complète de l’image corrigée avait déjà réussi à 24 tests.
- Le test OIDC de reprise échoue sur la validation TOTP : Keycloak rejette le code. Aucun credential permanent n’a été changé. Le dernier script de provisionnement s’est arrêté sur une assertion du claim `aud`, avant de prouver `/events` après le scope `kc-admin-api`; la migration permanente reste bloquée.
- Le compte de récupération utilisé lors d’un essai antérieur sous le nom littéral `LOT7B_RECOVERY_USER` n’a pas eu de suppression confirmée (le jeton de nettoyage a expiré). Il s’agit d’une identité de la copie restaurée uniquement; vérifier et retirer cette identité avant toute réutilisation de cette copie. Aucun compte permanent n’a été créé.
- Un rapport de statut et de blocage est établi dans `docs/PERMANENT_DEPLOYMENT_VALIDATION.md`. Il ne prétend pas que le Lot 7B ou la mise en service sont terminés.
- Suite à la validation, les quatre conteneurs `phs-dia-lot7b-app-*` ont été arrêtés explicitement; le volume `phs-dia-lot7b-restore-data` est conservé. La pile permanente est restée arrêtée.
- Commit local `34f70ec` créé : `fix(security): préparer la migration Keycloak 26.8.2`. Aucun dataset, dump, secret, cache ni volume n’est dans Git.
