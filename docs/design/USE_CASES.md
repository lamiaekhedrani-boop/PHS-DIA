# Fiches descriptives des cas d’utilisation

Version 2.0, Lot8B. Les scénarios sont issus des routes/services, des exigences initiales et des preuves disponibles; aucun parcours applicatif n’est rejoué ici. Les codes HTTP sont ceux des branches concernées, sans promettre un ordre de contrôle identique pour toutes les ressources. Les tests cités sont disponibles, pas déclarés nouvellement exécutés.

## UC-01 — Authentification, MFA et session

- **Objectif :** Authentification, MFA et session dans le périmètre autorisé.
- **Acteurs :** Personnel des quatre rôles; Keycloak externe.
- **Préconditions :** Compte actif et synchronisé; client OIDC configuré.
- **Déclencheur :** Ouverture d’une route protégée.
- **Scénario nominal :** Redirection code+PKCE; formulaire Keycloak; TOTP conditionnel au rôle; échange code/verifier; validation API et dashboard.
- **Scénarios alternatifs :** Identifiants/OTP invalides : pas de code; JWT expiré/invalide 401; IAM indisponible 503; renouvellement si SSO valide; logout et nettoyage multi-onglets.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Session du rôle valide ou accès refusé sans données.
- **Règles métier :** MFA obligatoire ADMIN_SYS/ADMIN_HOSP, tokens en mémoire.
- **Exigences :** EF-01 à EF-06.
- **Endpoints / interface :** GET /api/auth/me.
- **Tests disponibles :** frontend/integration/auth.mjs; frontend/integration/keycloak-lot7b.mjs; backend/tests/test_security.py.
- **Diagramme associé :** [seq_01_authentification](rendered/seq_01_authentification.svg), [source](uml/seq_01_authentification.puml).

## UC-02 — Gérer les comptes et les rôles

- **Objectif :** Gérer les comptes et les rôles dans le périmètre autorisé.
- **Acteurs :** ADMIN_SYS; Keycloak externe.
- **Préconditions :** ADMIN_SYS valide; IAM et base disponibles.
- **Déclencheur :** Soumission ou consultation de l’écran Comptes.
- **Scénario nominal :** Valider unicité; créer IAM désactivé, configurer, ajouter app et audit, activer; en modification synchroniser profil/rôle et committer.
- **Scénarios alternatifs :** 409 doublon; rôle invalide 422; non ADMIN_SYS 403; panne IAM/commit 503, compensation et état à réconcilier selon branche.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Profil cohérent sur succès; sinon échec signalé, pas de succès fictif.
- **Règles métier :** Une seule fonction métier; mot de passe temporaire de création; changement rôle révoque les sessions.
- **Exigences :** EF-07, EF-08, EF-11, EF-12.
- **Endpoints / interface :** GET /api/users; POST /api/users; PUT /api/users/{user_id}.
- **Tests disponibles :** frontend/integration/auth.mjs; frontend/integration/security-lot5.mjs.
- **Diagramme associé :** [seq_02_utilisateur](rendered/seq_02_utilisateur.svg), [source](uml/seq_02_utilisateur.puml).

## UC-03 — Désactiver ou débloquer un compte

- **Objectif :** Désactiver ou débloquer un compte dans le périmètre autorisé.
- **Acteurs :** ADMIN_SYS; Keycloak externe.
- **Préconditions :** Compte cible existant; ADMIN_SYS valide.
- **Déclencheur :** Action explicite de statut.
- **Scénario nominal :** Définir enabled; logout si désactivation ou lever verrou bruteforce si activation; synchroniser app et audit; vérifier prochaine requête.
- **Scénarios alternatifs :** 401 session révoquée; 403 autre rôle; 404 cible absente; 409 compte non synchronisé; 503 IAM indisponible.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Compte dans le nouvel état ou erreur et reprise opérateur; aucun déblocage de token révoqué.
- **Règles métier :** Pas de désactivation automatique déclenchée par une anomalie.
- **Exigences :** EF-09, EF-10.
- **Endpoints / interface :** PUT /api/users/{user_id}/status.
- **Tests disponibles :** frontend/integration/auth.mjs; frontend/integration/keycloak-lot7b.mjs.
- **Diagramme associé :** [seq_03_desactivation](rendered/seq_03_desactivation.svg), [source](uml/seq_03_desactivation.puml).

## UC-04 — Créer, rechercher et modifier un dossier administratif

- **Objectif :** Créer, rechercher et modifier un dossier administratif dans le périmètre autorisé.
- **Acteurs :** ADMIN_HOSP ou ASSISTANT.
- **Préconditions :** Rôle administratif et patient dans le périmètre lors d’une consultation/modification.
- **Déclencheur :** Formulaire, recherche ou sélection d’un patient fictif.
- **Scénario nominal :** Valider données; déterminer créateur depuis l’acteur; enregistrer/auditer; lire ou rechercher avec restriction créateur avant pagination; projeter seulement l’administratif.
- **Scénarios alternatifs :** 403 autre créateur/rôle; 404 absent selon contrôle; 422 données ou createdBy injecté; erreur SQL sans succès partiel annoncé.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Dossier enregistré/consulté dans le périmètre; absence de contenu clinique.
- **Règles métier :** ADMIN_HOSP tous; ASSISTANT ses créations; aucune suppression définitive exposée.
- **Exigences :** EF-13 à EF-18.
- **Endpoints / interface :** GET /api/patients; GET /api/patients/{patient_id}; POST /api/patients; PUT /api/patients/{patient_id}.
- **Tests disponibles :** frontend/integration/business-lot4.mjs; frontend/tests/patients.test.mjs.
- **Diagramme associé :** [seq_04_patient](rendered/seq_04_patient.svg), [source](uml/seq_04_patient.puml).

## UC-05 — Gérer et consulter les affectations

- **Objectif :** Gérer et consulter les affectations dans le périmètre autorisé.
- **Acteurs :** ADMIN_HOSP ou ASSISTANT propriétaire.
- **Préconditions :** Patient accessible, médecin actif/service de référence disponible.
- **Déclencheur :** Ajout, remplacement ou retrait explicite.
- **Scénario nominal :** Vérifier propriété et cible; ajouter un lien ou clore le précédent de même type et insérer le nouveau; auditer dans une transaction; consulter historique.
- **Scénarios alternatifs :** 409 doublon concurrent et rollback; 422 cible/type invalide; 404 lien actif absent; 403 hors périmètre.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Affectations datées, historique conservé; retrait coupe accès médecin aux requêtes suivantes.
- **Règles métier :** Cible XOR; liens multiples autorisés; MEDECIN ne s’auto-affecte pas.
- **Exigences :** EF-18 à EF-23.
- **Endpoints / interface :** GET /api/assignment-targets/{kind}; GET /api/patients/{patient_id}/assignments; POST /api/patients/{patient_id}/assignments; DELETE /api/patients/{patient_id}/assignments/{assignment_id}.
- **Tests disponibles :** frontend/integration/business-lot4.mjs.
- **Diagramme associé :** [seq_05_affectation](rendered/seq_05_affectation.svg), [source](uml/seq_05_affectation.puml).

## UC-06 — Consulter un dossier et sa prise en charge

- **Objectif :** Consulter un dossier et sa prise en charge dans le périmètre autorisé.
- **Acteurs :** MEDECIN actuellement affecté.
- **Préconditions :** Compte médecin actif et affectation actuelle en base.
- **Déclencheur :** Sélection d’un patient de la liste clinique.
- **Scénario nominal :** Vérifier affectation; lire toutes les entrées et les participants historiques; auditer sans contenu; afficher le dossier.
- **Scénarios alternatifs :** 403 non affecté ou autre rôle; 401 session invalide; après retrait, écran nettoyé au refus détecté.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Historique partagé consultable seulement tant que l’accès est autorisé.
- **Règles métier :** Lire l’entrée d’autrui est permis, la modifier ne l’est pas.
- **Exigences :** EF-24 à EF-26, EF-31.
- **Endpoints / interface :** GET /api/records/patients; GET /api/records/{patient_id}.
- **Tests disponibles :** frontend/integration/business-lot4.mjs; frontend/tests/records.test.mjs.
- **Diagramme associé :** [seq_06_consultation_clinique](rendered/seq_06_consultation_clinique.svg), [source](uml/seq_06_consultation_clinique.puml).

## UC-07 — Ajouter ou modifier une entrée clinique

- **Objectif :** Ajouter ou modifier une entrée clinique dans le périmètre autorisé.
- **Acteurs :** MEDECIN affecté; auteur pour modification.
- **Préconditions :** Affectation active, contenu valide, entrée existante si édition.
- **Déclencheur :** Validation d’un diagnostic, prescription ou observation.
- **Scénario nominal :** Vérifier affectation; créer avec auteur authentifié ou verrouiller l’entrée et vérifier auteur/type; persister contenu et audit sans texte clinique.
- **Scénarios alternatifs :** 403 autre auteur/non affecté; 404 entrée d’un autre patient/absente; 422 type modifié ou champ inattendu.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Entrée conservée dans historique; aucune suppression définitive ni changement d’auteur.
- **Règles métier :** Type immuable lors de l’édition, contenu seul modifié.
- **Exigences :** EF-27 à EF-30.
- **Endpoints / interface :** POST /api/records/{patient_id}/entries; PUT /api/records/{patient_id}/entries/{entry_id}.
- **Tests disponibles :** frontend/integration/business-lot4.mjs; frontend/tests/records.test.mjs.
- **Diagramme associé :** [seq_07_entree_medicale](rendered/seq_07_entree_medicale.svg), [source](uml/seq_07_entree_medicale.puml).

## UC-08 — Collecter les événements IAM

- **Objectif :** Collecter les événements IAM dans le périmètre autorisé.
- **Acteurs :** Keycloak externe; aucun acteur humain pour le cycle; ADMIN_SYS observe.
- **Préconditions :** Scope kc-admin-api et view-events du service account; base disponible.
- **Déclencheur :** Boucle interne de collecte, toutes les 60s après fin du cycle.
- **Scénario nominal :** Verrou; jeton neuf; pagination Admin REST; normalisation/tri; insert dédupliqué; détection seulement sur insertion; commit et publier réussite.
- **Scénarios alternatifs :** Verrou occupé : pas de succès publié; 401 audience/scope; 403 droits; panne IAM/SQL : échec, pas de fausse fraîcheur.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Nouveaux événements persistés une fois, statut disponible si réussite récente.
- **Règles métier :** Liste blanche, aucun details sensible; ID ou empreinte stable.
- **Exigences :** EF-32.
- **Endpoints / interface :** GET /api/audit/collection-status.
- **Tests disponibles :** backend/tests/test_audit_collector.py; backend/tests/audit_stack_probe.py.
- **Diagramme associé :** [seq_08_collecte](rendered/seq_08_collecte.svg), [source](uml/seq_08_collecte.puml).

## UC-09 — Détecter un comportement atypique

- **Objectif :** Détecter un comportement atypique dans le périmètre autorisé.
- **Acteurs :** Aucun acteur externe déclencheur supplémentaire; traitement interne.
- **Préconditions :** Événement inséré; LOGIN/LOGIN_ERROR avec sujet pour détection individuelle.
- **Déclencheur :** Nouvel événement exploitable.
- **Scénario nominal :** Calculer features causales; règles; inférence si modèle compatible; stocker score et créer alerte si seuil dépassé.
- **Scénarios alternatifs :** Sujet absent : pas de détection; IP absente : pas de nouveauté IP; actif absent/incompatible : règles conservées, pas de score inventé.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Alertes traçables, compte inchangé.
- **Règles métier :** Fixe ≥10/10min accepté; cinq échecs; horaires UTC; score=-decision_function, anomalie score>0.
- **Exigences :** EF-38 à EF-41.
- **Endpoints / interface :** Aucun endpoint /detection; appel interne evaluate après collecte.
- **Tests disponibles :** backend/tests/test_detection.py; backend/tests/detection_stack_probe.py.
- **Diagramme associé :** [seq_09_detection](rendered/seq_09_detection.svg), [source](uml/seq_09_detection.puml).

## UC-10 — Consulter et acquitter une alerte

- **Objectif :** Consulter et acquitter une alerte dans le périmètre autorisé.
- **Acteurs :** ADMIN_SYS.
- **Préconditions :** Alerte persistée, acteur ADMIN_SYS.
- **Déclencheur :** Ouverture puis acquittement explicite.
- **Scénario nominal :** Lire détail par ID, origine/événement/métadonnées existantes; UPDATE conditionnel; tracer le premier acquittement et committer.
- **Scénarios alternatifs :** 404 absent; 403 autres rôles; déjà traité : 204 sans doublon d’audit; champs score/version manquants non fabriqués.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** handled_at et handled_by établis pour le premier acquittement.
- **Règles métier :** Traitée ne signifie ni attaque confirmée ni faux positif.
- **Exigences :** EF-42 à EF-44.
- **Endpoints / interface :** GET /api/alerts; GET /api/alerts/{alert_id}; PUT /api/alerts/{alert_id}/acknowledge.
- **Tests disponibles :** frontend/integration/auth.mjs avec fixtures security views; backend/tests/security_views_fixture.py.
- **Diagramme associé :** [seq_10_alerte](rendered/seq_10_alerte.svg), [source](uml/seq_10_alerte.puml).

## UC-11 — Importer et entraîner un candidat

- **Objectif :** Importer et entraîner un candidat dans le périmètre autorisé.
- **Acteurs :** ADMIN_SYS.
- **Préconditions :** Dataset synthétique autorisé et conforme; test de cette fonction sur isolé.
- **Déclencheur :** Import puis déclenchement distinct du fitting.
- **Scénario nominal :** Valider CSV/limites/classes/indépendance; persister; verrouiller fitting; partitionner par vecteurs; entraîner sans labels en features; calculer métriques et benchmark; créer Entraîné.
- **Scénarios alternatifs :** 422 CSV/panel réservé; 404 dataset absent; échec fitting : aucun actif remplacé; rôle interdit 403.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Dataset ou candidat persisté sur succès; pas d’activation automatique.
- **Règles métier :** Au plus 20000 lignes/2Mo, cinq colonnes exactes et cinq exemples de chaque classe minimum.
- **Exigences :** EF-49, EF-50.
- **Endpoints / interface :** POST /api/ml/datasets; POST /api/ml/datasets/{dataset_id}/train.
- **Tests disponibles :** backend/tests/test_ml.py; frontend/integration/auth.mjs options ML isolées.
- **Diagramme associé :** [seq_11_import_entrainement](rendered/seq_11_import_entrainement.svg), [source](uml/seq_11_import_entrainement.puml).

## UC-12 — Évaluer, décider et versionner un modèle

- **Objectif :** Évaluer, décider et versionner un modèle dans le périmètre autorisé.
- **Acteurs :** ADMIN_SYS.
- **Préconditions :** Candidat Entraîné, métriques existantes; référence active connue.
- **Déclencheur :** Revue des métriques puis approve true/false.
- **Scénario nominal :** Lire comparaison commune calculée au fitting; verrouiller décision; si approbation vérifier référence et reconstruction; archiver ancien actif et activer atomiquement; audit.
- **Scénarios alternatifs :** 409 version non Entraîné, référence changée ou artefact incompatible; rejet conserve Rejeté; échec transaction conserve actif.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Au plus un actif; historique conservé.
- **Règles métier :** Les métriques synthétiques ne prouvent pas l’efficacité réelle; aucun actif au permanent actuel.
- **Exigences :** EF-51 à EF-53.
- **Endpoints / interface :** GET /api/ml/models; PUT /api/ml/models/{version}/decision.
- **Tests disponibles :** backend/tests/test_ml.py; backend/tests/detection_stack_probe.py.
- **Diagramme associé :** [seq_12_activation](rendered/seq_12_activation.svg), [source](uml/seq_12_activation.puml).

## UC-13 — Consulter le tableau de bord du rôle

- **Objectif :** Consulter le tableau de bord du rôle dans le périmètre autorisé.
- **Acteurs :** Chacun des quatre rôles dans son espace.
- **Préconditions :** Session valide; périmètre du rôle.
- **Déclencheur :** Navigation vers dashboard.
- **Scénario nominal :** Charger les API autorisées, agréger côté serveur pour la sécurité, présenter période et états courants distincts; montrer erreurs/chargement/absence d’actif.
- **Scénarios alternatifs :** 403 route interdite; collection initialement indisponible puis actualisation après réussite; ENF à grande échelle non qualifiées.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Données réelles du backend sans extrapolation d’une page aux totaux.
- **Règles métier :** Aucun nom/contenu patient dans le dashboard ADMIN_SYS.
- **Exigences :** EF-45 à EF-48.
- **Endpoints / interface :** GET /api/audit/summary; GET /api/audit/collection-status; GET /api/patients; GET /api/records/patients; GET /api/records/activity.
- **Tests disponibles :** frontend/integration/auth.mjs; frontend/tests/browser.test.mjs.
- **Diagramme associé :** [composants_frontend](rendered/composants_frontend.svg), [source](uml/composants_frontend.puml).

## UC-14 — Consulter et vérifier les journaux

- **Objectif :** Consulter et vérifier les journaux dans le périmètre autorisé.
- **Acteurs :** ADMIN_SYS.
- **Préconditions :** Événements disponibles, rôle autorisé.
- **Déclencheur :** Filtres utilisateur/période/source, pagination ou contrôle intégrité.
- **Scénario nominal :** Filtrer avant pagination, total cohérent, ordre stable; consulter événement ancien; recalculer la chaîne métier.
- **Scénarios alternatifs :** 422 bornes/filtres invalides; résultat vide sans données fabriquées; 403 autres rôles; journal non modifiable.
- **Exceptions techniques :** une indisponibilité de dépendance ou une transaction interrompue ne doit pas produire un succès apparent; les codes et compensations applicables sont précisés ci-dessus.
- **Postconditions :** Résultats consultables et intégrité attestée dans la limite des privilèges SQL.
- **Règles métier :** Sources séparées; pas de contenu clinique ni credentials; ancrage externe absent.
- **Exigences :** EF-33 à EF-37.
- **Endpoints / interface :** GET /api/audit/authentication; GET /api/audit/business; GET /api/audit/integrity.
- **Tests disponibles :** frontend/integration/auth.mjs options audit; backend/tests/security_views_fixture.py.
- **Diagramme associé :** [composants_securite](rendered/composants_securite.svg), [source](uml/composants_securite.puml).
