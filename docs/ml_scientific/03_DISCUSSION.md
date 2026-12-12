## 14. Pourquoi Isolation Forest reste dans l’application

Les expériences ne montrent pas qu’Isolation Forest est systématiquement meilleur que Gradient Boosting ou XGBoost. S6 montre au contraire un gain du groupe IP et de certaines recettes supervisées sur D3. Cette observation reste conditionnelle au générateur, aux annotations et à la prévalence. Elle ne constitue pas une autorisation d’intégration ni une preuve d’efficacité clinique réelle.

Le choix applicatif conserve une architecture déjà intégrée et testée, un coût modéré et la possibilité d’un fitting sans labels. Les futurs logs Keycloak ne fournissent pas de vérités terrain de compromission; un modèle supervisé ne pourrait pas être réentraîné correctement avec eux seuls. La collecte de labels indépendants, les changements de contrat, la calibration et la qualification d’un nouveau modèle exigeraient un chantier distinct. Le contrat actuel de quatre features est aussi une limite : conserver l’algorithme ne signifie pas que cette représentation est suffisante.

Trois dimensions restent donc séparées : **qualité expérimentale**, **faisabilité de l’apprentissage en exploitation**, **décision de mise en service**. Le résultat opérationnel actuel est même plus prudent qu’un maintien de modèle : **aucun modèle actif dans la pile permanente**, fonctionnement par règles, et nécessité d’une activation explicite ADMIN_SYS pour un candidat futur. Le projet ne remplace pas une politique de sécurité ni un analyste.

## 15. Menaces à la validité scientifique

- **Validité de construction.** Une annotation synthétique exprime un scénario; certaines causes malveillantes ne sont pas identifiables dans les quatre champs observés. Attack IP ne signifie pas compte compromis. La précision/FPR RBA sont relatifs à des annotations imparfaites, pas à une expertise indépendante sur chaque ligne.
- **Validité interne.** Les corrections S5 sont conjointes; leur effet individuel n’est pas identifié. Les références IF S6 diffèrent à la fois par taille, features et composition. Le passage S4 → S5 change aussi le générateur; comparer directement leurs scores ne mesure pas un effet algorithmique pur.
- **Dépendance des exemples.** Des événements partagent utilisateur, incident, IP ou site. Les folds groupés et cohortes réduisent certaines fuites; RBA conserve des utilisateurs/IP entre périodes pour simuler l’usage, avec dépendance de label au réseau. Un grand nombre d’événements n’est pas un grand nombre d’incidents indépendants.
- **Sélection et multiplicité.** Tester plusieurs configurations exploite la validation; D3/D4 ont des fonctions distinctes. Les erreurs des tests finaux sont décrites sans modifier les seuils. Les six études forment un parcours adaptatif; elles ne sont pas six réplications indépendantes d’une hypothèse figée initialement.
- **Validité externe.** Les historiques synthétiques ne reproduisent pas les usages hospitaliers, les équipes, incidents réels, équipements, proxies et politiques de saisie. RBA est resynthétisé et issu d’un autre contexte. Aucun score n’est une preuve de généralisation hospitalière.
- **Mesure opérationnelle.** Les médianes de délai ignorent les incidents non détectés; les faux épisodes dépendent de la règle de regroupement et du calendrier. Une précision équilibrée ne représente pas la valeur prédictive sur des incidents rares.
- **Reproductibilité.** Les matrices et les sources légères sont conservées, les données RBA volumineuses ont été supprimées. S5/S6 n’étaient pas committées. Les dépendances, générations pseudo-aléatoires, environnements et historiques doivent être identiques pour espérer retrouver les scores; un hash seul ne remplace pas un fichier.

## 16. Perspectives raisonnables, sans implémentation

1. Constituer un protocole d’annotation d’incidents et de faux positifs indépendant du modèle, avec provenance, incertitude et contrôle humain. Les prédictions et LOGIN_ERROR ne doivent jamais devenir automatiquement la vérité terrain.
2. Évaluer progressivement des logs synthétiques de recette puis, uniquement avec un cadre autorisé et des données protégées, des logs représentatifs. Un futur jeu réel doit traiter confidentialité, anonymisation, conservation et accès; ce dossier ne fournit pas cette autorisation.
3. Conserver les cas faibles volumes/indiscernables et mesurer ce qui est détectable avec le contrat, plutôt que simplifier le générateur pour atteindre un score. Étudier les nouvelles features comme changements versionnés, avec tests causaux et budget mémoire.
4. Séparer fitting non étiqueté, calibration annotée, benchmark gelé et test chronologique renouvelé. Surveiller dérives, volumes d’alertes, distribution des scores et qualité du contexte. Ne pas prétendre mesurer un rappel réel sans annotations.
5. Examiner une architecture hybride où règles et scores complémentaires sont présentés à un analyste; les objectifs de charge d’alertes et les responsabilités de décision doivent être fixés avant toute automatisation. L’extension de collecte User-Agent doit être justifiée et vérifiée, non présumée disponible.
6. Qualifier séparément la reproductibilité logicielle, la stabilité statistique et l’efficacité de sécurité. Une recette de l’application, un test unitaire et une bonne AP synthétique ne sont pas interchangeables.

## 17. Reproduction documentaire et portée de cette livraison

Le présent lot exécute seulement des scripts de lecture/agrégation des résultats sauvegardés et de rendu local. Les fichiers `tools/ml_docs/` ne font aucun import des modules expérimentaux. Ils produisent des tableaux, vérifient les matrices, rendent des figures et assemblent un PDF sans requêtes HTTP du navigateur. Les notebooks historiques sont conservés comme preuves d’origine, pas réexécutés.

Les vérifications numériques contrôlent les métriques calculables depuis les matrices, les cinq folds S4 et les comptes/classes des manifestes. AP et ROC-AUC ne peuvent être recalculées depuis une matrice; seules la provenance et la plage de valeurs sont contrôlées lorsque les scores ne sont pas disponibles. Les fichiers de preuves sont vérifiés par SHA-256 et la préservation du worktree expérimental par comparaison d’empreintes des fichiers non suivis.

Les erreurs de lecture de schéma JSON ou de chemin rencontrées pendant la préparation documentaire ont conduit à corriger les scripts/liaisons, sans modifier les résultats sources. Les contrôles finaux exécutés et leurs limites figurent dans [ML_DOCUMENTATION_VALIDATION](../ML_DOCUMENTATION_VALIDATION.md). Ce dossier n’est ni une certification ni une validation de mise en production hospitalière.
