# Conception et UML v2.0

[Documentation](../README.md) · [SRS v2](../specifications/SRS_PHS-DIA_v2.0.md) · [SDD v2](../specifications/SDD_PHS-DIA_v2.0.md)

Les sources sont éditables en Markdown, JSON et PlantUML. Les rendus sont générés localement avec Java et PlantUML 1.2026.10 MIT, moteur Smetana embarqué (pas de Graphviz système requis). Aucun diagramme privé n’est envoyé à un service externe. La distribution publique de l’outil a été téléchargée depuis le site officiel; le JAR reste hors dépôt.

Style partagé : [uml/_style.iuml](uml/_style.iuml), fond blanc, bleu Digital Health, turquoise et notes orange. Le même fichier est inclus par les 28 diagrammes. Aucune bibliothèque d’icônes externe, image distante ou inclusion URL.

## Dossier de conception

- [Dictionnaire des données](DATA_DICTIONARY.md) et [JSON](data_dictionary.json).
- [Fiches UC](USE_CASES.md).
- [Registre des décisions/écarts](DECISIONS_ET_ECARTS.md).
- [Rapport de validation](../DESIGN_DOCUMENTATION_VALIDATION.md).

## Générer à nouveau

Depuis la racine du worktree, avec un JAR PlantUML de la version ci-dessus disponible localement :

```bash
java -Xmx512m -Djava.awt.headless=true -jar /tmp/phs-plantuml-1.2026.10.jar -checkonly docs/design/uml/*.puml
java -Xmx512m -Djava.awt.headless=true -jar /tmp/phs-plantuml-1.2026.10.jar -tsvg -o ../rendered docs/design/uml/*.puml
# Environnement documentaire dédié; ne pas installer dans l’image permanente.
python3 -m venv /tmp/phs-docs-venv
/tmp/phs-docs-venv/bin/python -m pip install -r tools/docs/requirements.txt
/tmp/phs-docs-venv/bin/python tools/docs/render.py
node tools/docs/print.mjs
node tools/docs/visual.mjs
```

La première ligne valide la syntaxe; la seconde régénère les fichiers SVG dans le répertoire frère. Le convertisseur Markdown écrit son HTML intermédiaire sous `/tmp/phs-design-html` et Chromium imprime les PDF à côté des sources v2. Il bloque les requêtes HTTP. Le module Playwright et son navigateur local doivent déjà être présents dans l’environnement frontend; sinon suivre le guide développement. Ne pas exécuter les tests ML pour produire ces documents.

Les éditions PDF v1.0 ne sont jamais une sortie de ces scripts. Les pages PDF v2 portent la date/portée documentaire; les états d’implémentation sont ceux des preuves citées, pas une nouvelle recette.

## Catalogue

| Diagramme | Source | Rendu |
| --- | --- | --- |
| Activité — traitement d’un événement nouveau | [activite_detection.puml](uml/activite_detection.puml) | [SVG](rendered/activite_detection.svg) |
| Activité — fitting et approbation encadrés | [activite_entrainement.puml](uml/activite_entrainement.puml) | [SVG](rendered/activite_entrainement.svg) |
| Classes SQLAlchemy métier — sans héritage métier inventé | [classes_domaine.puml](uml/classes_domaine.puml) | [SVG](rendered/classes_domaine.svg) |
| Backend — modules Python internes | [composants_backend.puml](uml/composants_backend.puml) | [SVG](rendered/composants_backend.svg) |
| Frontend — organisation effective | [composants_frontend.puml](uml/composants_frontend.puml) | [SVG](rendered/composants_frontend.svg) |
| Composants — monolithe et IAM externe | [composants_global.puml](uml/composants_global.puml) | [SVG](rendered/composants_global.svg) |
| Intégration IAM, audit, règles et ML | [composants_securite.puml](uml/composants_securite.puml) | [SVG](rendered/composants_securite.svg) |
| Déploiement local permanent — phs-dia-dev-7b2 | [deploiement_permanent.puml](uml/deploiement_permanent.puml) | [SVG](rendered/deploiement_permanent.svg) |
| Modèle physique applicatif — FK et cardinalités | [donnees_er.puml](uml/donnees_er.puml) | [SVG](rendered/donnees_er.svg) |
| États d’une alerte — dérivés de handled_at | [etat_alerte.puml](uml/etat_alerte.puml) | [SVG](rendered/etat_alerte.svg) |
| États stockés d’une version ML | [etat_modele.puml](uml/etat_modele.puml) | [SVG](rendered/etat_modele.svg) |
| OIDC, PKCE et contrôle de session | [seq_01_authentification.puml](uml/seq_01_authentification.puml) | [SVG](rendered/seq_01_authentification.svg) |
| Création et modification d’un compte | [seq_02_utilisateur.puml](uml/seq_02_utilisateur.puml) | [SVG](rendered/seq_02_utilisateur.svg) |
| Désactivation et révocation | [seq_03_desactivation.puml](uml/seq_03_desactivation.puml) | [SVG](rendered/seq_03_desactivation.svg) |
| Création du dossier administratif | [seq_04_patient.puml](uml/seq_04_patient.puml) | [SVG](rendered/seq_04_patient.svg) |
| Affectation / remplacement transactionnel | [seq_05_affectation.puml](uml/seq_05_affectation.puml) | [SVG](rendered/seq_05_affectation.svg) |
| Consultation clinique autorisée et refusée | [seq_06_consultation_clinique.puml](uml/seq_06_consultation_clinique.puml) | [SVG](rendered/seq_06_consultation_clinique.svg) |
| Ajout et modification d’une entrée | [seq_07_entree_medicale.puml](uml/seq_07_entree_medicale.puml) | [SVG](rendered/seq_07_entree_medicale.svg) |
| Collecte et déduplication des événements | [seq_08_collecte.puml](uml/seq_08_collecte.puml) | [SVG](rendered/seq_08_collecte.svg) |
| Détection causale par règles et/ou modèle | [seq_09_detection.puml](uml/seq_09_detection.puml) | [SVG](rendered/seq_09_detection.svg) |
| Création et acquittement d’une alerte | [seq_10_alerte.puml](uml/seq_10_alerte.puml) | [SVG](rendered/seq_10_alerte.svg) |
| Import d’un dataset et fitting d’un candidat | [seq_11_import_entrainement.puml](uml/seq_11_import_entrainement.puml) | [SVG](rendered/seq_11_import_entrainement.svg) |
| Évaluation, décision et activation explicite | [seq_12_activation.puml](uml/seq_12_activation.puml) | [SVG](rendered/seq_12_activation.svg) |
| Cas d’utilisation — ADMIN_HOSP | [uc_admin_hosp.puml](uml/uc_admin_hosp.puml) | [SVG](rendered/uc_admin_hosp.svg) |
| Cas d’utilisation — ADMIN_SYS | [uc_admin_sys.puml](uml/uc_admin_sys.puml) | [SVG](rendered/uc_admin_sys.svg) |
| Cas d’utilisation — ASSISTANT | [uc_assistant.puml](uml/uc_assistant.puml) | [SVG](rendered/uc_assistant.svg) |
| Cas d’utilisation — périmètre PHS-DIA | [uc_global.puml](uml/uc_global.puml) | [SVG](rendered/uc_global.svg) |
| Cas d’utilisation — MEDECIN | [uc_medecin.puml](uml/uc_medecin.puml) | [SVG](rendered/uc_medecin.svg) |
