# Sécurité et écarts connus

[Documentation](../README.md) · [API](API_PERMISSIONS.md) · [Recette permanente](../PERMANENT_DEPLOYMENT_VALIDATION.md)

## Contrôles effectivement présents

Le login est confié à Keycloak 26.8.2, Authorization Code + PKCE S256; TOTP obligatoire pour ADMIN_SYS et ADMIN_HOSP. La configuration d’import prévoit un access token de cinq minutes et une session SSO de 30 minutes d’inactivité / huit heures maximum. Ces durées ne dispensent pas des contrôles de révocation. Les nouveaux comptes reçoivent un mot de passe temporaire et les administrateurs doivent s’enrôler au MFA.

[security.py](../../backend/app/core/security.py) impose RS256, clé JWKS liée à `kid`, issuer, audience, `exp`, `iat`, `sub`, `azp`, `typ`, et valide `nbf` lorsqu’il est présent. Il exige le client frontend attendu, le type Bearer, une seule des quatre fonctions métier et un sujet UUID. L’introspection vérifie la session côté Keycloak; le profil applicatif doit être actif, synchronisé et de rôle cohérent. Une indisponibilité IAM produit un refus de service 503; elle n’ouvre pas les accès. Les changements de rôle et désactivations révoquent les sessions, complétés par la vérification locale.

Les jetons React restent en mémoire. Le stockage de préférences ou des paramètres transitoires OIDC ne doit pas être décrit comme un stockage durable d’access/refresh tokens. Le logout est propagé entre onglets; le contenu clinique est nettoyé après un refus détecté. Une page inactive ne garantit pas l’effacement immédiat des données déjà vues. Les restrictions de ressources sont dans l’API, pas seulement dans la navigation React.

Nginx écrase les en-têtes d’IP transmis par le client. Keycloak et Uvicorn ne font confiance qu’au proxy `.247.10` de la révision permanente. Loopback/NAT/Docker limitent l’identification d’un poste individuel. Le proxy ne publie ni Admin REST, ni console Keycloak, ni les ports PostgreSQL/backend. Il limite les tailles de requêtes et ajoute Referrer-Policy, nosniff et SAMEORIGIN; les réponses `/api/` portent `Cache-Control: no-store`. Aucun ensemble exhaustif de protections OWASP ou conformité réglementaire n’est revendiqué.

Le mécanisme Bearer de l’API ne dépend pas d’un cookie applicatif automatiquement envoyé; le risque CSRF métier diffère d’une authentification cookie. Le flux IAM utilise néanmoins les cookies et contrôles OIDC natifs. React rend le contenu comme texte; les tests ont couvert des contenus d’injection synthétiques. Il ne faut pas introduire de HTML non nettoyé.

## Administration IAM et compte de service

Le service account `phs-api` dispose de `manage-users`, `view-realm` et `view-events`, sans `realm-admin`. Le scope intégré `kc-admin-api` est optionnel sur le client et explicitement demandé par le backend pour un **nouveau** jeton. Il génère l’audience `http://localhost:8080/iam/admin/realms/phs-dia`. Un jeton sans ce scope reçoit 401; avec scope et droits de lecture, `/events` répond 200; une création de rôle realm hors droits reçoit 403. Ne pas désactiver le contrôle d’audience.

L’outil [audit/provision.py](../../backend/app/modules/audit/provision.py) reçoit un jeton administratif autorisé sur stdin, ajoute idempotemment le scope et le seul rôle `view-events`, puis vérifie la lecture. Il préserve les droits préexistants nécessaires à la gestion des comptes. Ce jeton privilégié n’est pas celui d’un utilisateur applicatif ADMIN_SYS. Ne jamais le copier dans un rapport, une commande en clair, une capture ou Git.

La console et l’Admin REST ne sont pas accessibles par l’URL publique Nginx. Les opérations de configuration IAM nécessitent une session administrative autorisée depuis le réseau interne, sans ouvrir ces interfaces sur Internet.

## Récupération administrative

Le realm `master` permanent ne contient **aucun administrateur permanent**. Les identités de récupération des Lots7B.1/7B.2 ont été supprimées, sessions invalidées et absence vérifiée. Un rôle ADMIN_SYS de PHS-DIA ne donne pas automatiquement l’administration Keycloak.

Une future récupération doit être planifiée : sauvegardes et restauration de contrôle valides, arrêt de tous les nœuds Keycloak ciblés, puis procédure officielle avec les mêmes options base/hostname que le serveur. L’autorisation déjà accordée concernait la récupération contrôlée de ce déploiement; ce guide n’exécute aucune nouvelle récupération. [Procédure Keycloak](https://www.keycloak.org/server/bootstrap-admin-recovery).

Exemple de syntaxe officielle, uniquement pendant une fenêtre autorisée; `PHS_RECOVERY_PASSWORD` doit être fourni par un moyen local protégé et ne pas être enregistré dans le dépôt :

```bash
# Le projet et les fichiers Compose doivent être ceux de la cible sauvegardée.
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml stop keycloak
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml run --rm --no-deps -e PHS_RECOVERY_PASSWORD keycloak bootstrap-admin user --username phs-recovery-local --password:env PHS_RECOVERY_PASSWORD --no-prompt
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml start keycloak
```

Le Lot7 a validé cette procédure par un conteneur de récupération avec les mêmes options IAM. La variante Compose ci-dessus est une transcription des options existantes, non rejouée au Lot8A. Après les seules opérations autorisées, déconnecter puis supprimer l’identité temporaire via Admin REST. **Le logout invalide son propre jeton** : obtenir un nouveau jeton avant DELETE, ou utiliser une autre identité administrative autorisée. Vérifier ensuite comptes et sessions résiduels sans écrire directement dans les tables IAM. Retirer les secrets temporaires du shell et les protéger hors Git jusqu’à leur suppression contrôlée.

## Journalisation et secrets

`user_audit` trace acteur, action, cible, date, IP et résultat. Aucun contenu de diagnostic/prescription/observation, mot de passe, token ou secret MFA n’est attendu dans ces traces. La normalisation Keycloak utilise une liste blanche et ignore `details`. Les refus anonymes ou JWT invalides ne constituent pas tous un événement métier chaîné.

Les triggers interdisent les modifications ordinaires de `user_audit` et la chaîne SHA-256 est vérifiable; un administrateur PostgreSQL peut modifier schéma et protections. Il n’y a pas d’ancrage externe. Les logs d’accès Nginx sont désactivés pour éviter les paramètres OIDC sensibles. La configuration d’import retient les événements Keycloak 30 jours. Le SDD prévoit opérationnels 30 jours, sécurité un an, audit cinq ans; il n’existe pas de purge/archivage PostgreSQL automatique démontrant cette politique. Ne pas supprimer des segments chaînés sans procédure et ancrage dédiés.

## Risques et écarts conservés

| Sujet | État / limite |
| --- | --- |
| Images et JAR | Avis HIGH résiduels, pas tous qualifiés comme exploitables ou inexploitables. Scans et périmètres exacts dans le rapport permanent; aucun audit relancé dans le Lot8A |
| JVM | `-XX:-UseBASE64Intrinsics` confirmé actif sous OpenJDK 21.0.13.1. Contournement ciblé, pas correctif complet du JDK |
| Pip | Retiré du runtime après installation et `pip check`; les risques de la chaîne de construction restent distincts |
| Réconciliation IAM/PostgreSQL | Compensation de création et statut « Synchronisation requise » présents; pas de file durable complète de réconciliation. Réenregistrer le profil depuis un autre ADMIN_SYS après diagnostic; une simple alerte de désynchronisation n’est pas une réparation |
| Règle volume | ≥10 tentatives sur dix minutes, Haute. Le SDD propose >3× moyenne, WARNING; règle relative non activée, arbitrage utilisateur documenté |
| Horaires | LOGIN hors `[08:00,18:00[` UTC, Moyenne; l’ancienne mention avant 05 h/Faible est historique |
| ML | Aucun modèle permanent actif; scores synthétiques et benchmarks ne qualifient pas un contexte hospitalier. Les 25/43 features et XGBoost expérimentaux ne sont pas le contrat livré |
| Performance | ENF-01 dashboard <2 s / 100 000 logs non entièrement qualifiée; ENF-02 CRUD <500 ms non établie pour toutes conditions; ENF-03 <5 min mesurée pour règles seules, sans modèle actif |
| TLS et exploitation | HTTP loopback livré; HTTPS requis par EI-14 pour déploiement réel, déjà testé seulement sur isolé. Pas de certification hospitalière |

Aucune nouvelle correction de ces écarts n’est intégrée au Lot8A. Les figures SDD et la documentation scientifique complète feront l’objet de phases distinctes.
