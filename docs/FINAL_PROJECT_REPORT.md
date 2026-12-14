# PHS-DIA — Rapport final du projet

**Lot8E · 13 décembre 2026 · branche `feat/application-finalization`**

Le dossier de livraison est préparé pour une revue finale et une **future publication GitHub explicitement autorisée**. L’application a été recettée dans un périmètre local synthétique; la documentation et les preuves sont consolidées. Le projet n’est ni certifié ni qualifié pour la production hospitalière. Aucun push, merge, entraînement, démarrage/arrêt ou changement de la pile permanente n’a lieu dans ce lot.

Références : audit Git commencé au commit **7f507de**; dernière recette applicative permanente acceptée **50ad8e1**; révision déployée **phs-dia-dev-7b2**, application **http://localhost:8080**. Le commit documentaire final est celui contenant le présent rapport, consultable avec `git log -1`. L’état du service n’est pas relu en ligne au Lot8E.

## 1. Résultat livré et périmètre

PHS-DIA associe un frontend React/TypeScript, un backend FastAPI modulaire, PostgreSQL et Keycloak. Quatre espaces séparent administration technique/sécurité, administration hospitalière, dossiers créés par un assistant et prise en charge clinique par médecin affecté. RBAC/ABAC, auteurs authentifiés, historique des affectations et journalisation complètent cette séparation.

Les fonctionnalités livrées comprennent OIDC Authorization Code + PKCE S256, TOTP des deux rôles administrateurs, gestion des comptes et de leurs rôles, dossiers administratifs, affectations multiples et retrait logique, historique médical partagé avec modification personnelle, collecte Keycloak/déduplication, audit protégé, alertes et acquittement, agrégats de sécurité, thèmes clair/sombre/système et cycle ML encadré.

**Aucun modèle ML n’est actif sur la pile permanente de référence.** Les règles déterministes restent opérationnelles. Le contrat applicatif Isolation Forest utilise quatre caractéristiques; les modèles expérimentaux XGBoost/Gradient Boosting n’y sont pas transférés. Le seuil de volume reste **≥10 tentatives en dix minutes**, choix explicitement accepté, distinct du relatif du SDD.

La démonstration personnelle et l’activation ML manuelle préparées au Lot8D **restent à effectuer**. Une capacité éprouvée sur une pile isolée n’est pas un modèle déployé ni une validation scientifique hospitalière.

## 2. Inventaire final

Les chemins sont contrôlés dans le worktree applicatif. Versions de sources, versions déployées et références de recette sont distinguées. Les sources applicatives et la configuration déployée sont identiques à `50ad8e1` sur `frontend`, `backend`, `infra` et Compose; les Lots 8A–8E n’y ajoutent pas de changement fonctionnel.

<!-- INVENTORY_TABLE -->

| Livrable | Emplacement | Version | État / limite |
| --- | --- | --- | --- |
| Frontend connecté | [frontend/src/](../frontend/src/) | 50ad8e1, inchangé depuis la recette; paquet 0.0.0 | Livré et recetté localement; React 19.3.1, TS 6.0.3, Vite 8.3.8, keycloak-js 26.2.5; pas de version semver de livraison inventée |
| Backend modulaire | [backend/app/](../backend/app/) | 50ad8e1, inchangé depuis la recette | Livré et recetté localement; FastAPI 0.135.1, SQLAlchemy 2.0.48, Scikit-learn 1.8.0; règles et autorisations conservées |
| Docker et Nginx | [compose.yaml](../compose.yaml) | Révision déployée phs-dia-dev-7b2, overlay requis | Configuration/procédure livrées; Compose générique reste26.6.4; ne pas l’utiliser seul pour le permanent |
| Overlay permanent | [infra/deploy/compose.permanent.yaml](../infra/deploy/compose.permanent.yaml) | 50ad8e1 | Déployé selon Lot7B; non redémarré au Lot8E; Keycloak 26.8.2, imagesbackend/frontend lot7b-7ee8fc9, volume externe et proxy de confiance |
| Realm et thème Keycloak | [infra/keycloak/](../infra/keycloak/) | Thème1a6f028; serveur26.8.2 selon recette | Livré et testé en recette; Realm existant conservé; export initial ne reconfigure pas automatiquement un realm déjà importé |
| Migrations PostgreSQL | [backend/migrations/versions/](../backend/migrations/versions/) | 0001→0009_security_views | Appliquées/vérifiées au Lot7B; Neuf migrations; pas de migration nouvelle ni lecture de base au Lot8E |
| Tests backend | [backend/tests/](../backend/tests/) | Sources50ad8e1 | Disponibles; 22 tests passés au contrôle final Lot7; Certains tests font un fitting; ne pas lancer globalement sur le permanent |
| Tests frontend/Chromium | [frontend/tests/](../frontend/tests/) | Sources50ad8e1 | 11 tests passés au Lot7; parcours connectés historiques; Scénarios sous frontend/integration; pas de relance au Lot8E |
| CI GitHub | [.github/workflows/frontend-ci.yml](../.github/workflows/frontend-ci.yml) | Workflow frontend existant | Versionné; pas de CI distante de la livraison non poussée; Aucune CI backend nouvelle revendiquée |
| SRS initial | [docs/specifications/SRS_PHS-DIA_v1.0.pdf](specifications/SRS_PHS-DIA_v1.0.pdf) | v1.0 | Conservé intact; 53 exigences initiales non effacées |
| SDD initial | [docs/specifications/SDD_PHS-DIA_v1.0.pdf](specifications/SDD_PHS-DIA_v1.0.pdf) | v1.0 | Conservé intact; Conception historique distincte du réalisé |
| SRS actualisé | [docs/specifications/SRS_PHS-DIA_v2.0.md](specifications/SRS_PHS-DIA_v2.0.md) | v2.0, fd70300 | Production documentaire acceptée; PDF34 pages et JSON sources; propositions non approuvées |
| SDD actualisé | [docs/specifications/SDD_PHS-DIA_v2.0.md](specifications/SDD_PHS-DIA_v2.0.md) | v2.0, fd70300 | Production documentaire acceptée; PDF38 pages, décisions D-01..D-13/P-01..P-07 |
| UML et données | [docs/design/README.md](design/README.md) | fd70300 | 28 PlantUML/SVG vérifiés au Lot8B; Classes, ERD, séquences, composants, déploiement, activités/états; dictionnaire9 tables/69 colonnes |
| Guides techniques | [docs/guides/](guides/) | 5073aec | Six guides livrés/validés documentairement; Installation, architecture, API, sécurité, maintenance et développement/tests |
| Utilisateur | [docs/GUIDE_UTILISATEUR.md](GUIDE_UTILISATEUR.md) | 7f507de | Guide/PDF 15 pages validés au Lot8D; Quatre rôles; captures historiques identifiées |
| ML scientifique | [docs/ml_scientific/README.md](ml_scientific/README.md) | 334f0d7 | Dossier/PDF 51 pages validés au Lot8C; Six études, 222 preuves légères, 26 notebooks archivés; aucune reproduction des entraînements |
| Démonstration | [docs/GUIDE_DEMONSTRATION.md](GUIDE_DEMONSTRATION.md) | 7f507de | Scénarios principal/secours prêts; Exécution personnelle restant à effectuer |
| Cycle ML manuel | [docs/GUIDE_ACTIVATION_ML.md](GUIDE_ACTIVATION_ML.md) | 7f507de | Procédure prête; non exécutée; CSV 34 907 octets, projection S1 existant; aucun modèle actif permanent |
| Décisions ouvertes | [docs/DECISIONS_A_VALIDER.md](DECISIONS_A_VALIDER.md) | 7f507de | Sept propositions en attente; Aucune acceptation automatique au Lot8E |
| Audit initial | [docs/APPLICATION_STATUS.md](APPLICATION_STATUS.md) | Rapport10/12/2026, copie documentaire Lot8E | Original local préservé; lien de pilotage retiré de la copie avec traçabilité; Original non suivi conservé dans le worktree expérimental; pas de FRONTEND_REVIEW retrouvé |
| Sécurité | [docs/SECURITY_VALIDATION.md](SECURITY_VALIDATION.md) | Lot5, e9532d0 | Preuve historique complétée par Lots6/7/7B; Restauration du checkpoint revalidée ensuite; risques résiduels maintenus |
| Recette finale isolée | [docs/FINAL_ACCEPTANCE_REPORT.md](FINAL_ACCEPTANCE_REPORT.md) | e6471ee | Preuve historique, avant mise à jour permanente; Ne pas lire ses demandes d’autorisation comme encore ouvertes après Lot7B |
| Recette permanente | [docs/PERMANENT_DEPLOYMENT_VALIDATION.md](PERMANENT_DEPLOYMENT_VALIDATION.md) | 50ad8e1 | Recette acceptée; État au 12/12/2026; pas de requalification au Lot8E |
| Sauvegarde/restauration | [docs/guides/MAINTENANCE.md](guides/MAINTENANCE.md) | 5073aec, fondé Lot7B | Procédures et restauration de contrôle documentées; Sauvegardes privées horsGit; sauvegarde postmigration non restaurée lors de ce lot |
| Suivi/traçabilité | [docs/TRACABILITE.md](TRACABILITE.md) | Lots1–8, preuves datées | Conservés; synthèse actuelle dans rapport final; Statuts locaux ne sont pas certification hospitalière |

<!-- END_INVENTORY_TABLE -->

Les versions de dépendances indiquées correspondent aux manifests et à la recette conservée, sans vérification distante de nouveauté : React 19.3.1, TypeScript 6.0.3, Vite 8.3.8, adaptateur keycloak-js 26.2.5; FastAPI 0.135.1, SQLAlchemy 2.0.48 et Scikit-learn 1.8.0. Le paquet frontend reste `0.0.0`, privé; aucune version semver ou étiquette de release n’est inventée. PostgreSQL 15.20, Nginx 1.31.4 et Keycloak 26.8.2 sont les versions observées au Lot7B, pas une nouvelle mesure.

Les images backend/frontend de l’overlay portent `lot7b-7ee8fc9`. Les tags de base Docker génériques restent mobiles et le Compose sans overlay référence encore Keycloak 26.6.4. **Ne pas utiliser ce Compose seul pour le permanent migré** : suivre le [guide d’installation](guides/INSTALLATION_DEPLOIEMENT.md). Aucun ancien binaire Keycloak ne doit être lancé sur la base IAM migrée.

## 3. État final des exigences

La synthèse conserve les 53 identifiants et les réserves du SRS v2 : **46 satisfaites dans le périmètre recetté, six partiellement satisfaites, un écart accepté**. Cela ne signifie pas46 exigences prouvées sur une exploitation hospitalière réelle. Les propositions P-01..P-07 restent distinctes des statuts et ne sont pas approuvées par ce rapport.

### 3.1 Tableau des 53 exigences fonctionnelles

<!-- FUNCTIONAL_TABLE -->

| EF / fonctionnalité | Statut | Preuve / observation |
| --- | --- | --- |
| EF-01 — Connexion via Keycloak | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, requête code et défi S256 |
| EF-02 — Déconnexion | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, accès protégé dans deux onglets après logout |
| EF-03 — Validation du JWT | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : U7 et C7, JWT invalides refusés |
| EF-04 — MFA pour Admin système et Admin hospitalier | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7 et recette session, enrôlement puis OTP |
| EF-05 — Redirection des utilisateurs non authentifiés | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, redirection OIDC et accès anonyme 401 |
| EF-06 — Gestion des sessions expirées | Partiellement satisfaite | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : Le JWT expiré est refusé côté API. Le frontend tente un renouvellement autorisé; la reconnexion est présentée si la session ne peut pas être renouvelée. Clarification de rédaction proposée P-02, pas suppression de l’exigence initiale. |
| EF-07 — Création de compte | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, création 201 et première connexion |
| EF-08 — Modification de compte | Partiellement satisfaite | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : Les succès sont recettés; une panne entre IAM et PostgreSQL peut nécessiter une réconciliation opérateur. Aucune transaction distribuée ni file durable. |
| EF-09 — Désactivation de compte | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, ancien jeton 401 |
| EF-10 — Déblocage de compte | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, compte réactivé et ancien jeton toujours rejeté |
| EF-11 — Attribution de rôle | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, changement de rôle et refus de la session précédente |
| EF-12 — Consultation des rôles | Satisfaite dans le périmètre recetté | [SECURITY_VALIDATION](SECURITY_VALIDATION.md) : Lot 5, rôles affichés et rapprochés du contrôle backend |
| EF-13 — Création d'un dossier administratif patient | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, formulaire assistant et API hospitalière |
| EF-14 — Modification d'un dossier administratif | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, propriétaire autorisé, refus croisés |
| EF-15 — Consultation des patients (Admin hospitalier) | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, nom, prénom, UUID et neuf résultats paginés |
| EF-16 — Consultation des dossiers créés (Assistant) | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, deux assistants, périmètres distincts |
| EF-17 — Consultation des informations administratives | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, lecture et vérification de projection administrative |
| EF-18 — Consultation des affectations d'un patient | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, historique autorisé et refus hors périmètre |
| EF-19 — Affectation d'un patient à un ou plusieurs services | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, deux services et collision concurrente 201/409 |
| EF-20 — Affectation d'un patient à un ou plusieurs médecins | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, deux médecins, auto-affectation refusée |
| EF-21 — Modification des affectations | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, remplacement, rollback du doublon, type invalide |
| EF-22 — Retrait d'une affectation | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, retrait logique et perte d’accès |
| EF-23 — Historique des affectations | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, début, fin et lien clos consultable |
| EF-24 — Consultation de la liste des patients (Médecin) | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, tri et retrait immédiat à la requête suivante |
| EF-25 — Consultation d'un dossier médical | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, deux médecins autorisés et refus tiers |
| EF-26 — Consultation de l'historique médical | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, historique partagé conservé après retrait |
| EF-27 — Ajout d'un diagnostic | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, diagnostic et auteur authentifié |
| EF-28 — Ajout d'une prescription | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, prescription |
| EF-29 — Ajout d'une observation médicale | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, observation ajoutée depuis le formulaire |
| EF-30 — Modification des données médicales | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, édition personnelle et refus de l’autre auteur |
| EF-31 — Consultation des acteurs de la prise en charge | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, participants et services historiques |
| EF-32 — Collecte des événements Keycloak | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : Collecte permanente 26.8.2 et déduplication validées Lot7B; la mention « Permanent en attente » de la fiche v2 est antérieure/incohérente avec cette preuve plus récente. |
| EF-33 — Journalisation des actions métier sensibles | Partiellement satisfaite | [FINAL_ACCEPTANCE_REPORT](FINAL_ACCEPTANCE_REPORT.md) : Les actions sensibles et refus d’identités exploitables sont tracés. Les refus anonymes/JWT invalides et toutes erreurs de validation ne produisent pas systématiquement une trace métier. |
| EF-34 — Consultation des logs d'authentification (Admin système) | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, journal, période et pagination |
| EF-35 — Consultation des logs d'un utilisateur particulier | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, filtre utilisateur avec événement ancien |
| EF-36 — Consultation de la traçabilité métier | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, action, cible et résultat |
| EF-37 — Intégrité des logs d'audit | Partiellement satisfaite | [FINAL_ACCEPTANCE_REPORT](FINAL_ACCEPTANCE_REPORT.md) : Chaîne et triggers protègent les écritures ordinaires. Le terme initial « inviolables » ne vaut pas garantie face à un administrateur SQL; absence d’ancrage externe. |
| EF-38 — Analyse par règles complémentaires | Écart accepté (SDD) | [FINAL_ACCEPTANCE_REPORT](FINAL_ACCEPTANCE_REPORT.md) : Quatre signaux présents. Décision D-01 : seuil fixe ≥10/10 min au lieu du relatif du SDD; sévérité Haute au lieu de WARNING pour le volume. Les règles ne sont pas une vérité terrain. |
| EF-39 — Application du modèle ML | Partiellement satisfaite | [FINAL_ACCEPTANCE_REPORT](FINAL_ACCEPTANCE_REPORT.md) : Capacité d’inférence éprouvée avec un modèle de test isolé; aucun modèle permanent actif. Pas de score fictif en l’absence d’actif. |
| EF-40 — Génération d'alertes | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : U7, trois alertes annulées et 21 cas règle seule |
| EF-41 — Absence de désactivation automatique | Satisfaite dans le périmètre recetté | [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) : Lot 2, vérification des comptes après détection |
| EF-42 — Consultation des alertes (Admin système) | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, liste paginée et tests de rôles |
| EF-43 — Consultation du détail d'une alerte | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, détail hors page avec origine, seuil et version |
| EF-44 — Marquage d'une alerte comme traitée | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : C7, idempotence et audit. Concurrence initiale au Lot 3 |
| EF-45 — Tableau de bord Admin système | Satisfaite dans le périmètre recetté | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) : Agrégats serveur/état sans actif validés; la présence v3 dans C7 était isolée. |
| EF-46 — Tableau de bord Admin hospitalier | Satisfaite dans le périmètre recetté | [UI_UX_FINALIZATION](UI_UX_FINALIZATION.md) : Lot 6B, dashboard réel et chargement |
| EF-47 — Tableau de bord Assistant | Satisfaite dans le périmètre recetté | [UI_UX_FINALIZATION](UI_UX_FINALIZATION.md) : Lot 6B et tests UI, périmètre personnel |
| EF-48 — Tableau de bord Médecin | Satisfaite dans le périmètre recetté | [UI_UX_FINALIZATION](UI_UX_FINALIZATION.md) : Lot 6B, dashboard et tests UI des affectations |
| EF-49 — Import d'un dataset synthétique | Partiellement satisfaite | [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) : Import et métadonnées persistés. L’état importé est représenté par l’existence du dataset; aucune colonne status ne stocke ce mot (proposition P-03). |
| EF-50 — Déclenchement du réentraînement | Satisfaite dans le périmètre recetté | [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) : Lot 2, entraînement et benchmark. U7 fit synthétique en mémoire; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. |
| EF-51 — Affichage des indicateurs de performance | Satisfaite dans le périmètre recetté | [UI_UX_FINALIZATION](UI_UX_FINALIZATION.md) : Lot 6B, matrices et résultats backend affichés; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. |
| EF-52 — Validation du modèle par l'Admin système | Satisfaite dans le périmètre recetté | [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) : Lot 2, approbation et rejet explicites, C7 refus non-admin; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. |
| EF-53 — Versioning des modèles | Satisfaite dans le périmètre recetté | [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) : Lot 2, historique, archivage, version v3 observée dans U7; capacité testée sur isolé, pas d’actif ni de nouveau fitting permanent. |

<!-- END_FUNCTIONAL_TABLE -->

Les six partielles sont EF-06 (rédaction expiration/renouvellement), EF-08 (réconciliation durable), EF-33 (couverture non exhaustive des refus anonymes/JWT invalides et validations), EF-37 (limite face aux privilèges DDL), EF-39 (pas d’actif permanent) et EF-49 (statut importé dérivé). EF-38 conserve l’écart SDD accepté sur volume/sévérité.

La fiche v2 d’EF-32 cite encore « permanent en attente », alors que la collecte permanente a ensuite été prouvée au Lot7B. Cette contradiction documentaire est signalée dans la synthèse : la preuve déployée récente prévaut, sans réécrire le SRS ou effacer sa formulation historique. De même, les références à un modèle actif v3 dans C7 concernent la recette isolée.

### 3.2 Exigences non fonctionnelles

<!-- NONFUNCTIONAL_TABLE -->

| ENF | Exigence initiale | État repris des preuves |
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

<!-- END_NONFUNCTIONAL_TABLE -->

La [synthèse complète](release/CONFORMITY.md) conserve aussi les 16 exigences d’interface et cinq autres exigences. **EI-14 n’est pas satisfaite par HTTP loopback**; l’exception locale n’est pas une conformité TLS. EI-11 est partielle : OpenAPI disponible, Swagger/ReDoc désactivés. EA-03 ne constitue pas une certification RGPD/HDS. Rétention/archivage sont documentés mais non automatisés.

## 4. Preuves de validation réutilisées

- [Lot1](KEYCLOAK_AUDIT_VALIDATION.md) : collecte, service account, déduplication et journal; son contexte isolé est historique.
- [Lot2](DETECTION_ML_VALIDATION.md) : règles, contrat quatre features, cycle de vie ML, approbation/rejet et versioning avec modèles de test isolés.
- [Lot3](AUDIT_ALERTS_DASHBOARD_VALIDATION.md) : filtres/pagination serveur, détail/acquittement, dashboard et contrôles d’accès.
- [Lot4](BUSINESS_MODULES_VALIDATION.md) : droits par rôle/créateur/affectation/auteur et parcours clinique synthétique.
- [Lots5–7](FINAL_ACCEPTANCE_REPORT.md) : sécurité, checkpoint restauré, sessions/JWKS, cohérence IAM/SQL et contrôle final isolé. Le dernier bilan Lot7 consigne22 tests backend,11 frontend, lint, TypeScript, builds et Alembic check réussis. Ces résultats ne sont pas réexécutés ici.
- [Lot7B](PERMANENT_DEPLOYMENT_VALIDATION.md) : restauration de contrôle de la sauvegarde permanente, migrations jusqu’à0009, Keycloak 26.8.2, retrait des identités temporaires, recette Chromium quatre rôles/ABAC et persistance après redémarrage, sans entraînement permanent.
- [Lots 8B](DESIGN_DOCUMENTATION_VALIDATION.md), [8C](ML_DOCUMENTATION_VALIDATION.md) et [8D](USER_DOCUMENTATION_VALIDATION.md) : 28 diagrammes, spécifications, documentation scientifique,15 pages utilisateur et contrôles documentaires. Les 1 532 enregistrements de métriques contrôlés au Lot8C comprennent des répétitions entre fichiers, pas autant d’expériences indépendantes.

Aucun test applicatif n’est répété : les preuves existent et le code applicatif est inchangé depuis la recette permanente. La CI frontend est versionnée; elle n’a pas encore exécuté la branche finale non publiée sur GitHub. Une publication/PR ultérieure pourra déclencher cette CI après autorisation. Aucune nouvelle preuve backend distante n’est annoncée.

## 5. Audit des fichiers et de l’historique Git

### 5.1 Organisation et données exclues

Au point d’audit 7f507de : 609 fichiers suivis, total14 955 545 octets; plus gros fichier696 471 octets. Sur l’ensemble des références locales : 1 328 objets accessibles,807 blobs uniques,16 247 754 octets examinés et six PDF extraits en texte. Aucun blob≥1 Mio, sauvegarde sensible, fichier.env réel, clé privée ou modèle binaire suivi n’a été identifié par les contrôles de noms/contenus. Aucun `node_modules`, cache, build ou fichier temporaire suivi n’est présent.

Les nouveaux supports sont documentaires, dont le CSV synthétique léger de 34 907 octets. Les jeux bruts et modèles expérimentaux volumineux restent hors de la branche. Les 222 instantanés scientifiques sont des sources/rapports/résultats légers et non une fusion des branches de recherche.

`.gitignore` excluait déjà secrets usuels et dépendances. Le Lot8E complète la protection prospective des dossiers de sauvegarde, dumps, archives, modèles sérialisés, CSV compressés, données/artefacts expérimentaux et sorties temporaires de navigateur. Les CSV de démonstration, migrations, PDF/SVG et preuves restent publiables. Aucun fichier existant ou volume n’est supprimé; les règles d’ignore ne retirent pas les fichiers déjà suivis.

### 5.2 Confidentialité et limites du contrôle

Le contrôle local compare les cinq valeurs secrètes connues aux blobs accessibles, recherche clés privées/JWT/PAT et autres motifs, extrait les PDF et examine les messages des40 commits accessibles. **Aucun secret confirmé** et aucune occurrence de ces valeurs ne sont détectés. Dix candidats de littéraux ont été revus : politiques de mot de passe, valeur de protocole et références de variables shell/psql; ils ne sont pas des credentials en dur. L’URL distante examinée ne contient pas de credential.

Cette méthode n’est pas une preuve universelle : elle ne déchiffre pas des archives, ne reconnaît pas tout secret arbitraire, ne fait pas d’OCR exhaustive et exclut les objets inaccessibles/reflogs non destinés à la publication. Les captures conservent leur qualification synthétique et les revues existantes. Si un secret est trouvé ultérieurement, suspendre la publication, le révoquer/faire tourner de manière coordonnée et décider d’un traitement d’historique autorisé; **aucune réécriture automatique**.

Preuves : [audit des blobs/historique](release/repository_audit.json), [contrôles finaux](release/validation_checks.json). Les nouveaux documents/outils et la copie d’audit initial sont également contrôlés avant le commit. Aucune valeur secrète n’est écrite dans ces résultats.

### 5.3 Liens et preuves historiques

Les liens actuels/historiques de l’application sont contrôlés localement. Les 18 cibles manquantes relevées au premier contrôle appartiennent exclusivement aux archives scientifiques (données supprimées/ignorées, anciens chemins). Le contrôle éditorial ultérieur a rétabli neuf liens et explicité neuf références à des CSV locaux non livrés, sans téléchargement RBA; voir le [registre des corrections](release/editorial_link_resolutions.json). Les nouvelles entrées documentaires ne doivent avoir ni cible ni ancre manquante. Les liens externes ne font pas l’objet d’un balayage complet.

L’[audit initial APPLICATION_STATUS](APPLICATION_STATUS.md), retrouvé non suivi dans le worktree expérimental, a été copié **à l’identique** au Lot8E, avec [provenance](release/initial_audit_provenance.json). Le retrait ultérieur d’un lien vers les consignes de développement est tracé séparément, sans changement des constats. Son original est conservé. Il décrit l’état du 10 décembre 2026 avant les corrections, pas l’état final. `FRONTEND_REVIEW.md` n’a pas été retrouvé dans les références/emplacements de reprise documentés; aucun rapport de remplacement fictif n’est créé. Les constats/captures conservés dans UI_UX_FINALIZATION servent de preuve disponible, avec cette limite.

Les 35 fichiers non suivis du worktree expérimental et les six références de branches de recherche sont comparés au relevé initial du Lot8E avant livraison. Aucun checkout, prune ou nettoyage de ces branches/worktrees n’est effectué. L’entrée de worktree temporaire devenue prunable est conservée.

## 6. État Git et préparation de la publication

Au point d’audit, `main`, `origin/main` local et `main` distant observé correspondent à **8bbfdbafcc76a2e961708f83c077b409a08ee7a9**. `main` est un ancêtre de la branche applicative :0 commit exclusif à main et 28 commits exclusifs à la branche avant le commit de ce lot. L’historique est linéaire, sans commit de merge dans cet intervalle. Aucun conflit de fusion n’est à attendre avec cette référence ancêtre; cela ne garantit pas l’état après de nouvelles écritures distantes.

Les commits scientifiques5f9e1b7,9b61c56,29c627c et1efe6a4 **ne sont pas ancêtres** de la livraison. La branche applicative part de 2c5f9e6; les branches ML corrigée/comportementale pointent encore sur 1efe6a4 et leurs fichiers non suivis restent distincts. Les copies documentaires ne constituent pas une fusion de leurs commits.

Métadonnées GitHub lues sans fetch/push/modification : dépôt **privé**, branche par défaut main, protection main indiquée false à la date du contrôle. PR [nº4 frontend MVP](https://github.com/lamiaekhedrani-boop/PHS-DIA/pull/4) toujours ouverte; PR nº1/2/3 fusionnées. `feat/frontend-mvp` est dans l’ascendance locale de la livraison; son contenu frontend recouvre donc le futur dossier final. Ne pas fusionner/fermer cette PR automatiquement : décider comment la clôturer ou la remplacer lors de la revue finale. Aucune PR `feat/application-finalization` n’est créée ici.

[Preuve des métadonnées](release/github_metadata.json), [proposition de PR](PULL_REQUEST_FINAL.md), [commandes futures sous autorisation](RELEASE_CHECKLIST.md). Réactualiser l’état distant avant de publier. Un push ne doit concerner que la branche applicative, jamais toutes les branches expérimentales. La licence de redistribution du code n’est pas fixée par un fichier LICENSE : décision à prendre avant diffusion élargie, sans imposer une licence dans ce lot.

## 7. Risques résiduels et conditions d’utilisation

| Point restant | Portée / conséquence |
| --- | --- |
| Aucun ML actif permanent | Règles seules; import/fitting/activation restent des actions explicites futures. Aucun score fictif |
| Sept propositions SRS/SDD | Clarifications et chantiers non approuvés; voir §8 |
| Démonstration personnelle | Guide prêt; succès live non déclaré |
| Performance 100 000 événements | Règles mesurées historiquement 169,33 s; dashboard/CRUD/batch ML non entièrement qualifiés |
| Cohérence IAM/PostgreSQL | Compensations et quarantaine partielle; reprise durable/opérateur encore nécessaires |
| HIGH et JVM | Avis historiques résiduels, mitigation transitoire Base64; pas de preuve générale d’inexploitabilité |
| HTTP loopback / périmètre | Local uniquement; pas de qualification TLS permanente, d’exposition publique ou d’aptitude hospitalière |
| Administration IAM | master sans administrateur permanent, récupérations temporaires retirées; gestion durable à arbitrer |
| Journal/rétention | Pas d’ancrage externe, purge/rotation/archivage applicatifs non automatisés |
| Reproductibilité scientifique | RBA brut supprimé, limites synthétiques et labels; AP/AUC non recalculables par matrice seule |

Les comptes d’avis du Lot7B sont datés, pas un nouvel audit de vulnérabilités : frontend0 CRITICAL / 46 HIGH; PostgreSQL0/14; OS Keycloak0/4; backend précédent aux mêmes couches de dépendances0/99. L’inventaire Java avait un HIGH Guava, cinq MODERATE et un LOW. `pip` est retiré du runtime backend. La mitigation `-XX:-UseBASE64Intrinsics` ne corrige ni tous les défauts JDK ni Guava. Les composants doivent être requalifiés avant toute extension d’exposition; aucun nouveau scan ou upgrade massif n’est effectué ici.

## 8. Ce qui nécessite encore une intervention

1. **Autoriser explicitement la publication GitHub**, après lecture de la checklist et de la PR préparée; puis décider du traitement de la PR nº4. Rien n’est poussé/fusionné dans ce lot.
2. Arbitrer P-01..P-07, individuellement :
   - P-01 : préciser l’intégrité des logs selon le modèle de menace, et décider d’un ancrage externe si la menace DBA est incluse.
   - P-02 : clarifier expiration d’access token, renouvellement autorisé par SSO et reconnexion si impossible.
   - P-03 : définir le statut de dataset importé comme état dérivé ou futur champ persistant.
   - P-04 : concevoir une réconciliation IAM/PostgreSQL durable avec reprise et responsabilité opérateur.
   - P-05 : définir une campagne de performance aux critères/volumes ENF, sans conformité présumée.
   - P-06 : définir administration IAM durable, qualification TLS et traitement des HIGH avant tout autre périmètre.
   - P-07 : décider d’une éventuelle étude du volume relatif **en observation seulement**, en conservant le seuil fixe actuel.
3. Dérouler personnellement la démonstration et consigner les résultats réellement observés.
4. Si souhaité, réaliser personnellement le [cycle ML manuel](GUIDE_ACTIVATION_ML.md), sans en déduire une qualification réelle. Le CSV exact est :

```text
/home/monol/Projets/PHS-DIA-app/docs/demonstration/fixtures/DEMO-S1-auth10m.csv
```

Il contient 3 240 observations préexistantes, 2 825 annotations normales/415 anormales, 34 907 octets; cinq colonnes projetées sans génération. SHA-256 : `c73dbd7d318b259aefe45d71371baafc7fde3adf8fd076f57322886a6ac625f7`.

Les choix d’administration, licences/diffusion et durcissement de production éventuelle restent de futures décisions. La fin du lot documentaire ne les valide pas et ne modifie pas le périmètre local accepté.

## 9. Livraison documentaire et reproduction

Le Lot8E produit ce rapport, la [checklist](RELEASE_CHECKLIST.md), les [release notes](RELEASE_NOTES.md), la [description de PR](PULL_REQUEST_FINAL.md), les annexes machine/Markdown sous `docs/release/`, la copie historique et des outils d’audit local sous `tools/release/`. README et index sont actualisés; `.gitignore` est durci sans supprimer de preuve.

Les commandes de contrôle documentaire et leurs limites sont dans [release/README.md](release/README.md). Elles ne lancent pas les recettes. Le commit local final est réalisé après examen des diffs, de l’index, des références et de la confidentialité. La référence de livraison est consultable dans l’historique Git. **Autorisation attendue avant toute publication GitHub.**

## 10. Résultats finaux des contrôles documentaires

Au contrôle final du Lot8E : 1 553 liens locaux examinés, aucune cible/ancienne ancre manquante hors des 18 liens d’archives scientifiques déclarés; 26 groupes de livrables présents; 53 EF/18 ENF/16 EI/5 EA conservées; neuf migrations en chaîne avec tête 0009_security_views; 22 sondes d’ignore conformes. Les 25 fichiers texte nouveaux/modifiés sont contrôlés sans occurrence des cinq valeurs secrètes comparées, ni clé privée/JWT complet. Six blocs de commandes sont analysés avec bash-n, sans exécution des opérations de publication. Syntaxe des outils valide.

Les 35 non-suivis expérimentaux, leur état Git et les six références scientifiques restent identiques au relevé initial. Les sources applicatives sont inchangées depuis 50ad8e1. Les preuves historiques de scan sont réutilisées, pas remplacées par une nouvelle recette. Les contrôles des diffs/index/whitespace terminent la préparation du commit local; la référence de livraison et la propreté du worktree sont contrôlées avant commit.

L’inventaire a produit un avertissement initial d’échappement sur un chemin de workflow, corrigé avant les contrôles finaux. L’accès GitHub initialement bloqué par la sandbox a ensuite fonctionné en lecture seule autorisée. Aucune erreur applicative n’a été cachée et aucun succès de parcours non exécuté n’a été annoncé. La fin de cette préparation ne vaut pas autorisation de publication.
