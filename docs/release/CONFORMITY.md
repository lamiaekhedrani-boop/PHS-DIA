# Synthèse finale des exigences

**Statuts repris des preuves locales, sans nouvelle recette ni conformité totale.** Les 53 identifiants/énoncés v1 sont conservés. La synthèse maintient46 satisfaites dans le périmètre recetté, six partielles et un écart accepté; aucun statut n’est promu automatiquement par une clarification en attente.

## 53 exigences fonctionnelles

| ID / fonctionnalité | Statut | Observation / limite | Preuve |
| --- | --- | --- | --- |
| EF-01 — Connexion via Keycloak | Satisfaite dans le périmètre recetté | C7, requête code et défi S256 | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-02 — Déconnexion | Satisfaite dans le périmètre recetté | C7, accès protégé dans deux onglets après logout | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-03 — Validation du JWT | Satisfaite dans le périmètre recetté | U7 et C7, JWT invalides refusés | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-04 — MFA pour Admin système et Admin hospitalier | Satisfaite dans le périmètre recetté | C7 et recette session, enrôlement puis OTP | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-05 — Redirection des utilisateurs non authentifiés | Satisfaite dans le périmètre recetté | C7, redirection OIDC et accès anonyme 401 | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-06 — Gestion des sessions expirées | Partiellement satisfaite | Le JWT expiré est refusé côté API. Le frontend tente un renouvellement autorisé; la reconnexion est présentée si la session ne peut pas être renouvelée. Clarification de rédaction proposée P-02, pas suppression de l’exigence initiale. | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-07 — Création de compte | Satisfaite dans le périmètre recetté | C7, création 201 et première connexion | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-08 — Modification de compte | Partiellement satisfaite | Les succès sont recettés; une panne entre IAM et PostgreSQL peut nécessiter une réconciliation opérateur. Aucune transaction distribuée ni file durable. | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-09 — Désactivation de compte | Satisfaite dans le périmètre recetté | C7, ancien jeton 401 | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-10 — Déblocage de compte | Satisfaite dans le périmètre recetté | C7, compte réactivé et ancien jeton toujours rejeté | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-11 — Attribution de rôle | Satisfaite dans le périmètre recetté | C7, changement de rôle et refus de la session précédente | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-12 — Consultation des rôles | Satisfaite dans le périmètre recetté | Lot 5, rôles affichés et rapprochés du contrôle backend | [SECURITY_VALIDATION](../../docs/SECURITY_VALIDATION.md) |
| EF-13 — Création d'un dossier administratif patient | Satisfaite dans le périmètre recetté | C7, formulaire assistant et API hospitalière | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-14 — Modification d'un dossier administratif | Satisfaite dans le périmètre recetté | C7, propriétaire autorisé, refus croisés | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-15 — Consultation des patients (Admin hospitalier) | Satisfaite dans le périmètre recetté | C7, nom, prénom, UUID et neuf résultats paginés | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-16 — Consultation des dossiers créés (Assistant) | Satisfaite dans le périmètre recetté | C7, deux assistants, périmètres distincts | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-17 — Consultation des informations administratives | Satisfaite dans le périmètre recetté | C7, lecture et vérification de projection administrative | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-18 — Consultation des affectations d'un patient | Satisfaite dans le périmètre recetté | C7, historique autorisé et refus hors périmètre | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-19 — Affectation d'un patient à un ou plusieurs services | Satisfaite dans le périmètre recetté | C7, deux services et collision concurrente 201/409 | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-20 — Affectation d'un patient à un ou plusieurs médecins | Satisfaite dans le périmètre recetté | C7, deux médecins, auto-affectation refusée | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-21 — Modification des affectations | Satisfaite dans le périmètre recetté | C7, remplacement, rollback du doublon, type invalide | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-22 — Retrait d'une affectation | Satisfaite dans le périmètre recetté | C7, retrait logique et perte d’accès | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-23 — Historique des affectations | Satisfaite dans le périmètre recetté | C7, début, fin et lien clos consultable | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-24 — Consultation de la liste des patients (Médecin) | Satisfaite dans le périmètre recetté | C7, tri et retrait immédiat à la requête suivante | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-25 — Consultation d'un dossier médical | Satisfaite dans le périmètre recetté | C7, deux médecins autorisés et refus tiers | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-26 — Consultation de l'historique médical | Satisfaite dans le périmètre recetté | C7, historique partagé conservé après retrait | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-27 — Ajout d'un diagnostic | Satisfaite dans le périmètre recetté | C7, diagnostic et auteur authentifié | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-28 — Ajout d'une prescription | Satisfaite dans le périmètre recetté | C7, prescription | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-29 — Ajout d'une observation médicale | Satisfaite dans le périmètre recetté | C7, observation ajoutée depuis le formulaire | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-30 — Modification des données médicales | Satisfaite dans le périmètre recetté | C7, édition personnelle et refus de l’autre auteur | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-31 — Consultation des acteurs de la prise en charge | Satisfaite dans le périmètre recetté | C7, participants et services historiques | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-32 — Collecte des événements Keycloak | Satisfaite dans le périmètre recetté | Collecte permanente 26.8.2 et déduplication validées Lot7B; la mention « Permanent en attente » de la fiche v2 est antérieure/incohérente avec cette preuve plus récente. | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-33 — Journalisation des actions métier sensibles | Partiellement satisfaite | Les actions sensibles et refus d’identités exploitables sont tracés. Les refus anonymes/JWT invalides et toutes erreurs de validation ne produisent pas systématiquement une trace métier. | [FINAL_ACCEPTANCE_REPORT](../../docs/FINAL_ACCEPTANCE_REPORT.md) |
| EF-34 — Consultation des logs d'authentification (Admin système) | Satisfaite dans le périmètre recetté | C7, journal, période et pagination | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-35 — Consultation des logs d'un utilisateur particulier | Satisfaite dans le périmètre recetté | C7, filtre utilisateur avec événement ancien | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-36 — Consultation de la traçabilité métier | Satisfaite dans le périmètre recetté | C7, action, cible et résultat | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-37 — Intégrité des logs d'audit | Partiellement satisfaite | Chaîne et triggers protègent les écritures ordinaires. Le terme initial « inviolables » ne vaut pas garantie face à un administrateur SQL; absence d’ancrage externe. | [FINAL_ACCEPTANCE_REPORT](../../docs/FINAL_ACCEPTANCE_REPORT.md) |
| EF-38 — Analyse par règles complémentaires | Écart accepté (SDD) | Quatre signaux présents. Décision D-01 : seuil fixe ≥10/10 min au lieu du relatif du SDD; sévérité Haute au lieu de WARNING pour le volume. Les règles ne sont pas une vérité terrain. | [FINAL_ACCEPTANCE_REPORT](../../docs/FINAL_ACCEPTANCE_REPORT.md) |
| EF-39 — Application du modèle ML | Partiellement satisfaite | Capacité d’inférence éprouvée avec un modèle de test isolé; aucun modèle permanent actif. Pas de score fictif en l’absence d’actif. | [FINAL_ACCEPTANCE_REPORT](../../docs/FINAL_ACCEPTANCE_REPORT.md) |
| EF-40 — Génération d'alertes | Satisfaite dans le périmètre recetté | U7, trois alertes annulées et 21 cas règle seule | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-41 — Absence de désactivation automatique | Satisfaite dans le périmètre recetté | Lot 2, vérification des comptes après détection | [DETECTION_ML_VALIDATION](../../docs/DETECTION_ML_VALIDATION.md) |
| EF-42 — Consultation des alertes (Admin système) | Satisfaite dans le périmètre recetté | C7, liste paginée et tests de rôles | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-43 — Consultation du détail d'une alerte | Satisfaite dans le périmètre recetté | C7, détail hors page avec origine, seuil et version | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-44 — Marquage d'une alerte comme traitée | Satisfaite dans le périmètre recetté | C7, idempotence et audit. Concurrence initiale au Lot 3 | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-45 — Tableau de bord Admin système | Satisfaite dans le périmètre recetté | Agrégats serveur/état sans actif validés; la présence v3 dans C7 était isolée. | [PERMANENT_DEPLOYMENT_VALIDATION](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) |
| EF-46 — Tableau de bord Admin hospitalier | Satisfaite dans le périmètre recetté | Lot 6B, dashboard réel et chargement | [UI_UX_FINALIZATION](../../docs/UI_UX_FINALIZATION.md) |
| EF-47 — Tableau de bord Assistant | Satisfaite dans le périmètre recetté | Lot 6B et tests UI, périmètre personnel | [UI_UX_FINALIZATION](../../docs/UI_UX_FINALIZATION.md) |
| EF-48 — Tableau de bord Médecin | Satisfaite dans le périmètre recetté | Lot 6B, dashboard et tests UI des affectations | [UI_UX_FINALIZATION](../../docs/UI_UX_FINALIZATION.md) |
| EF-49 — Import d'un dataset synthétique | Partiellement satisfaite | Import et métadonnées persistés. L’état importé est représenté par l’existence du dataset; aucune colonne status ne stocke ce mot (proposition P-03). | [DETECTION_ML_VALIDATION](../../docs/DETECTION_ML_VALIDATION.md) |
| EF-50 — Déclenchement du réentraînement | Satisfaite dans le périmètre recetté | Lot 2, entraînement et benchmark. U7 fit synthétique en mémoire; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. | [DETECTION_ML_VALIDATION](../../docs/DETECTION_ML_VALIDATION.md) |
| EF-51 — Affichage des indicateurs de performance | Satisfaite dans le périmètre recetté | Lot 6B, matrices et résultats backend affichés; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. | [UI_UX_FINALIZATION](../../docs/UI_UX_FINALIZATION.md) |
| EF-52 — Validation du modèle par l'Admin système | Satisfaite dans le périmètre recetté | Lot 2, approbation et rejet explicites, C7 refus non-admin; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. | [DETECTION_ML_VALIDATION](../../docs/DETECTION_ML_VALIDATION.md) |
| EF-53 — Versioning des modèles | Satisfaite dans le périmètre recetté | Lot 2, historique, archivage, version v3 observée dans U7; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. | [DETECTION_ML_VALIDATION](../../docs/DETECTION_ML_VALIDATION.md) |

## 18 exigences non fonctionnelles

| ID | Exigence initiale | État et limite repris du SRS v2 |
| --- | --- | --- |
| ENF-01 | Le système doit afficher les tableaux de bord en moins de 2 secondes pour un volume de 100 000 logs. | Non vérifiée à 100 000 logs / rendu complet |
| ENF-02 | L'API doit répondre en moins de 500 ms pour les requêtes CRUD simples. | Partielle, quelques lectures locales seulement |
| ENF-03 | L'analyse batch des logs doit s'exécuter en moins de 5 minutes pour 100 000 événements. | Partielle : règles 100 000 en 169,33s; batch ML complet non qualifié |
| ENF-04 | Les mots de passe doivent être gérés et hashés par Keycloak (aucun stockage en clair côté application). | Satisfaite localement : Keycloak |
| ENF-05 | Les JWT doivent être validés (signature, expiration, audience) à chaque requête. | Satisfaite dans les cas testés, incluant introspection |
| ENF-06 | Les secrets (clés, identifiants BDD) doivent être externalisés (variables d'environnement ou gestionnaire de secrets). | Partielle : fichiers externalisés, pas de coffre éprouvé |
| ENF-07 | Le système doit être protégé contre les vulnérabilités OWASP Top 10 (injection, XSS, CSRF, contrôle d'accès cassé). | Partielle : protections et HIGH résiduels |
| ENF-08 | Les logs de traçabilité métier doivent être protégés contre la modification non autorisée. | Partielle : protections SQL contournables par privilèges DDL |
| ENF-09 | Le système doit appliquer le principe du moindre privilège pour chaque rôle. | Satisfaite pour la matrice recettée |
| ENF-10 | Le dataset d'entraînement du modèle doit être synthétique (aucune donnée patient réelle). | Satisfaite sur les datasets contrôlés, origine future à vérifier |
| ENF-11 | Le système doit exposer un endpoint /health retournant l'état des composants. | Satisfaite : DB et JWKS, sans promettre tous les sous-systèmes |
| ENF-12 | Le système doit redémarrer proprement via Docker Compose sans perte de données. | Satisfaite sur la révision permanente recettée |
| ENF-13 | L'interface doit être utilisable sans formation préalable pour un utilisateur familier d'un navigateur. | Partielle : revue UI sans mesure normative d’utilisabilité |
| ENF-14 | Les messages d'erreur doivent être explicites et en français. | Partielle : API métier en français, erreurs proxy/IAM non exhaustives |
| ENF-15 | Le code doit être organisé en modules à faible couplage (frontend, backend, ML). | Satisfaite dans le périmètre d’architecture inspecté |
| ENF-16 | Le projet doit être déployable via docker compose up. | Satisfaite pour la révision existante avec overlay; installation neuve non requalifiée |
| ENF-17 | Le code doit être versionné sur Git avec une stratégie de branches documentée. | Satisfaite : branches et commits, pas de publication distante nouvelle |
| ENF-18 | L'architecture doit permettre l'ajout d'un module sans modification majeure des modules existants. | Non vérifiée par une extension complète nouvelle |

## 16 exigences d’interface

| ID | Exigence initiale | État et limite repris du SRS v2 |
| --- | --- | --- |
| EI-01 | Le système doit fournir une page de connexion redirigeant vers Keycloak. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-02 | Le système doit fournir un tableau de bord Admin système avec indicateurs de sécurité et liste d'alertes. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-03 | Le système doit fournir un écran de gestion des comptes et rôles pour l'Admin système. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-04 | Le système doit fournir un écran de consultation des logs d'authentification et de traçabilité. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-05 | Le système doit fournir un écran de gestion des patients pour l'Admin hospitalier et l'Assistant. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-06 | Le système doit fournir un écran de gestion des affectations. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-07 | Le système doit fournir un écran de consultation du dossier médical pour le Médecin. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-08 | Le système doit fournir un écran d'import de dataset et de suivi du réentraînement pour l'Admin système. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-09 | L'interface doit être en français. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-10 | Le système doit s'interfacer avec Keycloak via OIDC (authentification) et Admin API (gestion comptes, événements). | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-11 | Le système doit exposer une API REST documentée (OpenAPI/Swagger). | Partielle : schéma OpenAPI présent, Swagger/ReDoc désactivés |
| EI-12 | Le système doit persister les données dans PostgreSQL. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-13 | Le système doit intégrer un module ML en Python (Scikit-learn) pour l'entraînement et l'inférence. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-14 | Toutes les communications client-serveur doivent utiliser HTTPS. | Non satisfaite sur HTTP local; obligation conservée |
| EI-15 | Les échanges API doivent utiliser le format JSON. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |
| EI-16 | Les jetons doivent être transmis via l'en-tête Authorization: Bearer. | Satisfaite dans les cas locaux cités; pas de nouvelle preuve Lot8B |

## 5 autres exigences

| ID | Exigence initiale | État et limite repris du SRS v2 |
| --- | --- | --- |
| EA-01 | Le système doit documenter sa politique de conservation des logs (opérationnels, sécurité, audit). | Documentée / présente; ne pas confondre politique et automatisation |
| EA-02 | Le système ne doit pas implémenter de suppression automatique des logs sans validation explicite. | Documentée / présente; ne pas confondre politique et automatisation |
| EA-03 | Le système doit documenter les mesures RGPD/HDS appliquées (pseudonymisation, minimisation, absence de données réelles). | Partielle : mesures documentées, pas de conformité réglementaire revendiquée |
| EA-04 | Le système doit être livré avec un README, un guide de déploiement et une documentation de sécurité. | Documentée / présente; ne pas confondre politique et automatisation |
| EA-05 | L'interface et la documentation doivent être en français. | Documentée / présente; ne pas confondre politique et automatisation |

## Lecture des écarts et actualité des preuves

EF-06/P-02 : expiration refusée, renouvellement permis selon SSO; clarification initiale non acceptée. EF-08/P-04 : réconciliation durable partielle. EF-33 : refus anonymes/JWT invalides et toutes validations ne sont pas systématiquement des traces métier. EF-37/P-01 : protection contre altération ordinaire, pas garantie absolue face au DBA. EF-38 : seuil fixe ≥10/10min et sévéritéHaute acceptés, distincts du relatif SDD. EF-39 : capacité d’inférence éprouvée sur isolé, aucun actif permanent. EF-49/P-03 : état importé dérivé, pas colonne persistante.

Les preuves de recette permanente Lot7B prennent le pas pour l’état déployé sur les formulations antérieures du Lot7 ou certaines références v2. L’ancienne mention « permanent en attente » d’EF-32 est signalée ici, sans réécrire le SRS. L’autorisation documentaire ne constitue pas une approbation des sept propositions.

ENF-01/18 restent non vérifiées dans leurs conditions complètes; ENF-02/03,06/07/08,13/14 restent partielles. EI-14 n’est pas satisfaite par HTTP loopback; la restriction locale est acceptée, pas une conformité TLS. EI-11 reste partielle (OpenAPI présent, Swagger/ReDoc désactivés). EA-03 ne constitue pas une certification RGPD/HDS. Rétention/archivage automatiques non implémentés. Les résultats existants ne couvrent pas un déploiement hospitalier réel.
