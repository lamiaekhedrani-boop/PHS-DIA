# Lot 7B — Validation du déploiement permanent

> Actualisation Lot 7B.1 : les trois blocages Keycloak ont été levés **sur la copie uniquement**. Voir la section finale. Les observations d’échec ci-dessous sont conservées comme historique de la préparation; elles ne décrivent plus le résultat final des sondes corrigées. Aucune mise à jour permanente n’a eu lieu.

Date du checkpoint : 12 décembre 2026. Branche `feat/application-finalization`, base `e6471ee`.

## Décision d’état

La mise à jour permanente n’a pas été lancée. La pile `phs-dia-dev` était arrêtée lors des contrôles et aucun conteneur permanent n’a été démarré. Aucune migration, modification du realm permanent, écriture dans ses bases ou modification de ses volumes n’a eu lieu. Les preuves disponibles ne permettent pas encore de franchir le dernier contrôle d’authentification sur la copie restaurée : le test navigateur atteint l’étape TOTP, mais Keycloak rejette le code. La vérification de collecte Admin REST après ajout du scope `kc-admin-api` n’a pas terminé avec succès. En conséquence, ce document est un état de préparation et non une validation de mise en service.

Le seuil de volume reste **10 tentatives sur 10 minutes**. La règle relative proposée par le SDD n’est pas activée. Son arbitrage demeure ouvert.

## Environnement et sauvegardes

- Environnement permanent identifié par les conteneurs `phs-dia-dev-{postgres,backend,keycloak,frontend}-1`; tous étaient arrêtés au contrôle de reprise.
- La copie de contrôle utilise les conteneurs `phs-dia-lot7b-app-*`, dont le frontend est publié uniquement sur `127.0.0.1:8080`. Elle utilise la restauration du volume existant `phs-dia-lot7b-restore-data`, pas les volumes permanents.
- Sauvegarde à froid et dumps des bases app et IAM conservés hors Git dans `/home/monol/.local/state/phs-dia/lot7b-pre-e6471ee` (répertoire 0700, fichiers 0600). `SHA256SUMS` et `RESTORE.SHA256` ont été vérifiés à nouveau sans erreur.
- La restauration a été effectuée dans un environnement distinct. Les nombres de lignes par table correspondent aux dumps, `pg_amcheck` et l’intégrité de la chaîne d’audit ont réussi. Les identités et credentials clonés correspondaient aux empreintes de référence avant les essais d’authentification.
- La base permanente sauvegardée était en Alembic `0007_ml`; la copie a migré jusqu’à `0009_security_views`, puis `alembic check` n’a détecté aucune opération nouvelle. Il n’y a pas de dataset ni de modèle actif en base.
- Aucun compte, secret, mot de passe, MFA ou sauvegarde n’est reproduit dans ce rapport.

## Changements préparés

- Backend : ajout de la portée OIDC `kc-admin-api` au jeton client-credentials, ajout idempotent de cette portée au client `phs-api`, et attribution contrôlée du rôle client `realm-management/view-events` sans `realm-admin`.
- Backend : tests ciblés du provisionnement de portée ajoutés. La suite backend de l’image corrigée avait précédemment réussi (24 tests). Une nouvelle commande de découverte lancée pendant la reprise a échoué uniquement parce que `/app/tests` n’existe pas dans l’image; elle n’invalide pas la suite antérieure.
- Images : correctifs système ciblés préparés pour `perl-base` (backend) et `brotli-libs` (frontend), `pip check`, puis retrait de pip de l’image runtime backend. Builds réussis. Les rescans précédents montraient zéro vulnérabilité CRITICAL dans les images app corrigées, avec des avis HIGH encore présents.
- Keycloak 26.8.2 a démarré et migré la copie. L’ancien Keycloak 26.6.4 avait l’avis critique `CVE-2026-18963`; celui-ci n’apparaît plus au scan des JAR 26.8.2. Des avis HIGH/MODERATE/LOW restent à examiner. L’option JVM `-XX:-UseBASE64Intrinsics` est une mesure provisoire ciblée, pas un correctif JDK.
- Les fichiers frontend d’intégration ont été ajustés pour accepter un parcours d’administration déjà enrôlé ou nouvellement enrôlé au MFA.

## Vérifications et résultats

| Vérification | Résultat observé | Portée / limite |
| --- | --- | --- |
| Sauvegardes, empreintes et restauration | Réussies; empreintes recontrôlées à la reprise | Copie isolée uniquement |
| Migration de copie `0007_ml` → `0009_security_views` | Réussie; `alembic check` propre | Aucune migration permanente |
| Keycloak 26.8.2 démarrage / migration sur copie | Réussis | N’autorise pas à lui seul la mise à jour permanente |
| Backend, suite précédemment exécutée | 24 tests réussis | La tentative de reprise a utilisé un chemin de tests inexistant et n’a pas relancé la suite |
| Frontend `npm ci` et audit | Install terminé, audit à zéro avis au contrôle précédent | Parcours applicatif dépendant de l’authentification |
| OIDC discovery et `/health` clone | HTTP 200 au contrôle antérieur | Ne prouve pas le parcours utilisateur complet |
| Admin REST `/events` avec service account après le nouveau scope | Non confirmé | Dernier script s’est arrêté sur une assertion d’audience avant l’appel `/events`; l’audience attendue doit être examinée sans imprimer le jeton |
| Login navigateur / TOTP sur clone | Échec : code TOTP rejeté par Keycloak | Ne pas toucher aux credentials permanents; isoler l’origine ou documenter un blocage reproductible |
| Scan Trivy des images app corrigées | 0 CRITICAL, 99 HIGH backend, 46 HIGH frontend | Avis HIGH non tous qualifiés; aucun déploiement permanent |
| OSV des JAR Keycloak 26.8.2 | 0 CRITICAL, 1 HIGH, 5 MODERATE, 1 LOW recensés | 288 coordonnées extraites sur 344 JAR; couverture à expliciter |
| Performance synthétique 100 000 événements | insertion 2,96 s; agrégat SQL p50 464,52 ms, p95 482,45 ms; règles 169,33 s | Transaction annulée, aucun événement conservé; pas une mesure HTTP ou hospitalière |

## Inventaire fonctionnel permanent sauvegardé

La copie de la base au moment de la sauvegarde indique : application `0007_ml`, un compte applicatif, aucun patient, aucune affectation, aucune entrée médicale, aucune alerte, aucun événement d’audit applicatif, aucun dataset ni modèle ML. Le realm `phs-dia` contient deux entités utilisateurs et le realm `master` aucune. Ces quantités sont des observations de sauvegarde, non un inventaire actualisé d’une pile démarrée.

Le modèle ML actif permanent est absent dans cette sauvegarde. Le comportement attendu reste donc la détection par règles; aucune métrique ou prédiction modèle ne doit être présentée comme active. Aucun modèle de test n’a été transféré.

## Vulnérabilités et risques résiduels

- La mise à niveau Keycloak 26.8.2 retire l’avis critique de prise de compte observé sur 26.6.4 dans les JAR analysés. Les avis Java restants et les avis HIGH d’images ne sont pas intégralement qualifiés comme exploitables ou non.
- La mesure JVM contre l’avis OpenJDK Base64 désactive l’intrinsèque affectée; elle ne remplace pas l’installation d’un JDK corrigé. Sa portée doit être revérifiée avec la version finale de l’image.
- L’intégration applicative à l’Admin REST de Keycloak 26.8.2 reste non prouvée après changement de scope. Ne pas désactiver la validation d’audience.
- Le parcours TOTP cloné n’a pas réussi; la continuité MFA doit être reproduite avant de toucher au permanent. Les credentials d’origine ont été préservés dans la sauvegarde.
- Une détection de désynchronisation Keycloak/PostgreSQL ne constitue pas une réconciliation durable. Aucun mécanisme compensatoire complet n’est encore prouvé pour tous les échecs partiels.
- Les adresses IP restent dépendantes des proxys de confiance et des réseaux Docker. Ne pas faire confiance à des `X-Forwarded-For` arbitraires.
- Rétention, rotation et archivage des journaux restent hors de cette preuve de mise en service.
- L’authentification administrative temporaire autorisée a concerné la copie. La dernière identité temporaire créée a reçu une réponse de suppression 204; un essai antérieur avait utilisé le nom littéral `LOT7B_RECOVERY_USER`, et son retrait n’a pas été confirmé après expiration du jeton. Vérifier et retirer cette identité sur la copie avant toute nouvelle utilisation. Aucun compte de récupération permanent n’a été créé.

## Conditions obligatoires avant mise à jour

1. Rejouer sur la copie la demande client-credentials avec `scope=kc-admin-api`, inspecter uniquement les noms de claims requis, puis réussir réellement `GET /admin/realms/phs-dia/events` en HTTP 200 avec `view-events`, sans `realm-admin`.
2. Finaliser un parcours OIDC/PKCE navigateur avec TOTP administrateur valide sur la copie. Ne pas modifier les credentials permanents pour contourner l’échec.
3. Qualifier le HIGH Guava et les avis image résiduels, vérifier les versions précises du JDK et des images, et confirmer l’absence de risque critique bloquant.
4. Vérifier le thème PHS-DIA sur le parcours de login, TOTP, configuration MFA, changement obligatoire du mot de passe et erreurs.
5. Avant la fenêtre permanente, refaire un point de sauvegarde à froid, revalider les sommes et restaurer cette sauvegarde fraîche sur une cible distincte. Conserver l’ancienne image, la configuration et le point de restauration pour le rollback.
6. Seulement ensuite, démarrer la procédure contrôlée : Keycloak compatible, permission minimale, migrations app vers `0009`, reconstruction des images, recette des quatre rôles, collecte/déduplication/intégrité, et persistance après redémarrage.

## Procédure de rollback préparée

Ne pas employer `docker compose down -v`, `docker system prune`, ni supprimer ou remplacer un volume. En cas d’échec après démarrage, arrêter proprement les services concernés sans supprimer leurs volumes, remettre les références d’images/configuration précédentes, puis restaurer les dumps et volume sauvegardés uniquement après décision explicite et vérification de la cible. Les commandes exactes doivent être générées à partir du Compose permanent réellement inventorié au moment de la fenêtre; elles ne sont volontairement pas codées ici avec des chemins ou noms de volume supposés.

## Reprise

```bash
cd /home/monol/Projets/PHS-DIA-app
git status -sb
docker ps -a --format '{{.Names}} {{.Status}} {{.Ports}}'
cd /home/monol/.local/state/phs-dia/lot7b-pre-e6471ee
sha256sum --quiet -c SHA256SUMS
sha256sum --quiet -c RESTORE.SHA256
```

Les fichiers `/tmp/7b-*` et `/tmp/7b-e2e.env` sont temporaires; certains contiennent des secrets et ne doivent ni être affichés, ni copiés dans Git. Ne relancer les scripts de provisionnement qu’après inspection de leur cible et de leur logique de suppression des identités temporaires.

## Résolution ciblée Lot 7B.1

### TOTP : cause et correction

Le défaut provenait du script de préparation du test : il utilisait la valeur interne du credential Keycloak comme si elle était déjà encodée en Base32 et la passait en majuscules. Cette valeur est ici un secret UTF-8 de 20 octets. Le générateur Node attend le Base32 de ces octets. La conversion correcte est `base64.b32encode(raw.encode()).decode().rstrip('=')`, versionnée dans `tools/lot7b_otp_env.py`. Elle lit seulement `candidate_iam` et écrit un fichier local de test protégé; elle ne met à jour aucun credential. Le secret n’est jamais affiché.

Horloges hôte et Keycloak mesurées dans le même contrôle : epoch UTC `1797113419` des deux côtés. Le générateur Node utilise `Date.now()` sur le même hôte. Politique effective conservée : TOTP, HmacSHA1, 6 chiffres, période 30 s, fenêtre 1. Les codes sont calculés à la soumission; la reconnexion après enrôlement attend le prochain pas de 30 secondes. Les preuves ne nécessitent ni fenêtre élargie ni comparaison avec un ancien serveur.

`frontend/integration/keycloak-lot7b.mjs` a réussi : compte ADMIN_SYS d’origine déjà enrôlé; enrôlement initial et reconnexion de deux nouveaux comptes synthétiques ADMIN_SYS et ADMIN_HOSP; refus explicite d’un mauvais code à chaque connexion déjà enrôlée; accès API 200 après le bon code. PKCE S256 et feuille CSS du thème PHS-DIA sont vérifiés. Le thème transmet correctement le formulaire natif. Les enregistrements complets des credentials du compte d’origine correspondent encore à ceux de la base source restaurée après tous les essais. Les deux nouveaux comptes de recette sont conservés désactivés.

### Audience et permissions administratives

La documentation officielle impose la portée `kc-admin-api` et une audience correspondant à l’URL de l’API administrative, et non la chaîne littérale `admin-api` : [guide Keycloak 26.8.2](https://www.keycloak.org/docs/26.8.2/upgrading/#_admin_rest_api_audience_check). L’ancienne assertion de la sonde était incorrecte. La portée intégrée est affectée au client comme scope optionnel et demandée par le backend déjà corrigé au commit `34f70ec`.

Un nouveau jeton a effectivement `scope=kc-admin-api email profile roles` et les audiences `http://localhost:8080/iam/admin/realms/phs-dia` et `realm-management`. L’URL publique, `/iam` et la résolution d’audience concordent; l’appel transporte le jeton via l’URL interne `http://keycloak:8080/iam`. `GET /events` répond 200. Sans demander la portée optionnelle, un jeton neuf reçoit 401 sur la même route. La vérification d’audience demeure donc active.

Permissions effectives : `view-realm`, `manage-users` préexistants et `view-events` ajouté précédemment. Aucun `realm-admin`. Les créations des deux comptes synthétiques, modifications des rôles, désactivations et déblocages ont réussi via les API applicatives, et une tentative de création de rôle realm par le service account a reçu 403. Le 401 correspond ici à l’audience/scope manquant; le 403 testé correspond à une autorisation insuffisante avec un jeton valide.

La collecte réelle Keycloak → backend → PostgreSQL réussit. À une mesure, la table contenait 268 événements et 268 identifiants distincts. Plusieurs cycles ont réussi sans duplication d’identifiant; le nombre total peut augmenter même sans connexion utilisateur, car l’obtention des jetons service produit des événements CLIENT_LOGIN. La chaîne d’audit passe. Le test Chromium reçoit 200 sur l’API d’audit, constate `available=true` sur le statut de collecte et affiche le dashboard. Une sonde complémentaire attend explicitement le texte « Collecte Keycloak disponible. » à l’écran et passe.

### Retrait de la récupération temporaire

La copie contenait encore `lot7b_recovery_user`, version normalisée du nom `LOT7B_RECOVERY_USER`. Le logout du compte invalide immédiatement son jeton; supprimer ensuite le compte avec ce jeton avait provoqué 401. La procédure corrigée déconnecte le compte, obtient un nouveau jeton, puis le supprime via Admin REST (204). Vérifications finales en lecture seule : aucun utilisateur dans `master`, aucun nom de récupération et aucune session dans `master`. Aucun recours à l’écriture directe des tables Keycloak et aucun nouveau bootstrap nécessaires. La [procédure officielle](https://www.keycloak.org/server/bootstrap-admin-recovery) impose le retrait des identités temporaires; celui-ci est désormais prouvé sur la copie.

### Tests et limites

- Chromium ciblé : terminé avec code 0, deux rôles administrateurs couverts, opérations comptes et révocation incluses.
- Sonde dashboard réel : code 0, collecte affichée disponible.
- Jeton sans portée : 401; jeton avec portée : 200; opération non autorisée : 403.
- Credentials originaux préservés : comparaison exacte réussie.
- Nettoyage : DELETE 204, compteurs master utilisateurs/sessions à zéro.
- ESLint réussi et syntaxe Python valide. Aucun code React de production ou backend applicatif modifié dans cette intervention; aucun rebuild ni nouveau scan requis.
- Les essais de sondes ont connu un chemin temporaire protégé, un sélecteur d’erreur absent et une attente insuffisante avant l’échange du code OIDC. Ces problèmes ont été corrigés et les parcours complets rejoués avec succès.

Les risques de dépendances et de réconciliation mentionnés précédemment restent hors de cette intervention. Les tests n’autorisent pas encore le démarrage de la mise à jour permanente. Tous les comptes et données permanents sont restés intacts.

### Commandes ciblées de reproduction

Les fichiers `.env` de test restent hors Git, mode 0600. Le script d’export s’exécute uniquement dans la copie avec les montages décrits dans son en-tête et l’image existante; ne pas afficher son fichier de sortie.

```bash
cd /home/monol/Projets/PHS-DIA-app
node --env-file=/tmp/7b1-e2e.env frontend/integration/keycloak-lot7b.mjs
cd frontend
npm run lint
```

Chaque exécution de la recette crée deux comptes synthétiques distincts et les laisse désactivés. La sonde de nettoyage temporaire utilisée est conservée sous `/tmp/7b1-cleanup.py`; sa cible doit être vérifiée avant toute réutilisation. Il n’y a plus d’identité de récupération pour la rejouer telle quelle. Aucun jeton ni mot de passe ne figure dans ces commandes.
