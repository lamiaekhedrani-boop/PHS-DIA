# Guide du Machine Learning effectivement intégré à PHS-DIA

Référence de lecture : `fd70300`, branche `feat/application-finalization`, après livraison permanente `50ad8e1`. **La pile permanente ne possède aucun modèle actif** selon la recette validée du Lot7; aucune connexion à la base ni requalification de cet état n’est effectuée au Lot8C. Les paramètres expérimentaux 25/43 features et XGBoost ne sont pas transférés dans l’application.

## Interfaces et permissions

Toutes les routes ci-dessous sont réservées à ADMIN_SYS par la dépendance backend `system_admin`. Elles s’ajoutent au préfixe API configuré dans FastAPI, `/api`. Les contrôles JWT/session/rôle sont indépendants du masquage React.

| Méthode / chemin | Contrat et effet |
| --- | --- |
| GET /api/ml/datasets | Métadonnées des imports, nombre de lignes, date, acteur |
| GET /api/ml/datasets/synthetic.csv | Générateur synthétique historique de démonstration; ne fournit pas de logs Keycloak réels |
| POST /api/ml/datasets | JSON `name`, `content` CSV; champs supplémentaires interdits; création auditée |
| GET /api/ml/models | Versions, statut et évaluation sauvegardée |
| POST /api/ml/datasets/{dataset_id}/train | Candidat Entraîné; jamais activation implicite |
| PUT /api/ml/models/{version}/decision | `approve: true` active explicitement; false rejette; retour 204 |

Source : [router.py](../../backend/app/modules/ml/router.py). Aucun endpoint autonome de comparaison/réentraînement automatique non présent dans le code n’est inventé : la comparaison est sauvegardée lors de l’entraînement et exposée avec les modèles.

## Import et stockage

En-tête **exact**, dans cet ordre :

```csv
failures,attempts,hour,unusual_ip,is_anomaly
```

Toutes les valeurs sont des entiers. Contraintes : 0≤failures≤attempts≤100000; 0≤hour<24; unusual_ip et is_anomaly dans {0,1}. Au plus 20 000 lignes, cinq exemples minimum de chaque classe, au moins quatre vecteurs distincts. Le nom doit finir par `.csv`; le service limite le contenu encodé UTF-8 à 2 000 000 octets. Le corps JSON possède aussi ses limites de schéma et de taille des requêtes. Un BOM initial est retiré. Une erreur de parsing/validation renvoie 422 sans publier le contenu.

Les échantillons complets sont stockés en JSONB dans `ml_datasets.samples` avec nom, taille et acteur. Il n’y a pas de fichier modèle binaire utilisé pour l’inférence : `ml_models` référence le dataset et mémorise recette/paramètres/évaluation. Les sauvegardes PostgreSQL sont donc indispensables à la reconstruction. Les bruts Keycloak sont des `auth_events`, distincts des CSV agrégés importés. L’application n’assemble pas actuellement automatiquement un dataset d’apprentissage à partir de ces nouveaux événements.

`validate_independence` refuse l’égalité du multiensemble complet des vecteurs avec les deux panels réservés. Ce contrôle ne prouve pas l’absence de tout recouvrement partiel, ni une indépendance temporelle ou par utilisateur : le CSV ne contient pas ces identifiants. Cette limite reste explicite.

## Recette courante unsupervised-v2

Contrat de features `auth-10m-v1`, quatre colonnes dans l’ordre indiqué. Aucun scaling ni encodage ajusté; pas de labels parmi les entrées. Les vecteurs identiques, même avec labels opposés, restent dans la même partition interne : tri des vecteurs uniques, mélange `Random(42)`, retenue `ceil(0.25×nombre_vecteurs_uniques)` pour le test. Ce n’est pas nécessairement 25 % des lignes. Le fitting reçoit toutes les classes du sous-ensemble d’apprentissage, sans consulter `is_anomaly`.

Paramètres exacts :

```json
{"n_estimators":100,"max_samples":"auto","contamination":0.15,"random_state":42,"n_jobs":1}
```

La recette `legacy-v1`, réservée à la compatibilité historique, faisait un split stratifié puis ajustait uniquement les lignes étiquetées normales; elle utilisait contamination .10. Il faut donc préciser la recette avant de comparer deux versions. Les métadonnées actuelles enregistrent Scikit-learn, recette, features, paramètres, empreinte du CSV canonique et seuil. La version de bibliothèque doit correspondre exactement lors de la reconstruction (1.8.0 dans l’environnement livré, à confirmer à chaque mise à jour logicielle).

## Évaluation et décision humaine

Les métriques sauvegardées applicatives sont accuracy, precision, recall, F1 et TN/FP/FN/TP sur train/test, plus benchmark commun. Elles peuvent être nulles si le dénominateur est absent. Les métriques AP/ROC-AUC/F2 des études ne sont pas présentées comme disponibles dans toutes les réponses de l’application.

Le benchmark synthétique figé de 800 lignes (120 positives) sert à comparer candidat et actif sur les mêmes observations, avec version/empreinte/deltas. Réutiliser durablement ce benchmark pour les décisions peut créer une adaptation indirecte; il ne remplace pas un nouveau test indépendant. Les résultats synthétiques ne constituent pas une qualification hospitalière.

L’entraînement prend un verrou transactionnel PostgreSQL et crée un statut **Entraîné**. Le modèle actif reste intact si un fitting échoue. L’approbation prend le même verrou, vérifie que la version active de référence n’a pas changé, contrôle la reconstructibilité et archive l’ancien actif dans la même transaction avant d’activer le candidat. Un index unique partiel garantit au plus un Actif. Un candidat déjà décidé ou une référence devenue obsolète entraîne 409. Le rejet conserve la version et ses informations avec statut **Rejeté**. Aucune métrique seule ne déclenche l’activation.

## Reconstruction, cache et reproductibilité

`load_estimator` vérifie `featureVersion`, version Scikit-learn, recette, paramètres, seuil et SHA-256 du dataset canonique. La reconstruction réexécute l’estimateur déterministe sur les échantillons persistés; un cache LRU évite les reconstructions répétées dans le même processus. Un redémarrage ne conserve pas le cache : il faut les mêmes données et dépendances. Ce mécanisme n’est pas un export portable universel entre versions de Scikit-learn. Le Lot8C n’exécute aucune reconstruction ni aucun fitting.

## Inférence et alertes

L’extracteur SQL compte les événements du sujet déjà persistés sur dix minutes; heure UTC; nouveauté IP à partir des réussites strictement antérieures sur 30 jours. Le [dictionnaire](FEATURE_DICTIONARY.md) donne les formules et limites.

Scikit-learn fournit `d=decision_function(x)=score_samples(x)−offset_`. L’application persiste **a=−d** et déclenche l’alerte ML si **a>0**. Un score négatif est donc du côté normal selon ce contrat. Une alerte déterministe peut avoir un score ML négatif sans contradiction : sa cause est la règle, pas le modèle. Le score ne représente pas une probabilité d’attaque. Version et seuil 0 sont enregistrés avec l’événement évalué; l’origine de l’alerte reste traçable. Les autres études utilisent parfois `−score_samples` avec un seuil autour de .5/.6 : ces nombres ne se comparent pas directement aux scores applicatifs.

Sans actif, `infer` renvoie None; aucun score artificiel n’est inventé. Les règles restent : erreurs répétées ≥5/10min sur un échec, tentatives ≥10/10min, succès hors 08–18 h UTC, succès depuis IP inhabituelle. Le seuil fixe de volume a été maintenu par arbitrage; la règle relative du SDD n’est pas mise en service. Aucune désactivation ou sanction automatique n’est produite par une alerte. Une incompatibilité du modèle est journalisée et laisse les règles opérationnelles.

## Réentraînement : réalisé et futur

Aujourd’hui : import explicitement étiqueté → candidat → évaluation sauvegardée sur benchmark commun → décision ADMIN_SYS → archivage/activation transactionnels. Les labels servent à évaluer et sont exigés à l’import, même si Isolation Forest courant peut se fitter sans eux. Le générateur CSV historique demeure dans le code; il ne démontre pas un apprentissage continu réel.

Futur, sans implémentation dans ce lot : séparer logs bruts immuables, fitting non étiqueté, validation annotée et benchmark versionné. Conserver l’historique causal et le contrat avec chaque modèle. Une nouvelle version supervisée Gradient Boosting/XGBoost nécessite des labels indépendants fiables; ni LOGIN_ERROR ni les prédictions de V1 ne peuvent servir de vérité terrain. Une calibration non supervisée par quantile peut fixer un budget de volume d’alertes, mais ne permet pas de mesurer le rappel réel. Réentraîner sur des attaques répétées risque de les intégrer au comportement « normal ».

Une architecture hybride règles + anomalie non supervisée + supervision annotée reste une perspective nécessitant validation fonctionnelle, scientifique et opérationnelle. Aucun des sept arbitrages de conception du Lot8B n’est approuvé par ce guide.

## Sources et preuves applicatives

[Pipeline courant](../../backend/app/modules/ml/pipeline.py), [service](../../backend/app/modules/ml/service.py), [détection](../../backend/app/modules/detection/service.py), [sources archivées au commit de référence](EVIDENCE_INDEX.md), [recette permanente](../PERMANENT_DEPLOYMENT_VALIDATION.md), [validation Lot2](../DETECTION_ML_VALIDATION.md). Les tests historiques sont des preuves de fonctionnement logiciel; ce dossier ne les transforme pas en validation scientifique de détection réelle.
