# Validation documentaire — Lot8D

**Date : 13 décembre 2026 · branche `feat/application-finalization` · départ `334f0d7`**

Le Lot8C a été accepté par l’utilisatrice. Le Lot8D produit les guides et prépare la démonstration sans modifier les fonctionnalités ni se connecter à la pile permanente. Aucune opération Docker, authentification, modification de compte/dossier, collecte, migration, entraînement, activation ou inférence ML n’est exécutée dans cette phase.

## 1. Livrables produits

| Livrable | Portée |
| --- | --- |
| [GUIDE_UTILISATEUR.md](GUIDE_UTILISATEUR.md) et [PDF](GUIDE_UTILISATEUR.pdf) | Connexion, TOTP, changement de mot de passe imposé, compte/thèmes/navigation, quatre rôles, restrictions, erreurs, captures identifiées |
| [GUIDE_DEMONSTRATION.md](GUIDE_DEMONSTRATION.md) | Scénario académique principal de 20 à 25 minutes, comptes/objets fictifs, refus après retrait, audit, alerte existante, cycle ML présenté sans l’exécuter; secours par composant |
| [GUIDE_ACTIVATION_ML.md](GUIDE_ACTIVATION_ML.md) | Opération manuelle de sélection/import/fitting/évaluation/décision/activation et contrôle des scores; aucune métrique nouvelle inventée |
| [DECISIONS_A_VALIDER.md](DECISIONS_A_VALIDER.md) | Sept propositions P-01..P-07 d’origine, situation actuelle, exigences, justification, conséquences et recommandations; toutes restent en attente |
| [Supports et reproduction](demonstration/README.md) | CSV léger prêt à sélectionner, provenance, empreintes des captures et contrôles de livraison |

Le guide utilisateur et la démonstration sont documentaires : le scénario n’a pas été joué dans le Lot8D. La fiche de constat de séance reste à remplir avec les résultats réellement observés par l’utilisatrice.

## 2. Sources et vérifications de fond

AGENTS.md et LOT8_CHECKPOINT.md ont été relus; les SRS/SDD v1.0 ont été consultés par extraction locale, en complément des guides et rapports déjà validés. Les figures historiques ne sont pas réinterprétées comme de nouvelles captures. Les références de conception Lot8B et les exigences restent intactes.

La rédaction a suivi le routage réel `ConnectedWorkspace`, les composants connectés de sécurité, les pages métier, les services API et les contrôles backend. Les pages historiques/mock `AuditPage`, `AlertsPage` ou `DemoWorkspace` ne servent pas à décrire le parcours permanent. Les points suivants sont explicités pour éviter des opérations inexistantes ou trompeuses :

- Le rôle ne se choisit pas avant connexion; Mon compte affiche identité, rôle et état en lecture seule.
- Aucun bouton de changement libre de mot de passe ou de réinitialisation TOTP n’est présent dans Mon compte. Le changement initial d’un mot de passe temporaire est natif Keycloak.
- L’assistant gère ses propres créations; le médecin doit cumuler affectation active et propriété pour modifier une entrée. Les autres rôles n’ouvrent pas les contenus médicaux.
- Les recherches/paginations des journaux connectés sont côté serveur; les recherches de certaines autres listes sont locales. Les bornes de sécurité sont UTC, début inclus/fin exclue, tandis que l’affichage utilise le fuseau du navigateur.
- Le bouton d’actualisation de collecte relit un état; il ne lance pas le collecteur. Le nombre d’utilisateurs connectés du dashboard correspond à des sujets LOGIN distincts sur la période, pas à un inventaire des sessions SSO actives.
- Le détail d’alerte est lu indépendamment de la page courante. Un score négatif peut accompagner une alerte de règle; l’acquittement n’est pas un label de vérité terrain.
- Approuver puis confirmer active le candidat; il n’existe pas de deuxième bouton d’activation ou de bouton de réactivation d’un Archivé/Rejeté.
- Les scores individuels ne sont pas une colonne de la liste Keycloak; un détail numérique n’est visible dans l’interface que dans les alertes qui en disposent. Aucune connexion normale n’est forcée à générer une alerte.

### Sources applicatives consultées

[Connexion/session](../frontend/src/auth/session.ts), [routage connecté](../frontend/src/app/ConnectedWorkspace.tsx), [navigation/profil](../frontend/src/components/layout/WorkspaceShell.tsx), [compte/préférences](../frontend/src/pages/profile/ProfilePages.tsx), [comptes](../frontend/src/pages/users/UsersPage.tsx), [patients](../frontend/src/pages/patients/PatientsPage.tsx), [affectations](../frontend/src/pages/assignments/AssignmentsPage.tsx), [dossier médical](../frontend/src/pages/records/MedicalRecordPage.tsx), [audit/alertes/dashboard connectés](../frontend/src/pages/security/ConnectedSecurity.tsx), [écran ML](../frontend/src/pages/ml/ModelsPage.tsx), [comparaison](../frontend/src/pages/ml/ModelComparison.tsx), [pipeline](../backend/app/modules/ml/pipeline.py), [service ML](../backend/app/modules/ml/service.py), [détection](../backend/app/modules/detection/service.py), [politique IAM versionnée](../infra/keycloak/phs-dia-realm.json).

## 3. Dataset recommandé : préparation sans génération

Aucun CSV déjà présent dans les emplacements examinés n’avait exactement l’en-tête applicatif attendu. Plutôt que générer un nouvel exemple, une **projection documentaire** de cinq colonnes du train S1 existant a été préparée :

`/home/monol/Projets/PHS-DIA-app/docs/demonstration/fixtures/DEMO-S1-auth10m.csv`

Elle conserve les 3 240 lignes, leur ordre et leurs valeurs/labels; 2 825 annotations normales et 415 anormales; 34 907 octets. L’empreinte de la source `experiments/ml/data/train.csv` correspond au manifeste S1 archivé (`7539b2a9ad015f829f780fb80551605450babb31f303338de88e7d8bf5bdefee`). Celle de la projection est `c73dbd7d318b259aefe45d71371baafc7fde3adf8fd076f57322886a6ac625f7`.

Les bornes CSV, le nombre minimum de classes/vecteurs, l’identité de la projection et les empreintes sont vérifiés sans importer un estimateur ML. Le jeu de test ou benchmark scientifique n’est pas réutilisé pour ce fichier de fitting. Les limitations S1, l’annotation simulée et la différence avec le split applicatif sont expliquées; **aucun score du futur modèle n’est prédit ou garanti**. Le bouton « Télécharger un exemple synthétique » n’a pas été appelé et la source expérimentale n’est pas modifiée.

## 4. Captures et PDF

Les 14 captures Lot6B sont référencées dans un [manifeste](demonstration/captures_manifest.json) avec SHA-256 et commit d’origine. Les captures de connexion, quatre rôles, modèles en clair/sombre et chronologie ont été inspectées localement; aucune valeur de mot de passe/QR TOTP/jeton n’est incluse. Les quatre images incorporées au PDF sont des originaux de connexion/dashboard. Les liens donnent accès aux autres vues en pleine définition.

Le thème et les composants correspondent au design validé; les noms fictifs, dates, compteurs et modèle isolé v3 restent des exemples **historiques**, pas l’état permanent. Aucune capture permanente récente, d’enrôlement TOTP ou de changement de mot de passe sûr n’est disponible dans cette sélection. Ces opérations sont donc décrites en texte, sans image fabriquée. Les captures du Lot3 proposées en secours sont identifiées comme plus anciennes.

PDF utilisateur : 15 pages A4 au rendu contrôlé, texte sélectionnable, zéro caractère de remplacement dans l’extraction; quatre images chargées, quatre légendes, aucun débordement global HTML et aucune requête HTTP. Les pages de connexion, permissions, ML et assistant ont été examinées visuellement. Le texte reste la référence des étapes; les images peuvent être ouvertes dans leur définition originale. Aucune conformité PDF/UA ou certification d’accessibilité n’est revendiquée.

## 5. Résultats de validation documentaire

Les résultats machine finaux sont dans [validation_checks.json](demonstration/validation_checks.json) et [pdf_checks.json](demonstration/pdf_checks.json). Ils couvrent liens locaux, propositions d’origine, CSV/provenance, libellés d’interface, préservation des captures, syntaxe des outils/commandes et confidentialité. Le premier passage a signalé le lien vers le résultat de validation encore à créer et deux différences de guillemets dans les citations P-01/P-03. Le fichier de résultat est désormais présent et les sept formulations originales sont reproduites exactement avant le contrôle final. Aucun test applicatif n’est déclaré réussi par la seule lecture du code.

La comparaison de secrets utilise les cinq valeurs sensibles du fichier permanent local en lecture seule, sans les afficher, et une recherche de JWT complets/clés privées dans les nouveaux documents et le texte PDF. Le CSV ne comporte que des valeurs numériques synthétiques; aucune donnée clinique réelle n’est copiée. Les captures sont inspectées comme preuves synthétiques existantes, pas générées depuis une session.

Les tests backend/frontend, lint, TypeScript, build, Chromium applicatif et les recettes des Lots 1–7 ne sont pas relancés : aucun code applicatif n’a changé et le présent lot interdit toute intervention sur la pile. Le Chromium utilisé ici imprime uniquement des fichiers locaux; il ne parcourt pas l’application.

## 6. Difficultés et limites restantes

- L’environnement documentaire temporaire du lot précédent avait disparu. Un environnement distinct sous `/tmp/phs-user-docs-venv` a été préparé, avec le seul convertisseur Markdown 3.11.4. Le premier accès sandbox n’a pas résolu le paquet; l’installation autorisée hors sandbox a réutilisé son wheel en cache (119 Ko). Aucune installation globale ou dépendance ML nouvelle.
- Un chemin supposé `audit/service.py` n’existe pas dans ce module; la lecture a été poursuivie dans router/repository/collector réels. Aucun composant manquant n’est inventé dans les guides.
- La démonstration live, les identifiants effectifs disponibles et l’état des compteurs restent à constater personnellement. Les repères S/H/A/M1/M2 ne sont pas des identifiants de connexion ni une promesse de disponibilité de noms précis.
- Le modèle permanent de référence est absent; aucune activation n’a été faite pour produire un écran plus rempli. Les résultats scientifiques n’ont pas été recalculés.
- Les sept propositions restent en attente. L’exigence HTTPS réelle, les HIGH résiduels/mitigation JVM, la réconciliation durable partielle, la performance incomplètement qualifiée et les limites hospitalières ne sont pas levées par cette documentation.

## 7. Reproduction et livraison

Voir [supports et commandes](demonstration/README.md). Les commandes ont une finalité documentaire; les manipulations du scénario et du guide ML sont futures, manuelles et distinctes. LOT8_CHECKPOINT.md et l’index documentaire sont actualisés. Les sources historiques, expérimentations, datasets originaux, comptes et volumes restent préservés.

Commit local des seuls livrables documentaires/supports légers sur `feat/application-finalization`, après examen de l’index. Aucun push, merge, modification/démarrage/arrêt du permanent ou début du Lot8E. Validation utilisatrice attendue avant la phase suivante.

## 8. Bilan final des contrôles exécutés

- 159 liens locaux vérifiés, aucune cible absente au contrôle final.
- Sept formulations originales P-01..P-07 présentes à l’identique, sept sections d’arbitrage distinctes; aucun statut d’approbation ajouté.
- 28 libellés importants confrontés aux composants réels et retrouvés dans les guides.
- CSV : 3 240 lignes, classes 2 825/415, 34 907 octets; projection identique à la source, bornes et empreintes conformes; source corroborée par le manifeste S1. Aucun appel de fitting.
- 14 captures existantes identiques aux blobs de `334f0d7`; quatre incorporées au PDF avec légendes. Les originaux restent intacts.
- PDF : 15 pages A4, 399 523 octets; quatre images chargées, quatre figures, aucune ressource HTTP sollicitée et aucun débordement HTML global; extraction lisible sans caractère de remplacement. Revue visuelle des pages 2, 3, 9 et 12.
- Zéro correspondance avec les cinq valeurs secrètes comparées, zéro clé privée/JWT complet dans le périmètre contrôlé; texte PDF inclus.
- Un bloc de six commandes de reproduction analysé par `bash -n`, sans exécuter une commande Docker ou une recette applicative. Syntaxe Python des outils valide.
- Diff limité au dossier documentaire, aux supports légers et aux outils de rendu; les vérifications d’index/whitespace sont effectuées avant le commit local.

L’erreur initiale de deux guillemets de citation et du lien de résultat en cours de création a été corrigée; le contrôle complet suivant ne signale plus aucune erreur. Les tests applicatifs et le scénario restent explicitement non exécutés. Aucune fonctionnalité n’est déclarée nouvellement validée par ce bilan documentaire.
