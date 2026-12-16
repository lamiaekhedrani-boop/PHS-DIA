# PHS-DIA — Recette finale et préparation de la mise en service

**Décision de déploiement en attente.** Point de départ `1a6f028`, branche `feat/application-finalization`. Les recettes utilisent la pile isolée et le volume `phs-dia-lot2_postgres-data`. Le projet permanent `phs-dia-dev` est inventorié en lecture seule. Le modèle actif de la recette est Isolation Forest v3. Aucune étude scientifique supplémentaire.

Références [SRS](specifications/SRS_PHS-DIA_v1.0.pdf), [SDD](specifications/SDD_PHS-DIA_v1.0.pdf), [collecte](KEYCLOAK_AUDIT_VALIDATION.md), [détection et ML](DETECTION_ML_VALIDATION.md), [audit](AUDIT_ALERTS_DASHBOARD_VALIDATION.md), [métier](BUSINESS_MODULES_VALIDATION.md), [sécurité](SECURITY_VALIDATION.md), [interface et thème](UI_UX_FINALIZATION.md). L’audit initial est disponible dans le worktree de développement principal. Les résultats de lots précédents restent identifiés comme tels. Le rapport d’un Lot 0 distinct n’a pas été retrouvé. L’audit initial et le suivi couvrent le point de départ.

## A — Résultats et risques

- Recette Chromium intégrée des lots 3 à 5 réussie en 78 s, incluant OIDC PKCE S256, enrôlement TOTP, quatre rôles, révocation après désactivation et changement de rôle, déconnexion multi-onglets, règles d’accès clinique, journaux et alertes. La requête suivante avec l’ancien jeton a reçu 401 en 18 ms dans cette exécution locale. Cette mesure ne borne pas un déploiement distribué.
- Sur Keycloak testé avec 15 s de durée du jeton, lecture initiale 200, jeton expiré 401, jeton renouvelé 200. La seconde connexion dans un contexte neuf a passé le formulaire OTP du compte déjà enrôlé. Avec 8 s d’inactivité et 90 s de durée maximale, le renouvellement a reçu 400 et l’interface est revenue à l’accès protégé.
- Les tests backend couvrent la mauvaise signature, les jetons malformés et expirés, l’émetteur, l’audience, le client, le rôle, les dates JWT et l’échec JWKS. La durée maximale a été testée avec 8 s de maximum et 90 s d’inactivité, suivies d’un retour à l’accès protégé et d’une lecture 401. Le premier test exigeait à tort une réponse de renouvellement même lorsque l’iframe Keycloak invalidait d’abord la session. La relance a vérifié les états finaux. Les durées du realm isolé ont été remises à leurs valeurs capturées. Une clé RS256 temporaire est devenue active, un jeton signé avec son `kid` a été accepté par FastAPI, puis la clé active d’origine a été vérifiée après retrait de la clé de test. Aucune modification MFA. [Guide Keycloak 26.6.4](https://www.keycloak.org/docs/26.6.4/server_admin/index.html).
- À l’arrêt contrôlé de Keycloak isolé, `/health` et l’appel à la dépendance d’introspection ont répondu 503. Après redémarrage, `/health` est revenu à 200. Aucun compte permanent n’a participé au test.
- **Cohérence IAM/DB.** Une réponse tardive de Keycloak ou une confirmation PostgreSQL incertaine pouvait laisser un profil présenté comme synchronisé. Une erreur IAM marque maintenant le compte à réconcilier même pour une modification de profil. Une erreur de commit après IAM déclenche une tentative de mise en quarantaine locale et d’audit dans une nouvelle transaction, puis une erreur 503 explicite. Si PostgreSQL reste indisponible, un événement serveur identifie l’opération à réconcilier. Les tests injectent l’échec via les interfaces du service. La reprise durable entre deux systèmes, notamment après perte d’accusé de réception d’une création distante, reste à concevoir. Le réenregistrement du profil et du rôle reste la procédure opérateur de réconciliation.
- **Scores et alertes.** Score enregistré = opposé de `decision_function`, seuil zéro, alerte ML pour un score strictement positif. Une règle produit sa propre alerte, même lorsque la décision ML est négative. La sonde SQL a retrouvé **21 événements** avec score sous seuil et origine règle seule, tous associés à v3, hors fixtures d’affichage du Lot 3. La génération contrôlée a produit trois alertes dans la transaction ensuite annulée.
- **Adresses IP.** Le navigateur atteint Nginx sur la boucle locale. Nginx transmet son adresse cliente observée. Keycloak et Uvicorn limitent la confiance au proxy configuré. Le collecteur stocke l’adresse remontée par Keycloak. En boucle locale, Docker peut transformer l’adresse en passerelle privée et un NAT peut regrouper plusieurs clients. L’adresse n’est pas une identité. Avant exposition, vérifier le chemin exact et configurer explicitement chaque proxy de confiance.

## Règle de volume proposée

Le SRS demande la détection d’une multiplication des tentatives. Le SDD décrit un seuil relatif à la moyenne. La règle actuelle compte les `LOGIN` et `LOGIN_ERROR` persistés du sujet connu sur `[t−10 min, t]` et déclenche à partir de dix. Aucun changement du routage de détection.

La sonde de recette `test_relative_volume_study.py` compare la règle fixe à des créneaux UTC ancrés à l’heure pleine puis toutes les dix minutes. Elle ne retient que les créneaux historiques **complets** et actifs dans `[t−30 jours, t−10 min[`. Les créneaux qui coupent une des bornes sont écartés. La fenêtre courante glissante inclut l’événement courant et sa borne inférieure. Les entrées sont des tentatives dédupliquées d’un même sujet. Avec au moins vingt créneaux, comparaison stricte `courant × nombre_de_créneaux > 3 × somme_historique`. Avec moins de vingt, retour au seuil fixe. La moyenne d’une population de créneaux actifs retenue vaut au moins 1. Une population vide suit le repli et la division est évitée.

| Cas déterministe | Règle fixe | Proposition |
| --- | --- | --- |
| 20 créneaux à 1 tentative, courant à 3 | Non | Non, égalité |
| 20 créneaux à 1 tentative, courant à 4 | Non | Oui |
| 20 créneaux à 5 tentatives, courant à 10 | Oui | Non |
| 19 créneaux actifs, courant à 10 | Oui | Oui, repli |
| Nouveau compte à 9 tentatives | Non | Non, repli |

Les trois tests vérifient seuils, repli et bornes sans utiliser d’informations futures. Les exemples démontrent qu’un compte peu actif peut alerter dès quatre tentatives et qu’un compte très actif peut cesser d’alerter à dix. Ils ne mesurent aucun taux réel de faux positifs. Recommandation — garder le seuil fixe et mesurer en mode observation, avec validation explicite du protocole et du traitement des comptes atypiques avant activation.

## Mesures locales progressives

Machine observée avec 14 Gio RAM, environ 10 Gio disponibles et swap inutilisé au départ. Mesures séquentielles, backend et PostgreSQL locaux, un thread BLAS/OMP pour la sonde. Percentiles par rang supérieur. Les séries de 100 et 1 000 événements sont synthétiques, datées dans une période libre et annulées. Aucun essai destructif.

| Mesure | Répétitions | P50 | P95 | Maximum |
| --- | ---: | ---: | ---: | ---: |
| GET patients paginé, huit lignes parmi 66, HTTP et IAM inclus | 10 | 24 ms | 26 ms | 26 ms |
| GET dossier clinique complet, HTTP et IAM inclus | 10 | 40 ms | 44 ms | 44 ms |
| Agrégat SQL pour 100 événements | 20 | 3,01 ms | 4,83 ms | 9,80 ms |
| Agrégat SQL pour 1 000 événements | 20 | 4,73 ms | 5,38 ms | 5,39 ms |
| Inférence v3, premier appel du processus | 1 | 378,61 ms | — | 378,61 ms |
| Inférence v3, appels suivants | 20 | 17,76 ms | 19,46 ms | 20,09 ms |
| Détection et écritures d’alertes annulées | 20 | 27,80 ms | 30,25 ms | 30,38 ms |
| Collecte sur corpus courant, une ligne nouvelle | 1 | 757,41 ms | — | 757,41 ms |

Instantané pendant la recette, CPU et mémoire approximatifs — PostgreSQL 8,81 % / 81,8 Mio, Keycloak 1,60 % / 731,1 Mio, backend 94,41 % / 281,6 Mio, Nginx 0 % / 8,15 Mio. Les mesures ne représentent pas un pic ni une moyenne. L’agrégat SQL ne mesure pas le temps de rendu du dashboard. Une mesure de rechargement Chromium avec session SSO sur chaque dashboard donne 1 468 ms ADMIN_SYS, 2 810 ms ADMIN_HOSP, 1 470 ms ASSISTANT et 1 453 ms MEDECIN. Le dashboard hospitalier dépasse 2 s sur ce seul échantillon. L’accès, les appels backend et les données de recette font partie de la mesure. Il n’y a pas assez d’observations par rôle pour publier un percentile navigateur. Les objectifs ENF-01 et ENF-03 portent sur 100 000 événements, volume non atteint ici. ENF-02 est documenté seulement pour la lecture paginée mesurée. Extrapolation linéaire à 100 000 à proscrire, notamment pour l’inférence ligne par ligne.

## Traçabilité des 53 exigences fonctionnelles

**R** indique une preuve rejouée dans ce lot, **H** un résultat de recette antérieure, **P** une validation partielle. Chaque statut est borné à l’environnement isolé et à la couverture indiquée. Les codes de preuve renvoient aux rapports du haut de page. **C7** est le scénario `frontend/integration/auth.mjs` avec options Lots 3 à 5. **U7** regroupe les tests backend et sondes du lot.

| Exigence SRS | Implémentation | Test, résultat et preuve | Statut |
| --- | --- | --- | --- |
| EF-01 — Connexion via Keycloak | `auth / session` | C7, requête code et défi S256 | R |
| EF-02 — Déconnexion | `auth / session` | C7, accès protégé dans deux onglets après logout | R |
| EF-03 — Validation du JWT | `core/security` | U7 et C7, JWT invalides refusés | R |
| EF-04 — MFA pour Admin système et Admin hospitalier | `realm Keycloak` | C7 et recette session, enrôlement puis OTP | R |
| EF-05 — Redirection des utilisateurs non authentifiés | `ConnectedWorkspace` | C7, redirection OIDC et accès anonyme 401 | R |
| EF-06 — Gestion des sessions expirées | `auth/session` | Recettes session, expiration, renouvellement et inactivité | R |
| EF-07 — Création de compte | `users / Keycloak` | C7, création 201 et première connexion | R |
| EF-08 — Modification de compte | `users/service` | C7 profil et U7 panne de commit. Reprise durable ouverte | P |
| EF-09 — Désactivation de compte | `users/status` | C7, ancien jeton 401 | R |
| EF-10 — Déblocage de compte | `users/status` | C7, compte réactivé et ancien jeton toujours rejeté | R |
| EF-11 — Attribution de rôle | `users / Keycloak` | C7, changement de rôle et refus de la session précédente | R |
| EF-12 — Consultation des rôles | `UsersPage` | Lot 5, rôles affichés et rapprochés du contrôle backend | H |
| EF-13 — Création d'un dossier administratif patient | `patients` | C7, formulaire assistant et API hospitalière | R |
| EF-14 — Modification d'un dossier administratif | `patients/service` | C7, propriétaire autorisé, refus croisés | R |
| EF-15 — Consultation des patients (Admin hospitalier) | `patients/repository` | C7, nom, prénom, UUID et neuf résultats paginés | R |
| EF-16 — Consultation des dossiers créés (Assistant) | `patients/service` | C7, deux assistants, périmètres distincts | R |
| EF-17 — Consultation des informations administratives | `patients/schemas` | C7, lecture et vérification de projection administrative | R |
| EF-18 — Consultation des affectations d'un patient | `assignments` | C7, historique autorisé et refus hors périmètre | R |
| EF-19 — Affectation d'un patient à un ou plusieurs services | `assignments/service` | C7, deux services et collision concurrente 201/409 | R |
| EF-20 — Affectation d'un patient à un ou plusieurs médecins | `assignments/service` | C7, deux médecins, auto-affectation refusée | R |
| EF-21 — Modification des affectations | `assignments/service` | C7, remplacement, rollback du doublon, type invalide | R |
| EF-22 — Retrait d'une affectation | `assignments/service` | C7, retrait logique et perte d’accès | R |
| EF-23 — Historique des affectations | `assignments/repository` | C7, début, fin et lien clos consultable | R |
| EF-24 — Consultation de la liste des patients (Médecin) | `records/patients` | C7, tri et retrait immédiat à la requête suivante | R |
| EF-25 — Consultation d'un dossier médical | `records/service` | C7, deux médecins autorisés et refus tiers | R |
| EF-26 — Consultation de l'historique médical | `records/repository` | C7, historique partagé conservé après retrait | R |
| EF-27 — Ajout d'un diagnostic | `records/entries` | C7, diagnostic et auteur authentifié | R |
| EF-28 — Ajout d'une prescription | `records/entries` | C7, prescription | R |
| EF-29 — Ajout d'une observation médicale | `records/entries` | C7, observation ajoutée depuis le formulaire | R |
| EF-30 — Modification des données médicales | `records/service` | C7, édition personnelle et refus de l’autre auteur | R |
| EF-31 — Consultation des acteurs de la prise en charge | `records/service` | C7, participants et services historiques | R |
| EF-32 — Collecte des événements Keycloak | `audit/collector` | U7 collecte réelle isolée, droits de recette. Permanent en attente | R |
| EF-33 — Journalisation des actions métier sensibles | `users / user_audit` | C7, écritures, refus et traces retrouvées | R |
| EF-34 — Consultation des logs d'authentification (Admin système) | `audit/authentication` | C7, journal, période et pagination | R |
| EF-35 — Consultation des logs d'un utilisateur particulier | `audit/authentication` | C7, filtre utilisateur avec événement ancien | R |
| EF-36 — Consultation de la traçabilité métier | `audit/business` | C7, action, cible et résultat | R |
| EF-37 — Intégrité des logs d'audit | `migration 0005 / audit` | C7 chaîne valide. Le propriétaire SQL garde les droits DDL | P |
| EF-38 — Analyse par règles complémentaires | `detection/service` | U7, bornes. Le seuil fixe diffère de la règle relative du SDD | P |
| EF-39 — Application du modèle ML | `ml/service` | U7, v3 et score de référence, contrat quatre features | R |
| EF-40 — Génération d'alertes | `detection / alerts` | U7, trois alertes annulées et 21 cas règle seule | R |
| EF-41 — Absence de désactivation automatique | `detection/service` | Lot 2, vérification des comptes après détection | H |
| EF-42 — Consultation des alertes (Admin système) | `alerts/router` | C7, liste paginée et tests de rôles | R |
| EF-43 — Consultation du détail d'une alerte | `alerts/repository` | C7, détail hors page avec origine, seuil et version | R |
| EF-44 — Marquage d'une alerte comme traitée | `alerts/acknowledge` | C7, idempotence et audit. Concurrence initiale au Lot 3 | R |
| EF-45 — Tableau de bord Admin système | `audit/summary / frontend` | C7, agrégats sur période et modèle actif | R |
| EF-46 — Tableau de bord Admin hospitalier | `AdminDashboard` | Lot 6B, dashboard réel et chargement | H |
| EF-47 — Tableau de bord Assistant | `AdminDashboard` | Lot 6B et tests UI, périmètre personnel | H |
| EF-48 — Tableau de bord Médecin | `DoctorDashboard` | Lot 6B, dashboard et tests UI des affectations | H |
| EF-49 — Import d'un dataset synthétique | `ml/datasets` | Lot 2 import valide. C7 et U7 rejettent les entrées invalides | H |
| EF-50 — Déclenchement du réentraînement | `ml/train` | Lot 2, entraînement et benchmark. U7 fit synthétique en mémoire | H |
| EF-51 — Affichage des indicateurs de performance | `ModelComparison` | Lot 6B, matrices et résultats backend affichés | H |
| EF-52 — Validation du modèle par l'Admin système | `ml/decision` | Lot 2, approbation et rejet explicites, C7 refus non-admin | H |
| EF-53 — Versioning des modèles | `ml_models` | Lot 2, historique, archivage, version v3 observée dans U7 | H |

## Exigences non fonctionnelles

| Exigence | État et preuve |
| --- | --- |
| ENF-01 · Dashboards < 2 s à 100 000 logs | Non qualifiée. Mesures SQL à 100 et 1 000 événements et navigation locale. |
| ENF-02 · CRUD simple < 500 ms | Partielle. Lecture paginée et lecture clinique échantillonnées en local. |
| ENF-03 · Batch < 5 min à 100 000 événements | Non qualifiée. Une collecte et une boucle de détection légère mesurées. |
| ENF-04 · Mots de passe gérés par IAM | Vérifiée en recette. Keycloak, mot de passe initial changé, comptes de test uniquement. |
| ENF-05 · Vérification JWT | Vérifiée en recette. Signature, émetteur, audience, client, dates, rôle et actifs, renouvellement et rotation isolée. |
| ENF-06 · Secrets externalisés | Partielle. Fichiers locaux mode 0600, aucun secret affiché. Gestion de coffre à éprouver au déploiement. |
| ENF-07 · Protections OWASP | Partielle. Revue JWT/RBAC, TLS de transport et avis de scanners. Les vulnérabilités d’image doivent encore être triées. |
| ENF-08 · Audit protégé | Partielle. Tests de chaîne et déclencheurs. Le propriétaire SQL conserve des privilèges structurels. |
| ENF-09 · Moindre privilège | Vérifiée pour les cas RBAC/ABAC de recette, à confirmer sur le compte de service et les rôles SQL permanents. |
| ENF-10 · Données de fitting synthétiques | Vérifiée pour les fixtures et modèles examinés. L’origine d’un futur CSV relève de la procédure opérateur. |
| ENF-11 · Health | Contrôlée localement, avec sondes PostgreSQL et JWKS. |
| ENF-12 · Persistance après redémarrage | Contrôlée sur le volume isolé et les restaurations SQL. Permanent en attente. |
| ENF-13 · Ergonomie | Revue visuelle validée au Lot 6. Aucune mesure normative d’utilisabilité. |
| ENF-14 · Erreurs explicites en français | Partielle. Messages métier vérifiés, erreurs génériques proxy et navigateur hors contrôle exhaustif. |
| ENF-15 · Modules | Inspectée par lecture du code et des frontières API. |
| ENF-16 · Déploiement Compose | Recette isolée confirmée. Exposition permanente soumise à autorisation. |
| ENF-17 · Versionnement | Branche dédiée, commit local et traçabilité. |
| ENF-18 · Extensibilité | Partielle. Frontières modulaires observées, ajout complet d’un nouveau module non évalué. |

## Dépendances, images et configuration

Audit npm final, zéro avis. OSV a reçu uniquement noms et versions publiques des 36 paquets Python. Il a relevé 12 références pour `pip 25.0.1` et aucune pour les autres paquets de cet inventaire lors de la requête. Les références peuvent inclure des alias. `pip` sert à l’installation, sans chemin de requête applicatif identifié. La stratégie avant exposition est de mettre à niveau la base de construction ou d’exclure pip de l’image d’exécution après validation du build reproductible et de `pip check`.

Trivy 0.77.0, base mise à jour le jour de la recette. Scanner exécuté hors réseau sur les archives d’images, sans accès au socket Docker. Les chiffres sont des couples paquet/avis HIGH ou CRITICAL, sans démonstration d’exploitabilité. Le contrôle Keycloak couvre l’OS et le JDK. Les JAR ont été exclus de la relance, faute de base Java installée. Les images backend et frontend correspondent aux bases installées de recette, pas à un audit indépendant des anciennes images locales permanentes.

| Image | Élevées | Critiques | Exemples critiques à trier |
| --- | ---: | ---: | --- |
| Backend Debian 13.6 | 103 | 3 | `perl-base`, CVE-2026-13221, CVE-2026-42496 et CVE-2026-8376 |
| Frontend Alpine 3.24.1 | 47 | 1 | `brotli-libs`, CVE-2026-111497 |
| Keycloak 26.6.4, OS et JDK | 22 | 2 | `java-21-openjdk-headless` CVE-2026-114938 et `ca-certificates` CVE-2026-114406 |
| PostgreSQL 15-alpine | 39 | 1 | `stdlib` Go embarquée, CVE-2025-68121 |

Le poste expose AVX-512 VBMI et le Keycloak de recette utilise OpenJDK 21.0.11. Le contexte correspond aux préconditions de CVE-2026-114938. Compose ajoute temporairement `-XX:-UseBASE64Intrinsics` à Keycloak, conformément à l’avis fournisseur. Cette mitigation est limitée au chemin accéléré. Elle ne corrige pas le paquet détecté et le permanent reste arrêté. La JVM de recette active a confirmé `UseBASE64Intrinsics=false`, `/health` est revenu à 200 et Chromium a réussi la connexion et l’appel authentifié après recréation. La priorité avant exposition est d’approuver un JDK corrigé, de qualifier les autres alertes et de rescanner les images candidates. [Avis Red Hat](https://access.redhat.com/security/vulnerabilities/RHSB-2026-018), [avis Go](https://pkg.go.dev/vuln/GO-2026-4337), [avis Debian](https://security-tracker.debian.org/tracker/CVE-2026-13221). Une bibliothèque ou un outil présent dans une image ne prouve pas qu’il est utilisé dans le chemin HTTP. Les correctifs d’images méritent une recette indépendante avec digests fixés et sans mise à jour massive en même temps que la migration. Les fichiers JSON du scanner sont restés locaux sous `/tmp/phs-lot7-scan.TJnJGN`.

Le transport HTTPS a répondu 200 sur `/health` avec un certificat local explicitement approuvé, sur un proxy éphémère en boucle locale. Referrer-Policy, X-Content-Type-Options et X-Frame-Options observés. Le chemin OIDC et les cookies sur le certificat de mise en service restent à valider. Aucun secret n’est nécessaire dans le bundle. Les mécanismes de rétention 30 j, 1 an et 5 ans restent une politique documentée sans purge automatisée.

## B — Inventaire permanent, sauvegarde et retour arrière

Les quatre conteneurs `phs-dia-dev` étaient arrêtés. PostgreSQL utilise `postgres:15-alpine` et le volume `phs-dia-dev_postgres-data`. Keycloak utilise `quay.io/keycloak/keycloak:26.6.4`; le JSON de realm est monté en lecture seule et l’ancien conteneur ne monte pas le thème. Le backend et le frontend utilisent les images locales `phs-dia-dev-backend` et `phs-dia-dev-frontend`. Réseaux `phs-dia-dev_data` et `phs-dia-dev_edge`. Seul Nginx a un port publié, `127.0.0.1:8080 → 80`. Aucun conteneur n’est privilégié. Le backend utilise l’UID 10001 et Keycloak l’UID 1000. Le fichier `.env` permanent est en mode 0600. Aucun secret, payload IAM ou extrait médical n’a été lu.

La configuration prévoit `phs_iam` pour Keycloak et `phs_app` pour l’application. Le niveau permanent `0007_ml` est historique dans SUIVI.md et doit être confirmé en lecture SQL après autorisation. Les paramètres du realm déjà importé, le rôle `view-events` et le modèle actif permanent restent à vérifier. Le montage du JSON d’import ne prouve pas la configuration du realm existant.

### Sauvegarde avant changement, à exécuter après autorisation

1. Valider la fenêtre de maintenance, bloquer les écritures et confirmer l’étiquette Compose du PostgreSQL source. Si la pile est arrêtée, prévoir sous autorisation le démarrage de PostgreSQL seul pour la sauvegarde logique. Maintenir backend et Keycloak arrêtés pour corréler les deux bases.
2. Créer un dossier chiffré hors du dépôt, mode 0700, sous un compte restreint. Enregistrer les digests, la configuration versionnée, les variables locales protégées et la version des migrations. Éviter une sortie `docker compose config` non filtrée.
3. Réaliser les commandes suivantes. Elles supposent un répertoire de sauvegarde déjà monté, chiffré, et une variable locale `backup_dir` pointant sur celui-ci.

```bash
umask 077
db=phs-dia-dev-postgres-1
test "$(docker inspect -f '{{index .Config.Labels "com.docker.compose.project"}}' "$db")" = phs-dia-dev
test -d "$backup_dir"
docker exec "$db" pg_dump -U postgres -Fc phs_app > "$backup_dir/phs_app.dump"
docker exec "$db" pg_dump -U postgres -Fc phs_iam > "$backup_dir/phs_iam.dump"
docker exec "$db" pg_dumpall -U postgres --globals-only > "$backup_dir/globals.sql"
(cd "$backup_dir" && sha256sum phs_app.dump phs_iam.dump globals.sql > SHA256SUMS)
```

Les rôles et leurs secrets éventuels sont dans `globals.sql`. Traiter les trois archives comme sensibles. Copier aussi le fichier `.env` avec `install -m 0600 /chemin/autorisé/.env "$backup_dir/compose.env"`. Archiver les manifests Compose et les montages de configuration en lecture seule après exclusion des données applicatives. Garder les clés TLS dans leur coffre ou un stockage chiffré distinct. L’archive IAM préserve le realm, les comptes, les credentials MFA, les clés et les liaisons. Un export partiel de realm ne s’y substitue pas. Les tables de datasets et de versions ML dans `phs_app` préservent données de reconstruction, statut, recette et évaluation. Vérifier l’existence et la version de l’actif à l’aide d’une requête ne renvoyant que `version,status`. [pg_dump](https://www.postgresql.org/docs/15/app-pgdump.html), [pg_restore](https://www.postgresql.org/docs/15/app-pgrestore.html).

### Restauration et migration de répétition

La restauration de **deux archives isolées** a réussi dans un PostgreSQL 15 sans réseau, sur stockage éphémère. L’archive applicative faisait 162 458 octets et l’archive IAM 307 443 octets. Contrôles après restauration — `0009_security_views`, 971 lignes d’audit, 1 056 événements, realm `phs-dia` et 94 comptes IAM. Ces restaurations techniques ont utilisé `--no-owner --no-privileges`; l’identité des rôles, le démarrage Keycloak depuis la copie et le dump réel permanent doivent encore être vérifiés.

Pour la répétition réelle, restaurer les rôles applicatifs et IAM dans un cluster neuf dont les rôles d’administration ne se heurtent pas aux rôles du dump. Comparer propriétaires et `CONNECT` croisés avant de lancer Keycloak dans un réseau séparé. Restaurer les deux archives avec `pg_restore --exit-on-error --single-transaction` dans des bases **neuves**, puis contrôler versions, effectifs, chaîne d’audit, thème, MFA et version du modèle. Conserver cette preuve avant tout changement permanent. Un second clone éphémère a été restauré et ramené à `0007_ml` uniquement pour rejouer `0007_ml → 0008_ml_evaluation → 0009_security_views`. Alembic a confirmé la cohérence. Les effectifs de 66 patients, 1 056 événements, 198 alertes et la version active v3 ont été conservés. Cette répétition démarre d’un clone de recette, dont les colonnes ajoutées ont été retirées puis créées à nouveau. Elle ne prouve pas la compatibilité avec le dump permanent qui reste à produire. Les colonnes historiques restent NULL lorsqu’il manque l’information.

### Déploiement et rollback, en attente d’autorisation

1. Choisir et approuver les digests corrigés. Préparer un checkout du commit validé avec `git status -sb` propre. Construire backend et frontend avec `docker compose build backend frontend` à partir de ce checkout.
2. Privilégier un projet distinct sur **copie** des volumes et des bases, avec port et sous-réseau distincts. Choisir une adresse de proxy fixe et configurer cette seule adresse dans `KC_PROXY_TRUSTED_ADDRESSES` et `FORWARDED_ALLOW_IPS`. Vérifier l’absence de collision dans `docker network ls` et les inspections en lecture seule. Ne jamais raccorder deux PostgreSQL au même volume.
3. Sur la copie, exécuter `alembic current`, `alembic upgrade head`, `alembic check`. En Compose, le backend applique également la montée de version au démarrage. Comparer le modèle actif, les comptes, l’audit et les volumes avant bascule. Le nouvel environnement ne doit accepter aucune écriture utilisateur tant que la recette n’est pas approuvée.
4. Monter le thème en lecture seule. Dans le realm **déjà importé**, sélectionner **Realm settings → Themes → Login theme → phs-dia**, puis tester connexion et OTP. Effectuer l’octroi depuis une session d’administration interne autorisée. Ouvrir **Clients → phs-api → Service account roles → Assign role**, filtrer les rôles du client `realm-management` et ajouter seulement `view-events`. Tester la lecture des événements par le compte de service. Ne pas attribuer `realm-admin`. La procédure technique idempotente figure dans le [rapport du Lot 1](KEYCLOAK_AUDIT_VALIDATION.md).
5. Après autorisation explicite de bascule, exposer l’origine approuvée avec TLS et confirmer les URLs OIDC et de retour déjà autorisées. L’ancien projet et ses conteneurs restent arrêtés et disponibles pour le retour arrière. Avant bascule, le rollback consiste à arrêter le projet candidat avec `docker compose -p PROJET_CANDIDAT stop` et à revenir à l’origine et aux images antérieures, puis `docker start` des conteneurs originaux lorsqu’autorisé. En cas d’écritures après bascule, geler les écritures et décider d’une réconciliation des nouvelles données avant tout retour. Ne pas écraser la base originale ou faire de downgrade destructif en service.

## C — Checklist réservée à la recette permanente

- [ ] Valider sauvegarde, preuve de restauration, images corrigées et autorisation de bascule.
- [ ] Vérifier santé, TLS, en-têtes proxy, ports et `0009_security_views`.
- [ ] Connexion, MFA des deux administrateurs et accès des deux autres rôles. Déconnexion et persistance de session.
- [ ] Dossiers administratifs, affectations, entrées médicales et refus RBAC/ABAC.
- [ ] Collecte Keycloak, fraîcheur, filtres et intégrité de l’audit. Vérifier trace et acquittement d’une alerte de recette.
- [ ] État et version du modèle actif, seuil et sens du score. Toute activation de modèle permanent relève d’une décision séparée.
- [ ] Vérifier thèmes React et Keycloak, puis redémarrage contrôlé et conservation des données.
- [ ] Confirmer la bascule uniquement après réussite complète ou déclencher la procédure de rollback.

### Décisions et interventions

Approbation distincte pour lancer la sauvegarde du permanent, puis pour basculer. Préparer un certificat et une origine de mise en service. Désigner l’administrateur Keycloak pour `view-events` et le thème. Valider le plan de traitement des avis critiques et la restauration réelle. Arbitrer séparément l’étude en observation de la règle de volume relative. Les performances à 100 000 logs et le cycle de réconciliation durable restent ouverts.

## Reproduction de la recette isolée

```bash
cd /tmp/phs-dia-lot1
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 up --wait --build
(cd frontend && npm ci && npm run lint && npm run typecheck && npm run build && npm test && npm audit)
docker cp backend/tests phs-dia-lot1-backend-1:/tmp/lot7-tests
docker exec -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 phs-dia-lot1-backend-1 python -m unittest discover -s /tmp/lot7-tests -v
docker exec phs-dia-lot1-backend-1 alembic check
docker exec -e PYTHONPATH=/srv -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 phs-dia-lot1-backend-1 python /tmp/lot7-tests/lot7_performance_probe.py
bash infra/qa/lot7_sessions.sh /tmp/phs-dia-lot2.env all
bash infra/qa/lot7_sessions.sh /tmp/phs-dia-lot2.env rotation
```

Vérifications finales — 22 tests backend et 11 tests frontend réussis, lint, TypeScript, builds frontend et backend et `alembic check` réussis. Le parcours Chromium après correction des écritures IAM/PostgreSQL a réussi en 92 s. Les premières relances du test de commit ont utilisé un mock de doublon mal configuré, puis une copie de tests imbriquée dans la précédente. La version corrigée a été exécutée depuis un chemin neuf. La recette de démarrage après mitigation OpenJDK s’est terminée par une API authentifiée 200.

Voir [le scénario intégré](SECURITY_VALIDATION.md#modifications-et-reproduction) pour activer simultanément les tests d’audit, de sécurité et de métier. Ajouter `PHS_LOT7_METRICS=1` pour mesurer les écrans. Ne pas activer les options historiques de cycle de vie ML sur le volume de démonstration conservé. Les procédures qui nécessitent des identifiants ne les placent ni dans le rapport ni dans Git.
