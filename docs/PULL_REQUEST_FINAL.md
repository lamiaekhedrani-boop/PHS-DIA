# Finaliser PHS-DIA : application sécurisée locale et dossier de livraison

## Résultat

`main` contient le socle frontend initial. Cette branche apporte les quatre espaces connectés et la chaîne complète React → FastAPI → PostgreSQL/Keycloak, ainsi que les autorisations, l’audit et les documents de livraison. Un dossier créé par un assistant est limité à ce créateur; un médecin n’accède au contenu clinique que tant que son affectation est active et ne modifie que ses propres entrées.

L’application est recettée **en développement local avec données fictives**, sous la révision `phs-dia-dev-7b2` sur http://localhost:8080. Cette PR ne constitue pas une mise en production hospitalière ni une exposition publique. Elle ne fusionne pas les branches expérimentales ML.

## Contenu

- OIDC Authorization Code/PKCE S256, TOTP administrateurs, contrôles JWT/session et RBAC/ABAC backend.
- Comptes/rôles, dossiers administratifs, affectations multiples/historiques et clinique partagée avec propriété des modifications.
- Collecte Keycloak/déduplication, audit protégé et filtré/paginé, alertes/acquittement, agrégats de sécurité et UI/UX Digital Health claire/sombre/système.
- Pipeline applicatif Isolation Forest à quatre features, candidats versionnés et approbation explicite. **Aucun modèle actif sur le permanent de référence**; règles seules, seuil fixe ≥10 tentatives/10min.
- Configuration locale Keycloak 26.8.2 par overlay, migrations jusqu’à0009_security_views, préservation des volumes et procédures de sauvegarde/restauration/rollback.
- SRS/SDD v2 éditables/PDF, UML, guides techniques/utilisateur, six études scientifiques, scénario principal/secours et sept propositions encore à arbitrer.

## Validation et preuves

Les preuves des Lots 1–7 sont réutilisées : dernier bilan isolé 22 tests backend/11 frontend, lint, TypeScript, builds et Alembic check; recette permanente ciblée quatre rôles/MFA/ABAC, collecte, intégrité et persistance après redémarrage. Les tests ML légers historiques sont limités aux environnements de recette, aucun entraînement permanent effectué.

Les Lots 8 sont documentaires. Le code applicatif est inchangé depuis 50ad8e1; aucune nouvelle recette sur le permanent n’est annoncée. Les contrôles finaux portent sur fichiers, liens, versions, secrets dans les blobs/messages accessibles et préservation des branches/worktrees. La CI distante de cette PR est à constater après sa création, pas déclarée réussie par anticipation.

- [Bilan global et exigences](https://github.com/lamiaekhedrani-boop/PHS-DIA/blob/feat/application-finalization/docs/FINAL_PROJECT_REPORT.md)
- [Checklist de livraison](https://github.com/lamiaekhedrani-boop/PHS-DIA/blob/feat/application-finalization/docs/RELEASE_CHECKLIST.md)
- [Recette permanente de référence](https://github.com/lamiaekhedrani-boop/PHS-DIA/blob/feat/application-finalization/docs/PERMANENT_DEPLOYMENT_VALIDATION.md)
- [Index et guides](https://github.com/lamiaekhedrani-boop/PHS-DIA/blob/feat/application-finalization/docs/README.md)

## Réserves à conserver en revue

La synthèse des 53 EF maintient46 satisfaites dans leur périmètre local recetté, six partielles et un écart SDD accepté. Les limites restantes sont : aucun ML actif permanent; démonstration personnelle à effectuer; performances 100 000 événements non entièrement qualifiées; réconciliation IAM/PostgreSQL partielle; HIGH/JVM provisoire; rétention/ancrage et administration IAM durable incomplets; HTTP loopback local. Les résultats ML synthétiques/publics ne démontrent aucune efficacité hospitalière réelle.

Les sept propositions SRS/SDD restent en attente : garantie d’intégrité, expiration/renouvellement, statut importé, réconciliation durable, qualification des performances, IAM/TLS/HIGH et éventuelle observation du volume relatif. Elles ne sont pas approuvées par la fusion du dossier documentaire sans décision explicite.

La PR nº4 frontend MVP, toujours ouverte lors de l’audit, recouvre des changements déjà présents dans l’ascendance de cette branche. Décider de son traitement séparément; aucune fermeture/fusion automatique. Les données brutes volumineuses, sauvegardes sensibles, secrets locaux et modèles expérimentaux ne sont pas joints. Les archives scientifiques légères sont des preuves historiques avec leurs limites de reproductibilité.

## Périmètre de revue proposé

Vérifier les écarts/réserves, la sécurité, les parcours des quatre rôles, les migrations et les procédures locales; consulter le guide utilisateur et les preuves scientifiques. L’overlay est requis pour la révision permanente26.8.2 : le Compose générique conserve encore26.6.4. Cette PR ne demande ni démarrage de cette configuration générique sur le volume migré, ni activation d’un modèle, ni suppression de données.
