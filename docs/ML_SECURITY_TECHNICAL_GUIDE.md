# Guide technique et préparation à la soutenance

> Document historique conservé comme preuve. Les commandes, l’ancien état 403 et la règle nocturne avant 05 h/Faible ne décrivent plus la livraison actuelle. Consulter les [guides actuels](README.md) et la [recette permanente](PERMANENT_DEPLOYMENT_VALIDATION.md) avant toute opération. Les résultats scientifiques ci-dessous restent ceux de leur expérience d’origine.

[État initial](ML_SECURITY_BASELINE.md) · [Protocole et résultats](ML_EVALUATION_PROTOCOL.md)

## Arborescence à parcourir

- `backend/app/modules/ml/synthetic.py` génère les CSV et les deux panels réservés. `pipeline.py` valide, sépare, entraîne et mesure. `service.py` persiste et restaure les versions. `router.py` expose les opérations ADMIN_SYS.
- `backend/app/modules/audit/collector.py` récupère les événements IAM. `detection/service.py` agrège, applique les règles et infère. `alerts/router.py` expose la liste, le détail et l’acquittement.
- `backend/migrations/versions/0005_audit_chain.py` contient les fonctions et déclencheurs d’intégrité. Les migrations suivantes créent les événements, alertes, datasets et modèles. `0008_ml_evaluation.py` ajoute le rapport JSONB.
- `frontend/src/api/securityBackend.ts` relie les API aux vues. `ModelsPage.tsx` couvre le cycle de vie et `ModelComparison.tsx` affiche les métriques, matrices et écarts. `AlertsPage.tsx`, `AuditPage.tsx` et `SecurityDashboard.tsx` couvrent la supervision.

## Prise en main du générateur

Le générateur d’origine produisait uniformément 160 lignes normales (0 à 2 échecs, 3 à 7 tentatives, heure 7 à 19, IP connue) et 40 anomalies (5 à 19 échecs, 20 à 44 tentatives, heure 0 à 4, IP nouvelle). La graine était 42, et les étiquettes étaient déterminées par le bloc de génération. Un simple seuil sur n’importe quelle colonne séparait les classes. En plus, certaines combinaisons normales avaient un nombre de tentatives incompatible avec la fréquence de connexion attendue.

Le schéma opérationnel reste inchangé. Le §5.3 du SDD propose en plus le jour, le user-agent, l’IP encodée, des agrégats sur 24 h et un intervalle depuis la connexion. Ils ne sont pas implémentés dans ce schéma. Une version de caractéristiques dédiée devrait les ajouter avec une migration coordonnée du collecteur au modèle.

| Colonne | Codage | Sens sur les événements |
| --- | --- | --- |
| `failures` | entier | Échecs LOGIN_ERROR du sujet sur dix minutes, événement courant inclus |
| `attempts` | entier | LOGIN ou LOGIN_ERROR du sujet dans la même fenêtre |
| `hour` | entier 0–23 | Heure UTC sur l’événement |
| `unusual_ip` | catégorie binaire 0/1 | IP présente et jamais observée sur une connexion réussie de ce sujet dans les 30 jours précédents, avec au moins une connexion passée |
| `is_anomaly` | annotation binaire 0/1 | Vérité synthétique, absente des caractéristiques d’entraînement et d’inférence |

Suivre `generate` dans l’ordre. Il tire un type de profil jour, garde ou mobile dans un mélange de poids différents selon le panel. L’heure est tirée d’une gaussienne d’écart type 4, arrondie et ramenée modulo 24. Le volume suit une exponentielle discrétisée, tronquée puis décalée de 1. Les échecs sont la somme d’essais de Bernoulli de probabilité 0,22 en garde et 0,12 ailleurs. L’IP nouvelle est un tirage Bernoulli de probabilité 0,40 en mobilité et 0,12 ailleurs. Dans les panels réservés, certains profils reçoivent une maintenance légitime dense ou un changement d’IP.

Exactement 120 observations sur 800 héritent du label anomalie (15 %), avant mélange. Suivant le scénario, le générateur ajoute une rafale visible, déplace faiblement le volume et les échecs, ou combine décalage horaire et IP nouvelle. Le test final contient aussi de petites activités nocturnes avec IP éventuellement habituelle. Le label décrit la cause tirée par le scénario, même si le vecteur résultant ressemble à une observation légitime. Cela produit du chevauchement, des faux positifs et des faux négatifs. Le générateur propose des fenêtres agrégées qui respectent les bornes du collecteur. Il ne reconstruit pas une chronologie réseau ou hospitalière réelle.

## Apprentissage et artefact

Dans `parse_csv`, l’en-tête doit correspondre au schéma. Le lecteur accepte un BOM, contrôle le nombre de champs et convertit en entiers. Il rejette les bornes incohérentes, les fichiers de plus de 20 000 lignes et les jeux avec moins de cinq observations par classe. L’API limite le CSV à 2 Mo. Il n’y a ni imputation, ni normalisation, ni encodage de catégories textuelles. La variable binaire est déjà encodée et l’ordre des colonnes est partagé par l’inférence.

Dans `estimator`, `row[:-1]` extrait uniquement les quatre variables. Chaque arbre sélectionne des variables et des seuils de séparation aléatoires. Les observations isolées sur des chemins courts ont tendance à être atypiques. Le score original repose sur la longueur de chemin moyenne normalisée : \(s(x)=2^{-E[h(x)]/c(n)}\), avec \(c(n)\) la longueur moyenne de référence pour un arbre binaire de taille \(n\). Scikit-learn expose sa propre convention de signe. L’application définit `score = -decision_function(X)`. Le seuil est zéro : un score strictement positif déclenche l’alerte ML.

Le modèle v2 conserve un artefact de reconstruction, composé du dataset immuable en base par l’API, de son empreinte, de la recette versionnée et de la version de Scikit-learn. Le processus reconstruit la forêt localement et la garde dans un cache borné. Cette approche évite de désérialiser un pickle utilisateur. Elle impose de conserver les recettes et dépendances historiques. Le v1 conserve sa reconstruction initiale. Aucun rollback n’est exposé. Une reprise contrôlée d’une version archivée nécessiterait une nouvelle décision auditée et la vérification de son artefact.

```mermaid
flowchart LR
  CSV[CSV synthétique importé] --> V[Validation et groupes]
  V --> T[Entraînement sans labels]
  V --> I[Test interne]
  T --> C[Candidat]
  C --> B[Benchmark commun]
  A[Modèle actif] --> B
  B --> D[Décision ADMIN_SYS]
  D -->|Approbation| N[Activation transactionnelle]
  D -->|Rejet| R[Historique rejeté]
```

L’API verrouille la décision avec un verrou transactionnel PostgreSQL. Le précédent modèle et le candidat changent d’état dans la même transaction. L’index unique partiel garantit au plus un actif. Une référence devenue obsolète donne HTTP 409. Une exception avant commit laisse l’ancienne version active. La décision enregistre l’acteur dans le journal.

## Collecte, détection et alertes

`run_collection` est lancé toutes les 60 secondes. Un verrou transactionnel évite les traitements concurrents. Keycloak est parcouru par pages de 100, avec une journée de recouvrement à partir du dernier événement et une fenêtre initiale limitée à la rétention. Les lectures s’appuient sur des événements persistés. La clé est l’identifiant Keycloak ou une empreinte des champs stables si l’identifiant manque. L’insertion en conflit est ignorée. Un succès de collecte met à jour le statut en mémoire. Un verrou détenu par un autre collecteur n’est plus interprété comme un succès.

```mermaid
flowchart LR
  K[Événement Keycloak] --> E[auth_events dédupliqué]
  E --> F[Fréquences et historique UTC]
  F --> R[Règles]
  F --> M[Isolation Forest actif]
  R --> A[alerts]
  M -->|score positif| A
  A --> C[Consultation et acquittement ADMIN_SYS]
  C --> U[user_audit chaîné]
```

Règles de démonstration : cinq échecs en dix minutes (Haute), dix tentatives en dix minutes (Haute), connexion réussie avant 05 h UTC (Faible), IP inhabituelle (Moyenne). Elles rendent visibles quatre signaux complémentaires, sans prétention de seuil clinique ou universel. Plusieurs règles peuvent se déclencher sur le même événement. Le modèle actif ajoute une alerte Moyenne si son score dépasse zéro. L’unicité est définie par événement et libellé de règle. Les règles sont indépendantes de la disponibilité du modèle, y compris pour une recette devenue incompatible. Aucun traitement ne modifie l’état des comptes. Un événement sans sujet exploitable est journalisé mais exclu de la détection individuelle. Les arrivées tardives ne recalculent pas rétroactivement les scores déjà persistés.

Les alertes pointent vers leur événement source et conservent règle, sévérité et date d’acquittement. L’acquittement est idempotent : la première mise à jour seule crée l’audit. `GET /api/alerts`, `GET /api/alerts/{id}` et `PUT /api/alerts/{id}/acknowledge` exigent ADMIN_SYS côté serveur. Le tableau React filtre par date, sévérité et déclencheur. Les alertes déjà chargées sont consultables même si la collecte est momentanément indisponible.

## Audit et limites de l’intégrité

`user_audit` contient identifiant d’acteur, identifiant cible, action, résultat, date UTC, IP, position, empreinte précédente et empreinte courante. Les actions sensibles couvertes incluent comptes, patients, affectations, consultation et écriture médicales, import, entraînement, décisions ML et acquittements. Les contrôles RBAC et ABAC journalisent des refus avec l’identité disponible. Les requêtes anonymes, JWT invalides et toutes les erreurs de validation ne donnent pas systématiquement un audit métier. L’API et les dépôts ne journalisent ni les contenus médicaux, ni les mots de passe, ni les JWT ou secrets TOTP. Keycloak est collecté par liste blanche de champs, en excluant le dictionnaire `details` et les jetons.

Le déclencheur prend un verrou transactionnel, trouve la dernière position et calcule SHA-256 sur un tableau JSONB ordonné, converti en UTF-8 et sérialisé avec l’horodatage en UTC. La première empreinte précédente est composée de 64 zéros. Le contrôle d’intégrité recalcule la chaîne et vérifie la continuité. Les déclencheurs empêchent modification, suppression et troncature ordinaires. Sans ancrage externe, une réécriture privilégiée de la base ou une troncature de fin de chaîne avec désactivation des protections peut rester indétectable. La rétention des événements dans Keycloak est configurée à 30 jours. Les tables PostgreSQL d’audit et d’événements n’ont pas de purge automatique. Une politique dédiée doit préserver un point d’ancrage attesté avant archivage.

## Données, API et couverture SRS

| Tables ou exigences | Comportement |
| --- | --- |
| `auth_events`, EF-32/34/35 | Réception, déduplication et consultation via `/api/audit/authentication`. Filtres côté serveur et côté écran |
| `user_audit`, EF-33/36/37 | `/api/audit/business`, `/api/audit/integrity`. Accès ADMIN_SYS et chaînage. Limites ci-dessus |
| EF-38/39/40/41 | Règles et score du modèle actif, stockage du score par événement, génération sans désactivation |
| `alerts`, EF-42/43/44 | Liste, détail et acquittement via `/api/alerts` |
| `ml_datasets`, EF-49 | `GET/POST /api/ml/datasets` et `GET /api/ml/datasets/synthetic.csv?seed=42` |
| `ml_models`, EF-50/51/52/53 | `POST /api/ml/datasets/{id}/train`, `GET /api/ml/models`, `PUT /api/ml/models/{version}/decision`. Recette, métriques, statut et référence au dataset |

## Realm permanent et procédure minimale

Sur le realm déjà importé, utiliser l’onglet **Service account roles** du client `phs-api` pour lui attribuer uniquement le rôle client `realm-management / view-events`, avec un compte Keycloak habilité. L’outil documenté dans le README et ajouté par `11cc93e` réalise exactement ce mapping avec un jeton administratif fourni sur stdin, puis vérifie le HTTP 200 avec les identifiants existants du compte de service. L’outil n’ajoute aucun rôle global. Ne pas placer le jeton dans un fichier de projet, sur un canal non protégé ou dans l’historique shell. [Administration des comptes de service Keycloak](https://www.keycloak.org/docs/26.6.4/server_admin/)

## Notebooks et soutenance

Lancer Jupyter depuis le dépôt avec les dépendances Python du backend et un noyau Python 3. Les trois notebooks importent directement le pipeline de l’application. Ils ne contactent ni PostgreSQL permanent ni Keycloak.

1. [Génération et exploration](notebooks/01_generation_exploration.ipynb)
2. [Entraînement et évaluation](notebooks/02_entrainement_evaluation.ipynb)
3. [Comparaison et réentraînement](notebooks/03_comparaison_reentrainement.ipynb)

Questions à préparer : pourquoi le v1 donnait-il un problème trop facile ? Pourquoi un rappel faible peut-il coexister avec une bonne exactitude ? Pourquoi une nouvelle IP est-elle compatible avec une connexion légitime ? Quels historiques manquent dans le CSV ? Comment démontrer l’atomicité de l’activation ? Que protège le chaînage face à un DBA ? Que se passe-t-il si aucun modèle actif ne peut être chargé ? Quel risque crée la réutilisation répétée du benchmark ?

## Vérifications de la mission

Sur une pile isolée, la collecte répétée a retrouvé les mêmes 35 connexions Keycloak. La base contenait 140 identifiants d’événements uniques et 37 scores persistés lors de ce contrôle. Le scénario Playwright étendu a vérifié l’import, la comparaison affichée à 320 px, le rejet, l’approbation, le refus d’une décision obsolète, le contrôle d’accès et l’acquittement d’une alerte déclenchée par cinq événements synthétiques. Une exception injectée avant le commit d’activation a laissé la version précédente active et le candidat entraîné. PostgreSQL a rejeté une instruction UPDATE sur le journal et la vérification de la chaîne est restée valide.

Le scénario `frontend/integration/auth.mjs` accepte `PHS_TEST_BUSINESS=1` et `PHS_TEST_ML_COMPARISON=1`. Ce second contrôle suppose qu’une alerte est disponible sur la pile isolée. Pour la préparer, renseigner cinq événements LOGIN_ERROR du même sujet synthétique dans une fenêtre de dix minutes dans la base isolée, et appeler `detection.service.evaluate` sur chaque insertion. L’événement source utilisé dans la validation était synthétique. Le compte de service du realm permanent a encore renvoyé HTTP 403 pendant cette mission.
