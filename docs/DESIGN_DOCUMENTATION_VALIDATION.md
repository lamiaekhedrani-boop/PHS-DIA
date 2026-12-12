# Validation documentaire — Lot8B

Branche `feat/application-finalization`, point de départ `5073aec`, réalisation applicative de référence `50ad8e1`. Date : 12 décembre 2026. Cette intervention produit des spécifications et modèles académiques; elle ne modifie ni le logiciel ni sa configuration déployée. Aucune opération Docker, aucun appel à l’application permanente, aucune connexion DB ni entraînement ML.

## Documents produits

| Livrable | Source éditable | Export / contenu |
| --- | --- | --- |
| SRS v2.0 | [Markdown](specifications/SRS_PHS-DIA_v2.0.md), [53 fiches JSON](specifications/v2/requirements.json), [autres exigences JSON](specifications/v2/other_requirements.json) | [PDF](specifications/SRS_PHS-DIA_v2.0.pdf); structure v1, révisions, critères, états et portée de preuve |
| SDD v2.0 | [Markdown](specifications/SDD_PHS-DIA_v2.0.md) | [PDF](specifications/SDD_PHS-DIA_v2.0.pdf); architecture réalisée et annexes UML |
| Conception UML | [Catalogue](design/README.md), [sources](design/uml/), [SVG](design/rendered/) | 28 diagrammes; style local partagé |
| Modèle de données | [Dictionnaire](design/DATA_DICTIONARY.md), [JSON](design/data_dictionary.json) | Neuf tables métier, 69 colonnes; métadonnée Alembic explicitement séparée |
| Cas d’utilisation | [14 fiches](design/USE_CASES.md) | Acteurs, préconditions, flux, alternatives/exceptions, postconditions, règles, EF, endpoints et tests |
| Décisions | [Registre](design/DECISIONS_ET_ECARTS.md) | D-01 à D-13 et P-01 à P-07 |

Les PDF v1.0 restent intacts. Les rapports et résultats ML antérieurs sont conservés. Les statuts SRS ne sont pas de nouvelles déclarations de conformité : 46 EF marquées satisfaites dans le périmètre local recetté, six partielles, une avec écart SDD accepté. Les ENF non vérifiées ou partielles, EI-14 non satisfaite et toutes les formulations initiales demeurent visibles. Les résultats scientifiques détaillés appartiennent au Lot8C.

## Diagrammes produits

- Cinq cas d’utilisation : global et les quatre rôles. Keycloak est un partenaire externe; l’estimateur et le planificateur ne sont pas des acteurs externes.
- Une vue de classes ORM réelles et un ERD physique; pas d’héritage ou FK fictifs.
- Douze séquences demandées : authentification/MFA; création/modification utilisateur; désactivation; dossier administratif; affectation; consultation clinique; entrée médicale; collecte/déduplication; détection; alerte/acquittement; import/fitting; évaluation/décision/activation.
- Quatre composants : global, modules backend, frontend, chaîne IAM/audit/détection/ML. Les modules Python restent dans un monolithe.
- Un déploiement permanent phs-dia-dev-7b2, proxy loopback, réseaux et volume externe. Aucun réseau de recette présenté comme permanent.
- Deux activités : détection et entraînement/approbation; deux états : alerte et modèle. Les noms et transitions correspondent au code, sans état d’attaque confirmée ou modèle approuvé inventé.

## Méthode et contrôle des outils

Les SRS/SDD v1 ont été lus via extraction texte locale et les huit figures SDD relues sur leurs pages PDF originales. Les nouveaux schémas ont été confrontés aux modèles SQLAlchemy, neuf migrations, routes/services/repositories, scripts frontend, Compose et overlay. L’API est décrite dans les guides Lot8A; les liens établissent le niveau de preuve des tests existants.

Java était disponible; PlantUML, Graphviz, Pandoc/LaTeX et convertisseurs Python PDF n’étaient pas présents. Le JAR officiel PlantUML MIT 1.2026.10 (environ 17,4 Mio) a été téléchargé sous `/tmp`, sans installation globale. SHA-256 : `30a66b81a16127fd3ec560992f31964fe9ae3f1233c614ef4558a4558a21489e`. Smetana embarqué permet le rendu sans Graphviz système. [Distribution officielle](https://github.com/plantuml/plantuml/releases/download/v1.2026.10/plantuml-mit-1.2026.10.jar).

Markdown 3.11.4 est isolé dans `/tmp/phs-docs-venv`, dépendance documentaire épinglée dans [requirements.txt](../tools/docs/requirements.txt). Chromium/Playwright existant imprime les PDF; le script bloque les requêtes HTTP et utilise seulement des fichiers locaux. Aucun schéma privé n’est transmis au service PlantUML ou autre site externe. Les HTML/PNG de travail et journaux restent dans `/tmp`.

Première passe : des retours de ligne dans les labels générés ont produit des erreurs PlantUML. Ils ont été corrigés en séquences échappées; la passe finale de syntaxe et de rendu remplace ces résultats. La revue PDF a aussi conduit à donner une page aux figures et à rendre le déploiement vertical, pour éviter une annexe trop large et les titres orphelins. Ces corrections concernent seulement la documentation.

## Vérifications de fond

- Titres/identifiants/priorités et énoncés des 53 EF conservés; 16 EI, 18 ENF et cinq EA maintenues, sans effacement d’une obligation incomplète.
- Modèle de données rapproché des modèles et migrations : XOR d’affectation, index partiels actifs, FK réellement présentes, absence de FK sur sujet IAM/version de score/acteur-cible d’audit, état d’alerte dérivé de handled_at.
- États ML exactement Entraîné, Actif, Archivé, Rejeté; activation seulement depuis Entraîné avec référence inchangée et artefact reconstructible.
- Routes réelles et 401/403/404/409/422/503 selon branches; pas de endpoints historiques proposés présentés comme existants.
- Seuil fixe, quatre features, score orienté `-decision_function`, absence d’actif et champs manquants correctement représentés.

## Décisions nécessitant validation

L’acceptation documentaire des deux versions v2.0 reste en attente. P-01 clarification de la garantie d’intégrité; P-02 expiration/renouvellement; P-03 statut importé dérivé ou champ futur; P-04 réconciliation durable; P-05 qualification des performances; P-06 administration IAM/TLS/HIGH; P-07 éventuelle étude du seuil relatif. Aucune proposition ne modifie le code. La décision utilisateur déjà prise maintient 10 tentatives/10 minutes.

## Limites restantes

Les mesures applicatives/scientifiques et avis de vulnérabilité ne sont pas relancés. Les preuves précédentes restent bornées à leurs jeux et environnements. Pas d’efficacité clinique ou de certification RGPD/HDS revendiquée. L’édition actuelle ne remplace pas une revue indépendante de conception ou de menace. Les PDF sont textuels et les SVG vectoriels, sans prétention de conformité PDF/UA/WCAG. La vérification d’intersections de boîtes de texte ne suffit pas à prouver toute la sémantique UML; elle complète la revue visuelle. Les liens externes ne font pas l’objet d’un balayage de disponibilité.

## Reproduction

Depuis la racine :

```bash
python3 tools/docs/validate.py
java -Xmx512m -Djava.awt.headless=true -jar /tmp/phs-plantuml-1.2026.10.jar -checkonly docs/design/uml/*.puml
java -Xmx512m -Djava.awt.headless=true -jar /tmp/phs-plantuml-1.2026.10.jar -tsvg -o ../rendered docs/design/uml/*.puml
/tmp/phs-docs-venv/bin/python tools/docs/render.py
node tools/docs/print.mjs
node tools/docs/visual.mjs
git diff --check
```

Voir le catalogue pour préparer l’environnement documentaire sans réinstaller les outils applicatifs. Les commandes ne ciblent pas la pile permanente. Les résultats finaux des vérifications sont consignés à la fin de ce rapport.

## Résultats finaux des contrôles

- SRS : 53 EF uniques avec titres et énoncés conservés dans Markdown/JSON; les 53 IDs sont aussi présents dans le texte du PDF. 16 EI, 18 ENF et cinq EA sont conservées. Les PDF v1.0 sont identiques à leurs blobs Git (SHA-256 comparés).
- Liens : 486 références locales et deux ancres contrôlées sans cible manquante au contrôle final; aucun balayage de liens externes.
- API : 30 méthodes/routes citées par les nouvelles fiches et schémas correspondent exactement au code; le guide Lot8A couvre les 32 routes métier. Aucun endpoint proposé ancien n’est présenté comme implémenté.
- Données : neuf tables et 69 colonnes concordent avec les déclarations AST. Le contrôle indépendant a détecté l’omission initiale de birth_date (annotation sans mapped_column), corrigée avant livraison. Contraintes et migrations rapprochées des sources.
- PlantUML : -checkonly et rendu local terminés sans erreur sur 28 sources. SVG analysables, aucune inclusion distante; les premiers essais de syntaxe erronés ne sont pas comptés comme réussis.
- Visuel : 28 rendus examinés, aucune intersection de boîtes de texte de plus de 2 pixels détectée dans Chromium. Planches de contact et lecture détaillée du modèle, déploiement et séquences; revue de pages PDF représentatives. Les croisements de liens sémantiques ne sont pas assimilés à un chevauchement de texte.
- PDF : SRS 34 pages A4 et SDD 38 pages A4, texte sélectionnable et SVG incorporés localement; images chargées vérifiées. Aucune conformité PDF/UA revendiquée.
- Confidentialité : comparaison aux cinq valeurs secrètes locales sans affichage, zéro occurrence dans les nouvelles sources/SVG et les textes PDF; zéro motif de clé privée ou JWT complet.
- Git : diff --check propre; seuls Markdown/JSON/PlantUML/SVG/PDF et outils documentaires sont prévus au commit. Aucun code fonctionnel, dataset, artefact ML ou fichier de secrets n’est modifié.

Les outils de reproduction sont dans tools/docs. Le rapport atteste la qualité documentaire observée, pas une nouvelle recette ou certification de l’application.
