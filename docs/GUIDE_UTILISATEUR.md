# PHS-DIA — Guide utilisateur

**Édition Lot8D · 13 décembre 2026 · application locale validée au Lot7**

Ce guide décrit les fonctions présentes dans la version de référence `334f0d7`, après la refonte UI/UX validée. Adresse de l’application : **http://localhost:8080**. La connexion Keycloak utilise le même site sous `/iam`. Cette livraison est destinée au développement et à la démonstration avec des données exclusivement fictives. Elle n’est ni certifiée ni qualifiée pour un usage hospitalier réel.

L’état de référence validé de la pile permanente `phs-dia-dev-7b2` ne comporte **aucun modèle ML actif**. Il n’est pas recontrôlé en ligne pendant la rédaction de ce guide. Les règles de détection restent disponibles. Si l’utilisatrice active ensuite un candidat manuellement, l’état de son écran peut naturellement différer.

Les captures sont celles de la recette isolée du **Lot6B**, correspondant au design validé, et non de nouvelles captures de la pile permanente. Comptes fictifs, compteurs, dates, versions de test et métriques visibles sont historiques. En particulier, **Isolation Forest v3 visible dans certaines captures n’est pas un modèle actif permanent**. Les figures ne doivent pas servir de valeurs attendues pour une nouvelle démonstration.

## 1. Choisir son parcours et connaître ses droits

Votre rôle est attribué par l’administrateur système et reconnu après connexion. Il n’existe pas de choix de rôle permettant d’obtenir d’autres droits sur la page de connexion.

| Rôle | Espace et responsabilités | Limites principales |
| --- | --- | --- |
| ADMIN_SYS — Administrateur système | Comptes, rôles, audit, alertes, supervision et modèles | Aucun accès aux dossiers patients ou aux contenus médicaux |
| ADMIN_HOSP — Administrateur hospitalier | Tous les dossiers administratifs et leurs affectations | Aucun accès au contenu médical, aux journaux de sécurité ou au ML |
| ASSISTANT — Assistant administratif | Création et suivi des dossiers dont il est le créateur; affectations de ces dossiers | Aucun accès aux dossiers d’un autre créateur ni aux contenus médicaux |
| MEDECIN — Médecin | Patients actuellement affectés, lecture du dossier médical et rédaction | Aucune création administrative ou auto-affectation; modification des seules entrées personnelles |

Les deux rôles administrateurs utilisent obligatoirement le TOTP. Les assistants et médecins n’y sont pas soumis par la politique métier de référence. Le masquage des boutons facilite la navigation; les autorisations sont également vérifiées par le backend à chaque opération protégée.

## 2. Se connecter, utiliser le TOTP et se déconnecter

### 2.1 Connexion à l’application

1. Ouvrir **http://localhost:8080** dans un navigateur récent, sur le poste de démonstration.
2. La page redirige vers Keycloak. Si l’écran **Accès protégé** propose **Se connecter**, utiliser ce bouton.
3. Saisir l’identifiant et le mot de passe du compte autorisé, puis **Connexion**. Aucun identifiant secret n’est fourni dans ce guide.
4. Effectuer les actions demandées par Keycloak : changement d’un mot de passe temporaire et, pour un administrateur, configuration ou saisie du TOTP.
5. Après retour à PHS-DIA, vérifier le nom et le rôle dans le menu de profil avant de commencer.

Une session SSO déjà ouverte peut éviter un nouveau formulaire lors du retour sur l’application. Ce comportement ne permet pas de changer d’identité ou de contourner les droits. Pour présenter plusieurs rôles, se déconnecter entre les comptes ou utiliser des profils de navigateur réellement distincts; deux onglets du même profil partagent généralement la session.

![Écran de connexion PHS-DIA, capture Lot6B avec champs vides](captures/lot6b/keycloak-light.png)

*Figure 1 — Thème de connexion validé au Lot6B. Les formulaires natifs restent gérés par Keycloak; aucune capture de secret ou de QR code TOTP n’est incluse.*

**Difficultés possibles :** identifiants erronés, compte désactivé, verrouillage temporaire, compte en synchronisation requise ou service de connexion indisponible. Corriger une erreur de saisie sans multiplier les tentatives; contacter ADMIN_SYS si le refus persiste. Ne pas modifier le realm ni réinitialiser un compte pour contourner le problème.

### 2.2 Premier enrôlement TOTP d’un administrateur

Sur un compte de démonstration nouvellement créé nécessitant l’enrôlement :

1. Après les identifiants, suivre l’écran de configuration d’authentification demandé par Keycloak.
2. Ouvrir une application d’authentification compatible sur un appareil dont l’heure est correcte.
3. Scanner le QR code affiché ou utiliser l’option de saisie manuelle proposée par Keycloak. Ce QR code et sa clé sont des secrets : ne pas les photographier pour le rapport, les projeter ou les transmettre.
4. Saisir le code courant dans le formulaire, compléter les champs demandés et valider.
5. Vérifier le retour à PHS-DIA. L’application d’authentification doit rester disponible pour les connexions suivantes.

La configuration versionnée prévoit TOTP, six chiffres et une période de 30 secondes. Les écrans/politiques effectifs du realm restent la référence d’exécution. Ce guide ne demande aucun élargissement de fenêtre, aucune désactivation du MFA ni aucun nouvel enrôlement d’un compte permanent déjà configuré.

**Difficultés possibles :** code expiré ou déjà utilisé, mauvaise entrée dans l’application d’authentification, horloges décalées, formulaire de connexion expiré. Attendre un nouveau code et vérifier l’entrée du bon compte; si nécessaire recommencer la connexion. En cas de perte du dispositif, contacter l’administrateur habilité : aucun mécanisme « break-glass » ni procédure de récupération libre n’est fourni dans PHS-DIA.

### 2.3 Compte administrateur déjà enrôlé

1. Saisir les identifiants lorsque Keycloak les demande.
2. À l’étape du code à usage unique, saisir le code courant du compte dans l’application d’authentification.
3. Valider puis attendre le retour au tableau de bord du rôle.

Un code incorrect doit être refusé. Ne pas répéter volontairement des codes invalides sur un compte permanent pour une démonstration : utiliser les preuves de recette ou un compte de test dédié dans le cadre approprié.

### 2.4 Changement de mot de passe

Lors de la création d’un compte, ADMIN_SYS reçoit un **mot de passe temporaire** dans une modale. Il le transmet uniquement par un canal privé. À la première connexion, Keycloak impose le choix d’un nouveau mot de passe : renseigner les champs de nouveau mot de passe et de confirmation, puis valider conformément aux indications affichées.

**Limite importante :** la rubrique **Mon compte** de PHS-DIA ne propose pas de bouton de changement libre du mot de passe, de réinitialisation du TOTP ou de gestion des sessions Keycloak. Le présent guide ne documente donc pas de bouton inexistant, de lien « mot de passe oublié » ni d’envoi de courriel présumé configuré. Pour un changement ultérieur ou une perte de secret, contacter l’administration habilitée. Ne jamais envoyer de mot de passe ou de secret MFA dans un journal, une capture ou un échange public.

### 2.5 Expiration et déconnexion

Les jetons peuvent être renouvelés lorsque la session SSO le permet. Si le renouvellement échoue ou si l’accès est révoqué, l’application demande de se reconnecter. Après un changement de rôle ou une désactivation, une page encore affichée n’est pas une preuve de maintien des droits : les nouvelles requêtes protégées sont contrôlées.

Pour terminer une session, ouvrir le menu du profil puis **Déconnexion**. PHS-DIA nettoie sa session locale et redirige vers la déconnexion Keycloak. Les autres onglets de l’application dans le même contexte navigateur reçoivent la notification de déconnexion. Fermer ensuite les onglets contenant des données. En cas d’indisponibilité de Keycloak pendant cette action, la suppression locale du jeton ne suffit pas à prouver que la session SSO distante est close; demander l’aide de l’administrateur et ne pas laisser le navigateur partagé ouvert.

## 3. Navigation, compte et préférences

### 3.1 Retrouver une page

- Sur ordinateur, utiliser la barre latérale; la page active est mise en évidence. Le bouton de menu permet de la rétracter ou de la déployer.
- Sur un petit écran, **Ouvrir la navigation** affiche le menu mobile. Choisir une rubrique ou fermer le menu.
- Le fil d’Ariane **Accueil** revient au tableau de bord.
- Les liens du profil donnent accès à **Mon compte**, **Préférences** et **Déconnexion**.

Les identifiants longs peuvent apparaître abrégés. Lorsqu’ils sont présentés comme un bouton de copie, un clic copie la valeur complète. Le survol permet de la consulter; si la copie échoue, la valeur est affichée en retour. Ne pas recopier une valeur tronquée depuis le texte visuel pour constituer une URL ou une recherche exacte.

### 3.2 Mon compte et apparence

1. Ouvrir le menu du profil puis **Mon compte**.
2. Lire l’identité professionnelle, l’identifiant, l’adresse e-mail, le rôle et l’état.
3. Pour l’affichage, choisir **Système**, **Clair** ou **Sombre**, ici ou dans **Préférences**.

Les informations du compte sont en lecture seule; une erreur doit être corrigée par ADMIN_SYS. Le choix d’apparence est conservé dans le navigateur. En mode Système, il suit les préférences du navigateur/système. Le thème de connexion Keycloak s’adapte indépendamment au contexte clair/sombre du navigateur; le choix manuel fait dans React n’est pas une garantie de synchronisation du thème Keycloak.

### 3.3 Tableaux, menus et formulaires

Les tableaux proposent, selon la page, **8, 16 ou 32 lignes**, avec **Précédent** et **Suivant**. Les journaux et la liste administrative paginée appliquent les filtres côté serveur avant pagination. D’autres listes, notamment les comptes et les patients déjà chargés du médecin, utilisent une recherche/pagination locale : ne pas les confondre avec un moteur de recherche général de tous les journaux.

Le bouton **Actions** ouvre les commandes de la ligne. Au clavier, utiliser Tab puis Entrée/Espace; Échap ferme les menus ou dialogues pris en charge. Les formulaires obligatoires signalent les champs à renseigner. **Fermer** quitte une modale sans soumettre; le bouton **Enregistrer…** soumet. Tant que l’opération est en cours, attendre son résultat et éviter les doubles clics. Une erreur laisse généralement le formulaire ouvert pour correction.

### 3.4 Dates et fuseaux

Les horodatages sont affichés dans le fuseau du navigateur avec un format français. Les graphiques d’activité marqués UTC et les filtres de sécurité utilisent UTC. Le champ de date de naissance conserve une date civile; son format visuel dépend aussi des réglages du navigateur.

Dans l’audit, les alertes et la supervision, **Début inclus (UTC)** commence à 00:00 UTC; **Fin exclue (UTC)** exclut la journée choisie à partir de 00:00 UTC. Pour couvrir le 13 décembre entier, choisir un début au 13 et une fin au **14 décembre**. Une fin égale ou antérieure au début est refusée. Le dashboard de sécurité accepte au maximum 93 jours par période.

## 4. Espace ADMIN_SYS — Sécurité et administration

### 4.1 Tableau de bord de sécurité

Ouvrir **Tableau de bord**. Dans **État du système**, lire l’état de la collecte, la dernière collecte réussie et l’état du modèle. **Actualiser le statut de la collecte** relit cet état; ce bouton ne déclenche pas lui-même un cycle de collecte. Attendre le cycle périodique si une connexion vient d’être réalisée, puis actualiser.

Choisir la **Période d’analyse**, puis **Appliquer les filtres**. Les compteurs d’événements Keycloak, connexions réussies, échecs et alertes à traiter, l’activité et la répartition des alertes proviennent des agrégats backend. Les alertes de la période sont rattachées à la date de leur événement source, pas nécessairement à leur date d’acquittement.

**Comptes actifs actuellement** est un état instantané, pas un compte sur la période. Le nombre d’« utilisateurs connectés » correspond aux sujets distincts ayant un LOGIN dans la période, pas au nombre de sessions SSO encore ouvertes. Les événements peuvent inclure des types techniques autres que LOGIN/LOGIN_ERROR; le total d’événements n’est donc pas forcément la somme des seuls succès et échecs affichés.

**Cas particuliers :** « Aucun modèle actif » ne signifie pas que les règles sont arrêtées. « Collecte indisponible » ou une date inconnue ne prouve pas l’absence d’événements; attendre puis actualiser, et solliciter l’exploitant si nécessaire. Ne pas présenter les anciens journaux comme une collecte en temps réel confirmée.

[Capture claire historique](captures/lot6b/ADMIN_SYS-light.png) · [Capture sombre historique](captures/lot6b/ADMIN_SYS-dark.png). Elles montrent un modèle de test v3 et des compteurs de la recette isolée; ces valeurs ne décrivent pas la pile permanente de référence.

### 4.2 Créer et rechercher un compte

1. Ouvrir **Comptes**, puis **Créer un compte**.
2. Renseigner **Identifiant**, **Adresse e-mail**, **Prénom**, **Nom**, puis sélectionner l’un des quatre rôles.
3. Choisir **Enregistrer le compte** et attendre la confirmation.
4. Si la modale **Mot de passe temporaire** apparaît, transmettre sa valeur par un canal privé, sans capture ni projection. Choisir **Terminer** lorsque la remise a été sécurisée.
5. Rechercher ensuite le compte dans **Rechercher un compte** par identifiant, nom ou e-mail. **Réinitialiser** efface la recherche.

L’identifiant accepte lettres non accentuées, chiffres, point, tiret et soulignement; l’e-mail doit être valide. Les champs sont limités à 120 caractères. Un identifiant ou e-mail déjà pris est refusé. La création/configuration distante peut échouer : ne pas annoncer le compte utilisable avant une réussite; si l’état paraît incohérent, contacter l’exploitant.

### 4.3 Modifier les informations et les rôles

1. Sur la ligne du compte concerné, ouvrir **Actions → Modifier**.
2. Vérifier l’identité du compte, corriger les champs autorisés ou le rôle, puis **Enregistrer le compte**.
3. Informer l’utilisateur qu’une nouvelle connexion peut être nécessaire après une modification d’accès. Un rôle administrateur reste soumis au MFA.

Le panneau **Rôles et permissions** résume les quatre périmètres. Il n’existe pas d’éditeur de permissions arbitraires, de création de rôle métier supplémentaire ou de sélecteur de rôle libre dans le profil. Éviter de modifier son propre rôle ou son propre état pendant une présentation : cela peut interrompre la session d’administration.

L’état **Synchronisation requise** indique un échec partiel possible entre Keycloak et PostgreSQL. Le parcours prévu est de vérifier puis réenregistrer les informations et le rôle via **Modifier**. Le déblocage est indisponible tant que la synchronisation n’est pas rétablie. Si cela ne suffit pas, arrêter les manipulations et transmettre à l’exploitant : une réconciliation durable automatique n’est pas entièrement implémentée.

### 4.4 Désactiver ou débloquer un compte

Dans **Actions**, choisir **Désactiver** ou **Débloquer**, vérifier l’identifiant présenté puis **Confirmer**. La désactivation est administrative et explicite; une anomalie ne la déclenche jamais automatiquement. Le déblocage peut réactiver un compte ou retirer un verrouillage de connexion; vérifier le contexte avant de l’utiliser. Les mots de passe et MFA ne sont pas réinitialisés par ce bouton.

Un message d’erreur doit être pris en compte même si une modification distante a partiellement abouti. Ne pas supposer une synchronisation réussie à partir d’un écran inchangé; relire l’état puis appliquer le parcours de réenregistrement ou contacter l’exploitant.

### 4.5 Événements Keycloak et traçabilité métier

1. Ouvrir **Événements Keycloak** ou **Traçabilité métier**; les onglets **Keycloak / Application** permettent de changer de source.
2. Renseigner **Utilisateur** : identifiant, nom ou fragment de la référence connue. Le lien **Événements** depuis une ligne de compte préremplit la recherche.
3. Ajouter les filtres utiles : type de connexion côté Keycloak; **Action exacte** et **Identifiant de la cible** côté application; résultat, IP et période.
4. Choisir **Appliquer les filtres**, parcourir les pages et lire le total correspondant aux filtres.
5. Utiliser **Actualiser** pour relire les résultats; **Réinitialiser** revient aux valeurs initiales de la page. Si l’entrée provenait d’un compte, sa recherche préremplie peut donc rester active : l’effacer manuellement puis appliquer pour retrouver tous les utilisateurs.

Les filtres IP et identifiants exacts nécessitent des valeurs valides et complètes. Certains codes d’événement restent techniques; un libellé français ou une infobulle permet de consulter leur valeur originale lorsque prévu. **Utilisateur inconnu** est possible pour un échec sans compte identifié. Une IP peut appartenir à Docker, un NAT ou un proxy; elle n’identifie pas à elle seule une personne ou une machine.

Les journaux ne disposent pas de commandes de modification ou de suppression. Les traces permettent de relier acteur, action, cible, date et résultat sans afficher diagnostics, prescriptions ou observations. ADMIN_SYS ne doit pas utiliser l’audit pour accéder aux contenus médicaux ou à une identité patient nominative. Les identifiants de ressource ne doivent pas être interprétés comme une autorisation de consultation clinique.

### 4.6 Examiner et acquitter une alerte

1. Ouvrir **Alertes**; filtrer par sévérité, statut, origine, déclencheur exact ou période, puis appliquer.
2. Choisir **Consulter**, y compris depuis les alertes récentes du dashboard. Le détail est lu par son identifiant, indépendamment de la page courante.
3. Examiner la sévérité et le statut, la date de l’événement, l’acteur, l’IP et l’identifiant source.
4. Lire **Origine de détection** et la liste des déclencheurs : règle, Isolation Forest ou combinaison lorsque plusieurs détecteurs concernent l’événement.
5. Examiner **Analyse ML** seulement lorsque score, seuil et version sont disponibles. « Indisponible » n’est pas un score nul.
6. Après prise en charge, choisir **Acquitter l’alerte**. La date et l’auteur sont conservés; une alerte déjà acquittée ne présente plus cette action.

Dans le contrat applicatif, le score vaut l’opposé de `decision_function`. Le ML signale une anomalie si le score dépasse strictement le seuil, actuellement 0. **Un score négatif peut accompagner une alerte déclenchée uniquement par une règle**. Le score n’est pas une probabilité d’attaque. Les détails arrondissent l’affichage; l’infobulle conserve la précision disponible.

L’acquittement signifie que l’alerte a été prise en charge. Il ne classe pas l’événement comme « attaque confirmée » ou « faux positif », ne supprime pas l’historique et ne désactive pas l’utilisateur. Une référence inexistante peut retourner « Alerte introuvable »; une erreur d’acquittement ne doit pas être présentée comme une réussite.

### 4.7 Datasets et modèles

Ouvrir **Modèles de détection**. Le parcours détaillé et le fichier prêt à sélectionner sont dans le [guide d’activation manuelle ML](GUIDE_ACTIVATION_ML.md).

1. Déplier **Colonnes du fichier CSV** pour vérifier le format, puis sélectionner un CSV synthétique compatible et choisir **Importer**.
2. Vérifier son nom, sa taille, son nombre de lignes, sa date et son importateur dans **Datasets importés**.
3. **Réentraîner** crée un candidat Isolation Forest. Ce bouton réalise effectivement un entraînement; il ne doit pas être utilisé pendant une simple présentation documentaire.
4. Dans **Historique des versions**, choisir **Évaluation** pour lire les métriques train/test/benchmark, les comptes TN/FP/FN/TP, le contrat, la recette, la version Scikit-learn et les empreintes.
5. **Rejeter** conserve le candidat dans l’historique. **Approuver**, puis **Confirmer la décision**, l’active et archive l’ancien actif dans la même décision. Il n’existe pas une seconde validation d’activation séparée.

Le CSV contient exactement `failures,attempts,hour,unusual_ip,is_anomaly`. Les quatre premières colonnes sont les features; la dernière sert à l’évaluation de la recette courante. Limites : 2 000 000 octets, 20 000 lignes, valeurs entières contrôlées, au moins cinq annotations de chaque classe et quatre vecteurs distincts. Un fichier expérimental à 25/43 features ne peut pas être envoyé tel quel.

Le candidat est refusé à l’approbation si sa référence active a changé ou si sa reconstruction est incompatible. La page peut demander de le réentraîner; cela crée une nouvelle version, ce n’est pas une simple actualisation. Aucune activation automatique n’est autorisée. Une accuracy élevée sur un dataset synthétique ne prouve pas une bonne détection réelle; lire aussi rappel, précision, faux positifs et faux négatifs. L’interface n’affiche pas systématiquement les AP/ROC-AUC des études scientifiques.

[Écran ML historique du Lot6B](captures/lot6b/models-light.png) : les datasets TEST-Lot2 et le modèle v3 appartiennent à la recette isolée, pas à un import effectué dans ce lot.

## 5. Espace ADMIN_HOSP — Administration hospitalière

### 5.1 Tableau de bord hospitalier

Ouvrir **Tableau de bord**. Les cartes présentent les dossiers administratifs, les patients affectés et ceux en attente d’affectation. **Créer un dossier**, **Gérer les affectations** et **Voir les dossiers sans affectation** sont des raccourcis. Les dernières créations et affectations permettent de rejoindre le dossier concerné. Un patient affecté à plusieurs services peut être compté dans plusieurs catégories de la répartition.

Pendant le chargement initial, attendre le résultat; un tiret, un message de chargement ou d’indisponibilité n’est pas un zéro confirmé. Pour relire des modifications faites dans une autre session, revenir à la page ou actualiser le navigateur. Le dashboard n’est pas une promesse de rafraîchissement temps réel.

![Dashboard hospitalier du Lot6B, données fictives historiques](captures/lot6b/ADMIN_HOSP-light.png)

*Figure 2 — Parcours et indicateurs du design validé. Les 57 dossiers et autres nombres visibles appartiennent à la recette isolée historique.*

### 5.2 Créer un dossier administratif

1. Ouvrir **Dossiers administratifs → Créer un dossier**.
2. Renseigner prénom, nom, date de naissance et sexe. L’interface accepte quatre valeurs : Féminin, Masculin, Autre, Non renseigné.
3. Saisir, si nécessaire, des **Informations administratives**; ne jamais y placer de contenu clinique. Pendant la démonstration, utiliser uniquement des informations fictives.
4. Choisir **Enregistrer le dossier**. Une fois le succès confirmé, retrouver le dossier par son nom et noter son identifiant complet.

Le créateur est enregistré depuis le compte authentifié. Il ne se choisit pas dans le formulaire. Les noms sont limités à 80 caractères dans ce formulaire; les informations administratives à 1 000 caractères. Le sélecteur de naissance est borné à partir de 1900 et n’accepte pas une date future. Les limites frontend peuvent être plus strictes que celles de l’API; respecter les champs affichés.

### 5.3 Rechercher, consulter et modifier

1. Saisir un nom, prénom ou identifiant dans le champ de recherche. Le filtre **Affectation** propose Toutes, Affectés ou Sans affectation.
2. Parcourir les pages; la liste indique le total filtré. **Réinitialiser** enlève les filtres.
3. Utiliser **Consulter** pour les seules informations administratives, ou **Actions → Modifier** pour les modifier puis enregistrer.
4. Utiliser **Actions → Affectations** pour gérer les liens du patient.

ADMIN_HOSP peut modifier tous les dossiers administratifs, quel que soit leur créateur. Cette permission ne donne pas accès au dossier médical. Il n’y a pas de bouton de suppression définitive d’un patient. Une recherche vide peut résulter d’un filtre trop restrictif; une erreur ou un refus d’accès n’est pas un résultat vide normal.

### 5.4 Ajouter plusieurs affectations

1. Ouvrir **Affectations** depuis le dossier ou le menu.
2. Dans **Rechercher · Dossier patient**, saisir le nom ou un identifiant; choisir ensuite le dossier dans la liste. Vérifier l’identifiant secondaire en cas d’homonymie.
3. Choisir le type **Médecin** ou **Service**.
4. Rechercher la cible puis la sélectionner. Les cibles déjà actives sont écartées du sélecteur.
5. Choisir **Affecter**, attendre la confirmation et vérifier **Affectations actives**.
6. Répéter l’opération pour chaque médecin/service supplémentaire. Le formulaire ajoute une cible à la fois; il n’existe pas de validation groupée de toutes les cibles.

Les médecins proposés doivent être des comptes autorisés, actifs et synchronisés. Si un médecin manque, demander à ADMIN_SYS de vérifier son compte et son rôle. Les services sont des références préchargées; cette page ne permet pas d’en créer de nouveaux.

### 5.5 Remplacer ou retirer; lire l’historique

- **Actions → Remplacer** prépare le remplacement d’une affectation par une autre cible du même type. Sélectionner la nouvelle cible puis **Enregistrer le remplacement**. **Annuler le remplacement** revient au mode d’ajout.
- **Actions → Retirer** ouvre une confirmation. Vérifier la cible et confirmer pour terminer logiquement l’affectation.
- **Historique des affectations** affiche les liens terminés, avec dates de début et de fin; il ne faut pas les confondre avec les actifs.

Les dates proviennent du backend; aucun champ de rétrodatation n’est proposé ici. Les doublons actifs et les références invalides sont refusés. En cas de modification simultanée par une autre personne, relire les affectations avant de recommencer. Retirer l’affectation d’un médecin lui fait perdre l’accès lors des prochaines requêtes backend, même avec un JWT encore valide; ses anciennes entrées médicales sont conservées. Un autre médecin toujours affecté garde son accès. Le navigateur du médecin retiré peut nécessiter une nouvelle lecture pour constater ce changement; le retrait n’efface pas à distance les pages déjà affichées.

## 6. Espace ASSISTANT — Ses propres dossiers

### 6.1 Tableau de bord et création

Le menu propose **Tableau de bord**, **Dossiers administratifs** et **Affectations**, comme pour ADMIN_HOSP, mais uniquement sur le périmètre du créateur connecté. Le tableau de bord est intitulé **Mon tableau de bord administratif** et compte les **Dossiers créés par moi**.

Pour créer un dossier, suivre les étapes du §5.2. L’identité du créateur est automatiquement celle de l’assistant; une saisie dans les informations administratives ne change pas cette propriété. Les dossiers créés par ADMIN_HOSP ou un autre assistant ne sont pas transférés implicitement.

![Dashboard assistant vide, capture réelle du Lot6B](captures/lot6b/ASSISTANT-light.png)

*Figure 3 — Un état vide est légitime pour un compte sans dossier créé. Ce n’est pas une panne et cela n’autorise pas à consulter les dossiers d’un autre utilisateur.*

### 6.2 Consulter, modifier et affecter

Rechercher et modifier ses dossiers selon le §5.3; gérer leurs médecins/services selon les §5.4–5.5. Les filtres et les totaux côté serveur respectent le créateur avant pagination. Un assistant ne peut ni choisir un autre créateur ni affecter un patient qui ne lui appartient pas.

Si un lien concerne un dossier d’un autre créateur, le backend refuse l’accès même si l’identifiant est connu. Ne pas contourner ce refus par un changement d’URL; demander une prise en charge autorisée par ADMIN_HOSP. L’assistant n’accède jamais au contenu médical et ne peut pas s’attribuer un rôle médecin depuis **Mon compte**.

## 7. Espace MEDECIN — Prise en charge médicale

### 7.1 Dashboard et patients affectés

Le **Tableau de bord médical** présente les affectations actives, les nouvelles affectations actives sur sept jours et les entrées personnelles sur les dossiers encore affectés. Le graphique de rédaction utilise les sept derniers jours en UTC. Ces indicateurs ne représentent pas toutes les entrées de tous les médecins de l’établissement.

1. Choisir **Mes patients**, ou **Ouvrir Mes patients**.
2. Utiliser la recherche par nom, prénom ou identifiant dans la liste autorisée, ordonnée par date d’affectation décroissante.
3. Choisir **Consulter le dossier** pour le patient souhaité.

Une liste vide signifie qu’aucune affectation active n’a été chargée pour ce médecin, ou qu’aucun résultat ne correspond à la recherche. Effacer les filtres et demander au responsable administratif de vérifier l’affectation. Le médecin ne peut pas s’affecter lui-même ni créer le dossier administratif.

![Dashboard médecin du Lot6B, état sans affectation](captures/lot6b/MEDECIN-light.png)

*Figure 4 — L’état vide ne permet aucune consultation hors périmètre; la même interface se remplit avec les affectations autorisées.*

### 7.2 Consulter le dossier et son historique partagé

L’en-tête indique le patient et la date d’affectation. Les rubriques **Médecins** et **Services** présentent les acteurs de la prise en charge présents dans l’historique. **Historique médical** liste les entrées par date de création décroissante, avec type, auteur, date et éventuelle date de modification.

Utiliser **Filtrer le type d’entrée** pour choisir Diagnostic, Prescription, Observation ou Tous les types. Un médecin actuellement affecté peut lire les entrées des autres médecins; cette lecture partagée ne donne pas le droit de les modifier. Les trois autres rôles n’ont pas accès au contenu clinique.

### 7.3 Ajouter un diagnostic, une prescription ou une observation

1. Dans le dossier autorisé, choisir **Ajouter une entrée**.
2. Choisir le **Type d’entrée** : Diagnostic, Prescription ou Observation.
3. Saisir le **Contenu de l’entrée médicale** (obligatoire, au plus 2 000 caractères dans l’interface).
4. Choisir **Enregistrer l’entrée** et vérifier le message de réussite puis la chronologie.

Pendant toute la démonstration, les textes doivent indiquer leur nature fictive et ne constituer aucune consigne médicale réelle. L’auteur est imposé par le compte connecté; aucun champ de choix d’auteur n’est proposé. Une erreur ne permet pas de supposer l’enregistrement effectué : relire l’historique avant une nouvelle saisie afin d’éviter les doublons.

### 7.4 Modifier sa propre entrée

Le bouton **Modifier** apparaît sur une entrée appartenant au médecin connecté. L’ouvrir, corriger le contenu puis choisir **Enregistrer l’entrée**. Le type d’une entrée existante ne peut pas être changé. Il n’existe pas de suppression définitive dans ce parcours.

Le backend vérifie à la fois la propriété de l’entrée et l’affectation encore active. Si l’affectation a été retirée, même l’auteur ne peut plus modifier cette entrée par ce parcours. Un refus peut conduire à l’écran **Dossier médical indisponible** et au lien **Revenir à mes patients**. Ne pas tenter de changer les identifiants du patient ou de l’auteur pour contourner le contrôle.

[Chronologie réelle de recette](captures/lot6b/clinique.png) : elle illustre la lecture partagée et les actions sur les seules entrées personnelles; tous les noms et contenus sont synthétiques historiques.

## 8. Reconnaître une erreur et demander de l’aide

| Situation | Ce qu’il faut faire | Ce qu’il ne faut pas conclure |
| --- | --- | --- |
| Chargement en cours | Attendre; si cela dure, relire la page et noter le contexte sans secret | Qu’un compteur vaut zéro ou qu’une opération est réussie |
| Aucune ligne / filtre vide | Vérifier rôle, critères, pagination et période; réinitialiser si nécessaire | Que toutes les données de l’établissement ont disparu |
| Session expirée / 401 | Revenir à la connexion et utiliser le compte autorisé | Que les droits peuvent être obtenus par une page déjà ouverte |
| Accès refusé / 403 | Vérifier propriété/affectation avec le responsable; conserver le refus comme preuve de contrôle | Qu’il faut contourner la restriction ou élargir les rôles |
| Ressource introuvable / 404 | Vérifier l’identifiant complet et le lien utilisé | Qu’une suppression d’un dossier est nécessaire |
| Conflit / 409 | Relire l’état : doublon, version déjà décidée, référence active changée, synchronisation requise | Qu’un deuxième clic force légitimement l’opération |
| Données invalides / 422 | Corriger les champs, CSV, valeurs ou bornes temporelles | Que la validation doit être désactivée |
| Service d’identité/API indisponible / 503 ou erreur réseau | Contacter l’exploitant avec page, heure, action et message non sensible | Qu’un message local de succès remplace une confirmation backend |

Les messages affichés peuvent être plus génériques que le détail des contrôles. Ne pas transmettre de mot de passe, code TOTP, QR, jeton, contenu médical ou capture de la modale de secret temporaire pour obtenir de l’aide.

## 9. Captures disponibles et documents complémentaires

| Vue du design validé — recette isolée Lot6B | Clair | Sombre |
| --- | --- | --- |
| Connexion Keycloak, champs vides | [Voir](captures/lot6b/keycloak-light.png) | [Voir](captures/lot6b/keycloak-dark.png) |
| ADMIN_SYS | [Voir](captures/lot6b/ADMIN_SYS-light.png) | [Voir](captures/lot6b/ADMIN_SYS-dark.png) |
| ADMIN_HOSP | [Voir](captures/lot6b/ADMIN_HOSP-light.png) | [Voir](captures/lot6b/ADMIN_HOSP-dark.png) |
| ASSISTANT | [Voir](captures/lot6b/ASSISTANT-light.png) | [Voir](captures/lot6b/ASSISTANT-dark.png) |
| MEDECIN | [Voir](captures/lot6b/MEDECIN-light.png) | [Voir](captures/lot6b/MEDECIN-dark.png) |
| Modèles — exemple de test historique, pas l’état permanent | [Voir](captures/lot6b/models-light.png) | [Voir](captures/lot6b/models-dark.png) |

Aucune capture sûre de l’enrôlement/saisie TOTP ou du changement de mot de passe n’est livrée dans cette sélection; les étapes sont décrites textuellement. Les captures ne sont ni fabriquées ni retouchées pour faire croire à un état plus récent.

Pour poursuivre : [démonstration académique](GUIDE_DEMONSTRATION.md), [activation ML manuelle](GUIDE_ACTIVATION_ML.md), [arbitrages à valider](DECISIONS_A_VALIDER.md), [guide de sécurité](guides/SECURITE.md), [ML scientifique et limites](ml_scientific/README.md). Les guides d’installation/maintenance sont destinés à l’exploitant; aucune commande de démarrage ou d’arrêt n’est nécessaire pour lire ce guide.
