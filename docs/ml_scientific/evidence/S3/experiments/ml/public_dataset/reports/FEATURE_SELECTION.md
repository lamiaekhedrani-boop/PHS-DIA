# Contrat causal et sélection des caractéristiques

Le contrat `auth-causal-30j-v1` reçoit un instant UTC en millisecondes, un identifiant de compte facultatif, une IP canonique facultative et l'issue de la tentative. Les annotations Attack IP et ATO suivent des chemins distincts. Les identifiants et les adresses brutes servent aux historiques et aux diagnostics de couverture. La matrice de fitting contient uniquement les caractéristiques numériques documentées ici.

Pour un événement à l'instant (t), (H_w) désigne les événements du même compte dans ([t-w,t)). Les événements au même instant sont traités en groupe, puis incorporés à l'historique dans l'ordre stable des identifiants. (n_w=|H_w|), (f_w) est le nombre d'échecs, (e) vaut 1 si l'événement courant échoue. (H=H_{30j}), (S) compte tous ses succès, (S_i) ses succès depuis l'adresse courante (i). Les ratios à dénominateur nul valent zéro. La durée de warm-up est de 30 jours sur le jeu complet.

| Caractéristique | Formule, type et intérêt |
|---|---|
| attempts_10min, attempts_1h, attempts_24h | (n_w+1), entiers. Mesurent les rafales et le volume récent. |
| activity_ratio | ((n_{10min}+1)/(n_{24h}+1)), flottant. Mesure la concentration récente. |
| failures_10min, failures_1h, failures_24h | (f_w+e), entiers. Mesurent le volume récent d'échecs. |
| failure_rate_10min | ((f_{10min}+e)/(n_{10min}+1)), flottant. Mesure la proportion d'échecs récents. |
| consecutive_failures | 0 en cas de succès, sinon 1 + longueur de la suite d'échecs en fin de (H). Entier, mesure la répétition. |
| historical_failure_rate | (f_{30j}/n_{30j}), flottant. Estime le bruit de fond par compte. |
| hour, day_of_week | Heure UTC 0–23 et jour UTC 0–6 à partir du lundi. Entiers, détectent des habitudes temporelles. |
| hour_sin, hour_cos | (sin(2\pi h/24)), (cos(2\pi h/24)), flottants. Rendent 23 h et 0 h proches. |
| time_since_last_attempt | ((t-\max H)/1000) en secondes, zéro pour un historique vide. Flottant, mesure la cadence. |
| hour_deviation | (|h-\mathrm{moyenne}_{H}(h)|), zéro si vide. Flottant. Signal d'horaire inhabituel avec discontinuité à minuit. |
| unusual_ip | (1[i\text{ connu comme champ},S>0,S_i=0]), entier binaire. Mesure la nouveauté de l'IP parmi les succès précédents. |
| ip_frequency | (S_i/S) pour une IP disponible, zéro sinon. Flottant, mesure l'usage habituel. |
| ip_change | 1 si l'IP courante et celle du dernier événement de (H) sont présentes et différentes. Entier binaire. |
| unique_ips_24h | Cardinal des IP présentes dans (H_{24h}) plus l'IP actuelle si disponible et nouvelle sur cette fenêtre. Entier, mesure la dispersion. |
| history_size | (n_{30j}), entier. Mesure la profondeur de l'historique disponible. |
| account_activity_days | ((t-\min H)/86400000), zéro si vide. Flottant. Mesure l'ancienneté visible sur 30 jours. |
| missing_subject, missing_ip | Drapeaux binaires. Distinguent une information absente d'un historique réellement vide. |

Les comptes absents n'alimentent aucun historique commun. Un nouveau compte a des comptages courants, une IP inhabituelle à zéro et des signaux historiques à zéro. L'IP manquante ou invalide est exclue des ensembles d'IP. Les fenêtres incluent l'événement courant uniquement via les termes explicites (+1), (+e), la suite d'échecs ou le cardinal IP spécifié. L'issue courante est admissible pour la détection après collecte. Un usage avant authentification imposerait un contrat différent.

L'état ne couvre qu'un compte à la fois. Chaque insertion et expiration coûte un nombre constant d'opérations amorties par fenêtre. Les compteurs et les files consomment une mémoire proportionnelle aux événements d'un compte sur les 30 derniers jours. Le tri et les index SQLite sont calculés sur disque. `users_per_ip_10min` est exclue de cette campagne car ce parcours ne calcule pas un contexte réseau global chronologique. Les champs natifs sont disponibles à partir des événements collectés, sous réserve de vérifier les IP et les timestamps en déploiement. Le groupe B utilise des indicatrices de type d'appareil, avec une catégorie inconnue. Il exclut les chaînes User-Agent complètes et les valeurs de navigateur et d'OS à forte cardinalité.

Tous les historiques excluent les événements futurs et les égalités temporelles au moment du score. Des IP peuvent être partagées entre périodes. La fréquence et la nouveauté résument un historique causal mais peuvent rester indirectement corrélées à l'identité d'une IP. D3 inclut un diagnostic sur les utilisateurs et IP absents de D1. Le contrat historique de PHS-DIA compte les événements à temps égal déjà persistés dans l'ordre du collecteur. Le sous-ensemble de quatre variables reproduit leurs familles, avec des sémantiques propres à ce contrat. M1 et M6 ont été mesurés avec leurs recettes et cibles synthétiques. Leurs scores historiques ne constituent pas une mesure comparable de transfert vers RBA.

## Arbres supervisés

L'impureté de Gini d'un nœud est (1-\sum_k p_k^2). Pour un seuil (s) sur une variable (j), l'arbre maximise (G(p)-w_gG(g)-w_dG(d)) parmi les séparations admissibles. Les probabilités et les poids reflètent les poids d'échantillon lorsqu'ils sont fournis. `feature_importances_` agrège les baisses pondérées d'impureté par variable, puis les normalise. Une profondeur de 4 et au moins 15 lignes par feuille limitent les divisions opportunistes. Une forêt de 40 arbres de profondeur 7 apporte un contrôle de stabilité à un autre niveau de régularisation.

Les importances d'impureté peuvent favoriser les variables ayant beaucoup de seuils. Des variables corrélées peuvent capter le même gain et s'échanger leurs rangs. Sur D2, l'importance par permutation est la baisse d'Average Precision après mélange d'une colonne, répétée trois fois, avec les poids d'inclusion. Une faible importance peut refléter une variable substituable ou une association peu stable. L'ordre principal vient de la permutation de la forêt sur D2. Les modèles Isolation Forest évaluent ensuite séparément chacune des tailles demandées. La performance de chaque sous-ensemble est décidée sur D3.

Les histogrammes pondérés décrivent la distribution estimée par classe. Les boxplots, les médianes et la corrélation de Spearman dépendent de l'échantillon conservé. Les graphiques et classements calculés sont dans `results/full/`. Une concentration des comptages à 1 indique surtout une activité isolée. Un chevauchement visible des classes indique que la variable nécessite du contexte. Les colonnes horaires cycliques et leurs variables d'origine, ainsi que les compteurs emboîtés, peuvent expliquer des rangs instables. Les événements non annotés à volume élevé sont des cas à examiner et restent non étiquetés.

L'alerte à seuil figé est comparée à l'annotation Attack IP. Modifier la contamination d'Isolation Forest déplace son offset de décision. Avec la convention `-score_samples` et recalibration externe, le contrôle à 5 % de contamination doit produire le même score continu à données, graine et arbres identiques. Les variations ciblées de graine mesurent la sensibilité et restent hors de la compétition pour choisir V1. Les variantes de profondeur supervisée ont une fonction de régularisation. Un arbre plus profond ou une feuille plus petite peuvent épouser des combinaisons spécifiques à D1 qui disparaissent sur D2.

## Lecture des résultats mesurés

Sur les 61 346 lignes conservées de D1, 26 252 ont moins de trois événements antérieurs disponibles. Les indicateurs `missing_subject` et `missing_ip` sont constants. On compte 15 688 événements sans annotation Attack IP positive ayant au moins dix tentatives dans les dix minutes. Le volume d'événements d'un seul identifiant explique une partie des très grands historiques. Les médianes observées du nombre de tentatives dans les dix minutes sont de 2 chez les lignes non annotées et de 67 chez les lignes annotées. L'historique médian est respectivement de 4 et 772 094 événements dans l'échantillon. Les classes restent multimodales et les médianes ne décrivent pas un compte typique.

L'arbre à Gini place `failures_1h` en tête, suivi de `time_since_last_attempt` et de `hour`. La forêt classe `failures_10min`, `account_activity_days` et `hour` en tête selon Gini. La permutation de la forêt sur D2 place `hour`, `time_since_last_attempt` et `account_activity_days` aux trois premiers rangs, avec des baisses moyennes d'AP de 1,10, 0,80 et 0,75 point. L'écart entre les classements reflète des critères distincts et les compensations possibles entre comptages. Le gain observé en classification supervisée n'est pas transférable directement à Isolation Forest.

Le panel de 670 observations non annotées et 650 annotées a été réalisé sans remplacement. Les références supervisées obtenues sur ce panel ont un rappel D3 de 1,02 % pour l'arbre et de 3,34 % pour la forêt. La forêt avec pondération de population et rééquilibrage des classes atteint 7,44 % de rappel pour 3,09 % de FPR sur D3. Le scénario nommé `sous_echantillon_4_1` dans la campagne initiale a plafonné les négatifs disponibles et atteint 41 455 négatifs pour 19 891 positifs, soit 2,08 pour 1. Le contrôle supervisé séparé ajuste également le nombre de positifs pour obtenir exactement quatre négatifs pour un positif. Ce contrôle utilise les seules périodes D1 à D3 et ne participe pas à la sélection V1. [Résultats du contrôle](results/full/supervised_control.json)

V1 utilise les huit premiers rangs de la permutation forêt et un fitting sans annotation Attack IP positive. Son FPR estimé passe de 5,00 % sur D2 à 4,35 % sur D3. À ce seuil, le rappel est de 4,36 % sur D3 et de 3,88 % sur D4. Sur D3, la précision estimée est de 9,13 % dans la population et de 53,85 % sur le panel équilibré. Les recettes utilisant le type d'appareil présentent un FPR D3 de 41,27 % et 35,96 % selon leur composition. Les mêmes recettes natives complètes ont des FPR de 29,43 % et 27,26 %. Ces résultats ne justifient pas de collecte enrichie pour le modèle étudié. Les autres budgets et résultats par candidat sont disponibles dans [les résultats bruts](results/full/candidates.json).
