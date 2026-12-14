# Contrôle éditorial avant livraison

**Date : 14 décembre 2026 · référence initiale : `fefd429` · branche : `feat/application-finalization`**

## Périmètre

L’ensemble des 630 fichiers versionnés a été inventorié. Les textes Markdown, commentaires et chaînes des sources, cellules et sorties des notebooks, sources documentaires et textes des six PDF ont été examinés localement. Le code, les tests et l’infrastructure ne sont pas modifiés. Aucun appel à l’application, opération Docker, entraînement, téléchargement de données, publication ou réécriture de l’historique n’entre dans ce contrôle.

Les formulations de pilotage sont retirées ou remplacées par une rédaction technique neutre. Les validations fonctionnelles, les décisions ADMIN_SYS et les arbitrages SRS/SDD restent distincts des consignes de travail. Aucun auteur, résultat ou contrôle absent n’est ajouté. Aucune déclaration institutionnelle d’usage de l’IA ni attribution obligatoire n’a été identifiée dans les documents examinés; les attributions bibliographiques, licences et métadonnées de provenance sont préservées. Cette observation ne se substitue pas aux obligations de déclaration propres à l’établissement.

## Archivage préalable et retraits

Archive locale privée, hors dépôt : `~/PHS-DIA-recovery/editorial-fefd429-20261214/`. Répertoire en mode 0700; fichiers en mode 0600. Les trois originaux ont été comparés à leurs copies avant retrait. L’archive `tracked-fefd429.tar` conserve également l’intégralité de l’arbre versionné initial; `MANIFEST.json` fournit les empreintes SHA-256. Aucun fichier sensible local ni fichier non suivi n’a été ajouté à cette archive. L’archive n’est pas un livrable Git.

| Chemin retiré de la version finale | Traitement | Information utile conservée |
| --- | --- | --- |
| `AGENTS.md` | Copie locale exacte avant retrait | Règles du produit et pratiques techniques déjà décrites dans les guides et spécifications |
| `LOT8_CHECKPOINT.md` | Copie locale exacte avant retrait | Livrables, résultats de contrôles, limites et tâches ouvertes dans les rapports de validation, l’index et la checklist |
| `LOT7B_CHECKPOINT.md` | Copie locale exacte puis retrait de l’ancien chemin | Chronologie technique dans [DEPLOYMENT_HISTORY](DEPLOYMENT_HISTORY.md), complétée par le rapport permanent |

Le retrait du pilotage concerne l’arbre final. Ces fichiers et leurs mentions restent consultables dans les anciens commits; aucun effacement de l’historique n’est revendiqué.

## Documents reformulés

Les rapports de sécurité, de recette et de traçabilité restent présents. Les incidents techniques, preuves défavorables, métriques et réserves sont conservés. Le récit de restauration des sources reste explicite, avec la portée exacte des tests antérieurs et ultérieurs. Les mentions de limites de crédits et les instructions de passage à une phase suivante ont été retirées. Les références à un interlocuteur de session ont été remplacées par des responsabilités de projet ou des rôles applicatifs.

- `README.md`
- `docs/APPLICATION_STATUS.md`
- `docs/DECISIONS_A_VALIDER.md`
- `docs/DETECTION_ML_VALIDATION.md`
- `docs/DOCUMENTATION_INVENTORY.md`
- `docs/FINAL_PROJECT_REPORT.md`
- `docs/GUIDE_ACTIVATION_ML.md`
- `docs/GUIDE_DEMONSTRATION.md`
- `docs/GUIDE_UTILISATEUR.md`
- `docs/ML_DOCUMENTATION_VALIDATION.md`
- `docs/ML_SECURITY_TECHNICAL_GUIDE.md`
- `docs/PERMANENT_DEPLOYMENT_VALIDATION.md`
- `docs/README.md`
- `docs/RELEASE_CHECKLIST.md`
- `docs/RELEASE_NOTES.md`
- `docs/SECURITY_VALIDATION.md`
- `docs/SUIVI.md`
- `docs/UI_UX_FINALIZATION.md`
- `docs/USER_DOCUMENTATION_VALIDATION.md`
- `docs/demonstration/README.md`
- `docs/design/DECISIONS_ET_ECARTS.md`
- `docs/guides/DEVELOPPEMENT_TESTS.md`
- `docs/ml_scientific/EVIDENCE_INDEX.md`
- `docs/ml_scientific/README.md`
- `docs/ml_scientific/evidence/S1/experiments/ml/README.md`
- `docs/ml_scientific/evidence/S1/experiments/ml/reports/HANDOFF_CHATGPT.md`
- `docs/ml_scientific/evidence/S1/experiments/ml/reports/SCIENTIFIC_VALIDATION.md`
- `docs/ml_scientific/evidence/S2/experiments/ml/performance/README.md`
- `docs/ml_scientific/evidence/S4/experiments/ml/supervised_boosting/README.md`
- `docs/ml_scientific/evidence/S4/experiments/ml/supervised_boosting/reports/DATASET_ANALYSIS.md`
- `docs/ml_scientific/evidence/S5/experiments/ml/corrected_dataset/reports/CORRECTED_DATASET_STUDY.md`
- `docs/ml_scientific/evidence/S6/experiments/ml/behavioral_features/reports/BEHAVIORAL_FEATURE_STUDY.md`
- `docs/release/INVENTORY.md`
- `docs/release/README.md`
- `docs/specifications/SDD_PHS-DIA_v2.0.md`
- `docs/specifications/SRS_PHS-DIA_v2.0.md`

Les PDF utilisateur et SRS/SDD v2.0 sont régénérés depuis leurs sources corrigées. Les PDF v1.0 et scientifique ne nécessitent aucune correction éditoriale de leur texte et restent identiques. Les rendus UML, captures, données et sorties de notebooks restent intacts. Les outils de contrôle documentaire sont adaptés aux chemins actuels et à la traçabilité des révisions, sans importer les estimateurs.


### Sources et supports documentaires adaptés

- Sources PDF et exports : `docs/GUIDE_UTILISATEUR.md` et PDF; `docs/specifications/SRS_PHS-DIA_v2.0.md` et PDF; `docs/specifications/SDD_PHS-DIA_v2.0.md` et PDF.
- Outils de rendu/contrôle : `tools/docs/render.py`, `tools/docs/validate.py`, `tools/ml_docs/tables.py`, `tools/ml_docs/validate.py`, `tools/release/audit_links.py`, `tools/release/build_inventory.py`, `tools/release/validate_release.py`, `tools/user_docs/validate.py`; nouveau contrôle `tools/release/validate_editorial.py`. Les anciens contrôles de périmètre restent associés à leur édition historique.
- Provenance et inventaire : `docs/release/initial_audit_provenance.json`, `docs/release/inventory.json`; nouveaux registres `docs/ml_scientific/editorial_provenance.json` et `docs/release/editorial_link_resolutions.json`. Les résultats des contrôles éditoriaux sont séparés des résultats historiques.
- Nouveaux documents : cette fiche et `docs/DEPLOYMENT_HISTORY.md`; complément scientifique exact `docs/ml_scientific/supplements/test_performance.py`.

## Références scientifiques : 18 liens traités

Le [registre des résolutions](release/editorial_link_resolutions.json) décrit chaque occurrence initiale.

- Neuf liens sont rétablis vers des sources vérifiées : protocole d’évaluation, test de performance, dépendances RBA identiques entre les versions comparées, rapports supervisé/corrigé et instantané du collecteur. Le lien d’un collecteur désigne explicitement un instantané de référence, pas la preuve d’une version historique indisponible.
- Neuf occurrences visent huit CSV D1 à D5c présents seulement dans le worktree expérimental. Les chemins sont désormais du texte annoté « CSV local non livré ». Aucun dataset n’est copié, supprimé ou présenté comme portable dans Git.
- Le [test de performance complémentaire](ml_scientific/supplements/test_performance.py) est extrait à l’identique de `9b61c56:experiments/ml/tests/test_performance.py`. Sa provenance est enregistrée; il n’est pas exécuté.

Les huit Markdown d’archives modifiés ne sont plus qualifiés de copies exactes actuelles. Leur [registre éditorial](ml_scientific/editorial_provenance.json) conserve tailles et SHA-256 avant/après; le manifeste original des 222 preuves reste inchangé. Le commit `fefd429` donne accès aux octets d’origine. Seuls un titre, un libellé et des liens/annotations de disponibilité sont modifiés, sans changement des tableaux numériques, formules ou conclusions. Le retrait d’un lien de pilotage dans l’audit initial est tracé dans sa [provenance](release/initial_audit_provenance.json).

Les noms historiques `HANDOFF_CHATGPT.md` et `CHATGPT_REVIEW.md` sont conservés dans les chemins sources, manifestes et scripts expérimentaux archivés pour respecter leur provenance. Leurs contenus scientifiques restent utiles; le titre conversationnel du premier est remplacé par « Synthèse scientifique pour revue technique ». Aucune attribution humaine de substitution n’est introduite.

## Preuve frontend non retrouvée

`FRONTEND_REVIEW.md` n’a été retrouvé ni dans les chemins de référence des deux worktrees, ni dans l’archive locale de récupération examinée, ni dans les chemins de l’historique Git accessible. Il reste cité comme preuve indisponible, sans lien fictif ni reconstitution. Les [constats UI/UX et captures](UI_UX_FINALIZATION.md) demeurent des preuves distinctes; ils ne remplacent pas ce rapport manquant.

## Vérifications et limites

Le [contrôle éditorial](release/editorial_validation.json) et le [contrôle des liens](release/editorial_link_audit.json) enregistrent les résultats de cette édition. Les comparaisons portent sur les empreintes, les cellules et les fichiers déjà présents; aucun entraînement, contrôle métrique déjà établi ou parcours applicatif n’est rejoué. La vérification des secrets se limite aux motifs à forte spécificité et à la comparaison locale avec les valeurs connues, sans affichage. Elle ne constitue pas une garantie absolue. Aucun lien externe ni contenu de capture n’est envoyé à un service tiers.

Les risques connus restent documentés : déploiement strictement local, avis HIGH et mitigation JVM provisoire, réconciliation IAM/PostgreSQL partielle, seuil fixe 10/10 minutes, limites des jeux synthétiques et des labels RBA, performances à grande échelle non entièrement qualifiées, aucun modèle actif permanent selon la recette de référence et sept décisions en attente. La démonstration personnelle reste à effectuer. Aucune conformité hospitalière ou autorisation de publication n’est ajoutée.

## Résultats de cette édition

- 1 537 liens locaux vérifiés : zéro cible absente et zéro ancre absente. Les liens externes ne sont pas balayés.
- 369 fichiers protégés, dont les 29 notebooks, identiques à la référence initiale. Les 222 entrées scientifiques d’origine sont conservées : huit Markdown comportent seulement les révisions éditoriales tracées. Leurs valeurs numériques de corps restent identiques après exclusion des destinations de liens et annotations de disponibilité.
- Aucune table CSV/JSON scientifique historique modifiée; aucune métrique recalculée.
- Trois PDF réédités : guide utilisateur 15 pages, SRS v2.0 34 pages et SDD v2.0 38 pages. Le PDF scientifique de 51 pages et les deux PDF v1.0 restent inchangés. Les pages représentatives des trois rendus corrigés ont été inspectées; les images du guide sont chargées, sans ressource HTTP ni débordement global. L’en-tête de version du tableau de révisions est conservé sur une ligne dans les sources de rendu.
- Comparaison avec cinq valeurs secrètes locales et motifs de clé privée/JWT : aucune correspondance. Les résultats machine donnent le nombre exact de fichiers examinés.
- 35 fichiers expérimentaux non suivis et références des autres branches préservés. Archive privée vérifiée; `git diff --check` sans erreur.
- La première passe de liens a signalé les fichiers de résultat encore en cours de création. La passe finale, après création des preuves, ne signale plus d’erreur. Une relance Chromium pour l’ajustement de l’en-tête a rencontré la restriction système `Operation not permitted`; le rendu a ensuite été relancé avec l’autorisation d’exécution requise, en maintenant le blocage HTTP. Aucun résultat applicatif n’est annoncé à partir de ces contrôles documentaires.

## Reproduction locale

```bash
python3 tools/release/audit_links.py
python3 tools/release/validate_editorial.py
git diff --check
```

Ces commandes écrivent seulement leurs résultats documentaires; elles ne démarrent ni n’arrêtent la pile. La publication reste soumise à une autorisation distincte.
