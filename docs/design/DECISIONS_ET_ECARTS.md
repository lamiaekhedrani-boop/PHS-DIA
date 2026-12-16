# Registre des décisions, écarts et propositions

Édition Lot8B, référence validée `50ad8e1`, documentation précédente `5073aec`. Les décisions acceptées sont bornées à leur contexte; les propositions ne deviennent pas des exigences approuvées par la seule génération des PDF.

| ID | Objet / référence initiale | Réalisation et preuve | Statut / décision |
| --- | --- | --- | --- |
| D-01 | SDD §5.5 volume >3× moyenne, WARNING; EF-38 | ≥10 LOGIN/LOGIN_ERROR en dix minutes, Haute; tests bornes, étude relative Lot7 | Écart accepté explicitement par la responsable du projet au Lot7B. Maintenir le fixe; aucun relatif activé |
| D-02 | EI-14 et H-05 HTTPS | HTTP sur 127.0.0.1:8080; TLS éprouvé seulement sur isolé | Restriction locale autorisée; EI-14 non satisfaite dans la révision permanente. Pas d’acceptation pour Internet |
| D-03 | EF-39 application d’un modèle | Aucun actif permanent; règles fonctionnelles; modèle de test isolé seulement | État opérationnel accepté pour la recette locale, obligation/capacité ML conservée. Toute activation future exige décision explicite |
| D-04 | SDD modèle.pkl / AnomalyScore / features larges | Reconstruction depuis samples/recette/version; score dans auth_events; quatre features | Conception réalisée et recettée, distincte de la proposition v1; aucun transfert d’étude XGBoost |
| D-05 | SDD Service/PatientService/PatientMedecin | Dictionnaire de trois services et table assignments avec XOR | Écart structurel documenté; pas de module autonome de services. Persistance du catalogue à décider séparément |
| D-06 | ENF-01/02/03 | Mesures locales et règles 100000/169,33s; pas qualification complète navigateur/CRUD/batch avec ML | Exigences conservées, performance non entièrement vérifiée; aucune extrapolation |
| D-07 | EF-08 et cohérence IAM/app | Compensations et synchronized=false; pannes de commit encore opérateur | Satisfaction partielle; détection de désynchronisation ≠ réconciliation durable |
| D-08 | ENF-07 dépendances et JVM | HIGH résiduels, JDK et mitigation -XX:-UseBASE64Intrinsics vérifiée au Lot7 | Risque résiduel documenté pour local; ni correction complète ni preuve d’inexploitabilité |
| D-09 | Administration IAM et moindre privilège | master sans compte permanent; récupérations temporaires retirées; phs-api sans realm-admin | Récupération officielle autorisée pour Lot7B, pas de nouvel accès créé au Lot8B. Politique d’administration durable à décider |
| D-10 | EF-37 logs « inviolables » | Triggers et SHA-256; propriétaire DDL peut contourner; aucune ancre externe | Satisfaction partielle, limite de menace explicite |
| D-11 | SDD rétention 30j/1an/5ans | Politique documentée, Keycloak 30j, pas de purge/archivage app automatique | Ne pas annoncer l’archivage comme implémenté; EA-02 interdit une suppression non validée |
| D-12 | SDD couches et endpoints proposés | Nginx et React dans même conteneur, pas de /detection public; routes réelles dans guide API | Conception réalisée, pas de microservices ou endpoints fictifs |
| D-13 | EF-49..53 résultats synthétiques | Labels requis par import, benchmark/version, limites des jeux discrets | Capacité applicative éprouvée sur isolé; aucune fiabilité hospitalière ni extrapolation des études scientifiques |

## Modifications proposées nécessitant validation

| ID | Proposition | Motivation / conséquence si acceptée |
| --- | --- | --- |
| P-01 | Reformuler la sortie absolue « logs inviolables » d’EF-37 selon le modèle de menace, et définir un ancrage externe si menace DBA | Réduit une ambiguïté de vérifiabilité; ne pas effacer la rédaction initiale avant accord |
| P-02 | Clarifier EF-06 : access token expiré refusé, renouvellement OIDC autorisé si SSO valide, reconnexion si renouvellement impossible | L’implémentation renouvelle les tokens; la v1 pouvait se lire comme reconnexion à toute expiration |
| P-03 | Clarifier « statut importé » d’EF-49 : état dérivé de l’existence ou nouveau champ persistant | Actuellement aucune colonne status du dataset; pas de modification SQL dans ce lot |
| P-04 | Définir une stratégie de réconciliation IAM/app persistante avec reprise et responsabilité opérateur | Nécessite conception, tests de pannes et autorisation de développement |
| P-05 | Définir campagne ENF à volume cible, scénarios et critères statistiques | Compléter les validations sans annoncer une conformité absente |
| P-06 | Définir l’administration IAM durable, la qualification TLS et le traitement des HIGH avant tout autre périmètre | Ne pas élargir l’autorisation locale à un déploiement réel |
| P-07 | Décider d’une nouvelle étude de seuil relatif en observation uniquement | D-01 reste en vigueur; aucune règle nouvelle activée par le SRS v2 |

Les sources v1 restent intactes. Les fiches SRS v2 marquent les états constatés et les critères proposés; l’acceptation académique de ces éditions reste à recueillir. Les preuves fonctionnelles sont celles des rapports de lots, pas de nouvelles recettes du Lot8B.
