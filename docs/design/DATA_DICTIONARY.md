# Dictionnaire des données et migrations

Référence physique : modèles SQLAlchemy et migrations 0001 à 0009, inspectés sans connexion aux bases. [ERD](rendered/donnees_er.svg) · [Classes métier](rendered/classes_domaine.svg) · [Source structurée](data_dictionary.json). Les champs ci-dessous sont ceux de la base app, pas les tables internes de Keycloak. L’extraction AST ne crée ni moteur DB ni modèle ML.

Les contraintes SQL ont été rapprochées des neuf migrations. « Non nul » est une contrainte de persistance; « défaut client » n’est pas un DEFAULT SQL. Les champs role/kind/sex ont des validations métier, sans inventer de contrainte CHECK en base. FetchedValue signale au mapper une valeur fournie notamment par un trigger; ce n’est pas un DEFAULT SQL ajouté par cette notation.

## alerts

SQLAlchemy Core Table. Source : [backend/app/modules/alerts/models.py](../../backend/app/modules/alerts/models.py). Migration(s) : `0006_detection + 0009_security_views`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK |
| `event_id` | text | non | FK auth_events.id |
| `rule` | text | non | — |
| `severity` | text | non | — |
| `handled_at` | timestamptz | oui | — |
| `handled_by` | uuid | oui | FK users.id |
## assignments

Classe Assignment. Source : [backend/app/modules/assignments/models.py](../../backend/app/modules/assignments/models.py). Migration(s) : `0003_assignments`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK; default: uuid4 |
| `patient_id` | uuid | non | FK patients.id |
| `doctor_id` | uuid | oui | FK users.id |
| `service_id` | varchar(40) | oui | — |
| `started_at` | timestamptz | non | server_default: func.now() |
| `ended_at` | timestamptz | oui | — |
## auth_events

SQLAlchemy Core Table. Source : [backend/app/modules/audit/models.py](../../backend/app/modules/audit/models.py). Migration(s) : `0006_detection + 0009_security_views`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | text | non | PK |
| `occurred_at` | timestamptz | non | — |
| `subject` | text | oui | — |
| `kind` | text | non | — |
| `ip` | text | oui | — |
| `error` | text | oui | — |
| `model_score` | double precision | oui | — |
| `model_version` | integer | oui | — |
| `model_threshold` | double precision | oui | — |
## medical_entries

Classe Entry. Source : [backend/app/modules/records/models.py](../../backend/app/modules/records/models.py). Migration(s) : `0004_records`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK; default: uuid4 |
| `patient_id` | uuid | non | FK patients.id |
| `author_id` | uuid | non | FK users.id |
| `kind` | varchar(20) | non | — |
| `content` | text | non | — |
| `created_at` | timestamptz | non | server_default: func.now() |
| `updated_at` | timestamptz | oui | — |
## ml_datasets

SQLAlchemy Core Table. Source : [backend/app/modules/ml/models.py](../../backend/app/modules/ml/models.py). Migration(s) : `0007_ml`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK |
| `name` | text | non | — |
| `size` | integer | non | — |
| `actor` | uuid | non | FK users.id |
| `imported_at` | timestamptz | non | server_default: func.now() |
| `samples` | jsonb | non | — |
## ml_models

SQLAlchemy Core Table. Source : [backend/app/modules/ml/models.py](../../backend/app/modules/ml/models.py). Migration(s) : `0007_ml + 0008_ml_evaluation`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `version` | integer | non | PK; GENERATED ALWAYS AS IDENTITY |
| `dataset_id` | uuid | non | FK ml_datasets.id |
| `created_at` | timestamptz | non | server_default: func.now() |
| `train` | double precision | non | — |
| `test` | double precision | non | — |
| `status` | text | non | — |
| `evaluation` | jsonb | oui | — |
## patients

Classe Patient. Source : [backend/app/modules/patients/models.py](../../backend/app/modules/patients/models.py). Migration(s) : `0002_patients`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK; default: uuid4 |
| `first_name` | varchar(120) | non | — |
| `last_name` | varchar(120) | non | — |
| `birth_date` | date | non | — |
| `sex` | varchar(20) | non | — |
| `information` | text | non | — |
| `created_by` | uuid | non | FK users.id |
| `created_at` | timestamptz | non | server_default: func.now() |
## user_audit

Classe UserAudit. Source : [backend/app/modules/users/models.py](../../backend/app/modules/users/models.py). Migration(s) : `0001_users + 0005_audit_chain + index 0009`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK; default: uuid4 |
| `actor_id` | uuid | non | — |
| `resource_id` | uuid | oui | — |
| `action` | varchar(40) | non | — |
| `result` | varchar(16) | non | — |
| `ip` | varchar(45) | oui | — |
| `occurred_at` | timestamptz | non | server_default: func.now() |
| `chain_position` | bigint | non | server_default: FetchedValue() |
| `previous_digest` | text | non | server_default: FetchedValue() |
| `digest` | text | non | server_default: FetchedValue() |
## users

Classe User. Source : [backend/app/modules/users/models.py](../../backend/app/modules/users/models.py). Migration(s) : `0001_users`.

| Colonne | Type SQL / type inféré | NULL | Clé / défaut |
| --- | --- | --- | --- |
| `id` | uuid | non | PK; default: uuid4 |
| `keycloak_id` | uuid | non | UNIQUE |
| `username` | varchar(120) | non | UNIQUE |
| `email` | varchar(120) | non | UNIQUE |
| `first_name` | varchar(120) | non | — |
| `last_name` | varchar(120) | non | — |
| `role` | varchar(16) | non | — |
| `active` | boolean | non | — |
| `synchronized` | boolean | non | default: True |
| `created_at` | timestamptz | non | server_default: func.now() |

## Contraintes, relations et index

| Table | Contraintes et index effectivement présents |
| --- | --- |
| users | PK id, UQ keycloak_id/username/email; aucun CHECK SQL des quatre rôles |
| patients | FK created_by→users.id; ix_patients_created_by |
| assignments | FK patient_id et doctor_id; CHECK ck_assignment_target impose exactement une cible; ix_assignments_patient_id; uq_active_doctor_assignment et uq_active_service_assignment uniques partiels sur liens non clos |
| medical_entries | FK patient_id et author_id; ix_medical_entries_patient_id et ix_medical_entries_author_id |
| user_audit | UQ uq_user_audit_chain_position; ix_user_audit_time(occurred_at,chain_position); triggers append/protect de 0005 |
| auth_events | PK texte; ix_auth_events_subject_time(subject,occurred_at), ix_auth_events_time, ix_auth_events_kind_time(kind,occurred_at,id) |
| alerts | FK event_id→auth_events.id, handled_by→users.id; UNIQUE(event_id,rule); pas de colonne status |
| ml_datasets | FK actor→users.id; samples JSONB obligatoire, size en octets calculés à l’import |
| ml_models | FK dataset_id→ml_datasets.id; CHECK status dans Entraîné/Actif/Archivé/Rejeté; uq_ml_active unique partiel pour Actif |

Le PK implied NOT NULL n’est pas répété comme contrainte distincte. Aucun ON DELETE CASCADE n’est déclaré. `auth_events.subject`, `auth_events.model_version`, `user_audit.actor_id` et `resource_id` n’ont **pas** de FK : sujet IAM potentiellement inconnu, métadonnée historique ou référence polymorphe. L’ERD ne dessine pas de FK fictive. `service_id` est une référence applicative sans table services. Les rôles médecin, la propriété et la cohérence du type d’entrée sont contrôlés par les services, pas des FK/enum SQL supplémentaires. Aucune contrainte SQL de fin ≥ début ou handled_by/handled_at simultanés n’est déclarée.

`alembic_version(version_num)` est la dixième table de métadonnées de migration, gérée par Alembic, hors modèle métier. Il n’existe pas de table `anomaly_scores`, `Service`, `PatientService` ou `PatientMedecin` distincte : la conception v1 proposait ces éléments; le modèle livré utilise `assignments` et les champs score d’`auth_events`.

## Chaîne d’intégrité

0005 ajoute chain_position, previous_digest et digest NOT NULL, réécrit les lignes initiales dans l’ordre date/ID, puis installe les fonctions `audit_digest`, `append_audit_chain`, `protect_audit_chain`. Le trigger INSERT prend le verrou 7311407 et construit le SHA-256 d’un tableau JSONB ordonné en UTF-8, dates UTC, avec empreinte initiale de 64 zéros. UPDATE/DELETE/TRUNCATE ordinaires sont refusés. Le propriétaire SQL peut altérer le schéma : aucune inviolabilité face au DDL ni ancrage externe n’est établi. Les événements IAM sont un stockage distinct, sans prétendre qu’ils portent cette chaîne.

## Correspondance des migrations

| Révision | Parent | Effet |
| --- | --- | --- |
| 0001_users | aucun | users/user_audit et compte d’amorçage synthétique |
| 0002_patients | 0001_users | patients et index créateur |
| 0003_assignments | 0002_patients | liens, XOR et unicité active |
| 0004_records | 0003_assignments | medical_entries et index |
| 0005_audit_chain | 0004_records | chaîne, fonctions et triggers d’intégrité |
| 0006_detection | 0005_audit_chain | auth_events, alerts et index temporels |
| 0007_ml | 0006_detection | datasets, modèles, états et actif unique |
| 0008_ml_evaluation | 0007_ml | evaluation JSONB nullable |
| 0009_security_views | 0008_ml_evaluation | score version/seuil, auteur d’acquittement et index de lecture |

Les sources sont dans [migrations/versions](../../backend/migrations/versions/). Les commandes de migration ne sont pas exécutées au Lot8B.

## Sensibilité, rétention et protection

Identités, e-mails, IP et horodatages sont des données personnelles potentielles; contenu médical et `patients.information` sont sensibles même si les exemples livrés sont fictifs. Aucun contenu clinique dans l’audit. Les secrets/passwords/MFA relèvent de la base IAM et des fichiers privés, pas de ces tables app. Les datasets numériques restent soumis au contrôle de provenance; les métadonnées JSONB peuvent inclure empreintes, recette, métriques et référence active, mais pas de feature identifiante.

Les droits API isolent l’administration et la clinique. Les FK et transactions protègent la cohérence; les sauvegardes doivent conserver ensemble données et métadonnées ML. Politique SDD : opérationnel 30j/sécurité un an/audit cinq ans, sans automatisation de purge PostgreSQL; événements Keycloak configurés à 30 jours. Aucun chiffrement de colonne ni politique HDS/RGPD complète n’est inféré du simple usage de PostgreSQL. Les sauvegardes sont protégées hors Git; restauration distincte obligatoire avant migration.
