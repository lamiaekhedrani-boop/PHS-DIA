# PHS-DIA — Cycle Machine Learning manuel

**Lot8D · procédure à exécuter personnellement par ADMIN_SYS**

Aucun entraînement ni aucune activation n’a été exécuté pour préparer ce guide. L’état permanent validé au Lot7 est **sans modèle actif**; les règles fonctionnent. Ce constat historique n’est pas une lecture en direct de la base. Le parcours ci-dessous est une démonstration de fonctionnement logiciel, pas une recommandation d’usage hospitalier ou une validation scientifique du futur modèle.

## 1. Fichier recommandé et provenance

Sélectionner exactement :

```text
/home/monol/Projets/PHS-DIA-app/docs/demonstration/fixtures/DEMO-S1-auth10m.csv
```

[Ouvrir le CSV](demonstration/fixtures/DEMO-S1-auth10m.csv) · [Provenance et SHA-256](demonstration/fixtures/DEMO-S1-auth10m.provenance.json)

| Propriété contrôlée | Valeur |
| --- | --- |
| Origine | Jeu d’apprentissage synthétique S1, code de génération `5f9e1b7`, seed 201 |
| Source locale conservée | `/home/monol/Projets/PHS-DIA/experiments/ml/data/train.csv` |
| Copie préparée | Projection des cinq colonnes déjà calculées, sans ajout, suppression, rééchantillonnage ni modification de leurs valeurs |
| Dimensions | 3 240 observations; 2 825 annotations normales, 415 anomalies simulées (12,81 %) |
| Historiques sources | 80 utilisateurs synthétiques, événements du 1er au 14 janvier 2025 UTC; features calculées historiquement avant la projection |
| En-tête exact | `failures,attempts,hour,unusual_ip,is_anomaly` |
| Taille | 34 907 octets, sous la limite de 2 000 000 octets |
| SHA-256 du fichier fourni | `c73dbd7d318b259aefe45d71371baafc7fde3adf8fd076f57322886a6ac625f7` |

**Pourquoi ce choix :** ce jeu existe déjà, son hash source correspond au manifeste S1 archivé et ses quatre caractéristiques correspondent à la représentation applicative historique. Seul le panel **train** est utilisé; les benchmarks et tests finaux scientifiques restent hors fitting. La copie enlève les colonnes de contexte qui empêchaient un import direct et préserve toutes les lignes et labels existants. Ce n’est ni une nouvelle génération de données ni un transfert de modèle expérimental.

Les labels représentent des scénarios de simulation; ils ne constituent pas des incidents réels confirmés. Les limites S1 et la différence entre agrégats CSV et historique en exploitation restent présentes. Le CSV importé ne conserve pas les identifiants ou timestamps nécessaires à une validation temporelle/groupée complète; le split applicatif est différent du protocole scientifique S1. **Aucune performance de ce fichier avec la version actuelle n’est annoncée : aucun fitting n’a été lancé ici.**

Ne pas envoyer directement les jeux RBA, les 25/43 features expérimentales ou des fichiers de métriques. Le bouton existant **Télécharger un exemple synthétique** génère un autre exemple; il n’est pas nécessaire pour ce parcours avec un fichier déjà préparé.

## 2. Prérequis et lecture initiale

1. Ouvrir **http://localhost:8080**, se connecter avec son compte ADMIN_SYS et effectuer le TOTP demandé.
2. Dans **Tableau de bord**, lire l’état de collecte et celui du modèle; noter en privé la version active si une activation a déjà été faite depuis la recette de référence.
3. Ouvrir **Modèles de détection** et vérifier la portée synthétique de l’évaluation. Les données/versions de recette visibles dans les captures historiques ne sont pas des modèles à importer.
4. Si le service d’identité, la collecte ou la page ML est indisponible, résoudre ce problème avec l’exploitant avant de démontrer l’inférence. Ne pas changer de modèle pour masquer une panne.

L’opération d’import écrit un dataset dans PostgreSQL. **Réentraîner** réalise réellement un fitting; **Approuver** modifie réellement la version active locale. Pour une présentation seulement documentaire, s’arrêter avant ces actions et utiliser les preuves existantes.

## 3. Importation du CSV

1. Déplier **Colonnes du fichier CSV** et vérifier l’en-tête.
2. Utiliser **Ou sélectionner un fichier CSV**, coller le chemin indiqué dans le sélecteur de fichiers ou parcourir le répertoire. Le dépôt par glisser-déposer est aussi possible.
3. Vérifier le nom `DEMO-S1-auth10m.csv` et la taille affichés, puis choisir **Importer**.
4. Attendre **Dataset synthétique importé.** et vérifier la ligne dans **Datasets importés** : nom, taille, **3 240 lignes**, date et importateur.

L’import valide cinq colonnes dans l’ordre, des entiers, les bornes 0≤failures≤attempts≤100000, hour 0..23, flags 0/1, cinq exemples minimum de chaque classe et au moins quatre vecteurs distincts. Il applique aussi ses protections de séparation et de taille. Une erreur 422 ou un message d’échec signifie que le dataset n’a pas été accepté; ne pas modifier les labels pour forcer une réussite. Des imports répétés peuvent créer plusieurs lignes avec un même nom : utiliser l’importateur, la date et l’identifiant pour sélectionner la bonne.

## 4. Entraînement du candidat

Sur la ligne du dataset choisi, cliquer une fois sur **Réentraîner** puis attendre le résultat. Le nouveau modèle apparaît dans **Historique des versions** avec le statut **Entraîné**. Son numéro réel dépend de l’historique de la base : ne pas supposer qu’il s’appellera toujours v1.

Le modèle reste Isolation Forest : 100 arbres, max_samples=auto, contamination=0,15, random_state=42, n_jobs=1. La recette courante `unsupervised-v2` n’utilise pas `is_anomaly` comme feature ou comme cible du fitting. Les labels évaluent les décisions. Le split interne regroupe les vecteurs identiques, puis réserve environ un quart des vecteurs distincts au test; ce n’est pas nécessairement un quart des lignes. Le fitting ne provoque aucune activation automatique et un échec ne doit pas remplacer l’actif.

## 5. Lecture de l’évaluation et comparaison

1. Choisir **Évaluation** sur la nouvelle version.
2. Lire les métadonnées : recette, contrat `auth-10m-v1`, version Scikit-learn, paramètres, seuil et empreintes du dataset/benchmark.
3. Distinguer les lignes **Candidat · entraînement**, **Candidat · test interne**, **Candidat · benchmark** et, s’il existe, **Actif … · benchmark**.
4. Examiner exactitude, précision, rappel et F1; lire aussi **Vrais négatifs / Faux positifs / Faux négatifs / Vrais positifs**. L’accuracy seule peut masquer un faible rappel.
5. Comparer candidat et actif sur le **même benchmark**, pas l’accuracy d’apprentissage de l’un au test de l’autre. Si aucun actif n’existe, le message **Aucun modèle actif à comparer** est normal.

Les métriques proviennent du backend; ne pas remplacer une valeur manquante/« Indéfinie » par zéro. Les AP, ROC-AUC ou courbes des études scientifiques ne sont pas automatiquement calculées/affichées dans cette interface. La recommandation textuelle affichée est une aide de lecture, pas une décision automatique ni une preuve de fiabilité réelle.

## 6. Décision explicite : rejeter ou activer

**Pour rejeter :** sur un candidat encore Entraîné, choisir **Rejeter**, vérifier la version dans la modale et **Confirmer la décision**. Son état devient Rejeté et l’actif éventuel reste inchangé. Ce même candidat ne peut plus être approuvé ensuite par le parcours normal.

**Pour activer personnellement dans la démonstration locale :** choisir **Approuver**, lire le message de remplacement, puis **Confirmer la décision**. Cette confirmation **est l’activation**. L’ancien actif, s’il existe, est archivé; le candidat devient Actif. Au plus une version peut être active. Noter le numéro de la version ainsi activée comme modèle de démonstration, sans qualification scientifique réelle.

Si le modèle actif a changé depuis l’évaluation, l’approbation est bloquée et un réentraînement est demandé. Cela crée un nouveau candidat avec une référence à jour; ne pas contourner le 409. Une version Archivée/Rejetée ne dispose pas d’un bouton de réactivation dans ce cycle. Le retour arrière éventuel nécessite une procédure d’exploitation autorisée; il ne faut pas supprimer des lignes SQL pour simuler une annulation.

## 7. Vérifier les nouveaux scores et les alertes

1. Revenir au dashboard puis actualiser l’état du modèle. Confirmer la version active affichée.
2. Réaliser personnellement une connexion normale d’un **compte de démonstration synthétique** autorisé. Ne pas chercher à modifier le mot de passe/MFA d’un compte permanent pour déclencher un événement.
3. Attendre le cycle périodique de collecte puis actualiser **Événements Keycloak**; retrouver le nouveau LOGIN et son horodatage. L’activation ne réévalue pas automatiquement tous les anciens événements déjà traités.
4. Ouvrir **Alertes** et chercher sur la même période. Si une alerte liée à cet événement existe, son détail présente l’origine, le score éventuel, le seuil et la version ayant servi. Un événement peut être scoré sans créer d’alerte.
5. Sur le dashboard, le compteur **événements évalués par ML** peut confirmer que des scores sont enregistrés dans la période, mais ce total ne constitue pas un détail de score pour chaque événement.

**Limite UI :** la liste des événements Keycloak n’affiche pas une colonne de score; le détail numérique apparaît dans une alerte lorsqu’elle existe. Il n’y a pas de garantie qu’une connexion normale crée une alerte ML. Ne pas fabriquer une alerte ou modifier un seuil pour en montrer une. Si aucun détail n’existe, montrer le compteur et expliquer la limite, ou présenter le détail historique de recette comme tel. Une preuve exhaustive par événement demanderait une lecture d’exploitation autorisée distincte.

Le score applicatif est `−decision_function`; **score>0** déclenche la composante ML. Un score négatif avec une alerte de règle reste cohérent. Une alerte n’est pas une attaque confirmée et n’entraîne jamais de désactivation automatique. La règle de volume reste **au moins dix tentatives en dix minutes**; le seuil relatif n’est pas activé.

## 8. Traçabilité de la manipulation manuelle

Après la manipulation, noter uniquement : nom/SHA du dataset, date, version du candidat, décision, version active constatée et limites de la vérification des scores. Ne pas consigner de jeton, mot de passe, secret TOTP ou contenu clinique. Cette fiche ne sera complétée qu’avec les résultats effectivement observés par la responsable du projet; elle est vide de résultats nouveaux à la livraison du Lot8D.

Références : [guide utilisateur](GUIDE_UTILISATEUR.md), [guide applicatif ML détaillé](ml_scientific/INTEGRATED_ML_GUIDE.md), [résultats scientifiques et limites](ml_scientific/README.md), [recette permanente sans actif](PERMANENT_DEPLOYMENT_VALIDATION.md), [tests fonctionnels historiques Lot2](DETECTION_ML_VALIDATION.md).
