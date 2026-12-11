# Validation du Lot 4 — modules hospitaliers

## État initial et périmètre

Branche `feat/application-finalization`, référence propre `087c728`. Recette sur le projet Compose `phs-dia-lot1`, port 18881 et volume PostgreSQL `phs-dia-lot2_postgres-data`. Références relues pour le lot [SRS](specifications/SRS_PHS-DIA_v1.0.pdf), [SDD](specifications/SDD_PHS-DIA_v1.0.pdf), audit `APPLICATION_STATUS.md` du worktree principal et rapports des [lots 1](KEYCLOAK_AUDIT_VALIDATION.md), [2](DETECTION_ML_VALIDATION.md) et [3](AUDIT_ALERTS_DASHBOARD_VALIDATION.md).

M3, M4 et M5 utilisaient déjà des routes et services distincts, le contrôle de propriété, les clés étrangères et les index uniques partiels. La recherche administrative portait sur une liste téléchargée. Les refus métier ne renseignaient pas la ressource. Le remplacement pouvait changer de type d’affectation. La lecture clinique consultait la liste des affectations sans verrou de lecture sur le lien utilisé. La liste des médecins de prise en charge se fondait sur les libellés des affectations.

## Permissions

| Opération | ADMIN_SYS | ADMIN_HOSP | ASSISTANT | MEDECIN |
| --- | --- | --- | --- | --- |
| Créer un dossier administratif | Refus | Oui | Oui | Refus |
| Lire, rechercher ou modifier les dossiers administratifs | Refus | Tous | Dossiers créés par le compte | Refus |
| Lire ou gérer les affectations administratives | Refus | Tous | Dossiers créés par le compte | Refus |
| Lire un dossier clinique et les entrées de tous ses auteurs | Refus | Refus | Refus | Avec une affectation active |
| Ajouter une entrée clinique | Refus | Refus | Refus | Avec une affectation active |
| Modifier une entrée clinique | Refus | Refus | Refus | Affectation active et auteur connecté |
| Lire le journal métier | Oui | Refus | Refus | Refus |

Le créateur et l’auteur viennent de l’identité résolue par le backend. Les schémas rejettent les champs supplémentaires. Un JWT valide ne remplace jamais le contrôle d’affectation lors d’une nouvelle requête. Les dossiers administratifs renvoient uniquement leurs champs propres. Les refus liés à une ressource portent l’identifiant demandé, sans enregistrer le contenu de la requête.

## Corrections et contrats

| Route | Contrat |
| --- | --- |
| `GET /api/patients` | Historique de retour tableau conservé. `paged=true` retourne `{items,total}`. `search` cherche littéralement dans prénom, nom et UUID, indépendamment de la casse. `assigned` filtre la présence d’au moins une affectation active. Le filtre du créateur et la recherche précèdent le comptage et le découpage. `limit` de 1 à 1 000, `offset` de 0 à 1 000 000, tri date de création décroissante puis UUID. |
| `POST /api/patients`, `GET/PUT /api/patients/{id}` | Création 201, lecture ou modification 200. Accès hors périmètre 403, patient inexistant pour un rôle administratif 404, validation d’entrée 422. |
| `GET /api/assignment-targets/{kind}` | Services préchargés ou comptes médecins actifs. |
| `GET/POST /api/patients/{id}/assignments` | Historique avec début et fin. Ajout ou remplacement 201. `previousId` doit désigner une affectation active du même dossier et du même type. Doublon actif 409, cible invalide ou remplacement entre types 422. |
| `DELETE /api/patients/{id}/assignments/{id}` | Retrait logique 204. La ligne inactive reste consultable dans l’historique administratif. |
| `GET /api/records/patients`, `GET /api/records/activity` | Affectations actives du médecin et activité autorisée. Liste des patients triée par date d’affectation décroissante. |
| `GET /api/records/{id}` | Lecture avec verrou partagé du lien actif pendant la transaction. Historique complet. Participants tirés des affectations et des identités d’auteur. Dossier hors affectation, y compris identifiant inconnu, refusé avec 403. |
| `POST /api/records/{id}/entries`, `PUT /api/records/{id}/entries/{entryId}` | Diagnostic, prescription ou observation. Seul l’auteur encore affecté peut modifier le contenu. Une entrée d’un autre dossier retourne 404 si le médecin a accès au dossier de l’URL. Le type d’entrée est fixe lors de l’édition. |
| `GET /api/audit/business`, `GET /api/audit/integrity` | Traces et vérification du chaînage par ADMIN_SYS. |

Les listes connectées réutilisent CSS Modules, les formulaires et les composants existants. Le détail administratif peut être chargé par identifiant indépendamment de la page courante. La liste administrative connectée demande une page de huit dossiers et leurs affectations. Les dashboards administratifs et le sélecteur du module affectations gardent leur chargement historique.

**Migrations.** Les contraintes de `0002_patients`, `0003_assignments` et `0004_records` restent suffisantes pour la recette. PostgreSQL expose les index `uq_active_doctor_assignment`, `uq_active_service_assignment` et `ix_assignments_patient_id`. Le remplacement utilise une transaction PostgreSQL unique. La migration en tête reste `0009_security_views`.

## Traçabilité de recette

| SRS | Vérification ciblée dans le scénario connecté |
| --- | --- |
| EF-13 | Création par le formulaire assistant et l’API ADMIN_HOSP. Créateurs vérifiés. Tentative de forçage rejetée. |
| EF-14 | Modification personnelle assistant et par ADMIN_HOSP, refus croisés entre assistants. |
| EF-15 | Recherche prénom, nom et UUID, total, navigation sur neuf résultats. |
| EF-16 | Deux assistants authentifiés. Totaux filtrés et refus croisés. |
| EF-17 | Lecture administrative et contrôle des champs exposés. |
| EF-18 | Lecture de l’historique des affectations et refus hors périmètre. |
| EF-19 | Deux services actifs, concurrence et doublon refusé. |
| EF-20 | Deux médecins actifs pour un même patient, refus de s’auto-affecter. |
| EF-21 | Remplacement valide, changement de type refusé, annulation transactionnelle sur doublon. |
| EF-22 | Retrait logique, refus médical avec JWT encore accepté sur `/auth/me`. |
| EF-23 | Dates et maintien du lien clos dans l’historique. |
| EF-24 | Ordre récent → ancien, exclusion du patient retiré. |
| EF-25 | Accès des médecins affectés et refus des autres rôles et du médecin tiers. |
| EF-26 | Historique commun aux deux auteurs et conservé après le retrait. |
| EF-27 | Diagnostic ajouté par le premier médecin, auteur vérifié. |
| EF-28 | Prescription ajoutée par le deuxième médecin. |
| EF-29 | Observation créée depuis le formulaire clinique. |
| EF-30 | Modification personnelle depuis le formulaire, refus sur l’entrée d’autrui, mauvais dossier et retrait. |
| EF-31 | Deux médecins et trois services historiques affichés dans les données renvoyées. |

## Résultats et captures

- Quatre tests backend JWT et ABAC réussis. La suite frontend a réussi ses onze tests, ainsi que le lint, TypeScript et les builds de production local et connecté.
- `alembic current` a confirmé `0009_security_views` et `alembic check` a confirmé la cohérence des modèles.
- Les deux premiers lancements du scénario connecté ont rencontré des sélecteurs de formulaire trop larges ou trop stricts. La recette utilise désormais le libellé exact du prénom et des sélecteurs spécifiques pour le type et la cible d’affectation.
- Parcours connecté final réussi en 62 s. Un assistant a créé le dossier, deux médecins ont partagé trois entrées de types distincts et le retrait d’un médecin a déclenché des refus avec son JWT toujours accepté par `/auth/me`. Le second médecin a relu les trois entrées. La concurrence sur un service a donné 201 et 409. ADMIN_SYS a retrouvé les traces et la chaîne d’intégrité a été vérifiée.
- [Historique clinique des trois entrées fictives](captures/lot4/clinique.png).
- [Patient fictif retrouvé par identifiant depuis l’espace administratif](captures/lot4/administration.png).

## Fichiers et limites

- `backend/app/modules/{patients,assignments,records}` pour les requêtes, contrôles et contrats ciblés. `backend/app/modules/users/service.py` pour la ressource des refus.
- `frontend/src/api/{business,patients}.ts`, `frontend/src/pages/patients/PatientsPage.tsx` et `frontend/src/app/ConnectedWorkspace.tsx` pour le chargement connecté.
- `frontend/integration/{auth,business-lot4}.mjs` et `backend/tests/security_views_fixture.py` pour la recette.
- Le catalogue de trois services reste dans le module d’affectation. Le SDD décrit des références persistantes. Le Lot 4 n’introduit aucun catalogue autonome.
- Le chargement historique des dashboards administratifs et du sélecteur d’affectations reste à mesurer sur des volumes réalistes. La comparaison des noms est sensible aux accents. Un décalage peut déplacer les pages entre deux requêtes lorsque de nouveaux dossiers arrivent.
- La recette de retrait couvre les requêtes suivantes et la conservation des entrées. Elle ne mesure pas le délai de notification d’un écran clinique qui resterait ouvert et inactif.

## Reproduction isolée

```bash
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 up --build --wait --wait-timeout 240
docker cp backend/tests phs-dia-lot1-backend-1:/tmp/lot4-tests
docker exec phs-dia-lot1-backend-1 python -m unittest discover -s /tmp/lot4-tests -p test_security.py -v
docker exec phs-dia-lot1-backend-1 alembic current
docker exec phs-dia-lot1-backend-1 alembic check
(cd frontend && npm run lint && npm run typecheck && npm run build && npm test)
docker cp backend/tests/security_views_fixture.py phs-dia-lot1-backend-1:/tmp/security_views_fixture.py
umask 077
docker exec -e PYTHONPATH=/srv phs-dia-lot1-backend-1 python /tmp/security_views_fixture.py --admin-only > /tmp/phs-lot4-browser.env
mkdir -p docs/captures/lot4
PHS_TEST_BUSINESS_LOT4=1 PHS_BUSINESS_CAPTURE_DIR=docs/captures/lot4 node --env-file=/tmp/phs-dia-lot2.env --env-file=/tmp/phs-lot4-browser.env --test frontend/integration/auth.mjs
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 stop
```

Utiliser l’environnement protégé du Lot 2. Le scénario crée des comptes et dossiers synthétiques à chaque exécution. Le mode `PHS_TEST_BUSINESS_LOT4` isole la recette métier de l’ancien scénario qui déclenche l’entraînement ML.
