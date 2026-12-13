# PHS-DIA — Scénario de démonstration académique

**Lot8D · parcours préparé, non exécuté pendant sa rédaction**

Objectif : montrer une chaîne cohérente entre accès sécurisé, séparation des responsabilités, prise en charge fictive, traçabilité et détection. Durée indicative : **20 à 25 minutes**, à adapter à la connexion et aux questions. Les durées ne sont pas des mesures de performance du SRS.

Application locale de référence : **http://localhost:8080**; connexion Keycloak sous **http://localhost:8080/iam**. Utiliser la pile permanente déjà disponible; ce lot ne la démarre, ne l’arrête ni ne la modifie. Le rôle de la présentatrice est de dérouler ultérieurement les opérations autorisées, avec de nouveaux objets exclusivement synthétiques. Les captures et rapports proposés en secours restent des preuves historiques identifiées.

## 1. Préparation personnelle avant la présentation

### Comptes et contextes navigateur

Prévoir les comptes **existants et autorisés** suivants, identifiés par l’utilisatrice hors du rapport :

| Repère de scénario | Compte requis | Usage |
| --- | --- | --- |
| S | ADMIN_SYS, déjà enrôlé TOTP | Sécurité, audit, alertes, aperçu ML |
| H | ADMIN_HOSP, déjà enrôlé TOTP | Vue hospitalière et retrait d’affectation |
| A | ASSISTANT | Création et gestion de son dossier |
| M1 | MEDECIN actif | Consultation puis refus après retrait |
| M2 | Autre MEDECIN actif, si disponible | Conservation de l’accès et de l’historique après retrait de M1 |

Ces repères ne sont pas des identifiants de comptes à saisir. Aucun mot de passe ou secret MFA n’est livré. Vérifier les identifiants existants de manière privée, avec l’aide de l’administration autorisée si nécessaire. Le Lot7 atteste des comptes synthétiques, mais leurs noms ne sont pas requalifiés en ligne au Lot8D. Ne pas recréer ou réinitialiser les comptes permanents pour obtenir un nom de démonstration plus pratique.

Utiliser un profil/contexte navigateur séparé par identité, ou se déconnecter entre chaque rôle. Plusieurs onglets d’un même profil ne sont pas quatre sessions indépendantes et la déconnexion multi-onglets peut les fermer ensemble. Vérifier le rôle affiché à chaque bascule. Préparer les applications TOTP en privé pour S et H, sans projeter le téléphone ou les QR codes. Pour montrer l’enrôlement initial, préférer une explication du guide ou, dans un autre cadre autorisé, un compte de test nouveau; ne pas réenrôler les administrateurs permanents pendant cette démonstration.

### Données et supports

- Choisir un nom de patient **fictif et distinct**, par exemple prénom `Démo`, nom `LOT8D-20261213-1430`, naissance `1990-06-15`, sexe `Non renseigné`. Ajuster le suffixe à la séance pour éviter de confondre plusieurs dossiers.
- Préparer l’information administrative : « Dossier exclusivement fictif — démonstration académique Lot8D ».
- Préparer trois textes non cliniques : « Diagnostic fictif de démonstration — sans usage médical », « Prescription fictive de démonstration — ne pas appliquer » et « Observation fictive de démonstration ».
- Identifier au moins un service de référence existant et les médecins M1/M2. Les services ne sont pas créés par l’interface.
- Ouvrir les guides [utilisateur](GUIDE_UTILISATEUR.md), [activation ML manuelle](GUIDE_ACTIVATION_ML.md), [synthèse scientifique](ml_scientific/SYNTHESIS.md) et [arbitrages](DECISIONS_A_VALIDER.md).
- Garder disponibles les captures finales du design et les rapports de recette, sans mot de passe/jeton. Aucune capture ne doit être présentée comme un état permanent courant si elle vient du Lot6B isolé.

Les manipulations d’import/fitting/activation ML ne sont pas nécessaires au scénario principal. Le CSV est prêt si l’utilisatrice décide personnellement de faire cette manipulation séparément : [DEMO-S1-auth10m.csv](demonstration/fixtures/DEMO-S1-auth10m.csv). Aucun modèle de test isolé ne doit être transféré.

## 2. Fil conducteur principal

### Séquence 1 — Problématique et architecture (2 minutes)

**Dire :** « Une plateforme hospitalière doit séparer les responsabilités, protéger les dossiers et tracer les actions. Un accès inhabituel est un signal à examiner, pas une attaque confirmée. PHS-DIA combine Keycloak, contrôles backend, audit, règles et un pipeline Isolation Forest. »

Montrer le [diagramme global](design/README.md) ou la [vue d’architecture](guides/ARCHITECTURE.md). Préciser monolithe modulaire, quatre rôles, données fictives et développement local seulement. Ne pas qualifier l’application de certifiée, conforme HDS ou prête pour un hôpital réel.

**Preuve attendue :** les frontières de responsabilité sont visibles; l’authentification n’est pas recréée dans React et le ML n’est pas un acteur utilisateur externe.

### Séquence 2 — Authentification sécurisée (2 à 3 minutes)

Ouvrir l’application avec S ou H et montrer le thème Keycloak. Saisir les secrets hors projection, puis montrer uniquement les écrans sans valeur sensible. Utiliser le TOTP du compte déjà enrôlé. Ne jamais capturer un QR code, un secret de configuration, le mot de passe temporaire ou un jeton.

**Dire :** « Le flux est OIDC Authorization Code avec PKCE S256. Les deux rôles administrateurs ont le TOTP obligatoire; le backend contrôle les jetons et les autorisations. Une session SSO existante peut éviter un nouveau formulaire à chaque retour. »

Dans PHS-DIA, ouvrir **Mon compte**, montrer le rôle en lecture seule et choisir éventuellement le thème sombre puis clair. Il n’existe pas de bouton de modification personnelle du rôle ni de changement libre de mot de passe dans cet écran.

**Preuve attendue :** connexion sur un rôle connu, refus de toute extrapolation sur des écrans non montrés. Les refus de mauvais OTP et les tests PKCE peuvent être expliqués à partir des rapports de recette plutôt que rejoués sur un compte permanent.

### Séquence 3 — Création administrative par ASSISTANT (3 minutes)

1. Avec A, montrer **Mon tableau de bord administratif** puis **Dossiers administratifs**.
2. Choisir **Créer un dossier**, saisir le patient fictif préparé, puis **Enregistrer le dossier**.
3. Retrouver ce patient par recherche, ouvrir **Consulter**, puis noter son identifiant complet comme **P** dans les notes privées de séance.
4. Souligner que le créateur provient du compte authentifié, sans champ `createdBy` fourni par l’utilisateur.

**Dire :** « L’assistant voit et gère ses propres créations. Son espace n’ouvre pas les dossiers cliniques. »

**Preuve attendue :** message de succès et dossier présent après relecture. Ne pas annoncer une création si le formulaire reste en erreur. Si l’on a fait cette création lors d’une répétition, réutiliser uniquement le dossier fictif clairement identifié; ne pas modifier un dossier historique ambigu.

### Séquence 4 — Affectations et supervision ADMIN_HOSP (3 minutes)

1. Toujours avec A, choisir **Actions → Affectations** du patient P.
2. Ajouter un service de référence, puis M1, puis M2 si prévu. Chaque clic **Affecter** enregistre une cible; vérifier les actifs après chaque opération.
3. Avec H, montrer le **Tableau de bord hospitalier**, rechercher P et consulter les mêmes affectations. H peut gérer tous les dossiers administratifs; il n’accède pas au contenu clinique.
4. Montrer la séparation entre **Affectations actives** et **Historique des affectations**. Ne pas retirer encore M1.

**Preuve attendue :** P reste la même ressource; les identifiants permettent de distinguer les homonymes et les dates sont conservées. Ne pas confondre affecter à un service et affecter à un médecin : seul le lien actif vers le médecin autorise son accès clinique.

### Séquence 5 — Consultation et enrichissement médical (3 minutes)

1. Avec M1, recharger **Mes patients** et ouvrir P.
2. Montrer l’identité autorisée, les médecins/services et l’historique. Ajouter successivement Diagnostic, Prescription et Observation avec les textes fictifs préparés.
3. Modifier une entrée personnelle et montrer l’indication de modification.
4. Avec M2, si disponible, lire le même historique partagé. Montrer l’absence de bouton de modification pour une entrée de M1; M2 peut ajouter sa propre observation.

**Dire :** « L’affectation autorise la lecture partagée; la propriété autorise la modification. L’auteur est imposé par la session et les entrées ne sont pas supprimées lors d’un retrait d’affectation. »

**Preuve attendue :** les entrées sont réellement relues après sauvegarde. Leur texte est fictif; aucune recommandation médicale réelle n’est présentée.

### Séquence 6 — Refus d’accès légitime après retrait (2 minutes)

1. Avec H, retirer **uniquement l’affectation de M1 sur P**, après vérification de la cible. Ne pas désactiver le compte et ne pas modifier son rôle.
2. Avec M1, utiliser **Revenir à mes patients** puis relire la liste : P ne doit plus y figurer après actualisation.
3. Pour déclencher le contrôle de ressource, ouvrir dans ce contexte médecin l’adresse déjà connue du dossier : `http://localhost:8080/#/records?patient=<P_UUID>`, en remplaçant le repère par l’UUID complet de P. Une nouvelle requête backend doit être réalisée; ne pas se contenter d’une page déjà en cache.
4. Constater **Dossier médical indisponible** / le refus. Une éventuelle inspection réseau doit se limiter au code 403 et au chemin, jamais aux en-têtes ou jetons.
5. Avec M2 toujours affecté, montrer que le dossier et les anciennes entrées restent consultables.

**Dire :** « Un JWT encore valide ne suffit pas : l’affectation active est vérifiée sur la ressource. Le retrait ne détruit pas les anciennes entrées. »

**Sans M2 :** montrer le retrait/refus et expliquer la conservation à partir des preuves du Lot4, sans prétendre avoir démontré en direct l’accès maintenu d’un second médecin. Si un contrôle critique ne se comporte pas comme attendu, arrêter cette partie, noter le résultat réel sans tenter de contourner la sécurité, puis utiliser le scénario de secours.

### Séquence 7 — Audit de la chaîne métier (2 minutes)

Avec S, ouvrir **Traçabilité métier**. Utiliser la période UTC adaptée à la séance et la recherche utilisateur. Montrer les opérations `patient_cree`, `affectation_creee` ou le code réellement affiché, `dossier_medical_consulte`, `entree_medicale_creee` et le refus `acces_refuse` effectivement retrouvé. Pour un filtre **Action exacte**, utiliser le code observé, sans inventer un libellé différent.

Le refus de consultation après retrait peut avoir P comme cible; une modification d’entrée utilise son identifiant propre. Les journaux ne contiennent pas les textes cliniques. Ne pas attendre qu’un filtre ciblant uniquement P retrouve toutes les opérations de l’historique médical, puisque certaines visent un identifiant d’entrée.

**Dire :** « Les traces relient acteur, action, cible, résultat et date. Elles sont protégées par contrôles et chaîne d’intégrité, avec une limite face à un propriétaire de base privilégié; “inviolables” ne signifie pas résistantes à toute menace possible. »

**Preuve attendue :** résultats venant du backend et total filtré, pas des lignes inventées. Il n’existe pas de bouton général de validation de la chaîne dans cette page : présenter le résultat d’intégrité du [Lot7B](PERMANENT_DEPLOYMENT_VALIDATION.md) comme une preuve historique, sans annoncer un contrôle nouveau.

### Séquence 8 — Détection et analyse d’une anomalie (2 minutes)

**Option principale, non intrusive :** dans **Alertes**, choisir une alerte existante de règle dans une période historique pertinente. Les règles et alertes déjà produites au Lot7 peuvent être consultées si elles sont encore présentes. Relever l’événement source, la règle, la sévérité, l’IP et le statut. Élargir la période si les alertes sont plus anciennes que le dashboard par défaut.

Expliquer la règle réellement montrée : au moins 5 échecs/10min, volume au moins 10 tentatives/10min, succès hors 08–18hUTC ou IP inhabituelle. Le seuil relatif du SDD reste non activé. Les IP Docker/NAT ne permettent pas une attribution certaine à un poste ou une personne.

**Si aucune alerte n’est disponible :** utiliser le détail historique du [Lot3](AUDIT_ALERTS_DASHBOARD_VALIDATION.md) et sa [capture](captures/lot3/lot3-alerte.png), en indiquant son ancien design et son origine isolée. Ne pas produire une rafale d’échecs ou changer l’horloge pour garantir une alerte en direct. Les nouvelles connexions normales de la séance peuvent générer des événements sans alerte; c’est un résultat légitime.

**Dire :** « Une alerte demande une revue. Son acquittement signifie prise en charge, pas attaque confirmée ni faux positif. Aucune désactivation automatique n’en découle. » Consulter sans acquitter une ancienne alerte si la séance n’en prend pas réellement la responsabilité; l’acquittement écrit dans le journal et ne sert pas à nettoyer l’écran.

### Séquence 9 — Cycle ML et limites (2 à 3 minutes)

Dans **Modèles de détection**, montrer le contrat CSV, l’import, les métadonnées et le cycle candidat/évaluation/décision. Si la base est encore sans dataset/modèle, présenter cet état comme tel : ne pas afficher des métriques historiques en les faisant passer pour la base courante.

Ouvrir le [guide d’activation ML](GUIDE_ACTIVATION_ML.md) et le fichier prêt, sans lancer **Réentraîner** ni **Approuver** dans le scénario principal. Expliquer que l’approbation avec confirmation active effectivement le candidat; il n’y a pas d’activation automatique après fitting. Une manipulation manuelle réelle peut être effectuée séparément par l’utilisatrice avec le guide; ne pas en promettre une durée ou des scores avant exécution.

Conclure sur la [synthèse scientifique](ml_scientific/SYNTHESIS.md) : expériences insuffisantes dans plusieurs cas, précision sensible à la prévalence, limites NAT, labels synthétiques et difficulté du réentraînement supervisé sans annotations fiables. Isolation Forest est conservé pour l’intégration et la possibilité d’un fitting non supervisé; cela ne prouve pas une supériorité universelle sur XGBoost.

### Séquence 10 — Fin de séance (1 minute)

Noter les objets fictifs créés et les étapes réellement démontrées. Fermer la projection des contenus puis se déconnecter des contextes utilisés. Ne pas supprimer dossiers, comptes, journaux ou volumes et ne pas arrêter la pile permanente. Les affectations retirées restent dans l’historique; aucune remise à zéro n’est nécessaire.

## 3. Scénario de secours

Le secours remplace une partie indisponible par une **présentation de preuves identifiées**, sans simulation de réussite live. Les PDF, Markdown et captures sont consultables localement sans Keycloak, API ou Docker.

| Composant indisponible | Adaptation et preuve | Limite à annoncer |
| --- | --- | --- |
| Keycloak ou connexion/MFA | Montrer le [guide utilisateur PDF](GUIDE_UTILISATEUR.pdf), écran de connexion vide et séquence OIDC du [catalogue UML](design/README.md); lire les résultats Lot7B | Authentification non reproduite en direct; aucune désactivation du MFA ou utilisation du mock |
| Backend ou PostgreSQL | Présenter le parcours avec [captures finales Lot6B](UI_UX_FINALIZATION.md) et le [rapport métier Lot4](BUSINESS_MODULES_VALIDATION.md) | Créations/consultations live impossibles; les captures décrivent une recette isolée antérieure |
| Collecte Keycloak | Montrer l’indicateur indisponible si accessible et le [rapport collecte](KEYCLOAK_AUDIT_VALIDATION.md) / Lot7B | Ne pas présenter des données anciennes comme une collecte actuelle; le bouton Actualiser ne répare pas IAM |
| Aucune alerte pertinente | Utiliser le rapport/capture Lot3 et expliquer règles, source et acquittement | Pas de nouvelle anomalie détectée pendant la séance |
| Aucun modèle actif ou page ML en erreur | Montrer le guide ML, la capture de test historique et le dossier scientifique | Aucun actif permanent garanti; pas de transfert du modèle v3, pas de métriques inventées |
| Téléphone TOTP indisponible | Présenter les écrans non sensibles et les preuves existantes | Aucun contournement, nouvel enrôlement ou récupération privilégiée improvisée |
| Temps limité | Problème → matrice des rôles → chronologie fictive → preuve de refus → synthèse des limites | Séquences omises explicitement signalées, pas déclarées réussies |

Ne pas utiliser le mode mock de développement pour remplacer silencieusement le backend connecté. Il ne prouverait ni OIDC, ni RBAC/ABAC, ni audit persistant. Ne lancer aucun script de recette qui crée de nombreux comptes, entraîne ou active automatiquement un modèle pour sauver une présentation.

## 4. Fiche de constat de séance — à compléter seulement après exécution

| Élément | Résultat à renseigner par la présentatrice |
| --- | --- |
| Date, commit et contexte utilisé | Non exécuté dans le Lot8D |
| Connexions des quatre rôles | À constater personnellement |
| Identifiant du dossier fictif créé | À conserver dans les notes de séance, sans donnée réelle |
| Affectations ajoutées et retrait M1 | À constater personnellement |
| Entrées cliniques fictives et historique partagé | À constater personnellement |
| Refus observé et trace retrouvée | À constater; ne pas préremplir « réussi » |
| Alerte consultée, origine et période | À constater ou indiquer secours historique |
| ML présenté seulement / manipulation réelle séparée | Choix et résultats effectifs à noter |
| Composants indisponibles et preuves de secours | À renseigner si utilisés |

La rédaction et les validations documentaires du présent lot ne remplissent pas cette fiche de résultats applicatifs.
