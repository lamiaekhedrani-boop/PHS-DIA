# Inventaire final des livrables

Référence audit 7f507de; état applicatif validé50ad8e1. Les statuts de recette sont repris des preuves, sans nouvelle exécution.

| Livrable | Emplacement | Version/référence | État | Limite |
| --- | --- | --- | --- | --- |
| Frontend connecté | [frontend/src/](../../frontend/src/) | 50ad8e1, inchangé depuis la recette; paquet 0.0.0 | Livré et recetté localement | React 19.3.1, TS 6.0.3, Vite 8.3.8, keycloak-js 26.2.5; pas de version semver de livraison inventée |
| Backend modulaire | [backend/app/](../../backend/app/) | 50ad8e1, inchangé depuis la recette | Livré et recetté localement | FastAPI 0.135.1, SQLAlchemy 2.0.48, Scikit-learn 1.8.0; règles et autorisations conservées |
| Docker et Nginx | [compose.yaml](../../compose.yaml) | Révision déployée phs-dia-dev-7b2, overlay requis | Configuration/procédure livrées | Compose générique reste26.6.4; ne pas l’utiliser seul pour le permanent |
| Overlay permanent | [infra/deploy/compose.permanent.yaml](../../infra/deploy/compose.permanent.yaml) | 50ad8e1 | Déployé selon Lot7B; non redémarré au Lot8E | Keycloak 26.8.2, imagesbackend/frontend lot7b-7ee8fc9, volume externe et proxy de confiance |
| Realm et thème Keycloak | [infra/keycloak/](../../infra/keycloak/) | Thème1a6f028; serveur26.8.2 selon recette | Livré et testé en recette | Realm existant conservé; export initial ne reconfigure pas automatiquement un realm déjà importé |
| Migrations PostgreSQL | [backend/migrations/versions/](../../backend/migrations/versions/) | 0001→0009_security_views | Appliquées/vérifiées au Lot7B | Neuf migrations; pas de migration nouvelle ni lecture de base au Lot8E |
| Tests backend | [backend/tests/](../../backend/tests/) | Sources50ad8e1 | Disponibles; 22 tests passés au contrôle final Lot7 | Certains tests font un fitting; ne pas lancer globalement sur le permanent |
| Tests frontend/Chromium | [frontend/tests/](../../frontend/tests/) | Sources50ad8e1 | 11 tests passés au Lot7; parcours connectés historiques | Scénarios sous frontend/integration; pas de relance au Lot8E |
| CI GitHub | [.github/workflows/frontend-ci.yml](../../.github/workflows/frontend-ci.yml) | Workflow frontend existant | Versionné; pas de CI distante de la livraison non poussée | Aucune CI backend nouvelle revendiquée |
| SRS initial | [docs/specifications/SRS_PHS-DIA_v1.0.pdf](../../docs/specifications/SRS_PHS-DIA_v1.0.pdf) | v1.0 | Conservé intact | 53 exigences initiales non effacées |
| SDD initial | [docs/specifications/SDD_PHS-DIA_v1.0.pdf](../../docs/specifications/SDD_PHS-DIA_v1.0.pdf) | v1.0 | Conservé intact | Conception historique distincte du réalisé |
| SRS actualisé | [docs/specifications/SRS_PHS-DIA_v2.0.md](../../docs/specifications/SRS_PHS-DIA_v2.0.md) | v2.0, fd70300 | Production documentaire acceptée | PDF34 pages et JSON sources; propositions non approuvées |
| SDD actualisé | [docs/specifications/SDD_PHS-DIA_v2.0.md](../../docs/specifications/SDD_PHS-DIA_v2.0.md) | v2.0, fd70300 | Production documentaire acceptée | PDF38 pages, décisions D-01..D-13/P-01..P-07 |
| UML et données | [docs/design/README.md](../../docs/design/README.md) | fd70300 | 28 PlantUML/SVG vérifiés au Lot8B | Classes, ERD, séquences, composants, déploiement, activités/états; dictionnaire9 tables/69 colonnes |
| Guides techniques | [docs/guides/](../../docs/guides/) | 5073aec | Six guides livrés/validés documentairement | Installation, architecture, API, sécurité, maintenance et développement/tests |
| Utilisateur | [docs/GUIDE_UTILISATEUR.md](../../docs/GUIDE_UTILISATEUR.md) | 7f507de | Guide/PDF 15 pages validés au Lot8D | Quatre rôles; captures historiques identifiées |
| ML scientifique | [docs/ml_scientific/README.md](../../docs/ml_scientific/README.md) | 334f0d7 | Dossier/PDF 51 pages validés au Lot8C | Six études, 222 preuves légères, 26 notebooks archivés; aucune reproduction des entraînements |
| Démonstration | [docs/GUIDE_DEMONSTRATION.md](../../docs/GUIDE_DEMONSTRATION.md) | 7f507de | Scénarios principal/secours prêts | Exécution personnelle restant à effectuer |
| Cycle ML manuel | [docs/GUIDE_ACTIVATION_ML.md](../../docs/GUIDE_ACTIVATION_ML.md) | 7f507de | Procédure prête; non exécutée | CSV 34 907 octets, projection S1 existant; aucun modèle actif permanent |
| Décisions ouvertes | [docs/DECISIONS_A_VALIDER.md](../../docs/DECISIONS_A_VALIDER.md) | 7f507de | Sept propositions en attente | Aucune acceptation automatique au Lot8E |
| Audit initial | [docs/APPLICATION_STATUS.md](../../docs/APPLICATION_STATUS.md) | Rapport10/12/2026, copie documentaire Lot8E | Original local préservé; lien de pilotage retiré de la copie avec traçabilité | Original non suivi conservé dans le worktree expérimental; pas de FRONTEND_REVIEW retrouvé |
| Sécurité | [docs/SECURITY_VALIDATION.md](../../docs/SECURITY_VALIDATION.md) | Lot5, e9532d0 | Preuve historique complétée par Lots6/7/7B | Restauration du checkpoint revalidée ensuite; risques résiduels maintenus |
| Recette finale isolée | [docs/FINAL_ACCEPTANCE_REPORT.md](../../docs/FINAL_ACCEPTANCE_REPORT.md) | e6471ee | Preuve historique, avant mise à jour permanente | Ne pas lire ses demandes d’autorisation comme encore ouvertes après Lot7B |
| Recette permanente | [docs/PERMANENT_DEPLOYMENT_VALIDATION.md](../../docs/PERMANENT_DEPLOYMENT_VALIDATION.md) | 50ad8e1 | Recette acceptée | État au 12/12/2026; pas de requalification au Lot8E |
| Sauvegarde/restauration | [docs/guides/MAINTENANCE.md](../../docs/guides/MAINTENANCE.md) | 5073aec, fondé Lot7B | Procédures et restauration de contrôle documentées | Sauvegardes privées horsGit; sauvegarde postmigration non restaurée lors de ce lot |
| Suivi/traçabilité | [docs/TRACABILITE.md](../../docs/TRACABILITE.md) | Lots1–8, preuves datées | Conservés; synthèse actuelle dans rapport final | Statuts locaux ne sont pas certification hospitalière |

Les rapports Lots1–4, Lot6B et validations Lot8 sont reliés dans l’[index](../README.md). Les sauvegardes sensibles et fichiers.env ne sont pas des livrables Git; seule leur procédure est fournie. Les sources Markdown/PlantUML et exports PDF/SVG sont conservés. L’absence de LICENSE à la racine laisse la licence de redistribution du code à décider avant diffusion élargie; la licence RBA/attribution est documentée séparément dans le dossier scientifique.
