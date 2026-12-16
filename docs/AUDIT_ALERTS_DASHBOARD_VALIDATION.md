# Validation du Lot 3 — audit, alertes et dashboard de sécurité

## État initial

Référence `ba1fb76` sur `feat/application-finalization`, avec arbre applicatif initialement propre. Le projet Compose `phs-dia-lot1` a réutilisé le volume `phs-dia-lot2_postgres-data` et le modèle de test Isolation Forest v3. Le proxy isolé écoute sur le port 18881. La pile permanente `phs-dia-dev` reste hors recette.

Les listes connectées chargeaient au plus 1 000 lignes, puis filtraient et comptaient localement. Le détail d’une alerte dépendait de ce chargement et du chargement du journal d’authentification. Le dashboard agrégeait ces mêmes listes. Les dates des vues ne partageaient pas de contrat de filtrage commun. Références [SRS](specifications/SRS_PHS-DIA_v1.0.pdf), [SDD](specifications/SDD_PHS-DIA_v1.0.pdf), audit applicatif `APPLICATION_STATUS.md` conservé dans le worktree expérimental, [Lot 1](KEYCLOAK_AUDIT_VALIDATION.md) et [Lot 2](DETECTION_ML_VALIDATION.md).

## Contrats HTTP

Toutes les routes suivantes exigent le rôle ADMIN_SYS. Les listes existantes acceptent `paged=true` pour retourner `{items, total}`. Le retour historique sous forme de tableau reste disponible sans ce paramètre. Limite par requête de 1 à 1 000, valeur par défaut 100. Décalage de 0 à 1 000 000, valeur par défaut 0. Le total et la page filtrée proviennent de la même instruction SQL. Les dates d’entrée sont des horodatages ISO avec fuseau et la période suit `[since, until)`. L’écran compose ces bornes en UTC et affiche les événements dans le fuseau du navigateur.

| Route | Filtres et résultat |
| --- | --- |
| `GET /api/audit/authentication` | Source Keycloak. `actor` UUID exact, `user` recherche littérale insensible à la casse, `kind` exact, `ip` IPv4/IPv6, `result` Autorisé (LOGIN) ou Refusé (LOGIN_ERROR), `since`, `until`. Date et ID décroissants. |
| `GET /api/audit/business` | Source application. `actor`, `user`, `action` exacte, `target` UUID, `ip`, `result` Autorisé ou Refusé, `since`, `until`. Date et position dans la chaîne décroissantes. Les échecs techniques restent consultables sans filtre de résultat. |
| `GET /api/audit/integrity` | Nombre d’entrées et vérification du chaînage existant. |
| `GET /api/alerts` | `severity`, `status` (`pending`, `handled`), `origin` (`rule`, `ml`), `rule` exacte, `since`, `until`. Date de l’événement et UUID décroissants. L’origine filtre chaque alerte individuelle. |
| `GET /api/alerts/{id}` | Événement, utilisateur et IP disponibles, déclencheurs associés au même événement, sévérité, score et métadonnées stockées, acquittement. UUID inconnu → 404. Deux types de déclencheurs sur le même événement indiquent une détection combinée. |
| `PUT /api/alerts/{id}/acknowledge` | 204, y compris lors d’une répétition. La première requête enregistre l’auteur, l’heure et une entrée chaînée `alerte_acquittee` dans la même transaction. UUID inconnu → 404. |
| `GET /api/audit/summary` | Bornes obligatoires, 93 jours au maximum. Comptes de connexions, échecs, sujets distincts connectés, événements avec score, alertes par sévérité et statut, série journalière UTC, cinq événements et cinq alertes récents. Nombre de comptes actifs fourni comme état courant. |
| `GET /api/audit/collection-status` | Dernière collecte réussie et disponibilité courante du collecteur. État courant du modèle issu de `GET /api/ml/models`. |

La séparation par source utilise les deux journaux existants. Les compteurs d’événements, de scores et d’alertes décrivent trois populations. Plusieurs alertes peuvent correspondre à un événement. Un acquittement signifie qu’une alerte a été prise en charge.

## Corrections et fichiers

- Contrats de période, sélection paginée et agrégats dans `backend/app/core/{read_filters,pagination}.py` et `backend/app/modules/audit/{router,repository,models}.py`.
- Détail, filtres et mise à jour atomique dans `backend/app/modules/alerts/{router,repository,models}.py`. La dernière étape d’inférence écrit aussi la version et le seuil applicatif dans `backend/app/modules/detection/service.py`.
- Migration additive `backend/migrations/versions/0009_security_views.py` depuis `0008_ml_evaluation`, avec `auth_events.model_version`, `auth_events.model_threshold`, `alerts.handled_by` référençant `users.id`, et index `ix_auth_events_kind_time`, `ix_user_audit_time`. Les champs historiques indisponibles restent NULL. Le déclencheur et les permissions SQL du journal chaîné sont conservés.
- Écrans connectés dans `frontend/src/pages/security/ConnectedSecurity.tsx` et routage dans `frontend/src/app/ConnectedWorkspace.tsx`. Le service de chargement de `frontend/src/api/securityBackend.ts` est limité aux besoins de `frontend/src/pages/ml/ModelsPage.tsx`. Les écrans de démonstration gardent leur service dédié.
- Recette dans `backend/tests/security_views_fixture.py` et `frontend/integration/auth.mjs`. Les événements, IP de documentation et scores injectés pour ce parcours sont des fixtures synthétiques. Ils testent l’affichage et les agrégats sur PostgreSQL.

## Résultats de recette

- Cas contrôlé du 1ᵉʳ au 14 février 2026 (fin exclue). 25 événements, 12 connexions réussies, 13 échecs, 1 événement avec score, 26 alertes. Les filtres retrouvent l’événement le plus ancien, absent des premières pages. Deux événements au même instant et la borne exclusive ont été vérifiés.
- Les identifiants inexistants et paramètres invalides ont retourné les statuts attendus. Les trois rôles ADMIN_HOSP, ASSISTANT et MEDECIN reçoivent 403 sur les accès directs aux routes de sécurité, y compris détail et acquittement.
- Le double acquittement simultané reçoit deux 204, avec une seule trace chaînée. Le contrôle API d’intégrité reste valide. Le détail hors page affiche score synthétique +0,125, seuil 0 et version de test 3.
- 14 tests backend et 11 tests frontend exécutés avec succès. Lint, TypeScript, build de production connecté et `alembic check` réussis. Migration courante `0009_security_views`.

Lors d’une répétition sur le volume conservé, le scénario Chromium attendait le nouvel administrateur sur la première page de la liste des comptes. Le scénario recherche désormais l’identifiant avant de vérifier la ligne. Le parcours Chromium connecté vérifie aussi la navigation entre pages, les résultats vides, la réinitialisation, les thèmes à 320 px et l’acquittement depuis le détail.

## Captures synthétiques

- [Détail d’une alerte combinée](captures/lot3/lot3-alerte.png)
- [Dashboard pour la période de recette](captures/lot3/lot3-dashboard.png)

## Traçabilité

| SRS | Statut de recette |
| --- | --- |
| EF-34 à EF-36 | Pagination et recherche d’un événement d’authentification ancien vérifiées. Filtres métier revus et requête d’acquittement filtrée par action, cible et résultat vérifiée. |
| EF-37 | Lecture de l’intégrité vérifiée après les écritures concurrentes, avec le mécanisme PostgreSQL hérité. |
| EF-38 à EF-41 | Règles et inférence conservées. La conformité complète de la règle de volume reste ouverte. |
| EF-42 à EF-44 | Liste filtrée, détail hors page, accès direct, acquittement et unicité de sa trace vérifiés. |
| EF-45 | Agrégats sur plusieurs pages, période, état de collecte et modèle de test actif. |

## Limites restantes

- La règle de volume utilise toujours au moins 10 tentatives sur 10 minutes. Le SDD propose plus de trois fois la moyenne et laisse en attente la définition de la moyenne et de l’historique admissible.
- La pagination par décalage peut se déplacer entre deux requêtes lorsque la collecte ajoute des événements. Le tri est déterministe pour un jeu donné.
- Le filtre IP compare la représentation canonique de la requête au texte stocké. Des représentations historiques non canoniques d’une même IPv6 peuvent ne pas correspondre.
- Les scores antérieurs à la migration peuvent manquer de seuil ou de version stockés. Les anciens acquittements peuvent manquer d’auteur. La recette porte sur le collecteur et le modèle de la pile isolée. La série du dashboard affiche les jours comportant des événements.

## Reproduction isolée

Utiliser le fichier d’environnement local protégé du Lot 2 et le volume indiqué ci-dessus. Les commandes de fixture créent un ADMIN_SYS avec mot de passe temporaire et préservent les données de recette existantes. Exécuter depuis le worktree de la branche applicative.

```bash
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 up --build --wait --wait-timeout 240
docker exec phs-dia-lot1-backend-1 alembic current
docker exec phs-dia-lot1-backend-1 alembic check
docker cp backend/tests phs-dia-lot1-backend-1:/tmp/lot3-tests
docker exec phs-dia-lot1-backend-1 python -m unittest discover -s /tmp/lot3-tests -v
(cd frontend && npm test && npm run lint && npm run typecheck && npm run build)
docker cp backend/tests/security_views_fixture.py phs-dia-lot1-backend-1:/tmp/security_views_fixture.py
umask 077
docker exec -e PYTHONPATH=/srv phs-dia-lot1-backend-1 python /tmp/security_views_fixture.py > /tmp/phs-lot3-browser.env
mkdir -p docs/captures/lot3
PHS_TEST_SECURITY_VIEWS=1 PHS_TEST_SECURITY_CAPTURE_DIR=docs/captures/lot3 node --env-file=/tmp/phs-dia-lot2.env --env-file=/tmp/phs-lot3-browser.env --test frontend/integration/auth.mjs
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 stop
```
