# Validation de sécurité — Lot 5

## Périmètre et architecture

Point de départ `cd68577`, branche `feat/application-finalization`. Pile `phs-dia-lot1` sur le port 18881, volume conservé `phs-dia-lot2_postgres-data`. Comptes et patients exclusivement synthétiques. Les lots [1](KEYCLOAK_AUDIT_VALIDATION.md), [2](DETECTION_ML_VALIDATION.md), [3](AUDIT_ALERTS_DASHBOARD_VALIDATION.md) et [4](BUSINESS_MODULES_VALIDATION.md), l’audit `APPLICATION_STATUS.md` et les [exigences](specifications/SRS_PHS-DIA_v1.0.pdf) ont servi de référence avec le [SDD](specifications/SDD_PHS-DIA_v1.0.pdf).

React utilise `phs-web`, client public Authorization Code avec PKCE S256. Keycloak gère TOTP, renouvellement et sessions. Les secrets de `phs-api`, client confidentiel, restent côté serveur. FastAPI vérifie RS256, JWKS du realm configuré, émetteur, audience, type, client, sujet UUID, dates et unicité du rôle métier. L’introspection de session et la vérification du profil en base suivent la vérification cryptographique. Les jetons du navigateur restent en mémoire. Les cookies SSO Keycloak servent au parcours OIDC. Les API métier utilisent l’en-tête Bearer et le trajet navigateur est de même origine. Le risque CSRF par envoi automatique d’un cookie applicatif est ainsi réduit. Le frontend purge la session sur 401 et une vue clinique efface sa copie du dossier lorsque le serveur refuse sa lecture ou une édition.

Nginx est le seul service publié, sur la boucle locale. PostgreSQL n’a aucun port hôte et le réseau de données est interne. Keycloak et l’application utilisent deux bases et rôles distincts. PostgreSQL a confirmé les deux refus de privilège CONNECT croisé et les deux déclencheurs du journal activés. Nginx écrase les en-têtes d’adresse client pertinents, et Keycloak et Uvicorn limitent leur confiance à l’adresse du proxy. Les routes d’administration Keycloak restent derrière le réseau interne. Le backend s’exécute avec l’UID 10001. Le maître Nginx conserve les privilèges nécessaires à la configuration actuelle. En développement Keycloak démarre en `start-dev`. Le déploiement doit utiliser HTTPS, un certificat de confiance et le mode serveur approprié. Références [Keycloak reverse proxy](https://www.keycloak.org/server/reverseproxy) et [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

## Inventaire et autorisations

Préfixe `/api` sauf `/health`. Les variantes regroupées dans une ligne partagent la même autorisation. **Propre** signifie créé par l’assistant authentifié. **Actif** signifie affectation médicale active vérifiée en base. **Auteur** s’ajoute au contrôle d’affectation.

| Endpoints | ADMIN_SYS | ADMIN_HOSP | ASSISTANT | MEDECIN |
| --- | --- | --- | --- | --- |
| GET `/auth/me` | Oui | Oui | Oui | Oui |
| GET/POST `/users`, PUT `/users/{id}`, `/users/{id}/status` | Oui | 403 | 403 | 403 |
| GET/POST `/patients` | 403 | Oui | Création et liste propre | 403 |
| GET/PUT `/patients/{id}` | 403 | Tous | Propre | 403 |
| GET `/assignment-targets/{kind}` | 403 | Oui | Oui | 403 |
| GET/POST `/patients/{id}/assignments`, DELETE `/patients/{id}/assignments/{assignment}` | 403 | Tous | Propre | 403 |
| GET `/records/patients`, `/records/activity` | 403 | 403 | 403 | Actif. Activité limitée à ses entrées |
| GET `/records/{id}`, POST `/records/{id}/entries` | 403 | 403 | 403 | Actif |
| PUT `/records/{id}/entries/{entry}` | 403 | 403 | 403 | Actif et auteur |
| GET `/audit/{authentication,business,integrity,collection-status,summary}` | Oui | 403 | 403 | 403 |
| GET `/alerts`, `/alerts/{id}`, PUT `/alerts/{id}/acknowledge` | Oui | 403 | 403 | 403 |
| GET `/ml/datasets`, `/ml/datasets/synthetic.csv`, `/ml/models`, POST `/ml/datasets`, `/ml/datasets/{id}/train`, PUT `/ml/models/{version}/decision` | Oui | 403 | 403 | 403 |

`/health` et `/api/openapi.json` sont publics. Le premier vérifie l’accès à PostgreSQL et aux clés publiques Keycloak, le second expose le contrat. Aucun des deux ne renvoie de dossier ou de secret. Les recherches et comptes ABAC appliquent le périmètre avant pagination.

## EF-01 à EF-12

| Exigence | État de recette |
| --- | --- |
| EF-01 | Chromium connecté sur les quatre rôles, code OIDC et présence du défi S256. |
| EF-02 | Déconnexion, invalidation et retour à l’accès protégé dans l’onglet frère. |
| EF-03 | Tests cryptographiques avec clés locales, mauvaise signature, mauvais realm, audience et client, expiration, validité temporelle, jeton illisible et erreur JWKS. Le fournisseur JWKS est simulé pour les erreurs unitaires. Rotation réelle non mesurée. |
| EF-04 | Enrôlement TOTP des deux rôles administrateurs et connexion classique des autres rôles sur la pile de recette. |
| EF-05 | Routes protégées sans session, API 401, navigateur réorienté vers Keycloak. |
| EF-06 | Expiration et date future refusées par le validateur. La durée maximale d’une session Keycloak entière et un cycle d’expiration/renouvellement en temps réel restent à mesurer dans cette recette. |
| EF-07 | Création, authentification du compte créé, doublon et rôle hors contrat rejetés. |
| EF-08 | Modification de profil et rôle via API, synchronisation observée lors du parcours. Panne IAM simulée avec passage en état non synchronisé et trace d’échec. Réconciliation après un échec de confirmation PostgreSQL restant à éprouver. |
| EF-09 | Désactivation et 401 sur la requête suivante avec ancien jeton. |
| EF-10 | Déblocage exécuté. L’ancien jeton est resté invalide. |
| EF-11 | Rôle modifié puis ancienne session refusée. Champs de permissions supplémentaires rejetés. |
| EF-12 | Tableau statique des rôles et permissions dans l’écran ADMIN_SYS, rapproché de l’inventaire backend. |

Sur le premier parcours, le 401 après désactivation a été reçu 10 ms après réception de la réponse de mutation, en incluant la requête suivante. La recette finale a observé 7 ms dans les mêmes conditions. Ces observations locales ne bornent ni le délai de propagation dans un cluster ni le retrait de données d’un écran inactif.

## Constats et corrections

| Réf. | Catégorie et gravité | Condition et constat | Correction et contrôle |
| --- | --- | --- | --- |
| SEC-01 | A02 confidentialité, moyenne | Les réponses métier dépendaient du réglage de cache du client, hors réponse de création de compte. Un intermédiaire devait interpréter correctement les réponses authentifiées. | `Cache-Control: no-store` sur les réponses API. En-tête vérifié sur GET comptes et 401. |
| SEC-02 | A05 configuration, moyenne | Le plafond Nginx implicite de 1 Mio contredisait le contrat CSV de 2 Mo et s’appliquait aussi aux autres opérations. | Plafond général API à 128 Kio, enveloppe JSON jusqu’à 12 Mio sur la route d’import. Le backend maintient le plafond CSV de 2 000 000 octets et rejette les champs supplémentaires. Import surdimensionné refusé en 422 dans Chromium. |
| SEC-03 | A07 identité, faible | Les dates de JWT pouvaient bénéficier d’une conversion implicite dans la bibliothèque. | Entiers exigés pour `iat`, `exp` et `nbf` présent. Tests de rejet associés. |
| SEC-04 | A01 contrôle d’accès, moyenne | Une édition refusée pouvait laisser visible le dossier chargé dans l’onglet. | Purge de la vue clinique sur 403 et purge sur lecture échouée. Les parcours d’affectation et de propriété réutilisent le backend du Lot 4. |
| SEC-05 | A05 configuration, faible | Durcissement navigateur et en-têtes proxy incomplets. | Nginx ajoute `nosniff` et `SAMEORIGIN`, et retire les valeurs port et préfixe de transfert fournies par le client. Origine étrangère sans autorisation CORS. |
| SEC-06 | A06 composants, faible | `minimatch` 11.0.9 signalé par npm. Dépendance transitive de développement. Aucun chemin de l’API n’a été identifié vers cet outillage. | Verrou mis à jour vers 11.0.10. [Advisory CVE-2026-141514](https://github.com/advisories/GHSA-3924-r96c-gp9w). |
| SEC-07 | A06 composants, prioritaire | PyJWT 2.12.1 signalé par OSV, dont des avis concernant la résolution JWKS. La pile utilise un serveur JWKS d’origine fixe. L’algorithme de vérification est fixé à RS256. | PyJWT ciblé à 2.15.1 et vérification de non-régression cryptographique et OIDC. [Avis mainteneur PyJWT](https://github.com/jpadilla/pyjwt/security/advisories?state=published). |
| SEC-08 | A04 intégrité, restant | Les changements utilisateur traversent IAM et PostgreSQL. Un échec tardif peut laisser une écriture distante sans confirmation locale. | Le code existant marque les échecs IAM de synchronisation et refuse un compte incohérent. Une reprise durable des transactions distribuées reste une décision d’architecture. |
| SEC-09 | A09 journalisation, restant | Le rôle SQL propriétaire peut modifier la configuration de sa base. Le chaînage et le déclencheur d’ajout seul protègent les usages normaux. | Prévoir un rôle DDL distinct du rôle d’exécution et un archivage à droits séparés. La rétention 30 j/1 an/5 ans du SDD est une politique documentée. Aucun ordonnanceur de purge ou archivage n’a été relevé. |

Les écritures interrogeant PostgreSQL ont été revues pour l’utilisation de paramètres liés. Les schémas valident UUID, valeurs bornées et types. Le sérialiseur métier d’audit conserve l’acteur, l’action, le résultat, la ressource et l’horodatage. Les traces relues après le parcours médical ne contenaient pas le texte des entrées synthétiques. Nginx désactive l’access log de ce vhost, notamment pour les paramètres OIDC. Les états de formulaires et le journal ont été inspectés sans afficher de jeton. Les textes React sont rendus par interpolation. La recette emploie un fragment de balisage inerte, attendu comme texte dans le dossier médical. La vérification de la confidentialité n’est pas un audit exhaustif de toutes les sorties de chaque conteneur.

## Dépendances, performances et exigences non fonctionnelles

- `npm audit --omit=dev` a remonté zéro avis avant correction. L’audit complet a identifié l’avis minimatch. OSV a reçu les noms et versions de 36 paquets PyPI publics et signalé `pip` 25.0.1 et PyJWT 2.12.1. La comparaison des inventaires finaux ne montre que le changement de PyJWT vers 2.15.1. OSV ne remonte plus d’avis PyJWT pour cette version et rapporte 12 références pour `pip`. L’audit npm final complet remonte zéro avis. `pip` est un outil de construction, sans usage par les requêtes applicatives. `pip check` contrôle la cohérence d’installation. Les détections de scanner ne constituent pas une reproduction.
- Les images inventoriées comprennent Keycloak 26.6.4, PostgreSQL 15-alpine, Python 3.12-slim et Nginx Alpine. Quelques tags de base restent mobiles. Aucun scanner d’image local n’était disponible. La recette ne qualifie pas l’exposition aux avis du JDK et de Keycloak. Une mise à niveau Keycloak se teste sur copie de volume avec retour arrière prévu. [Bulletin fournisseur](https://www.keycloak.org/2026/09/keycloak-2674-released).
- La première mesure de GET patients paginé inclut navigateur, réseau local, vérification IAM et lecture JSON. Dix demandes de 8 lignes, sur 18 dossiers visibles, ont pris 10 à 12 ms. Le parcours final a mesuré 8 à 9 ms sur 27 dossiers visibles. Ces mesures ne qualifient pas le chargement complet du dashboard administratif ni le seuil du SRS sur 100 000 logs.
- ENF-04, ENF-05 et ENF-06 contrôlés par architecture, recette JWT et inspection des chemins de secrets. Le fichier local de recette est en mode 600. La recherche ciblée des signatures de clés privées et jetons connus dans les fichiers suivis n’a renvoyé aucun chemin. Elle ne couvre pas tout l’historique Git.
- ENF-07 et ENF-09 partiellement vérifiés par les parcours JWT, RBAC, ABAC, CORS et le durcissement proxy. ENF-08 vérifié par l’intégrité de la chaîne et revue de son déclencheur, avec la limite du propriétaire SQL. ENF-10 repose sur le contrat numérique et la provenance déclarée des jeux importés. Aucun entraînement dans ce lot.
- ENF-11 et ENF-12 vérifiés sur la pile locale, avec les données existantes conservées lors des reconstructions. ENF-01 et ENF-03 non mesurés, ENF-02 observé sur la pagination locale uniquement. ENF-14 observé sur les erreurs API vérifiées, avec des réponses réseau standard restantes. ENF-13, ENF-15 à ENF-18 hors validation exhaustive de ce lot.

## Exécution et limites de la recette

- Le parcours connecté final a réussi en 53 secondes avec les scénarios Lots 3 et 4, après mise à jour PyJWT. Il a vérifié la purge du dossier ouvert lorsque l’édition est refusée après retrait et le rendu textuel du balisage synthétique. Treize tests backend et onze tests frontend ont réussi, ainsi que le lint, TypeScript, les builds et `alembic check`. Les tests backend couvrent aussi les conditions limites des règles de détection et les interfaces de collecte.
- Trois tests historiques de `test_ml.py` entraînent des estimateurs. Ils ont été exclus pour respecter la contrainte d’absence d’entraînement. Le test de validation CSV a été exécuté.
- Le certificat local éphémère `localhost` a été approuvé explicitement par le client de test. Le port TLS parallèle 18882 a répondu 200 sur `/health` avec TLS 1.3. Le parcours OIDC complet utilise le port 18881 configuré dans le realm existant. La configuration TLS de production reste à éprouver de bout en bout.
- Une première relance du build npm a échoué parce que l’override du manifeste fixait toujours 11.0.9. Manifeste et verrou sont désormais alignés, `npm ci` et l’audit complet ont réussi. La variante finale de l’image backend conserve les versions transitives observées avant le changement.

## Restauration des sources et portée des preuves

Le worktree temporaire a disparu avant le commit. Les corrections et le rapport ont été restaurés à partir du journal de travail conservé. Les sources backend, les contraintes Python et le test de sécurité restaurés correspondent aux fichiers lus dans le conteneur testé. Les vérifications de syntaxe des scénarios JavaScript et des sources Python modifiées ainsi que `git diff --check` ont été rejouées. Les résultats de la recette connectée proviennent de l’exécution antérieure à cette restauration. Les deux piles ont été observées à l’arrêt et leurs volumes sont présents.

## Modifications et reproduction

`backend/app/core/security.py`, `backend/app/main.py`, routeurs ML et comptes, `backend/requirements.txt`, `backend/tests/test_security.py`, configuration Nginx, verrou et override npm, contraintes transitives Python, Dockerfile backend, client API React, vue clinique et scénarios Chromium. Le SRS et le suivi sont référencés dans [TRACABILITE.md](TRACABILITE.md) et [SUIVI.md](SUIVI.md).

Reprendre la pile et le fichier d’environnement protégé du Lot 4. Le fichier temporaire `/tmp/phs-dia-lot2.env` n’était plus disponible lors du contrôle suivant. Pour rejouer la recette sur le volume conservé, il faut restaurer ce fichier depuis une copie protégée avec les valeurs de recette d’origine et `PHS_LOT1_VOLUME=phs-dia-lot2_postgres-data`. Exécuter ensuite le scénario sans activer les options historiques qui entraînent un modèle.

```bash
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 up --build --wait --wait-timeout 240
docker cp backend/tests/security_views_fixture.py phs-dia-lot1-backend-1:/tmp/security_views_fixture.py
umask 077
docker exec -e PYTHONPATH=/srv phs-dia-lot1-backend-1 python /tmp/security_views_fixture.py --admin-only > /tmp/phs-lot5-browser.env
PHS_TEST_SECURITY_LOT5=1 PHS_TEST_SECURITY_VIEWS=1 PHS_TEST_BUSINESS_LOT4=1 node --env-file=/tmp/phs-dia-lot2.env --env-file=/tmp/phs-lot5-browser.env --test frontend/integration/auth.mjs
(cd frontend && npm ci && npm run lint && npm run typecheck && npm run build && npm test && npm audit)
docker cp backend/tests phs-dia-lot1-backend-1:/tmp/lot5-tests
docker exec phs-dia-lot1-backend-1 python -m unittest discover -s /tmp/lot5-tests -p 'test_security.py' -v
docker exec phs-dia-lot1-backend-1 python -m unittest discover -s /tmp/lot5-tests -p 'test_audit*.py' -v
docker exec phs-dia-lot1-backend-1 python -m unittest discover -s /tmp/lot5-tests -p 'test_detection.py' -v
docker exec -e PYTHONPATH=/srv:/tmp/lot5-tests phs-dia-lot1-backend-1 python -m unittest test_ml.PipelineTests.test_rejects_csv_with_personal_columns_or_missing_class -v
docker exec phs-dia-lot1-backend-1 alembic check
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 stop
```

Avant déploiement, vérifier TLS avec les certificats réels, journalisation et rétention sur une plateforme de recette représentative, rotation JWKS, renouvellement expiré, réconciliation IAM et limites d’accès des rôles SQL. Prévoir un scan d’images à partir des digests effectivement déployés et une revue des versions Keycloak et JDK.
