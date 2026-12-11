# Lot 2 — Validation des règles et d’Isolation Forest

## État initial et périmètre

Référence `f79b688` sur `feat/application-finalization`. Recette dans le worktree `/tmp/phs-dia-lot1` avec le projet Compose `phs-dia-lot1`, le proxy local sur 18881 et un volume dédié `phs-dia-lot2_postgres-data`. Les deux volumes du Lot 1 sont conservés. `phs-dia-dev` est hors de cette recette. Les études ML ne sont pas intégrées. Aucun modèle ne préexiste dans la base neuve. Les imports de cette recette sont nommés `TEST-Lot2-*.csv`. Les activations ne valent que sur cette pile et ne constituent pas une validation scientifique.

Références examinées : [AGENTS.md](../AGENTS.md), [SRS EF-38 à EF-44 et EF-49 à EF-53](specifications/SRS_PHS-DIA_v1.0.pdf), [SDD §5](specifications/SDD_PHS-DIA_v1.0.pdf), audit `docs/APPLICATION_STATUS.md` dans le worktree expérimental et [recette du Lot 1](KEYCLOAK_AUDIT_VALIDATION.md). Les PDF ont été exploités à partir de leur extraction texte.

## Conformité des règles

Le SRS regroupe les quatre conditions sous EF-38. Les identifiants R1 à R4 sont utilisés dans ce rapport uniquement. EF-40 encadre leurs alertes et EF-41 exclut toute désactivation automatique. La correspondance de présentation locale est CRITICAL → Haute, WARNING → Moyenne. L’intervalle horaire est traité comme demi-ouvert `[08:00, 18:00[`. UTC est la convention déjà utilisée dans le collecteur et dans les autres écrans de sécurité.

| ID | Spécification | Condition appliquée | Fenêtre / historique | Événement | Sévérité et décision |
|---|---|---|---|---|---|
| R1 | SRS échecs répétés, SDD ≥5 en dix minutes | Au moins cinq `LOGIN_ERROR` par sujet, dont l’événement courant | Bornes inclusives `[t−10 min,t]` dans les événements persistés | `LOGIN_ERROR`, sujet connu | Haute. Conforme au seuil. À quatre, aucune alerte de cette règle. |
| R2 | SRS horaires atypiques, SDD hors 08–18 h | Heure UTC <8 ou ≥18 | Instant courant seulement | `LOGIN`, sujet connu | Moyenne. Corrige l’ancienne condition <5 h et sévérité Faible. |
| R3 | SRS multiplication des tentatives, SDD volume >3× la moyenne | Référence applicative ≥10 tentatives par sujet, courant inclus | Bornes inclusives `[t−10 min,t]` | `LOGIN` ou `LOGIN_ERROR`, sujet connu | Haute conservée. Écart ouvert. Le SDD ne précise ni période de la moyenne, ni population, ni traitement des historiques courts. La règle fixe reste testée, sans prétendre implémenter le seuil relatif. |
| R4 | SRS IP inhabituelles, SDD IP jamais vue | IP courante disponible, au moins un succès antérieur, aucun succès antérieur depuis cette IP | `[t−30 j,t[`, par sujet | `LOGIN`, sujet connu | Moyenne. Le SDD ne précise ni rétention ni si un échec établit une IP connue. La convention existante par succès est conservée. Une trace historique de succès sans IP ne prouve pas la nouveauté de l’adresse. |

Sans sujet, l’événement reste collecté mais ne reçoit ni règle par utilisateur ni score. Sans IP, R4 est ignorée et les règles restantes restent utilisables. Au démarrage, l’absence de succès antérieurs exclut R4. Pour un même instant, le volume compte les lignes déjà persistées et inclut l’événement courant. La nouveauté IP exclut les succès de même instant. Le collecteur protège l’unicité de l’ID événement et ne rappelle la détection que sur insertion. PostgreSQL garantit également un enregistrement `(event_id, rule)` unique. La détection ne modifie aucun compte.

## Contrat applicatif et cycle de vie

L’import ADMIN_SYS accepte un CSV UTF-8 à virgules, BOM initial accepté, avec cet en-tête strict :

```csv
failures,attempts,hour,unusual_ip,is_anomaly
```

Trois contraintes bornent les colonnes : `0 ≤ failures ≤ attempts ≤ 100000`, `0 ≤ hour ≤ 23`, et `unusual_ip` et `is_anomaly` binaires. Le plafond est de 20 000 lignes et 2 Mo, avec au moins cinq lignes par classe. Les quatre premières colonnes sont utilisées dans leur ordre par le fitting et l’inférence. La cinquième est une annotation. La recette actuelle ne l’utilise ni comme valeur d’entrée ni pour choisir le sous-ensemble de fitting. Le test de réétiquetage vérifie que les scores sont identiques. Les lignes identiques du point de vue du vecteur vont dans un même groupe, avec séparation déterministe par graine 42 et 25 % arrondis au supérieur des groupes mis de côté. En mémoire, aucun scaler ni encodeur.

| Feature | Valeur à l’inférence |
|---|---|
| `failures` | Nombre d’événements `LOGIN_ERROR` de ce sujet entre t−10 min et t inclus, courant inclus s’il s’agit d’un échec. |
| `attempts` | Nombre de `LOGIN` et `LOGIN_ERROR` du sujet dans la même fenêtre. |
| `hour` | Heure entière UTC de l’événement. |
| `unusual_ip` | 1 si l’IP actuelle est disponible, si un succès du sujet existe dans les 30 jours strictement précédents et si aucun de ces succès n’a cette IP. Sinon 0. |

Le partage du contrat garantit l’ordre et la nature des entrées. Le pipeline ne peut pas contrôler que le producteur d’un CSV préagrégé a réellement appliqué les mêmes fenêtres aux traces d’origine. Le SDD §5.3 décrit des signaux plus larges, dont les agrégats 24 h et le User-Agent. Le contrat activable reste `auth-10m-v1`.

`unsupervised-v2` utilise Scikit-learn 1.8.0, 100 arbres, `max_samples=auto` (256 au plus par arbre), contamination 0,15, graine 42 et un thread. Le score est `-decision_function` et le modèle alerte si le score est strictement supérieur à zéro. Les métriques sont accuracy, précision, rappel, F1 et matrice VN/FP/FN/VP, par partition et sur un benchmark synthétique commun de 800 fenêtres, `auth-benchmark-v1`. Les lignes de référence et de test final réservées sont refusées comme imports lorsqu’un multiensemble complet correspond. La recette existante ne prétend pas garantir une indépendance temporelle des CSV ni filtrer toutes les reprises partielles.

PostgreSQL conserve le dataset, son empreinte, le contrat, la recette, les paramètres, la version Scikit-learn, le seuil, les résultats et la version active comparée. Le chargement reconstruit puis met en cache l’estimateur. Une incompatibilité déclarée de version ou d’empreinte est refusée. Le mode historique `legacy-v1` sans métadonnées est conservé et ne permet pas le même niveau de preuve. Le score est enregistré dans `auth_events.model_score`. Quand le modèle déclenche une alerte, l’ID d’événement et le libellé de l’alerte associent le score à la version. Le schéma actuel n’enregistre pas de version dédiée pour les scores qui ne déclenchent pas cette alerte.

L’import ne crée pas d’actif. Le fitting crée un candidat Entraîné. Le rejet conserve le candidat comme Rejeté. L’approbation exige ADMIN_SYS et la référence active comparée. L’ancien actif est archivé dans la même transaction, sous verrou. La contrainte PostgreSQL empêche deux actifs. Si le fitting échoue, aucune activation ne se produit. En l’absence d’actif, les scores restent SQL NULL, et les règles restent opérationnelles. Le dashboard distingue « aucun modèle actif » d’un état indisponible. [ML](../backend/app/modules/ml/service.py) · [Pipeline](../backend/app/modules/ml/pipeline.py) · [Détection](../backend/app/modules/detection/service.py)

## Recette et preuves

- Sans actif, la sonde injecte une réponse Keycloak synthétique au niveau du collecteur, puis exécute PostgreSQL et la détection réels. Deux passages, avec identifiants répétés, aboutissent à 21 événements uniques. Les connexions à 07 h et 18 h déclenchent R2, celles à 08 h et 17 h n’en déclenchent aucune. Le cinquième échec et la dixième tentative déclenchent R1 et R3. Un échec exactement à t−10 min compte, une milliseconde avant ne compte pas. La sonde couvre IP nouvelle, IP absente, sujet absent et absence de score. Les fixtures contrôlées utilisent des dates historiques et ne correspondent pas à du trafic réel.
- Le test Chromium utilise les API connectées avec les vrais jetons Keycloak. Il vérifie le dashboard sans actif, le CSV invalide (422), l’import valide, le candidat V1 non activé par le fitting, l’approbation explicite, le score d’une nouvelle connexion Keycloak et le 404 d’un réentraînement sans dataset. Il vérifie aussi le benchmark partagé, le rejet de la version de test 2, l’activation de V2 (version SQL 3), l’archivage de V1, et l’affichage des métriques et de l’actif. Les trois autres rôles reçoivent 403 sur la lecture des scores, des alertes et des comparaisons, et sur l’import, le fitting, l’approbation et le rejet.
- La sonde PostgreSQL confirme l’index d’unicité de l’actif en refusant une deuxième activation directe hors pipeline, en transaction annulée. Un échec de fitting injecté avant persistance conserve la version active et le nombre de versions. Un rapport de version Scikit-learn incompatible est refusé. Après redémarrage du backend et retour de /health à 200, la version 3 est restée active. Les scores 0,17715378220946731 et −0,05812749315952087 ont été reproduits à l’identique sur les mêmes vecteurs dans un nouveau processus.
- V1 correspond à `TEST-Lot2-42.csv`. V2 correspond à `TEST-Lot2-43.csv`, dataset de la recette `6e86fcbb-eaae-4899-99ec-ab0d810a23b9`, SHA-256 canonique `a62bc4dea069dc19032f60b7bd973dbd9d494c9cd52638749072cc0e2f8ef3ce`. Sur le benchmark commun, exactitudes 80,625 % et 82,125 %. La version SQL 2, `TEST-Lot2-44.csv`, est rejetée. Ces valeurs décrivent les fixtures de recette.

| Exemple | Score | Alertes ou résultat |
|---|---:|---|
| Nouvelle connexion Keycloak après activation V1 | −0,13674951878431163 | Score consulté via l’API d’audit par ADMIN_SYS |
| 28 échecs en quelques secondes, 02 h et IP absente, V2 | 0,17715378220946731 | Échecs répétés, fréquence élevée, Isolation Forest version 3 |
| Connexion unique à 02 h, V2 | −0,05812749315952087 | Horaire seul |
| Fenêtre diurne sous les seuils déterministes, V2 | 0,019007992236794724 | Isolation Forest seule, rejeu dédupliqué |

## Fichiers, contrôles et exigences

- [Règle horaire et heure UTC](../backend/app/modules/detection/service.py) et [état Isolation Forest du dashboard](../frontend/src/pages/dashboard/SecurityDashboard.tsx).
- [Tests de bornes](../backend/tests/test_detection.py), [sonde SQL](../backend/tests/detection_stack_probe.py) et [test connecté](../frontend/integration/auth.mjs).
- 14 tests backend et 11 tests frontend réussis. Le parcours Chromium connecté, exécuté une fois sur volume neuf, a réussi en 116 s. Lint, TypeScript et build connecté Docker réussis.
- EF-38 partielle, car le seuil relatif de volume reste à arbitrer et la portée de l’historique IP est à préciser. EF-39/40 vérifiées en recette avec règle seule, modèle seul et combinaisons. EF-41 respectée par le chemin testé, sans mutation de comptes par la détection. EF-42 et EF-43 conservent les limites d’écran identifiées à l’audit applicatif. EF-45 reçoit un état ML explicite. EF-49 à EF-53 vérifiées en recette, avec approbation explicite, contrôle de rôle et archivage.
- Le test de reconstruction porte sur une même version Scikit-learn, sans prouver la compatibilité interversions. Accuracy sur données synthétiques et benchmark synthétique ne mesurent pas l’efficacité réelle. Les événements tardifs influencent la chronologie déjà persistée. La fenêtre historique du volume relatif, l’interprétation des IP multiréseaux et la traçabilité du numéro de version sur les scores non alertés restent ouvertes.

## Reproduction

Reprendre la configuration et les valeurs de recette décrites dans le [rapport du Lot 1](KEYCLOAK_AUDIT_VALIDATION.md). Dans une copie du fichier d’environnement isolé, choisir un nouveau `PHS_LOT1_VOLUME` pour l’enrôlement Chromium initial. Le fichier permanent ne participe pas. Les commandes suivantes sont à lancer depuis le worktree applicatif, avec les dépendances frontend et Chromium déjà installés.

```sh
lot2() {
  docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml \
    -f infra/qa/compose.audit.yaml -p phs-dia-lot1 "$@"
}
lot2 up --build --wait --wait-timeout 240
docker cp backend/tests phs-dia-lot1-backend-1:/tmp/lot2-tests
lot2 exec -T backend python -m unittest discover -s /tmp/lot2-tests -v
docker cp backend/tests/detection_stack_probe.py phs-dia-lot1-backend-1:/tmp/detection_stack_probe.py
lot2 exec -T -e PYTHONPATH=/srv backend python /tmp/detection_stack_probe.py rules
PHS_TEST_DETECTION_ML=1 node --env-file=/tmp/phs-dia-lot2.env --test frontend/integration/auth.mjs
lot2 exec -T -e PYTHONPATH=/srv backend python /tmp/detection_stack_probe.py before
lot2 restart backend
# Attendre HTTP 200 sur http://localhost:18881/health avant de poursuivre.
lot2 exec -T -e PYTHONPATH=/srv backend python /tmp/detection_stack_probe.py after
lot2 stop
lot2 ps -a
```

Les sondes d’injection et les activations de test doivent être exécutées sur la pile isolée. Les quatre conteneurs de recette ont été arrêtés. Les deux volumes du Lot 1 et le volume du Lot 2 ont été vérifiés présents après l’arrêt.
