# Documentation PHS-DIA

[Accueil du dépôt](../README.md) · [Checklist de livraison](RELEASE_CHECKLIST.md)

## Lire l’état actuel

La livraison applicative validée est `50ad8e1` : révision locale `phs-dia-dev-7b2`, Keycloak 26.8.2, migration `0009_security_views`, aucun modèle ML actif. Les guides du Lot8A synthétisent cet état à partir du code et des preuves existantes. Ils n’exécutent ni déploiement ni nouvelle recette.

| Besoin | Guide actuel |
| --- | --- |
| Reprendre l’installation livrée, configuration, ports et versions | [Installation et déploiement](guides/INSTALLATION_DEPLOIEMENT.md) |
| Comprendre les composants, données et contrats | [Architecture](guides/ARCHITECTURE.md) |
| Connaître les endpoints et restrictions backend | [API et permissions](guides/API_PERMISSIONS.md) |
| Comprendre IAM, JWT, audit, récupération et écarts | [Sécurité](guides/SECURITE.md) |
| Sauvegarder, restaurer et maintenir sans perte | [Maintenance](guides/MAINTENANCE.md) |
| Développer et sélectionner les tests sans toucher au permanent | [Développement et tests](guides/DEVELOPPEMENT_TESTS.md) |

## Spécifications et conception v2.0 — Lot8B

- [SRS v2.0 éditable](specifications/SRS_PHS-DIA_v2.0.md) et [PDF](specifications/SRS_PHS-DIA_v2.0.pdf).
- [SDD v2.0 éditable](specifications/SDD_PHS-DIA_v2.0.md) et [PDF](specifications/SDD_PHS-DIA_v2.0.pdf).
- [Catalogue UML et reproduction locale](design/README.md), [dictionnaire](design/DATA_DICTIONARY.md), [fiches UC](design/USE_CASES.md) et [décisions/écarts](design/DECISIONS_ET_ECARTS.md).
- [Validation documentaire](DESIGN_DOCUMENTATION_VALIDATION.md).

La production documentaire des éditions v2.0 a été acceptée au commit `fd70300`, sans changement du produit. Les sept propositions de conception restent en attente d’arbitrage explicite. Les v1.0 restent intactes et les exigences incomplètes ne sont pas supprimées.

## Guide utilisateur et démonstration — Lot8D

- [Guide utilisateur](GUIDE_UTILISATEUR.md) et [PDF](GUIDE_UTILISATEUR.pdf) : connexion/MFA, quatre rôles, droits, erreurs et captures du design validé.
- [Démonstration principale et secours](GUIDE_DEMONSTRATION.md), préparée sans exécution sur la pile.
- [Cycle ML manuel](GUIDE_ACTIVATION_ML.md), avec un CSV léger issu du train synthétique existant; aucun entraînement ou activation effectués.
- [Sept propositions à valider](DECISIONS_A_VALIDER.md), toutes en attente de décision explicite.
- [Supports/provenance et reproduction](demonstration/README.md), [rapport de validation](USER_DOCUMENTATION_VALIDATION.md).

Les captures sont historiques et identifiées; l’état permanent validé reste sans modèle actif jusqu’à une éventuelle manipulation explicite ultérieure par la responsable du projet. Le scénario n’est pas une nouvelle recette réussie.

## Livraison finale — Lot8E

- [Bilan global](FINAL_PROJECT_REPORT.md), [checklist de livraison](RELEASE_CHECKLIST.md), [release notes](RELEASE_NOTES.md) et [proposition de Pull Request](PULL_REQUEST_FINAL.md).
- [Inventaire final](release/INVENTORY.md), [synthèse des 53 EF et autres exigences](release/CONFORMITY.md), [preuves d’audit et reproduction](release/README.md).
- [Audit initial retrouvé](APPLICATION_STATUS.md), copie historique du rapport du 10 décembre 2026, avec retrait de lien de pilotage tracé dans sa [provenance](release/initial_audit_provenance.json); à lire comme état avant corrections, pas comme état final.

Publication GitHub en attente d’autorisation. Les sept arbitrages et la démonstration personnelle restent ouverts; aucun entraînement ni intervention sur la pile n’est effectué au Lot8E. Les résultats scientifiques sont conservés. Les 18 références d’archives ont été traitées avec une [traçabilité éditoriale](release/editorial_link_resolutions.json) : neuf liens rétablis et neuf références à des CSV locaux non livrés. `FRONTEND_REVIEW.md` reste non retrouvé; cette absence de preuve est documentée.

## Contrôle éditorial de livraison

Le [rapport de nettoyage](EDITORIAL_CLEANUP_REPORT.md) décrit l’archivage local du pilotage, les reformulations, les corrections de liens et la préservation des preuves. Le [registre des liens](release/editorial_link_resolutions.json) et le [registre des révisions scientifiques](ml_scientific/editorial_provenance.json) distinguent les corrections éditoriales des résultats originaux.

## Références et preuves

Le [SRS v1.0](specifications/SRS_PHS-DIA_v1.0.pdf) définit les comportements et autorisations; le [SDD v1.0](specifications/SDD_PHS-DIA_v1.0.pdf) décrit l’architecture proposée. Les écarts sont explicités dans l’[inventaire documentaire](DOCUMENTATION_INVENTORY.md), sans modifier les spécifications.

Le [suivi](SUIVI.md) et la [traçabilité](TRACABILITE.md) regroupent les validations. Pour une preuve de résultat ou une instruction opératoire actuelle, utiliser le [rapport permanent](PERMANENT_DEPLOYMENT_VALIDATION.md). L’[historique de mise en service](DEPLOYMENT_HISTORY.md) retrace les incidents et leur résolution; ses anciennes sections ne décrivent pas toutes l’état courant.

| Étape historique | Rapport conservé |
| --- | --- |
| Audit initial statique historique | [APPLICATION_STATUS](APPLICATION_STATUS.md) |
| Lot1, collecte IAM | [KEYCLOAK_AUDIT_VALIDATION](KEYCLOAK_AUDIT_VALIDATION.md) |
| Lot2, règles et cycle ML isolé | [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) |
| Lot3, audit/alertes/dashboard | [AUDIT_ALERTS_DASHBOARD_VALIDATION](AUDIT_ALERTS_DASHBOARD_VALIDATION.md) |
| Lot4, métier hospitalier | [BUSINESS_MODULES_VALIDATION](BUSINESS_MODULES_VALIDATION.md) |
| Lot5, sécurité | [SECURITY_VALIDATION](SECURITY_VALIDATION.md) |
| Lot6, UI/UX et thème | [UI_UX_FINALIZATION](UI_UX_FINALIZATION.md) |
| Lot7, recette finale isolée | [FINAL_ACCEPTANCE_REPORT](FINAL_ACCEPTANCE_REPORT.md) |
| Lot7B, recette permanente | [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) |

Ces rapports sont des preuves datées. Les ports de recette, anciens worktrees temporaires, versions de Keycloak et modèles de test qu’ils citent ne sont pas la configuration permanente actuelle. Les [captures existantes](captures/) sont également des preuves historiques, pas de nouvelles captures de livraison.

## ML applicatif et expérimentations

Le [protocole d’évaluation applicatif](ML_EVALUATION_PROTOCOL.md), l’[état initial ML](ML_SECURITY_BASELINE.md), le [guide historique ML/sécurité](ML_SECURITY_TECHNICAL_GUIDE.md) et les [notebooks](notebooks/) sont conservés. Le guide historique contient des conventions remplacées, notamment l’ancienne règle nocturne. Le contrat actuel et ses limites sont décrits dans les guides d’architecture et sécurité.

Les études `experiment/ml-*` et leurs artefacts restent dans le dépôt/worktree expérimental voisin. Aucun dataset, modèle ou résultat n’a été déplacé ou fusionné pendant le Lot8A. Les UML et éditions v2.0 ont été produits au Lot8B. Le Lot8C consolide désormais le parcours scientifique dans le [dossier ML](ml_scientific/README.md), avec [document autonome](ml_scientific/ML_SCIENTIFIC_STUDY.md), [PDF](ml_scientific/ML_SCIENTIFIC_STUDY.pdf), [synthèse pour la soutenance](ml_scientific/SYNTHESIS.md), [index des preuves](ml_scientific/EVIDENCE_INDEX.md) et [validation documentaire](ML_DOCUMENTATION_VALIDATION.md). Les branches et fichiers expérimentaux restent inchangés; seuls des instantanés légers vérifiés sont ajoutés ici. Le guide utilisateur et le scénario sont disponibles au Lot8D; leur déroulement live reste à effectuer personnellement. Les sept propositions de conception du Lot8B restent en attente de validation explicite.
