# Architecture réellement implémentée

[Documentation](../README.md) · [SRS](../specifications/SRS_PHS-DIA_v1.0.pdf) · [SDD](../specifications/SDD_PHS-DIA_v1.0.pdf)

## Flux et frontières

Le navigateur charge React depuis Nginx. Le proxy route `/api/` vers FastAPI, `/health` vers le health backend et les seules routes OIDC/login/ressources autorisées de `/iam/` vers Keycloak. L’Admin REST et la console IAM ne passent pas le proxy. FastAPI communique avec PostgreSQL et Keycloak sur les réseaux Docker. Les bases `phs_app` et `phs_iam` ont des rôles distincts et partagent un service PostgreSQL, sans port publié.

Keycloak réalise le login OIDC Authorization Code + PKCE S256 et le MFA; React ne remplace pas le login. Le backend valide le JWT, interroge l’introspection et vérifie le compte applicatif avant les règles RBAC et ABAC. Keycloak reste l’autorité des mots de passe et sessions; PostgreSQL applicatif conserve le profil métier et son statut de synchronisation.

## Frontend

| Répertoire | Responsabilité |
| --- | --- |
| [app](../../frontend/src/app/) | Sélection démo/connecté, composition des espaces |
| [api](../../frontend/src/api/) | Adaptateurs et contrats HTTP |
| [auth](../../frontend/src/auth/) | Session OIDC et rôles |
| [routes](../../frontend/src/routes/) | Navigation par hash, entrées autorisées selon le rôle |
| [pages](../../frontend/src/pages/) | Comptes, patients, affectations, clinique, sécurité et ML |
| [components](../../frontend/src/components/) | Composants partagés et CSS Modules |
| [hooks](../../frontend/src/hooks/) / [types](../../frontend/src/types/) / [utils](../../frontend/src/utils/) | Logique réutilisable, modèles typés, formatage |
| [styles](../../frontend/src/styles/) | Tokens Digital Health, thèmes et styles globaux |
| [mocks](../../frontend/src/mocks/) | Démonstration de développement avec données en mémoire |

Le build Docker active `VITE_AUTH_ENABLED=true`. Le build autonome sans cette option montre un écran protégé; les mocks et le choix d’un rôle de démonstration sont exclus de la production. Les thèmes React sont clair, sombre et système. Les contrôles de navigation ne remplacent pas les autorisations backend.

## Backend modulaire

| Domaine dans [modules](../../backend/app/modules/) | Responsabilité / stockage |
| --- | --- |
| `auth`, `users` | Identité, profil et opérations Keycloak; `users`, `user_audit` |
| `patients` | Informations administratives et créateur; `patients` |
| `assignments` | Liens multiples datés, retrait logique; `assignments` |
| `records` | Historique clinique, auteur et types d’entrées; `medical_entries` |
| `audit` | Collecte toutes les 60 s, normalisation, pagination et chaîne; `auth_events`, `user_audit` |
| `detection` | Extraction des quatre variables, règles et inférence éventuelle |
| `alerts` | Déclencheurs par événement et acquittement idempotent; `alerts` |
| `ml` | Import, fitting, comparaison, décision, reconstruction; `ml_datasets`, `ml_models` |

Les domaines utilisent routes, services, repositories, modèles et schémas selon leur besoin. `core` centralise configuration, base, identité, rôles et filtres. Les modules utilisent les interfaces de services entre domaines. Aucun module autonome de gestion des services : trois références résident dans `assignments/service.py`, écart au catalogue persistant du SDD.

## Chaîne de collecte et détection

Le collecteur récupère les événements par pages de 100, repart de la dernière date avec une journée de recouvrement et utilise initialement 30 jours plus ce recouvrement. Un verrou transactionnel sérialise les collectes. L’ID Keycloak, ou une empreinte des champs stables en son absence, déduplique les insertions. La détection n’est appelée que pour une insertion nouvelle.

Un événement LOGIN/LOGIN_ERROR avec sujet permet les agrégats utilisateur : `failures`, `attempts`, `hour` UTC et `unusual_ip`. Règles et éventuel modèle peuvent produire plusieurs alertes sur un même événement; `(event_id, rule)` reste unique. Sans sujet, l’événement est conservé sans détection individuelle. Une arrivée tardive ne recalcule pas rétroactivement les décisions déjà stockées.

Le journal `user_audit` est en ajout seul avec séquence et chaîne SHA-256 en base. Les événements d’authentification sont un stockage distinct; ne pas les présenter comme une seconde chaîne cryptographique. Les détails cliniques ne sont pas journalisés. Un administrateur PostgreSQL peut contourner les protections : pas d’ancrage externe.

## Contrat ML applicatif

| Caractéristique, dans cet ordre | Définition à l’inférence |
| --- | --- |
| `failures` | LOGIN_ERROR du sujet dans `[t−10 min,t]`, événement courant inclus |
| `attempts` | LOGIN ou LOGIN_ERROR dans la même fenêtre |
| `hour` | Heure UTC de l’événement, de 0 à 23 |
| `unusual_ip` | IP renseignée, succès antérieur dans `[t−30 j,t[`, aucun de ces succès depuis cette IP |

Le CSV ajoute `is_anomaly` comme annotation, hors features. Le contrat est `auth-10m-v1`, recette courante `unsupervised-v2` : 100 arbres, `max_samples=auto`, contamination 0,15, graine 42, `n_jobs=1`, Scikit-learn 1.8.0. Un partage par vecteurs distincts évite qu’un vecteur identique traverse les deux partitions internes; il ne garantit pas l’indépendance par utilisateur/temps d’un CSV amont.

Le score stocké est `-decision_function(X)`; déclenchement ML si score **strictement positif**, seuil 0. Un score négatif peut accompagner une alerte déterministe. PostgreSQL conserve le dataset et les métadonnées de recette/version, et l’estimateur est reconstruit puis mis en cache; ce n’est pas le chargement d’un pickle externe. Les incompatibilités déclarées de version/empreinte sont refusées. L’activation est explicite et transactionnelle, au plus un actif. **Aucun modèle actif sur le permanent livré** : score absent, règles disponibles.

Le [protocole applicatif](../ML_EVALUATION_PROTOCOL.md) est conservé. Les études sur d’autres features/algorithmes ne sont pas fusionnées dans ce contrat. Les UML et figures SDD seront actualisés dans les lots suivants; ce texte ne valide pas leurs cardinalités visuelles.
