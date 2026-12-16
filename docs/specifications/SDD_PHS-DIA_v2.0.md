# SDD — PHS-DIA v2.0

**Document de conception logicielle — réalisation observée, édition soumise à validation**<br>
Porteuse du projet : Lamiae KHEDRANI. Lot8B, 12 décembre 2026. Référence applicative recettée `50ad8e1`, documentation `5073aec`. Aucun changement applicatif ou opération sur la pile permanente dans ce lot.

## Historique des révisions

| Version | Nature | Référence |
| --- | --- | --- |
| 1.0 | Conception initiale, dont plusieurs éléments proposés | PDF d’origine conservé intact |
| 2.0 | Conception effective, schéma vérifié, UML éditables, écarts et limites | Sources actuelles et preuves des Lots1 à 7; production documentaire acceptée au commit fd70300; propositions en attente |

## 1. Introduction

### 1.1 Objectif du document

Décrire comment les comportements SRS sont réalisés. La conception initiale n’est pas traitée comme une preuve de code. Les noms, appels et tables sont rapprochés des sources et des migrations, pas d’une inspection live de la production au Lot8B. La SRS garde les obligations incomplètes; le SDD décrit la réalisation et ses limites.

### 1.2 Portée

Architecture frontend/backend, IAM, autorisations, données, traçabilité, collecte, détection, ML, déploiement et maintenance. Réalisation locale de démonstration avec données synthétiques exclusivement. Pas de certification hospitalière, de déploiement Internet ou de données réelles.

### 1.3 Références

[SRS v2.0](SRS_PHS-DIA_v2.0.md), [SDD v1.0](SDD_PHS-DIA_v1.0.pdf), [guides techniques](../README.md), [rapport permanent](../PERMANENT_DEPLOYMENT_VALIDATION.md), [registre des décisions](../design/DECISIONS_ET_ECARTS.md). Les huit figures initiales ont été relues visuellement sur les pages 3, 4, 6, 7, 9, 10, 11 et 12; les nouveaux diagrammes remplacent leur représentation actuelle sans modifier le PDF d’origine.

### 1.4 Définitions

Les acronymes SRS s’appliquent. « Acteur externe » décrit le point de vue du système applicatif : Keycloak est un système partenaire distinct, bien qu’il soit déployé localement. Le planificateur, les règles et l’estimateur sont des composants internes; les modules backend ne sont pas des microservices.

## 2. Architecture globale

### 2.1 Vue d’ensemble

Nginx sert le build React et relaie les routes API/OIDC autorisées. FastAPI est un monolithe modulaire Python relié à PostgreSQL et Keycloak. Les deux bases, phs_app et phs_iam, partagent le service PostgreSQL mais disposent de rôles distincts. Il n’existe pas de conteneur Node pour servir React en production, ni de reverse-proxy supplémentaire séparé du conteneur frontend.

### 2.2 Choix architecturaux et justifications

| Décision actuelle | Motif / limite |
| --- | --- |
| Monolithe modulaire | Frontières de domaines sans complexité de services réseau multiples |
| IAM natif | Passwords/MFA/sessions gérés par Keycloak, pas un login React maison |
| React/TypeScript strict/CSS Modules | Composants et contrats typés, styles Digital Health réutilisables |
| FastAPI/Pydantic/SQLAlchemy | Validation des entrées, dépendances de sécurité et transactions SQL |
| PostgreSQL/Alembic | FK/index/contraintes et neuf révisions; pas de génération de schéma ad hoc en service |
| Scikit-learn/Isolation Forest | Estimation interne sur contrat numérique fixe; aucune garantie scientifique implicite |
| Compose/Nginx | Déploiement local contrôlé, ports non publics et proxy unique |

La v1 proposait Axios, store/lib, un fichier model.pkl, anomaly_scores et plusieurs tables de liens séparées. Le code actuel utilise ses adaptateurs et états React, une reconstruction ML et une table assignments. Ces différences ne sont pas présentées comme des fonctionnalités cachées ou des classes manquantes à inventer.

### 2.3 Organisation des modules backend

| Module Python | Responsabilité / interface réelle |
| --- | --- |
| auth | `/api/auth/me`, dépendances current_user/system_admin |
| users | Profil, opérations IAM, état actif/synchronisé, trace des actions |
| patients | `/api/patients`, créateur authentifié et contrôle propriétaire |
| assignments | Liens multiples datés et cibles de référence, contrôle d’affectation partagé |
| records | `/api/records`, consultation partagée et édition personnelle sous affectation active |
| audit | Collecteur, journalisation/consultation, intégrité et agrégats sécurité |
| detection | Appel interne `evaluate`, aucune route publique `/detection` |
| alerts | Liste/détail/acquittement, création SQL dans detection |
| ml | Import, recette, comparaison et décision de version |

Les fichiers router/service/repository/models/schemas sont présents selon le besoin du domaine. `core` regroupe sécurité/base/configuration/ABAC/filtres. La traçabilité est notamment appelée via `users.service.record_success/record_denial`, puis `users.repository.audit`; elle n’est pas une requête HTTP à un microservice audit. Les dashboards n’ajoutent pas de module backend M9 autonome.

### 2.4 Vue fonctionnelle

Quatre rôles, un utilisateur personnel généralisé, Keycloak partenaire externe. Les cas d’utilisation séparés rendent explicites les restrictions administratives, le périmètre créateur des assistants et l’affectation active des médecins. Le login est une précondition de session, pas une répétition obligatoire à chaque fonction. Le TOTP étend conditionnellement l’authentification et reste obligatoire lorsque le rôle est administrateur. Les vérifications de périmètre représentent des sous-comportements obligatoires par include.

## 3. Conception détaillée

### 3.1 Modèle de données

Neuf tables applicatives et `alembic_version` pour les métadonnées. [Dictionnaire détaillé](../design/DATA_DICTIONARY.md) et [source structurée](../design/data_dictionary.json) : 69 colonnes applicatives, types, NULL, clés et défauts. Les index et migrations sont documentés séparément des règles applicatives.

Classes ORM existantes : User, UserAudit, Patient, Assignment et Entry. Les événements, alertes, datasets et modèles sont des objets SQLAlchemy Core Table; le diagramme de classes ne les transforme pas en classes ORM fictives. Pas d’héritage métier. Les FK définissent les associations physiques; actor/resource d’audit, sujet IAM et version de score n’ont pas de FK inventée. Une affectation a exactement une cible médecin ou service; unicité des liens actifs par patient/cible. Les services sont trois références dans le code, pas une entité persistante.

### 3.2 Conception des modules et transactions

Les routes reçoivent des schémas validés et l’acteur des dépendances de sécurité. Les services vérifient l’autorisation avant l’accès sensible, puis utilisent les repositories/SQL paramétrés. Les autorisations de lecture/écriture ne sont pas déduites du seul masquage de bouton.

- Patient : création avec created_by authentifié; recherche ASSISTANT filtrée avant pagination; projection sans contenu clinique.
- Affectation : patient accessible, cible existante, éventuelle clôture du précédent lien de même type, insertion et audit dans une transaction. Doublon actif → rollback/409. Retrait = ended_at, pas suppression.
- Clinique : affectation active en base, lecture des entrées de tous les médecins; modification avec verrou d’entrée, auteur et type immuable. Le retrait est effectif aux requêtes suivantes, même avec JWT valide; les anciennes entrées demeurent.
- Comptes : écriture sérialisée, création IAM initialement désactivée, configuration puis insertion app et activation. En erreur, compensation lorsque possible. En modification de rôle, désactivation/logout et configuration avant restauration d’état. Une erreur peut rendre synchronized=false; une panne durable exige intervention opérateur, sans transaction distribuée complète.
- Alertes : détail par ID, mise à jour conditionnelle handled_at IS NULL; le premier acquittement seul produit un audit. Un acquittement répété reçoit 204 sans double trace; ce n’est pas une qualification d’attaque.

Les [32 routes métier et leurs permissions](../guides/API_PERMISSIONS.md) sont la référence détaillée; `/health` et `/api/openapi.json` sont publics. Swagger/ReDoc sont désactivés. Aucun endpoint de suppression définitive patient/entrée médicale ou d’auto-affectation médecin.

### 3.3 Frontend React

`app/` compose les espaces, `routes/` sélectionne les vues par hash, `auth/` gère Keycloak et les rôles, `api/` adapte HTTP, `pages/` compose les écrans, `components/` et `styles/` portent les composants/tokens, `hooks/types/utils` la logique partagée. Pas de store ou bibliothèque de cache ajoutés à la conception sans source correspondante.

Les tokens restent en mémoire, avec restauration par SSO et renouvellement avant requêtes. Les états chargement/vide/erreur sont distincts; le refus clinique nettoie le contenu lors du contrôle. Un écran inactif n’assure pas un effacement instantané après retrait. Les préférences clair/sombre/système sont locales; le thème Keycloak suit le système et ne lit pas la préférence React. Les mocks sont réservés au développement et exclus du build connecté.

## 4. Conception de la sécurité

### 4.1 Authentification

Keycloak 26.8.2, clients phs-web/phs-api, code+PKCE S256, MFA TOTP des deux administrateurs. La validation backend impose RS256/JWKS, issuer/audience, dates requises, sub UUID, azp attendu, typ Bearer et rôle métier unique. L’introspection valide la session, puis le profil local doit être actif/synchronisé/cohérent. Les clés inconnues sont traitées par le client JWKS; une indisponibilité IAM donne 503, pas un contournement de JWT.

Durées d’import : access token 300s, SSO inactif 1800s, maximum 28800s; les durées réduites des tests isolés ne sont pas la configuration permanente. Logout multi-onglets et révocation après changement d’état/rôle sont éprouvés. Le secret OTP interne Keycloak est encodé en Base32 par la sonde de test, pas modifié en base.

### 4.2 Autorisation RBAC et ABAC

ADMIN_SYS gère comptes/sécurité/ML, sans dossier clinique ni administration patient. ADMIN_HOSP gère tous les dossiers administratifs, sans clinique. ASSISTANT ne gère que ses créations. MEDECIN lit les patients actuellement affectés; édition limitée à l’auteur sous affectation active. L’identité d’auteur/créateur ne vient pas du corps de requête. Les interdictions sont vérifiées même en accès direct API; selon la branche, 401/403/404/409/422/503 sont distincts.

### 4.3 Journalisation

`user_audit` : acteur, cible, action/résultat, IP/date et chaîne. Trigger INSERT sérialisé par verrou et SHA-256; triggers interdisent modification/suppression/troncature ordinaires. L’administrateur DDL reste hors garantie absolue. Pas d’ancrage externe. `auth_events` conserve la normalisation IAM et score éventuel, sans chaîne revendiquée. Les textes cliniques et credentials ne sont pas journalisés.

La rétention IAM est configurée à 30 jours; les durées SDD 30j/1an/5ans restent une politique sans purge/archivage PostgreSQL automatique. L’absence d’automatisation est conservée, conformément à l’interdiction d’effacement automatique non autorisé.

### 4.4 Protection des interfaces et risques

Nginx borne l’API à 128k et l’enveloppe d’import à 12m. Le service d’import vérifie aussi 2 000 000 octets UTF-8, au-delà de la limite de caractères du schéma. Réponses API no-store, logs d’accès proxy désactivés pour ne pas exposer les paramètres OIDC. React rend les contenus en texte; aucune CSP ou protection CSRF métier spécifique supplémentaire n’est inventée à partir du tableau v1. Les mécanismes IAM/OIDC natifs demeurent.

Le service account a manage-users/view-realm préexistants et view-events, sans realm-admin. La portée intégrée kc-admin-api, optionnelle et demandée sur chaque nouveau jeton service, produit l’audience de l’URL publique Admin REST. Sans portée : 401; rôle insuffisant avec jeton valide : 403. Le proxy interdit l’Admin REST public.

## 5. Conception du pipeline ML

### 5.1 Phase hors application et historique

Les notebooks applicatifs historiques et les études expérimentales sont conservés indépendamment. Les modèles supervisés/25 ou 43 features ne remplacent pas le contrat livré. Les performances synthétiques ne prouvent pas l’efficacité hospitalière. Le stockage model.pkl proposé en v1 n’est pas l’artefact actif de ce backend.

### 5.2 Pipeline applicatif réalisé

CSV exact `failures,attempts,hour,unusual_ip,is_anomaly`, au plus 20000 lignes et 2Mo; au moins cinq exemples de chaque classe. Les labels sont exclus des features et du choix de population dans la recette courante. Le producteur amont doit garantir la causalité : un CSV préagrégé ne prouve pas ses historiques.

Partition interne par groupes de vecteurs identiques, 75/25 approximatif en lignes, graine 42; fitting Isolation Forest avec 100 arbres, max_samples auto, contamination 0,15, n_jobs=1. Pas de validation dédiée ni calibration de seuil dans cette version : recette/seuil préfixés, à ne pas ajuster sur benchmark/test. Accuracy/précision/rappel/F1 et matrice sont calculés sur train/test et benchmark commun versionné; les métriques indéfinies restent absentes/None.

Import crée un dataset, entraînement crée une version Entraîné et son rapport JSONB. L’ADMIN_SYS consulte les résultats puis décide. L’approbation vérifie la référence active et la reconstruction avant archivage/activation atomiques sous verrou 7311409; index uq_ml_active. Un candidat obsolète ou incompatible reçoit 409; aucun remplacement automatique. Le rejet est persisté Rejeté. Zéro actif autorisé.

### 5.3 Caractéristiques effectivement extraites

failures et attempts sont les décomptes du sujet sur `[t−10min,t]`, courant inclus; hour est UTC; unusual_ip requiert IP présente, succès antérieur en 30j strictement avant t et absence de succès depuis cette IP. Les mêmes quatre noms et ordre servent à l’inférence. Une IP absente ou un historique initial ne prouve pas une nouveauté. Ni IP brute, ni userId, ni annotation ne sont des entrées numériques du modèle.

### 5.4 Inférence et reconstruction

`ml.service` lit l’actif, vérifie contrat/empreinte/Scikit-learn/recette/paramètres/seuil et reconstruit l’estimateur avec cache. Le legacy-v1 sans rapport reste une compatibilité historique moins probante : il utilise les labels pour sélectionner les normales de fitting, contrairement à la recette courante unsupervised-v2. Score `-decision_function`, seuil 0, anomalie si score>0. Les métadonnées sont conservées avec l’événement; une alerte règle seule peut donc accompagner un score négatif. Sans actif : None et règles seules. Aucun modèle actif permanent à la référence livrée.

### 5.5 Collecte, règles et alertes

La boucle interne lance run_collection, puis attend 60s; verrou 7311408, pages IAM de 100, tri date/ID, recouvrement d’une journée. Seule une insertion nouvelle appelle evaluate. Champs normalisés par liste blanche, sujet absent accepté pour journalisation. Une erreur de collecte préserve la dernière réussite mais marque l’indisponibilité; l’état en mémoire doit être rafraîchi dans le dashboard. Les événements tardifs ne recalculent pas les décisions déjà persistées.

| Règle actuelle | Condition | Sévérité |
| --- | --- | --- |
| Échecs | LOGIN_ERROR avec ≥5 échecs/10min | Haute |
| Volume | LOGIN/LOGIN_ERROR avec ≥10 tentatives/10min | Haute |
| Horaire | LOGIN hors [08h,18h[ UTC | Moyenne |
| IP | LOGIN depuis IP inhabituelle selon succès antérieurs 30j | Moyenne |

La règle relative >3× moyenne reste non activée (D-01). Les décisions suspectes ne désactivent jamais le compte. Plusieurs alertes par événement sont possibles; unicité par événement/règle et origine restituée sans inventer de score absent.

## 6. Conception du déploiement et maintenance

### 6.1 Docker et frontières de confiance

Projet permanent phs-dia-dev-7b2 : frontend/Nginx :80 publié uniquement sur 127.0.0.1:8080; backend :8000; Keycloak :8080/iam; PostgreSQL :5432 sans port hôte. Réseau edge 172.30.247.0/24, proxy .10; backend et Keycloak rejoignent aussi data, déclaré interne. Confiance proxy limitée à .247.10, en-têtes clients arbitraires écrasés. NAT/Docker empêchent de garantir qu’une IP identifie un poste.

Volume externe `phs-dia-dev_postgres-data`; anciens conteneurs phs-dia-dev conservés arrêtés, non compatibles avec un démarrage parallèle sur ce volume. Le Compose de base référence encore 26.6.4; l’overlay permanent fixe 26.8.2 et les images locales validées. HTTP loopback constitue un écart à EI-14; l’overlay TLS isolé ne prouve pas une livraison HTTPS permanente.

### 6.2 Configuration et récupération

Les secrets restent externalisés; aucun contenu secret dans ce document. KEYCLOAK_URL interne diffère de KEYCLOAK_ISSUER public; /iam est cohérent côté frontend et audience administrative. Il n’y a pas de variable active ML_MODEL_PATH/ANOMALY_THRESHOLD décrite comme en v1; la recette courant fixe le seuil zéro. Le thème local étend keycloak.v2 avec formulaires/actions natifs conservés.

Le realm master n’a pas d’administrateur permanent. La récupération officielle temporaire du Lot7B a été autorisée après sauvegarde/restauration, réalisée hors ligne puis supprimée. Le logout invalide le jeton qui le porte; un nouveau jeton est nécessaire avant suppression de soi-même. Les sessions et identités résiduelles ont été vérifiées absentes. Le présent lot n’exécute aucune récupération.

### 6.3 Health et gestion des erreurs

/health vérifie requête PostgreSQL et JWKS disponibles; ce n’est pas la preuve du droit view-events, de la fraîcheur ou de l’existence d’un modèle. Le statut de collecte est une API réservée à ADMIN_SYS. Validation invalide : erreur 422 générique sans payload sensible; indisponibilité IAM : 503; autorisation refusée : 401/403; conflits : 409 selon route. Les erreurs de transaction n’autorisent pas un succès apparent. La synchronisation IAM/app reste partielle dans les pannes durables.

### 6.4 Sauvegarde et restauration

Sauvegardes avant migration : volume froid, dumps des deux bases/globals, configuration et images; restauration sur volume distinct, comparaisons de comptes de lignes/empreintes, pg_amcheck et audit. Comparaison avant mutation de 2061 fichiers identiques au permanent arrêté. Les credentials/comptes originaux ont été préservés; sauvegarde logique postmigration aussi réalisée, non restaurée de nouveau dans ce lot.

Ne jamais démarrer un ancien Keycloak sur la base IAM migrée pour « rollback ». Restaurer un volume neuf dans un environnement distinct, puis revalider avant bascule; aucun écrasement ni suppression de volume permanent. Les [guides de maintenance](../guides/MAINTENANCE.md) et le rapport permanent contiennent les commandes et conditions exactes. Aucune commande de maintenance n’est exécutée pour générer ce SDD.

## 7. Conception des tests et niveau de preuve

Les tests backend utilisent unittest et des sondes ciblées; les tests frontend Node/Playwright incluent démo et recettes connectées. Aucun dossier pytest/integration fictif n’est ajouté parce que la v1 le proposait. Sources des tests : backend/tests, frontend/tests et frontend/integration. Les fiches [UC](../design/USE_CASES.md) relient comportements, endpoints et tests disponibles.

Preuves conservées : lots isolés 1–7, puis recette permanente quatre rôles/clinique/MFA, collecte/intégrité, persistance et 0009. Les nouveaux contrôles du Lot8B portent seulement sur les documents : IDs, sources, liens, syntaxe PlantUML, rendu local et inspection visuelle. Aucun fitting ni recette applicative. Les performances et HIGH ne sont pas réévalués; ENF-01/02 restent non pleinement qualifiées, batch100k mesuré pour règles seules.

## 8. Annexes de conception

[Registre des décisions](../design/DECISIONS_ET_ECARTS.md), [fiches UC](../design/USE_CASES.md), [dictionnaire](../design/DATA_DICTIONARY.md) et [catalogue des diagrammes](../design/README.md). Les SVG ci-dessous sont des rendus locaux des sources éditables, sans serveur PlantUML externe. Les diagrammes de classes et ERD décrivent deux niveaux distincts, sans ajouter de tables proposées mais inexistantes.

### Figure — Activité — traitement d’un événement nouveau

[Source PlantUML](../design/uml/activite_detection.puml) · [SVG](../design/rendered/activite_detection.svg)

![Activité — traitement d’un événement nouveau](../design/rendered/activite_detection.svg)

### Figure — Activité — fitting et approbation encadrés

[Source PlantUML](../design/uml/activite_entrainement.puml) · [SVG](../design/rendered/activite_entrainement.svg)

![Activité — fitting et approbation encadrés](../design/rendered/activite_entrainement.svg)

### Figure — Classes SQLAlchemy métier — sans héritage métier inventé

[Source PlantUML](../design/uml/classes_domaine.puml) · [SVG](../design/rendered/classes_domaine.svg)

![Classes SQLAlchemy métier — sans héritage métier inventé](../design/rendered/classes_domaine.svg)

### Figure — Backend — modules Python internes

[Source PlantUML](../design/uml/composants_backend.puml) · [SVG](../design/rendered/composants_backend.svg)

![Backend — modules Python internes](../design/rendered/composants_backend.svg)

### Figure — Frontend — organisation effective

[Source PlantUML](../design/uml/composants_frontend.puml) · [SVG](../design/rendered/composants_frontend.svg)

![Frontend — organisation effective](../design/rendered/composants_frontend.svg)

### Figure — Composants — monolithe et IAM externe

[Source PlantUML](../design/uml/composants_global.puml) · [SVG](../design/rendered/composants_global.svg)

![Composants — monolithe et IAM externe](../design/rendered/composants_global.svg)

### Figure — Intégration IAM, audit, règles et ML

[Source PlantUML](../design/uml/composants_securite.puml) · [SVG](../design/rendered/composants_securite.svg)

![Intégration IAM, audit, règles et ML](../design/rendered/composants_securite.svg)

### Figure — Déploiement local permanent — phs-dia-dev-7b2

[Source PlantUML](../design/uml/deploiement_permanent.puml) · [SVG](../design/rendered/deploiement_permanent.svg)

![Déploiement local permanent — phs-dia-dev-7b2](../design/rendered/deploiement_permanent.svg)

### Figure — Modèle physique applicatif — FK et cardinalités

[Source PlantUML](../design/uml/donnees_er.puml) · [SVG](../design/rendered/donnees_er.svg)

![Modèle physique applicatif — FK et cardinalités](../design/rendered/donnees_er.svg)

### Figure — États d’une alerte — dérivés de handled_at

[Source PlantUML](../design/uml/etat_alerte.puml) · [SVG](../design/rendered/etat_alerte.svg)

![États d’une alerte — dérivés de handled_at](../design/rendered/etat_alerte.svg)

### Figure — États stockés d’une version ML

[Source PlantUML](../design/uml/etat_modele.puml) · [SVG](../design/rendered/etat_modele.svg)

![États stockés d’une version ML](../design/rendered/etat_modele.svg)

### Figure — OIDC, PKCE et contrôle de session

[Source PlantUML](../design/uml/seq_01_authentification.puml) · [SVG](../design/rendered/seq_01_authentification.svg)

![OIDC, PKCE et contrôle de session](../design/rendered/seq_01_authentification.svg)

### Figure — Création et modification d’un compte

[Source PlantUML](../design/uml/seq_02_utilisateur.puml) · [SVG](../design/rendered/seq_02_utilisateur.svg)

![Création et modification d’un compte](../design/rendered/seq_02_utilisateur.svg)

### Figure — Désactivation et révocation

[Source PlantUML](../design/uml/seq_03_desactivation.puml) · [SVG](../design/rendered/seq_03_desactivation.svg)

![Désactivation et révocation](../design/rendered/seq_03_desactivation.svg)

### Figure — Création du dossier administratif

[Source PlantUML](../design/uml/seq_04_patient.puml) · [SVG](../design/rendered/seq_04_patient.svg)

![Création du dossier administratif](../design/rendered/seq_04_patient.svg)

### Figure — Affectation / remplacement transactionnel

[Source PlantUML](../design/uml/seq_05_affectation.puml) · [SVG](../design/rendered/seq_05_affectation.svg)

![Affectation / remplacement transactionnel](../design/rendered/seq_05_affectation.svg)

### Figure — Consultation clinique autorisée et refusée

[Source PlantUML](../design/uml/seq_06_consultation_clinique.puml) · [SVG](../design/rendered/seq_06_consultation_clinique.svg)

![Consultation clinique autorisée et refusée](../design/rendered/seq_06_consultation_clinique.svg)

### Figure — Ajout et modification d’une entrée

[Source PlantUML](../design/uml/seq_07_entree_medicale.puml) · [SVG](../design/rendered/seq_07_entree_medicale.svg)

![Ajout et modification d’une entrée](../design/rendered/seq_07_entree_medicale.svg)

### Figure — Collecte et déduplication des événements

[Source PlantUML](../design/uml/seq_08_collecte.puml) · [SVG](../design/rendered/seq_08_collecte.svg)

![Collecte et déduplication des événements](../design/rendered/seq_08_collecte.svg)

### Figure — Détection causale par règles et/ou modèle

[Source PlantUML](../design/uml/seq_09_detection.puml) · [SVG](../design/rendered/seq_09_detection.svg)

![Détection causale par règles et/ou modèle](../design/rendered/seq_09_detection.svg)

### Figure — Création et acquittement d’une alerte

[Source PlantUML](../design/uml/seq_10_alerte.puml) · [SVG](../design/rendered/seq_10_alerte.svg)

![Création et acquittement d’une alerte](../design/rendered/seq_10_alerte.svg)

### Figure — Import d’un dataset et fitting d’un candidat

[Source PlantUML](../design/uml/seq_11_import_entrainement.puml) · [SVG](../design/rendered/seq_11_import_entrainement.svg)

![Import d’un dataset et fitting d’un candidat](../design/rendered/seq_11_import_entrainement.svg)

### Figure — Évaluation, décision et activation explicite

[Source PlantUML](../design/uml/seq_12_activation.puml) · [SVG](../design/rendered/seq_12_activation.svg)

![Évaluation, décision et activation explicite](../design/rendered/seq_12_activation.svg)

### Figure — Cas d’utilisation — ADMIN_HOSP

[Source PlantUML](../design/uml/uc_admin_hosp.puml) · [SVG](../design/rendered/uc_admin_hosp.svg)

![Cas d’utilisation — ADMIN_HOSP](../design/rendered/uc_admin_hosp.svg)

### Figure — Cas d’utilisation — ADMIN_SYS

[Source PlantUML](../design/uml/uc_admin_sys.puml) · [SVG](../design/rendered/uc_admin_sys.svg)

![Cas d’utilisation — ADMIN_SYS](../design/rendered/uc_admin_sys.svg)

### Figure — Cas d’utilisation — ASSISTANT

[Source PlantUML](../design/uml/uc_assistant.puml) · [SVG](../design/rendered/uc_assistant.svg)

![Cas d’utilisation — ASSISTANT](../design/rendered/uc_assistant.svg)

### Figure — Cas d’utilisation — périmètre PHS-DIA

[Source PlantUML](../design/uml/uc_global.puml) · [SVG](../design/rendered/uc_global.svg)

![Cas d’utilisation — périmètre PHS-DIA](../design/rendered/uc_global.svg)

### Figure — Cas d’utilisation — MEDECIN

[Source PlantUML](../design/uml/uc_medecin.puml) · [SVG](../design/rendered/uc_medecin.svg)

![Cas d’utilisation — MEDECIN](../design/rendered/uc_medecin.svg)
