# API et permissions

[Documentation](../README.md) · [Architecture](ARCHITECTURE.md) · [Sécurité](SECURITE.md)

L’inventaire ci-dessous correspond aux décorateurs de `backend/app/modules/*/router.py` et aux services appelés. Préfixe commun `/api`. Les routes métier exigent un jeton `Authorization: Bearer` valide. Le schéma réel est `GET /api/openapi.json`; Swagger et ReDoc sont désactivés. `GET /health` est public. L’accès public au schéma n’accorde aucun accès aux opérations décrites.

## Matrice des opérations

A = ADMIN_SYS, H = ADMIN_HOSP, S = ASSISTANT, M = MEDECIN. « Propriétaire » signifie créateur administratif; l’auteur d’une entrée médicale est une autre propriété.

| Méthode / route sous `/api` | Rôle et restriction backend | Résultat principal |
| --- | --- | --- |
| `GET /auth/me` | A/H/S/M, compte actif et synchronisé | Profil authentifié |
| `GET /users` | A | Liste des comptes |
| `POST /users` | A | 201, profil et mot de passe temporaire retourné une fois |
| `PUT /users/{user_id}` | A | Profil/rôle; révocation si changement de rôle |
| `PUT /users/{user_id}/status` | A | Corps `{active: bool}`; désactivation ou déblocage |
| `GET /patients` | H : tous; S : créateur seulement | Liste ou page, filtrage serveur |
| `GET /patients/{patient_id}` | H; S propriétaire | Informations administratives |
| `POST /patients` | H/S | 201, créateur issu de l’identité authentifiée |
| `PUT /patients/{patient_id}` | H; S propriétaire | Modification administrative |
| `GET /assignment-targets/{kind}` | H/S | `kind=service` ou `doctor`; références et médecins actifs |
| `GET /patients/{patient_id}/assignments` | H; S propriétaire | Historique actif et clos |
| `POST /patients/{patient_id}/assignments` | H; S propriétaire | 201; ajout/remplacement transactionnel |
| `DELETE /patients/{patient_id}/assignments/{assignment_id}` | H; S propriétaire | 204, fin logique, aucun effacement médical |
| `GET /records/patients` | M | Patients actuellement affectés |
| `GET /records/activity` | M | Activité personnelle sur patients actuellement affectés |
| `GET /records/{patient_id}` | M actuellement affecté | Dossier et historique partagé, médecins/services |
| `POST /records/{patient_id}/entries` | M actuellement affecté | 201, auteur authentifié |
| `PUT /records/{patient_id}/entries/{entry_id}` | M actuellement affecté et auteur | Contenu modifiable, type immuable |
| `GET /audit/integrity` | A | Vérification de la chaîne métier |
| `GET /audit/business` | A | Journal applicatif |
| `GET /audit/authentication` | A | Événements Keycloak |
| `GET /audit/summary` | A | Agrégats sur période; comptes actifs en état courant |
| `GET /audit/collection-status` | A | Disponibilité et dernière collecte réussie |
| `GET /alerts` | A | Liste/page d’alertes |
| `GET /alerts/{alert_id}` | A | Détail indépendant de la page courante |
| `PUT /alerts/{alert_id}/acknowledge` | A | 204, acquittement idempotent, acteur tracé |
| `GET /ml/datasets` | A | Métadonnées de datasets |
| `GET /ml/datasets/synthetic.csv` | A | Exemple synthétique; option `seed` |
| `POST /ml/datasets` | A | 201, JSON `{name, content}`, contenu CSV |
| `GET /ml/models` | A | Versions, états, métriques et comparaison disponibles |
| `POST /ml/datasets/{dataset_id}/train` | A | 201, candidat; jamais d’activation automatique |
| `PUT /ml/models/{version}/decision` | A | 204, JSON `{approve: bool}` |

Les opérations ML mutantes ne sont pas nécessaires à l’exploitation actuelle sans modèle actif. Leur recette fonctionnelle demeure isolée. Il n’existe pas de route publique de scoring individuel, de suppression de compte/patient/entrée clinique, de gestion autonome des services ou de comparaison ML séparée : les données de comparaison sont incluses dans les versions.

## Restrictions de ressources

H et S ne peuvent pas accéder à `/records`; A ne peut accéder ni aux dossiers administratifs ni au contenu médical. M utilise la liste clinique, pas la route administrative `/patients`. Un médecin affecté lit les entrées d’autres médecins mais ne les édite pas. Le retrait d’affectation est vérifié en base à la prochaine requête, même avec un JWT encore valide. Un écran inactif peut conserver des données déjà affichées jusqu’à son prochain contrôle.

Créateur/auteur et rôle effectif ne sont jamais acceptés comme propriétés de confiance dans un formulaire patient/clinique. Les schémas métier refusent les champs inattendus; les autorisations sont appliquées dans les services avant les accès sensibles. Les ID restent des UUID complets côté API, même lorsque leur affichage est tronqué.

## Filtres et formats

| Liste | Paramètres |
| --- | --- |
| Patients, avec `paged=true` | `search` (nom, prénom, ID), `assigned`, `limit`, `offset`; restriction créateur avant pagination |
| Authentification | `actor`, `user`, `kind`, `result`, `ip`, `since`, `until`, pagination |
| Journal métier | `actor`, `user`, `action`, `target`, `result`, `ip`, `since`, `until`, pagination |
| Alertes | `severity` Haute/Moyenne/Faible, `rule`, `origin` rule/ml, `status` pending/handled, période, pagination |
| Résumé sécurité | `since`, `until` obligatoires, maximum 93 jours |

Pagination commune : `limit` 1–1000 (défaut 100), `offset` 0–1 000 000 (défaut 0), `paged=true` retourne `{items,total}`. Le retour historique sans `paged` reste une liste; sur `/patients`, les filtres de recherche sont appliqués dans le chemin paginé. Ne pas extrapoler un total à partir d’une page ou supposer que `/users` et les listes cliniques sont paginés.

Les périodes utilisent des horodatages avec fuseau, intervalle `[since,until)`, fin exclusive. Les tableaux de bord agrègent en UTC; l’interface affiche les dates selon ses fonctions de formatage. Les paramètres IP audit sont validés comme IPv4/IPv6. Les journaux ont un tri stable date puis clé de départage. Une pagination par offset peut bouger si les données évoluent entre requêtes.

## Erreurs et limites

401 : identité/session invalide ou compte indisponible; 403 : rôle ou ressource interdits; 404 : ressource introuvable lorsque le contrôle permet cette recherche; 409 : doublon, affectation active dupliquée ou référence ML obsolète; 422 : validation; 503 : dépendance indisponible. La priorité de ces vérifications dépend de la route; ne pas promettre 404 pour toutes les ressources inexistantes à tous les rôles.

Nginx borne les requêtes API ordinaires à 128k et l’import de dataset à 12m (enveloppe JSON). Pydantic limite `content` à 2 000 000 caractères; le parseur impose les cinq colonnes exactes, 20 000 lignes au plus, valeurs entières et au moins cinq exemples de chaque classe. Les quatre premières colonnes sont les features. Un LOGIN_ERROR n’est pas une vérité terrain d’attaque.

Sources : [routes](../../backend/app/modules/), [filtres](../../backend/app/core/read_filters.py), [proxy](../../frontend/deploy/default.conf), [pipeline ML](../../backend/app/modules/ml/pipeline.py). Les preuves par exigence figurent dans [TRACABILITE](../TRACABILITE.md); cet inventaire ne déclare pas une nouvelle recette.
