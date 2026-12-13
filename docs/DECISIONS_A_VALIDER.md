# PHS-DIA — Sept propositions de conception à valider

**Extraction du Lot8B · état au Lot8D : toutes en attente de décision explicite.**

L’acceptation de la production des SRS/SDD v2.0 au commit `fd70300` ne vaut pas approbation des modifications proposées. Les recommandations ci-dessous sont des avis pour l’arbitrage; elles ne modifient ni les exigences, ni le code, ni la pile. Les identifiants P-01 à P-07 sont ceux du [registre original](design/DECISIONS_ET_ECARTS.md), conservé intact. Les exigences initiales restent dans le [SRS v1.0](specifications/SRS_PHS-DIA_v1.0.pdf).

## Tableau de décision

| ID | Objet | Statut actuel | Décision utilisatrice |
| --- | --- | --- | --- |
| P-01 | Garantie d’intégrité et modèle de menace | En attente | À renseigner explicitement |
| P-02 | Expiration de jeton et renouvellement SSO | En attente | À renseigner explicitement |
| P-03 | Signification du statut de dataset importé | En attente | À renseigner explicitement |
| P-04 | Réconciliation IAM/PostgreSQL durable | En attente | À renseigner explicitement |
| P-05 | Qualification des performances | En attente | À renseigner explicitement |
| P-06 | Administration IAM, TLS et vulnérabilités HIGH | En attente | À renseigner explicitement |
| P-07 | Éventuelle étude de volume relatif en observation | En attente | À renseigner explicitement |

## P-01 — Préciser la garantie d’intégrité des journaux

**Exigences/sections :** EF-37, ENF-08; SDD v1 §4.3; registre D-10. L’exigence de protection contre les modifications non autorisées demeure; la sortie « Logs inviolables » est ambiguë.

**Situation actuelle :** chaînage SHA-256 et protections/triggers PostgreSQL, vérifiés pendant les recettes. Le propriétaire de la base disposant de privilèges DDL reste dans un modèle de menace différent; aucune ancre externe n’est implémentée.

**Proposition originale :** Reformuler la sortie absolue « logs inviolables » d’EF-37 selon le modèle de menace, et définir un ancrage externe si menace DBA

**Justification :** une garantie absolue serait invérifiable et plus large que les mécanismes réellement présents. Détecter une altération sous des droits applicatifs n’équivaut pas à résister à un administrateur de base capable de modifier les protections et les empreintes.

**Conséquence :** préciser la rédaction et les tests d’acceptation; si la menace DBA est incluse, concevoir une preuve/ancre indépendante et son exploitation. Cela nécessiterait une autorisation de développement distincte, pas une simple nouvelle phrase déclarant l’existant conforme.

**Recommandation soumise à décision :** approuver une clarification bornée de la garantie tout en conservant l’énoncé initial en historique; traiter un éventuel ancrage externe comme un travail séparé. **Aucune approbation enregistrée ici.**

## P-02 — Clarifier les sessions et le renouvellement des jetons

**Exigences/sections :** EF-03, EF-06; SRS v1 §3.1/M1; SDD v1 §4.1; registre de proposition P-02.

**Situation actuelle :** FastAPI refuse un jeton expiré/invalide. L’adaptateur Keycloak peut renouveler l’access token tant que la session SSO l’autorise; si le renouvellement échoue, PHS-DIA nettoie la session locale et propose la reconnexion. EF-06 v1 peut se lire comme une reconnexion nécessaire à chaque expiration d’access token.

**Proposition originale :** Clarifier EF-06 : access token expiré refusé, renouvellement OIDC autorisé si SSO valide, reconnexion si renouvellement impossible

**Justification :** distinguer durée d’un jeton d’accès, validité du renouvellement et durée de session SSO; éviter une contradiction entre texte et comportement sécurisé déjà réalisé.

**Conséquence :** préciser le critère d’acceptation et la terminologie; conserver les tests de refus, renouvellement, session inactive/maximale et déconnexion. Cette clarification n’autorise pas une prolongation illimitée des sessions ni une suppression des vérifications JWT/MFA.

**Recommandation soumise à décision :** retenir la clarification, avec durées/politiques documentées et sans les modifier dans ce lot. **Aucune approbation enregistrée ici.**

## P-03 — Définir le statut « importé » d’un dataset

**Exigences/sections :** EF-49, sortie « Dataset enregistré, statut importé »; SDD v1 §3.1 Dataset.status et §5.2; registre P-03.

**Situation actuelle :** le dataset est persisté avec identifiant, nom, taille, date, importateur et samples. La présence dans **Datasets importés** représente une réussite d’import. Aucune colonne de statut de dataset n’est présente; les états Entraîné/Actif/Archivé/Rejeté sont ceux des modèles et ne doivent pas être prêtés aux datasets.

**Proposition originale :** Clarifier « statut importé » d’EF-49 : état dérivé de l’existence ou nouveau champ persistant

**Justification :** éviter de décrire un champ SQL ou un cycle de vie qui n’existe pas. Une liste d’imports réussis peut suffire au besoin actuel; de futurs imports asynchrones pourraient nécessiter davantage d’états.

**Conséquence :** soit formaliser l’état dérivé sans migration, soit spécifier un nouveau champ, ses transitions, erreurs et migration. Aucun ajout de colonne n’est effectué au Lot8D.

**Recommandation soumise à décision :** privilégier pour le périmètre actuel une clarification de l’état dérivé de la persistance réussie, et réserver un cycle persistant à un besoin ultérieur explicite. **Aucune option approuvée ici.**

## P-04 — Concevoir une réconciliation durable Keycloak/PostgreSQL

**Exigences/sections :** EF-07 à EF-11, notamment EF-08; SDD v1 §3.2 module users et §4; registre D-07/P-04.

**Situation actuelle :** plusieurs compensations sont implémentées. En cas d’échec connu, le compte peut être marqué non synchronisé et ne plus obtenir l’accès applicatif; un réenregistrement opérateur est prévu. Les pannes au mauvais moment, notamment une confirmation PostgreSQL impossible après succès IAM, ne disposent pas d’une reprise durable complète prouvée. Détecter une désynchronisation ne constitue pas à lui seul une réconciliation persistante.

**Proposition originale :** Définir une stratégie de réconciliation IAM/app persistante avec reprise et responsabilité opérateur

**Justification :** deux systèmes distincts ne partagent pas une transaction PostgreSQL unique; il faut contrôler les échecs partiels au-delà de la durée de la requête initiale.

**Conséquence :** nouvelle conception d’état/reprise, idempotence et suivi opérateur, tests d’interruption et procédures de traitement; migrations ou tâches éventuelles à évaluer. Aucune file/outbox ou tâche de reprise n’est annoncée comme implémentée.

**Recommandation soumise à décision :** autoriser un lot spécifique de conception/implémentation avant d’étendre le périmètre de service. Conserver entre-temps les restrictions et procédures actuelles sans les appeler une solution durable complète. **Aucun développement autorisé par ce document.**

## P-05 — Qualifier les performances aux volumes cibles

**Exigences/sections :** ENF-01 dashboard <2 s à 100 000 logs; ENF-02 API CRUD simple <500 ms; ENF-03 batch<5min pour100 000 événements; SRS v1 §3.3.1; registre D-06/P-05.

**Situation actuelle :** mesures locales progressives et analyse de règles sur100 000 événements documentées (169,33 s dans la preuve du Lot7). Cela ne qualifie pas toutes les conditions navigateur, CRUD, concurrence, volume et batch incluant l’inférence ML. Aucun actif permanent n’existait dans la recette de référence.

**Proposition originale :** Définir campagne ENF à volume cible, scénarios et critères statistiques

**Justification :** une durée de traitement de règles ne démontre ni le temps d’affichage complet d’un dashboard ni les latences de toutes les opérations. Les volumes et percentiles doivent être définis avant de conclure.

**Conséquence :** réserver un environnement de mesure isolé, données synthétiques, budget de ressources, échauffement, répétitions, concurrence et protocole statistique; ne pas polluer la base permanente. Les critères initiaux restent visibles et ne sont pas abaissés pour déclarer une conformité.

**Recommandation soumise à décision :** approuver la préparation d’une campagne bornée, puis autoriser séparément son exécution. Ne pas considérer les ENF entièrement validées à ce jour. **Aucun test de charge nouveau ni conformité nouvelle ici.**

## P-06 — Administration IAM durable, TLS et traitement des HIGH

**Exigences/sections :** EI-14/H-05 (HTTPS), ENF-07 (sécurité), ENF-09 (moindre privilège), SDD v1 §4/§6; registres D-02, D-08, D-09/P-06.

**Situation actuelle :** déploiement limité à HTTP loopback `localhost:8080`; qualification TLS réalisée seulement sur pile isolée. Le realm master ne possède pas d’administrateur permanent; les identités de récupération temporaires autorisées ont été supprimées. Le service account phs-api n’a pas realm-admin. Des avis HIGH de dépendances subsistent. La mitigation JVM Base64 est provisoire, vérifiée au Lot7, et ne corrige pas tous les avis du JDK ou des bibliothèques Java.

**Proposition originale :** Définir l’administration IAM durable, la qualification TLS et le traitement des HIGH avant tout autre périmètre

**Justification :** le développement local accepté ne vaut pas une autorisation d’exposition publique ou un déploiement hospitalier; l’administration/reprise et la réduction du risque doivent être soutenables dans la durée.

**Conséquence :** arbitrer un accès IAM d’administration sous moindre privilège, sa protection et sa récupération, puis qualifier certificats, proxys et dépendances sur le périmètre visé. Toute création d’identité privilégiée, modification des secrets/MFA, mise à jour de dépendance ou exposition demeure soumise à un travail explicitement autorisé. Ne pas donner realm-admin à phs-api pour faciliter l’exploitation.

**Recommandation soumise à décision :** maintenir strictement le local actuel et traiter ces points avant toute extension. La proposition regroupe plusieurs chantiers à planifier; elle n’autorise pas automatiquement une nouvelle récupération administrative ou un déploiement externe. **Aucune approbation ni opération IAM dans ce lot.**

## P-07 — Éventuelle observation de la règle de volume relatif

**Exigences/sections :** EF-38; SDD v1 §5.5, volume supérieur à3× la moyenne, WARNING; registre D-01/P-07 et étude Lot7.

**Situation actuelle :** arbitrage utilisateur déjà pris : **au moins 10 tentatives LOGIN/LOGIN_ERROR en dix minutes, sévérité Haute**. Ce seuil fixe reste en vigueur. Ce n’est pas une conformité au seuil relatif et à la sévérité proposés dans le SDD v1.

**Proposition originale :** Décider d’une nouvelle étude de seuil relatif en observation uniquement

**Justification :** une référence par compte pourrait mieux refléter certains volumes habituels, mais un faible historique, des périodes actives rares et une dérive peuvent entraîner d’autres erreurs. Aucun gain scientifique universel n’est démontré.

**Conséquence :** si une étude est autorisée, préciser le calcul causal avant mesure : fenêtre courante glissante 10 min; historique 30 j, fenêtres historiques actives 10 min alignées et non chevauchantes; exclusion du courant/futur; minimum 20 fenêtres; dépassement strict de 3× la moyenne; repli fixe si historique insuffisant. Observer sans activer ni modifier les règles d’alerte. Une éventuelle mise en service demanderait une décision distincte après résultat.

**Recommandation soumise à décision :** différer ce chantier tant que la priorité est la livraison documentaire; conserver le fixe déjà accepté. Si la proposition est retenue, autoriser uniquement une observation bornée, pas l’activation de la règle relative. **Le seuil actuel reste inchangé.**

## Enregistrement ultérieur des arbitrages

Pour chaque P-01..P-07, noter : décision explicite (acceptée, refusée, différée ou demande de précision), date, périmètre autorisé et conséquences documentaires/de développement. Les recommandations ci-dessus ne remplissent pas ces champs. Toute mise à jour du SRS/SDD ou du produit doit conserver l’historique et les preuves; aucune exigence incomplète ne doit disparaître par simple reformulation.

Références : [registre original](design/DECISIONS_ET_ECARTS.md), [validation du Lot8B](DESIGN_DOCUMENTATION_VALIDATION.md), [rapport de recette finale](FINAL_ACCEPTANCE_REPORT.md), [déploiement permanent et risques](PERMANENT_DEPLOYMENT_VALIDATION.md), [SRS v2](specifications/SRS_PHS-DIA_v2.0.md), [SDD v2](specifications/SDD_PHS-DIA_v2.0.md).
