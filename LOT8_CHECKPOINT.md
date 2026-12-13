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
- [x] Lot8C validé explicitement par l’utilisatrice au commit `334f0d7`; Lot8D autorisé.

### Preuves manquantes et reprise

RBA brut/intermédiaires/modèles supprimés historiquement : les résultats et empreintes sont conservés, pas recréés. Les datasets/modèles synthétiques ignorés disponibles restent dans le worktree voisin. Les liens des archives ne sont pas réécrits silencieusement et peuvent viser des fichiers absents. Les sorties de 26 notebooks sont inventoriées, sans nouvelle exécution. Les [commandes documentaires](docs/ml_scientific/README.md) reproduisent seulement tableaux, figures et PDF depuis les preuves sauvegardées.

Le guide utilisateur, la démonstration, les captures finales et les décisions de livraison Git restent à traiter après validation; aucune validation nouvelle des exigences applicatives n’est revendiquée par ce lot.

### Finalisation du Lot8C sous contrainte de crédits

Les contrôles numériques déjà réussis ne sont pas relancés. Inspection visuelle du PDF effectuée; correction de deux formules Markdown de cardinalité puis régénération du PDF. Six empreintes de sources figées S4 concordantes. Livrables cohérents préparés pour un commit local documentaire; limites conservées dans ML_DOCUMENTATION_VALIDATION.md. Aucun Lot8D commencé. La prochaine étape est la validation utilisatrice; aucun entraînement ni opération sur la pile n’est nécessaire pour reprendre la documentation.

## Lot8D — guide utilisateur et démonstration

Reprise sur `feat/application-finalization`, commit `334f0d7`, worktree initial propre. AGENTS, checkpoint, spécifications v1 et sources des parcours connectés relus. Les anciennes cases non cochées ci-dessus décrivent leur date de rédaction; cette section constitue le dernier état documentaire.

- [x] [Guide utilisateur](docs/GUIDE_UTILISATEUR.md) et [PDF](docs/GUIDE_UTILISATEUR.pdf) : fonctions communes et quatre rôles, restrictions/erreurs, captures existantes du design validé.
- [x] [Scénario principal et secours](docs/GUIDE_DEMONSTRATION.md) : parcours académique, données fictives et preuve de refus; scénario préparé mais non exécuté dans ce lot.
- [x] [Guide ML manuel](docs/GUIDE_ACTIVATION_ML.md) : chemin exact du fichier synthétique compatible, import, fitting, évaluation, décision et limites de vérification des scores.
- [x] [CSV prêt](docs/demonstration/fixtures/DEMO-S1-auth10m.csv) et provenance : projection de cinq colonnes du train S1 existant,3 240 lignes/34 907 octets, sans génération ni changement des valeurs. Source expérimentale conservée.
- [x] [Sept arbitrages](docs/DECISIONS_A_VALIDER.md) extraits de P-01..P-07; recommandations distinctes des décisions, toutes encore en attente.
- [x] [Rapport documentaire](docs/USER_DOCUMENTATION_VALIDATION.md), supports, outils de rendu/validation et index actualisés.
- [x] Lot8D validé explicitement par l’utilisatrice au commit `7f507de`; Lot8E autorisé.

### Contraintes et reprise

Aucune fonctionnalité modifiée. Aucun appel à la pile, connexion, entraînement/inférence/activation, téléchargement de dataset, démarrage/arrêt Docker, modification de compte/volume ou nouveau scénario de recette exécuté. L’application permanente n’est pas requalifiée par cette documentation. Les états/versions des captures Lot6B isolées sont historiques, en particulier le modèle de test v3. La pile permanente de référence reste sans actif selon le Lot7.

Le PDF est rendu localement avec HTTP bloqué. L’environnement Markdown temporaire précédent avait disparu; un environnement documentaire léger a été reconstitué sous `/tmp/phs-user-docs-venv` à partir du paquet en cache, sans installation globale. Reproduction et résultats dans les [supports](docs/demonstration/README.md). Aucun push/merge; seuls les documents, outils et supports légers sont retenus pour le commit local.

### Éléments restant manuels ou ouverts

La présentatrice doit constater les comptes disponibles, dérouler la démonstration et, si elle le décide, réaliser elle-même l’entraînement et l’activation décrits. Ne pas préremplir ces résultats comme réussis. Aucune capture sûre de QR/TOTP ou changement de mot de passe n’est fabriquée. Les sept propositions, limites ML, sécurité/performance résiduelles et besoins de livraison Git restent distincts de l’acceptation des guides. Ne pas commencer le Lot8E sans autorisation.

### Contrôles et livraison Lot8D

Contrôle documentaire final : 159 liens locaux sans cible absente, sept propositions exactes et en attente, 28 libellés d’interface vérifiés, 14 captures existantes inchangées. CSV de démonstration conforme et identique aux cinq colonnes de sa source S1; aucun entraînement lancé. PDF utilisateur de 15 pages, quatre figures chargées, aucun appel HTTP, texte sélectionnable et pages représentatives relues. Cinq valeurs secrètes comparées sans occurrence; aucune clé privée/JWT complet. Syntaxe des outils et bloc de reproduction contrôlés. Les deux différences de guillemets et le lien de résultat initialement absent ont été corrigés avant livraison.

Les livrables sont enregistrés dans un commit local documentaire après contrôle de l’index, sans push/merge. La référence exacte est consultable dans Git. Le prochain travail attend l’autorisation explicite du Lot8E; la démonstration/activation restent personnelles et futures.

## Lot8E — préparation finale de livraison

Départ `7f507de`, branche `feat/application-finalization`, arbre initial propre. Les sections/cases antérieures conservent l’état à leur date de rédaction; cette section est le dernier bilan documentaire. Le code applicatif frontend/backend/infra/Compose est inchangé depuis la recette permanente `50ad8e1`.

### Terminé

- [x] [FINAL_PROJECT_REPORT](docs/FINAL_PROJECT_REPORT.md), [RELEASE_CHECKLIST](docs/RELEASE_CHECKLIST.md), [RELEASE_NOTES](docs/RELEASE_NOTES.md), [PULL_REQUEST_FINAL](docs/PULL_REQUEST_FINAL.md).
- [x] [Inventaire](docs/release/INVENTORY.md) de 26 groupes de livrables et [conformité](docs/release/CONFORMITY.md) : 53 EF (46 satisfaites dans leur périmètre local, six partielles, un écart accepté), 18 ENF, 16 EI, cinq EA; pas de conformité totale.
- [x] Audit local des 1 328 objets Git accessibles au point7f507de : 807 blobs/16 247 754 octets, six PDF et 40 messages de commit. Zéro secret confirmé; dix littéraux triés comme politiques/protocole/références de variables. Aucun blob≥1 Mio, backup sensible, modèle binaire ou temporaire suivi détecté. Méthode et limites documentées.
- [x] GitHub consulté en lecture seule : dépôt privé, main distant observé égal au main local 8bbfdba, PR nº4 frontend encore ouverte, nº1–3 fusionnées. Aucun fetch, push, merge, rebase ou changement distant.
- [x] Ancêtre main confirmé; 28 commits applicatifs avant le commit de ce lot, sans merge; aucun commit scientifique 5f9e1b7/9b61c56/29c627c/1efe6a4 dans l’ascendance applicative.
- [x] `.gitignore` renforcé pour backups/dumps/archives/modèles/données expérimentales et sorties temporaires sans modifier les fichiers existants.
- [x] [Audit initial](docs/APPLICATION_STATUS.md) retrouvé et copié à l’identique, original non suivi préservé; FRONTEND_REVIEW.md reste manquant et n’est pas reconstitué.
- [x] README et index actualisés. Liens actuels et références contrôlés;18 liens absents d’archives scientifiques sont signalés et conservés à l’identique.
- [x] Preuves expérimentales et 35 fichiers non suivis protégés par comparaison au relevé initial du Lot8E; six références scientifiques préservées.

### En attente d’intervention

- [ ] Validation de cette livraison locale et autorisation explicite avant publication GitHub.
- [ ] Choix du traitement de la PR nº4 et revue de la future PR finale; aucune fermeture/fusion automatique.
- [ ] Arbitrages individuels P-01..P-07; aucune proposition approuvée dans ce lot.
- [ ] Démonstration personnelle et éventuel cycle ML manuel. CSV exact : `/home/monol/Projets/PHS-DIA-app/docs/demonstration/fixtures/DEMO-S1-auth10m.csv`.
- [ ] Avant toute extension : IAM durable/TLS/HIGH, cohérence IAM/PostgreSQL, qualification ENF et licence/modalité de diffusion à décider.

L’absence de modèle ML actif, les sept propositions ouvertes, performances à 100 000 événements non entièrement qualifiées, vulnérabilités/JVM provisoire et déploiement local restent explicites. Aucun test applicatif, nouvelle expérimentation, entraînement ou opération Docker/permanente n’a été exécuté. Les commandes futures Git sont seulement documentées et suspendues à l’autorisation. Les preuves machine et outils d’audit sont dans docs/release et tools/release; commit local après contrôle des fichiers, de l’index et de la confidentialité.

### Résultat final des contrôles Lot8E

1 553 liens locaux examinés, aucun lien/ancres actuels manquants;18 cibles absentes uniquement dans les archives scientifiques intouchées. Les26 groupes de livrables et les statuts53 EF/18 ENF/16 EI/5 EA sont cohérents, neuf migrations jusqu’à0009_security_views. Vingt-deux sondes.gitignore conformes. Vingt-cinq fichiers texte contrôlés sans occurrence des cinq valeurs secrètes comparées, aucune clé privée/JWT. Six blocs de commandes analysés sans exécution de publication. Préservation différentielle des35 fichiers non suivis et six références expérimentales réussie. Aucune nouvelle recette applicative. Diff/index/whitespace relus avant commit; la référence finale figure dans Git et le bilan de conversation. Autorisation GitHub toujours attendue.
