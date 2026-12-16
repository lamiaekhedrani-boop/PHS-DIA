> Chronologie historique extraite du dossier opératoire de qualification. Les états successifs, erreurs, mesures et décisions sont conservés; les instructions anciennes ne décrivent pas un état courant ni une opération à relancer. L’état final et la procédure de maintenance sont définis dans le [rapport permanent](PERMANENT_DEPLOYMENT_VALIDATION.md) et le [guide de maintenance](guides/MAINTENANCE.md). Source : version `fefd429`, fichier de pilotage original archivé localement hors dépôt avant retrait.

# Historique technique de la mise en service locale

État initial de qualification, puis opérations du 12 décembre 2026. Branche `feat/application-finalization`, HEAD `e6471ee`. Le dépôt expérimental `/home/monol/Projets/PHS-DIA` n’a pas été modifié. Le worktree applicatif a été recréé dans `/home/monol/Projets/PHS-DIA-app` après disparition de l’ancien worktree temporaire.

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

## Correctifs préparés pendant la qualification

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

## Conditions préalables définies avant la mise en service

1. Corriger l’acquisition de jeton de service pour inclure l’audience `kc-admin-api` puis éprouver sur la copie que l’Admin REST accepte `view-events` sans rôle `realm-admin`. Rejouer `frontend/integration` OIDC/TOTP sur la copie Keycloak 26.8.2 en conservant les comptes, OTP, politiques et données clonés. Confirmer PKCE et thème PHS-DIA. Si les tests échouent, suspendre le déploiement.
2. Exécuter les scans Trivy Keycloak 26.8.2 et images corrigées avec la base déjà téléchargée. Vérifier le niveau de l’avis Guava. Ne pas refaire le téléchargement de la base.
3. Sur la copie restaurée, restaurer les globals et répéter `0007_ml` vers `0009_security_views`, puis `alembic check`. Documenter que la base réelle ne contient pas de modèle actif.
4. Vérifier la configuration compose permanente et les références de compte. Une migration permanente doit rester conditionnée aux gates précédentes.
5. Si aucune vulnérabilité critique exploitable ne reste et que le test OIDC/Admin REST passe, préparer la sauvegarde finale, appliquer la migration, reconstruire et recette permanente. Conserver le seuil fixe de 10 tentatives.
6. Compléter `docs/PERMANENT_DEPLOYMENT_VALIDATION.md`, `docs/SUIVI.md`, `docs/TRACABILITE.md`, puis mettre à jour ce checkpoint et effectuer des commits locaux.

## Contrôles opératoires historiques

```bash
cd /home/monol/Projets/PHS-DIA-app
git status -sb
sha256sum --quiet -c /home/monol/.local/state/phs-dia/lot7b-pre-e6471ee/SHA256SUMS
sha256sum --quiet -c /home/monol/.local/state/phs-dia/lot7b-pre-e6471ee/RESTORE.SHA256
docker ps -a --format '{{.Names}} {{.Status}} {{.Ports}}'
```

Les scripts temporaires de restauration, contrôle, de scan, de diagnostic et de provisionnement sont sous `/tmp/7b-*`. L’archive permanente est restreinte et ne doit pas être copiée dans le dépôt ou affichée.

## Qualification du 12 décembre 2026

- Branche et base vérifiées : `feat/application-finalization`, HEAD `e6471ee`; aucune opération permanente n’a été observée. Les conteneurs `phs-dia-dev-*` sont arrêtés.
- Docker était inaccessible au premier contrôle sandboxé; la lecture de l’état a ensuite été autorisée. La pile clone `phs-dia-lot7b-app-*` est active, avec son frontend lié uniquement à `127.0.0.1:8080`. Aucun volume n’a été supprimé.
- Empreintes des sauvegardes revalidées depuis le répertoire protégé : `SHA256SUMS` et `RESTORE.SHA256` passent.
- Une tentative additionnelle de découverte des tests a visé `/app/tests`, chemin absent dans l’image. Ce n’est pas un échec de test applicatif. La suite complète de l’image corrigée avait déjà réussi à 24 tests.
- Le test OIDC de reprise échoue sur la validation TOTP : Keycloak rejette le code. Aucun credential permanent n’a été changé. Le dernier script de provisionnement s’est arrêté sur une assertion du claim `aud`, avant de prouver `/events` après le scope `kc-admin-api`; la migration permanente reste bloquée.
- Le compte de récupération utilisé lors d’un essai antérieur sous le nom littéral `LOT7B_RECOVERY_USER` n’a pas eu de suppression confirmée (le jeton de nettoyage a expiré). Il s’agit d’une identité de la copie restaurée uniquement; vérifier et retirer cette identité avant toute réutilisation de cette copie. Aucun compte permanent n’a été créé.
- Un rapport de statut et de blocage est établi dans `docs/PERMANENT_DEPLOYMENT_VALIDATION.md`. Il ne prétend pas que le Lot 7B ou la mise en service sont terminés.
- Suite à la validation, les quatre conteneurs `phs-dia-lot7b-app-*` ont été arrêtés explicitement; le volume `phs-dia-lot7b-restore-data` est conservé. La pile permanente est restée arrêtée.
- Commit local `34f70ec` créé : `fix(security): préparer la migration Keycloak 26.8.2`. Aucun dataset, dump, secret, cache ni volume n’est dans Git.

## Lot 7B.1 — diagnostic ciblé en cours

- Base de reprise `6b69b42`, branche correcte, worktree initialement propre. Seule la pile de contrôle a été redémarrée.
- Cause TOTP identifiée : `/tmp/7b-mfa-env.py` traitait `credential.secret_data.value` comme Base32 et le mettait en majuscules. Keycloak conserve ici 20 octets de secret UTF-8; le générateur Node attend leur représentation Base32. La conversion `base64.b32encode(raw.encode())` restaure le login du compte ADMIN_SYS déjà enrôlé. Aucun credential ni politique OTP n’a été changé.
- Politique effective : TOTP / HmacSHA1 / 6 chiffres / 30 secondes / fenêtre 1. Hôte et conteneur partagent l’horloge; login avec secret corrigé réussi.
- Admin REST : l’assertion ancienne `admin-api in aud` était erronée. Audience réelle `http://localhost:8080/iam/admin/realms/phs-dia`, scope `kc-admin-api`, rôles effectifs `view-realm`, `view-events`, `manage-users`; `/events` répond 200 avec un nouveau jeton. Aucun `realm-admin`. POST d’un nouveau rôle realm par le service account refusé 403.
- Deux cycles de collecte réussissent, identifiants uniques en PostgreSQL; le nombre augmente pendant les connexions synthétiques. Test de stabilité à répéter sans nouvelle activité.
- Le premier test Chromium de refus OTP a rencontré un sélecteur `#input-error` inexistant avec ce thème; sélecteur remplacé par le texte d’erreur natif. Le rejet serveur est confirmé par `LOGIN_ERROR / invalid_user_credentials`.

### Lot 7B.1 — trois blocages levés sur la copie

- **TOTP** : test `frontend/integration/keycloak-lot7b.mjs` exécuté avec succès (sortie 0). ADMIN_SYS original déjà enrôlé : mauvais code refusé, bon code accepté. Deux nouveaux comptes synthétiques, ADMIN_SYS et ADMIN_HOSP : changement du mot de passe initial, enrôlement TOTP, attente du prochain pas temporel, connexion déjà enrôlée, mauvais code refusé, accès API 200. Ils sont conservés désactivés dans la copie. Les credentials du compte original ont été comparés aux enregistrements de la base source restaurée : identiques. Le correctif d’encodage est conservé dans `tools/lot7b_otp_env.py`; aucune modification de thème, de politique OTP ou des credentials originaux.
- **Admin REST** : audience URL complète + scope intégrés. Jeton neuf sans scope optionnel : 401; avec scope : 200. Rôles effectifs inchangés `view-realm`, `view-events`, `manage-users`, pas de `realm-admin`. Création comptes, changements de rôle, désactivation et déblocage passent via les API applicatives réelles. Création d’un rôle realm refusée 403. Collecte vers PostgreSQL : 268 événements / 268 identifiants distincts lors de la mesure; intégrité valide. Le nombre évolue normalement, car chaque authentification du service produit aussi un événement CLIENT_LOGIN. Indicateur réel « Collecte Keycloak disponible. » vérifié dans Chromium sur le dashboard.
- **Récupération** : compte restant `lot7b_recovery_user` (normalisation du nom par Keycloak). Le logout invalide immédiatement son jeton, expliquant le 401 lors du DELETE suivant. Nouveau jeton obtenu après logout, puis DELETE 204. Lecture de vérification : `master_users=0`, `recovery_named_users=0`, `master_sessions=0`. Aucune table IAM modifiée directement.
- **Échecs de développement des sondes** : premier export du secret vers un fichier temporaire déjà protégé a été refusé, résolu avec un nouveau fichier protégé; premier sélecteur d’erreur OTP inexistant, corrigé vers le texte natif; première vérification API trop tôt avant l’échange du code, corrigée avec attente du dashboard réel et du jeton. Ces erreurs concernent les sondes, pas une désactivation des contrôles de sécurité.
- **Validation finale ciblée** : script Chromium sortie 0; sonde dashboard sortie 0; ESLint zéro erreur; syntaxe Python valide. Images réutilisées, aucun build, téléchargement, scan, test de charge ni entraînement répété.
- Aucun démarrage ni changement permanent. Seuil fixe 10/10 minutes conservé. Les gates techniques de cette intervention sont levées uniquement sur la copie; déploiement permanent soumis à autorisation préalable à cette date.

### État final Lot 7B.1

Les trois blocages sont résolus sur la copie, les conteneurs de contrôle ont été arrêtés proprement en conservant les volumes. Aucun conteneur permanent démarré, aucune migration permanente. La mise en service était soumise à une autorisation préalable, obtenue avant la phase 7B.2. Les fichiers de test sensibles restent hors Git dans `/tmp` (mode 0600); aucune sauvegarde ni secret indexé. Rapport détaillé : `docs/PERMANENT_DEPLOYMENT_VALIDATION.md`, section « Résolution ciblée Lot 7B.1 ».

## Lot 7B.2 — préconditions avant mutation permanente

- Reprise `7ee8fc9`, branche correcte et worktree initialement propre. Sauvegardes SHA256SUMS/RESTORE.SHA256 passent; `.env` permanent identique au sauvegardé. Comparaison SHA-256 en lecture seule des 2061 fichiers du volume permanent : identiques à l’archive froide. Aucune modification depuis la sauvegarde restaurée et vérifiée.
- Ressources disponibles : environ 8,5 Gio RAM et 40 Gio disque. Images validées réutilisées; aucune reconstruction ni nouveau scan.
- Avis Guava HIGH : désérialisation Java native malveillante entraînant épuisement mémoire; pas de chemin de désérialisation native exposé identifié, interfaces loopback seulement, PostgreSQL interne de confiance. Le risque demeure pour tout futur chemin de désérialisation. Les avis système HIGH et la mitigation JVM restent résiduels, sans preuve de vulnérabilité critique exploitable sur ce périmètre local. Les critiques précédentes Perl/Brotli et prise de compte Keycloak sont corrigées dans les images choisies. Pip absent du runtime.
- Déploiement prévu avec projet `phs-dia-dev-7b2`, sur le volume permanent existant `phs-dia-dev_postgres-data` déclaré externe. Les anciens conteneurs `phs-dia-dev-*` restent arrêtés et conservés (aucun conteneur/volume supprimé). Réseau proxy .249 distinct du réseau précédent .248; confiance limitée à .249.10. URL locale inchangée.

### Lot 7B.2 — Keycloak permanent démarré

Keycloak 26.8.2 a migré et démarré sur `phs_iam` permanent; le realm existant a été conservé (`IGNORE_EXISTING`, import ignoré). Application encore `0007_ml` à ce contrôle. L’ancien sous-réseau .249 était occupé; Docker a refusé avant tout démarrage, puis .247 a été inventorié libre et retenu. Le proxy de confiance final est `172.30.247.10`. Les anciens conteneurs restent arrêtés. Après migration IAM, ne pas redémarrer Keycloak 26.6.4 directement : un rollback nécessite restauration de la sauvegarde pré-migration sur une cible distincte.

### Lot 7B.2 — récupération et provisionnement

Récupération officielle hors ligne exécutée avec l’identité temporaire `lot7b2-recovery` sur le permanent. Script de provisionnement prêt : scope intégré optionnel, view-events, thème via GET+PUT complet, test 200 et refus 403, suppression du temporaire avec nouveau jeton après logout. Recette permanente prévue avec `PHS_TEST_BUSINESS_LOT4=1` exclusivement; `PHS_TEST_BUSINESS` est retiré car ce flag déclenche des entraînements et activations ML interdits sur le permanent.

### Lot 7B.2 — migration applicative et préservation

- Services permanents nouvelle révision démarrés : `phs-dia-dev-7b2-*`; backend sain, frontend publié sur loopback. Alembic `0009_security_views`, `alembic check` sans différence. Zéro modèle en base.
- Provisionnement réalisé : thème phs-dia, scope optionnel kc-admin-api, view-events; rôles effectifs manage-users/view-events/view-realm, pas realm-admin; événements 200, opération hors droits 403. Identité temporaire supprimée 204, contrôles permanents `master_users=0`, `recovery_users=0`, `master_sessions=0`.
- Comparaison exacte après migration avec la base source restaurée : les deux credentials d’origine (OTP/password) et les deux identités IAM d’origine sont inchangés. Le PostgreSQL de contrôle démarré pour cette lecture a été arrêté ensuite.
- Versions observées : PostgreSQL 15.20, Nginx 1.31.4, scikit-learn 1.8.0, JDK 21.0.13.1. Pip absent du runtime. La recette Chromium des quatre rôles/parcours Lot4 est en cours; aucun flag ML activé.

### Lot 7B.2 — recette permanente réussie, contrôle de persistance

Chromium `auth.mjs` avec quatre rôles et `PHS_TEST_BUSINESS_LOT4=1` : 1 test passé, 0 échec, 68,02 s (aucun entraînement). Collecte/déduplication : 250 événements, 250 IDs distincts; intégrité audit valide, 66 entrées; 24 alertes. `active_row=None`, `infer=None`, zéro modèle. Le flag JVM a été vérifié sur le PID Java 93 (`UseBASE64Intrinsics=false`); PID1 était le script shell, ce qui explique les premières erreurs jcmd. Une séquence stop/up sans build est lancée pour vérifier la persistance. Les deux credentials et identités IAM originaux ont déjà été comparés inchangés.

### Lot 7B.2 — état final prêt pour revue utilisateur

- Stop/up permanent terminé. Compteurs avant/après identiques : 9 patients synthétiques, 6 affectations, 3 entrées médicales, 8 comptes applicatifs, aucun modèle ni dataset. Collecte reprise, intégrité valide (66), login TOTP original et dashboard passent après redémarrage. Premier affichage de statut indisponible conservé sur l’écran pendant initialisation; rechargement après le cycle périodique : disponible.
- Seule la nouvelle révision permanente `phs-dia-dev-7b2` reste en fonctionnement, port `127.0.0.1:8080`. Anciens conteneurs `phs-dia-dev` et tous les temporaires arrêtés, volumes conservés. Ne jamais démarrer l’ancien PostgreSQL en parallèle ni l’ancien Keycloak sur la base migrée.
- Sauvegardes logiques postmigration et inventaire protégés sous `/home/monol/.local/state/phs-dia/lot7b-post-7ee8fc9`; catalogue pg_restore et SHA256 passent. Leur restauration n’a pas été rejouée; le point pré-migration dispose déjà de sa restauration complète vérifiée.
- `docs/PERMANENT_DEPLOYMENT_VALIDATION.md` finalisé : versions, preuves, risques HIGH, rollback sur volume neuf et commandes permanentes. Overlay `infra/deploy/compose.permanent.yaml`. Images validées réutilisées, aucun entraînement. Règle fixe 10/10 minutes conservée.
- Lot7 livré techniquement sur le local, Recette locale terminée; acceptation ensuite enregistrée au commit `50ad8e1`. Aucun push/merge.
