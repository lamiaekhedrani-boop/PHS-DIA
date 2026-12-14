# Inventaire documentaire — Lot8A

Référence inspectée : `50ad8e1`, branche `feat/application-finalization`, worktree applicatif. Les documents sont classés par usage sans déplacer ni supprimer les preuves. Les fichiers de configuration et routes cités par les nouveaux guides ont été examinés en lecture seule. Les PDF ont été extraits localement avec `pdftotext -layout`; les figures SDD 1 à 8 restent à examiner visuellement lors du lot UML.

## Documents existants avant ce lot

| Document | Rôle et traitement |
| --- | --- |
| [SRS](specifications/SRS_PHS-DIA_v1.0.pdf), [SDD](specifications/SDD_PHS-DIA_v1.0.pdf) | Références v1.0 conservées; pas de réécriture des exigences |
| [README](../README.md) | Ancienne prise en main mêlant socle, démo et livraison; remplacée par l’entrée actuelle |
| [SUIVI](SUIVI.md) | Chronologie, actualisée avec état courant; anciennes étapes explicitement historiques |
| [TRACABILITE](TRACABILITE.md) | Couverture et preuves SRS, conservée; aucun statut validé ajouté sans test |
| [KEYCLOAK_AUDIT_VALIDATION](KEYCLOAK_AUDIT_VALIDATION.md) | Preuves Lot1, environnements et commandes datés |
| [DETECTION_ML_VALIDATION](DETECTION_ML_VALIDATION.md) | Preuves Lot2, quatre features, contrats et activations de test |
| [AUDIT_ALERTS_DASHBOARD_VALIDATION](AUDIT_ALERTS_DASHBOARD_VALIDATION.md) | Preuves Lot3 et migration 0009 |
| [BUSINESS_MODULES_VALIDATION](BUSINESS_MODULES_VALIDATION.md) | Preuves Lot4, permissions et scénarios hospitaliers |
| [SECURITY_VALIDATION](SECURITY_VALIDATION.md) | Preuves Lot5 et checkpoint restauré, complétées par les lots suivants |
| [UI_UX_FINALIZATION](UI_UX_FINALIZATION.md) | Preuves Lot6, thème et captures; version Keycloak/URL de recette historiques |
| [FINAL_ACCEPTANCE_REPORT](FINAL_ACCEPTANCE_REPORT.md) | Recette Lot7 isolée, 53 exigences et ENF; pas preuve suffisante de migration permanente à lui seul |
| [PERMANENT_DEPLOYMENT_VALIDATION](PERMANENT_DEPLOYMENT_VALIDATION.md) | Source de l’état permanent validé au Lot7B.2, risques et rollback |
| [ML_SECURITY_BASELINE](ML_SECURITY_BASELINE.md) | État initial ancien, preuve conservée |
| [ML_EVALUATION_PROTOCOL](ML_EVALUATION_PROTOCOL.md) | Protocole applicatif et résultats synthétiques, distincts de toutes les études ML |
| [ML_SECURITY_TECHNICAL_GUIDE](ML_SECURITY_TECHNICAL_GUIDE.md) | Guide historique, ajouté un avertissement d’obsolescence opératoire, contenu conservé |
| [Historique de mise en service](DEPLOYMENT_HISTORY.md) | Chronologie opératoire, incidents, mesures et décisions conservés |
| [notebooks](notebooks/) | Trois notebooks applicatifs historiques; non exécutés ni modifiés |
| [captures](captures/) | 30 images suivies dans Git, preuves historiques; aucune nouvelle capture |

Les 13 fichiers Markdown initiaux directement sous `docs/` ont des contenus distincts. Leurs sujets se recouvrent (authentification, ML, commandes et limites), mais aucun doublon byte pour byte n’a été identifié. Leur coexistence est justifiée par la date et le périmètre de chaque recette.

## Documents absents du worktree applicatif ou à consolider

- L’audit du Lot0 `APPLICATION_STATUS.md` existe dans `/home/monol/Projets/PHS-DIA/docs/`, dans le worktree expérimental voisin. Il a été consulté en lecture seule et n’a pas été copié ni modifié. Les rapports applicatifs y font référence textuellement; sa portabilité dans un paquet de livraison reste à traiter.
- `FRONTEND_REVIEW.md` n’a pas été retrouvé dans les emplacements applicatifs et le worktree expérimental examinés. Le rapport UI/UX ne remplace pas automatiquement cette preuve manquante; ne pas reconstituer des résultats prétendument exécutés.
- Guide utilisateur par rôle, UML actualisés, dossier scientifique complet et scénario de démonstration final : prochains lots, non produits ici.
- Installeur entièrement automatisé neuf Keycloak 26.8.2 et récupération reproductible indépendante de `/tmp` : aucune nouvelle recette dans ce lot. Les guides décrivent les préconditions et les procédures disponibles, pas une validation d’installation universelle.
- Sauvegardes et fichiers secrets : volontairement hors dépôt; ils ne sont pas des documents « manquants » à ajouter à Git.

## Obsolescences et contradictions

| Sujet | Référence / observation | Traitement documentaire |
| --- | --- | --- |
| Projet permanent | Anciennes commandes `phs-dia-dev`; actuel `phs-dia-dev-7b2` sur le même volume | README et guides utilisent la nouvelle révision; anciens conteneurs ne doivent pas être démarrés |
| Keycloak | Compose générique 26.6.4; overlay livré 26.8.2 | Overlay obligatoire pour l’existant; pas de modification de Compose dans le Lot8A |
| Port et worktree | Rapports isolés 18881, `/tmp/...`, anciens états arrêtés | Preuves datées; ne pas utiliser comme instruction permanente actuelle |
| Règle nocturne | Ancien guide avant 05h/Faible; code LOGIN hors 08–18h UTC/Moyenne | Avertissement du guide historique et définition actuelle dans sécurité |
| Volume | SDD >3× moyenne/WARNING; code ≥10/10 min/Haute | Arbitrage utilisateur conservant le fixe; conformité au relatif non revendiquée |
| Features ML | SDD plus large, User-Agent/24h; contrat livré à quatre variables | Contrat documenté; collecte User-Agent non supposée disponible |
| Services | SDD références persistantes; trois services en dictionnaire applicatif | Écart conservé, pas de module de gestion autonome ajouté |
| Réentraînement | Expériences enrichies/supervisées contre pipeline applicatif synthétique | Ne pas fusionner les contrats; futur fitting non étiqueté distinct du CSV actuel exigeant is_anomaly |
| Modèle actif | Divers modèles v1/v2/v3 sur isolé; zéro modèle permanent | Versions de test non transférées; règles seules actuellement |
| HTTPS | EI-14 exige HTTPS; HTTP loopback permanent | Écart local explicite, TLS testé isolément seulement |
| Conservation | SDD opérationnel 30j/sécurité 1an/audit 5ans | Pas de purge/archivage automatique PostgreSQL établi |
| Performance | ENF-01 <2s/100k logs, ENF-02 CRUD <500ms, ENF-03 batch <5min/100k | Mesures locales partielles; 169,33s pour règles seules ne qualifie pas l’inférence ni le chargement navigateur à 100k |
| Réconciliation IAM/DB | Comptes marqués non synchronisés et compensation | Pas de réconciliation durable complète; intervention opérateur encore nécessaire |
| Administration master | Aucun administrateur permanent | Récupération temporaire officielle, sauvegardée et contrôlée; suppression après usage |
| Sécurité dépendances | Avis HIGH et mesure JVM provisoire | Scans historiques référencés, pas de nouveau scan, pas de certification |

## Organisation retenue

- Racine : README de présentation, code et configuration; pilotage temporaire archivé hors dépôt. L’historique technique utile reste sous docs/.
- `docs/README.md` : index unique pour choisir une référence actuelle ou une preuve historique.
- `docs/guides/` : six guides techniques actuels, sans déplacement des rapports.
- `docs/specifications/` : PDF v1.0 intacts.
- `docs/*VALIDATION.md`, rapports de recette, protocole et baseline : preuves conservées à leurs chemins, avec avertissement ciblé lorsqu’une instruction est dépassée.
- `docs/captures/` et `docs/notebooks/` : archives utiles conservées.
- Branches/worktrees expérimentaux : conservés séparément; future documentation scientifique référencera les commits et limites sans changer l’application.

Les nouveaux guides renvoient aux preuves au lieu d’en recopier les métriques. Aucun déplacement global n’est nécessaire; une éventuelle arborescence `historique/` serait une décision de livraison ultérieure avec migration explicite des liens.

## Complément Lot8B

Les [sources SRS/SDD v2.0 et UML](design/README.md) et leur [validation](DESIGN_DOCUMENTATION_VALIDATION.md) sont désormais disponibles. Les PDF v1.0 et tous les rapports historiques restent à leurs chemins d’origine. Cette nouvelle édition ne résout pas fonctionnellement les écarts listés : elle les décrit et conserve les exigences initiales.
