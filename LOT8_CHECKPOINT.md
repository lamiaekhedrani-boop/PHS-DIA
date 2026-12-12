# Lot8 — Checkpoint documentaire

Reprise depuis `50ad8e1`, branche `feat/application-finalization`, worktree `/home/monol/Projets/PHS-DIA-app`. Lot7 validé par l’utilisatrice; révision permanente `phs-dia-dev-7b2`, http://localhost:8080. Aucune modification de pile, fonctionnalité ou algorithme pendant le Lot8A.

## Documents terminés au Lot8A

- [README](README.md) : présentation, rôles, stack, architecture, organisation, démarrage existant, configuration, tests et limites.
- [Index](docs/README.md) et [inventaire critique](docs/DOCUMENTATION_INVENTORY.md).
- [Installation/déploiement](docs/guides/INSTALLATION_DEPLOIEMENT.md).
- [Architecture](docs/guides/ARCHITECTURE.md).
- [API/permissions](docs/guides/API_PERMISSIONS.md).
- [Sécurité](docs/guides/SECURITE.md).
- [Sauvegarde/restauration/maintenance](docs/guides/MAINTENANCE.md).
- [Développement/tests](docs/guides/DEVELOPPEMENT_TESTS.md).
- Avertissement sur le guide ML historique; suivi et traçabilité signalent la nouvelle entrée documentaire sans nouvelle validation fonctionnelle.

Les guides décrivent la version livrée : Keycloak 26.8.2 via overlay, migration 0009_security_views, quatre features applicatives, aucun modèle actif. Les commandes ont été confrontées au code, Dockerfiles et configurations, sans les exécuter sur le permanent. Aucun secret n’est reproduit.

## Documents et livraison restant à produire

- [ ] Guide utilisateur par rôle : connexion/MFA, navigation, dossiers, affectations, clinique, audit/alertes, compte et erreurs.
- [x] Dossier UML actualisé et sources éditables au Lot8B; approbation documentaire en attente.
- [ ] Documentation scientifique ML consolidée : études négatives, générateurs, contrats, jeux indépendants, résultats et limites, en conservant les branches et artefacts.
- [ ] Démonstration de livraison, durée/parcours, comptes synthétiques disponibles et procédure de présentation sans secrets.
- [ ] Examiner la conservation portable de l’audit Lot0 présent dans le worktree voisin et rechercher l’original `FRONTEND_REVIEW.md` absent des emplacements examinés. Ne pas fabriquer cette preuve.
- [ ] Recette entièrement neuve 26.8.2 et outillage de reprise durable hors `/tmp`, si demandés; non exécutés au Lot8A.

## Diagrammes à actualiser

Figures SDD 1–8 à inspecter visuellement : composants; déploiement Docker; cas d’utilisation; classes et associations; séquence de consultation clinique; OIDC/appel API; cycle ML; collecte/détection/alertes. Intégrer l’overlay permanent, les réseaux de confiance, scope/audience Admin REST, contrôle de session et ABAC, migration 0009, absence actuelle de modèle actif et activation explicite. Ne pas dessiner la règle relative comme activée.

## Captures à préparer dans les prochains lots

Quatre dashboards et parcours principaux en clair/sombre; login, configuration et saisie MFA avec champs confidentiels masqués; dossier administratif/affectations; historique clinique synthétique; audit/alerte; écran ML sans actif; états erreur/vide et responsive utiles. Les 30 captures existantes sont historiques et conservées. Aucune nouvelle capture demandant connexion n’a été prise au Lot8A.

## Écarts et risques à garder visibles

HIGH résiduels; mitigation JVM temporaire; réconciliation IAM/DB partielle; seuil fixe ≥10/10min au lieu du relatif SDD; services en références applicatives; collecte et features plus limitées que certaines propositions SDD; absence de modèle permanent; limites scientifiques synthétiques; ENF-01/02 et couverture batch ML non entièrement qualifiées; rétention/archivage non automatisés; master sans administrateur permanent; HTTP loopback seulement. Les guides ne déclarent aucune certification ou aptitude hospitalière réelle.

## Validation documentaire et reprise

Contrôler les liens relatifs et ancres, les endpoints contre les décorateurs FastAPI, les versions contre les fichiers, les exemples shell par analyse syntaxique et les documents contre les secrets locaux sans afficher ces derniers. Les résultats finaux sont ajoutés ci-dessous après exécution des contrôles.

Les recettes applicatives, entraînements, scans, builds et opérations Docker sont exclus de cette phase documentaire. La rédaction a été interrompue par un redémarrage du serveur après enregistrement du README et des six guides; la reprise a vérifié Git et les fichiers avant de terminer, sans perdre de données.

## Livraison Git

- [x] Diffs documentaires relus; seuls les Markdown du Lot8A sont retenus.
- [x] Livrables validés et préparés pour le commit local `docs: organiser la documentation technique du lot 8A` sur la branche applicative; aucun push/merge. La référence de livraison est consultable dans Git.
- [x] Lot8A validé par l’utilisatrice au commit 5073aec; aucune suppression de branche, donnée, preuve ou volume.

## Résultats des contrôles Lot8A

- 239 liens locaux et deux ancres Markdown vérifiés : zéro cible manquante. Liens externes non balayés; aucune disponibilité distante nouvelle revendiquée.
- 32 couples méthode/route du guide API correspondent exactement aux décorateurs des routeurs backend. Health et OpenAPI publics sont décrits séparément.
- Neuf blocs shell analysés par `bash -n`, sans exécution des opérations. Les commandes ont également été confrontées aux Dockerfiles, scripts npm, options Compose et sources.
- Versions : overlay permanent 26.8.2 et migration 0009_security_views confirmés dans les fichiers. Aucun état des conteneurs n’a été requalifié dans cette phase.
- Comparaison locale avec les cinq valeurs secrètes du `.env` permanent, sans affichage : zéro correspondance dans les nouveaux documents. Zéro motif de clé privée ou JWT complet.
- 13 documents Markdown préexistants directement dans docs/ : contenus distincts. Les rapports, notebooks, captures, PDF et branches ML sont conservés.
- `git diff --check` réussi. Contrôles applicatifs, installations, builds, scans, récupérations IAM et entraînements non exécutés car aucune modification fonctionnelle ne les justifie.
- Sondes de validation documentaires temporaires : `/tmp/lot8-validate.py` et `/tmp/lot8-links.py`. Elles ne constituent pas de nouveaux outils applicatifs. Résultats décrits ici pour ne pas dépendre de leur conservation.

## Lot8B — livrables et suite

Reprise `5073aec`, branche vérifiée et arbre initialement propre. SRS et SDD v1.0 lus en extraction complète; huit figures SDD inspectées visuellement sur leurs pages PDF. Les PDF v1.0 sont conservés sans changement. Éditions v2.0 Markdown/JSON et PDF produites, avec 53 EF inchangées en identité/énoncé, EI/ENF/EA conservées et statut/preuves locaux distincts des propositions.

28 diagrammes PlantUML et SVG : cinq cas d’utilisation, classes et ERD, douze séquences, quatre composants, un déploiement, deux activités et deux états. 14 fiches UC; neuf tables/69 colonnes, migrations 0001–0009 et registre D-01..D-13/P-01..P-07. Outils documentaires locaux sous tools/docs; aucune pile, base ou modèle applicatif utilisé.

- [ ] Validation de l’édition académique v2.0 et arbitrage des propositions; aucun changement du produit autorisé par les documents.
- [ ] Lot8C : documentation scientifique ML; études et résultats expérimentaux inchangés.
- [ ] Guide utilisateur, démonstration et captures finales dans les phases suivantes.

Voir docs/DESIGN_DOCUMENTATION_VALIDATION.md pour les contrôles, outils et limites du Lot8B.

### Contrôles et livraison Lot8B

28 diagrammes : syntaxe/rendu local réussis; contrôles de texte SVG sans chevauchement détecté >2px. SRS PDF 34 pages, SDD PDF 38 pages. Liens locaux/ancres, 30 routes citées, neuf tables/69 colonnes, 53 EF et invariance des PDF v1 contrôlés. Aucune occurrence des cinq valeurs secrètes comparées, aucun JWT/clé privée. Les erreurs initiales de labels PlantUML et l’omission d’annotation SQLAlchemy ont été corrigées et les contrôles rejoués. Aucune recette ou opération sur le permanent. Livrables documentaires prêts pour commit local, sans push/merge; validation utilisatrice avant Lot8C.

## Lot8C — documentation scientifique ML consolidée

Reprise après validation de la production documentaire Lot8B au commit `fd70300`, branche `feat/application-finalization`. Les sept propositions de conception restent en attente; aucune modification du produit n’en découle.

- [x] Sept branches consultées sans changement de branche; six études S1–S6 et baseline applicative distinguées.
- [x] Sources/résultats S5/S6 identifiés comme non committés dans le worktree expérimental, dont les branches pointent encore sur `1efe6a4`; instantanés légers avec provenance et SHA. Les 35 fichiers non suivis sont préservés à l’identique.
- [x] [Dossier scientifique](docs/ml_scientific/README.md), source principale/PDF, synthèse stage/soutenance, fiches datasets, dictionnaire des features, guide ML applicatif, paramètres, CV, tableaux et graphiques produits.
- [x] Contrôles : 222 instantanés; 1 532 enregistrements de matrices/métriques sans divergence; 304 cellules d’agrégats CV concordantes; 41 panels documentés. AP/AUC restent des valeurs enregistrées lorsqu’aucun score n’est disponible.
- [x] Liens et secrets contrôlés; rendu PDF local, aucune requête HTTP du navigateur. Voir [rapport de validation](docs/ML_DOCUMENTATION_VALIDATION.md) et résultats machine.
- [x] Aucun entraînement, notebook, téléchargement de dataset, transfert de modèle, modification applicative, opération Docker ou modification de la pile permanente. Aucun push/merge.
- [ ] Validation documentaire utilisatrice du Lot8C avant Lot8D.

### Preuves manquantes et reprise

RBA brut/intermédiaires/modèles supprimés historiquement : les résultats et empreintes sont conservés, pas recréés. Les datasets/modèles synthétiques ignorés disponibles restent dans le worktree voisin. Les liens des archives ne sont pas réécrits silencieusement et peuvent viser des fichiers absents. Les sorties de 26 notebooks sont inventoriées, sans nouvelle exécution. Les [commandes documentaires](docs/ml_scientific/README.md) reproduisent seulement tableaux, figures et PDF depuis les preuves sauvegardées.

Le guide utilisateur, la démonstration, les captures finales et les décisions de livraison Git restent à traiter après validation; aucune validation nouvelle des exigences applicatives n’est revendiquée par ce lot.

### Finalisation du Lot8C sous contrainte de crédits

Les contrôles numériques déjà réussis ne sont pas relancés. Inspection visuelle du PDF effectuée; correction de deux formules Markdown de cardinalité puis régénération du PDF. Six empreintes de sources figées S4 concordantes. Livrables cohérents préparés pour un commit local documentaire; limites conservées dans ML_DOCUMENTATION_VALIDATION.md. Aucun Lot8D commencé. La prochaine étape est la validation utilisatrice; aucun entraînement ni opération sur la pile n’est nécessaire pour reprendre la documentation.
