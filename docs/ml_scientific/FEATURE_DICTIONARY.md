# Dictionnaire des caractéristiques et des conventions

## Notation et causalité

Un événement e=(u, ip, t, r) provient des quatre champs observables `userId`, `ipAddress`, `time`, `type`. r=1 pour LOGIN_ERROR, r=0 pour LOGIN; **r n’est pas le label d’attaque**. Hᵤ(t) représente les événements strictement antérieurs du compte, limités à 30 jours dans l’extracteur natif S3–S6. Wᵤ,Δ contient Hᵤ dont l’horodatage appartient à [t−Δ,t[. Les événements exactement à t sont traités en lot : aucun ne voit les autres de ce lot; chacun peut inclure son propre événement selon la formule. La borne basse est inclusive. Même principe pour les IP. Les historiques sont construits sur les flux complets avant échantillonnage.

Aᵤ,Δ=1+card(Wᵤ,Δ) et Fᵤ,Δ=r+Σrⱼ. Pour un événement à 10:10, les événements de 10:00:00 et 10:09:00 comptent; celui de 09:59:59 ne compte pas. Deux tentatives antérieures, dont un échec, et un succès courant donnent A₁₀=3, F₁₀=1 et taux=1/3. Une quantité « historique » sans inclusion explicite n’utilise jamais le résultat futur d’une authentification.

**Variantes à distinguer :** S1 construit des agrégats courts; S2 utilise notamment les réussites passées pour les habitudes; S3–S4 utilisent une déviation horaire arithmétique; S5–S6 la corrigent circulairement. L’application calcule ses quatre valeurs en SQL sur les événements déjà persistés, incluant ceux au même horodatage; elle n’implémente pas le contrat expérimental complet.

## Quatre caractéristiques applicatives — auth-10m-v1

Ordre immuable du CSV : `failures,attempts,hour,unusual_ip,is_anomaly`. La dernière colonne est une annotation d’évaluation, jamais une entrée de l’estimateur courant.

| Nom / type | Définition exacte à l’inférence | Exemple et limite |
| --- | --- | --- |
| failures / entier | Nombre de LOGIN_ERROR du sujet dans [t−10 min,t], en base | 3 erreurs donnent 3; ne suppose pas une attaque |
| attempts / entier | Nombre de LOGIN ou LOGIN_ERROR du sujet dans [t−10 min,t] | Inclut l’événement collecté; ambiguïtés possibles entre arrivées au même instant |
| hour / entier 0..23 | Heure UTC de t | 23:59 donne 23; écart 23/0 mal représenté sur un axe linéaire |
| unusual_ip / binaire | IP renseignée ET au moins une réussite dans [t−30 j,t[ ET aucune réussite depuis cette IP dans ce même passé | Nouveau compte : 0 faute de référence; NAT, VPN et mobilité limitent l’interprétation |

Source exacte : [detection/service.py](../../backend/app/modules/detection/service.py). Le nom `failures` d’un CSV agrégé ne garantit pas que son producteur ait suivi cette définition : l’import vérifie des bornes et le format, pas la reconstruction d’un historique inexistant dans le CSV.

## Noyau natif expérimental S3–S6 : 24 caractéristiques

Toutes sont numériques, compatibles conceptuellement avec les quatre champs Keycloak; les valeurs marquées manquantes restent une information, pas une preuve de normalité. Les dictionnaires et fenêtres exigent une conservation historique et une politique d’arrivées tardives avant industrialisation.

| Nom / type | Formule et fenêtre | Valeur sans historique, intérêt et limite |
| --- | --- | --- |
| attempts_10min / entier | Aᵤ,10min | 1; activité locale |
| attempts_1h / entier | Aᵤ,60min | 1; rafales étalées |
| attempts_24h / entier | Aᵤ,24h | 1; volume journalier |
| activity_ratio / réel | Aᵤ,10min / Aᵤ,24h | 1 au premier événement; ratio de comptes, sans normalisation par durée |
| failures_10min / entier | Fᵤ,10min | r; erreurs récentes |
| failures_1h / entier | Fᵤ,60min | r; erreurs étalées |
| failures_24h / entier | Fᵤ,24h | r; forte corrélation possible avec les volumes |
| failure_rate_10min / réel [0,1] | Fᵤ,10min / Aᵤ,10min | r; mélange d’erreurs ordinaires et suspectes |
| consecutive_failures / entier | 0 si succès; sinon 1+min(série précédente, taille historique) | r; série interrompue par une réussite, sensible aux événements manquants |
| historical_failure_rate / réel [0,1] | Σrⱼ / card(Hᵤ(t)), sur les 30 jours précédents | 0 si vide; moyenne empirique peu stable en démarrage |
| hour / entier | floor(heure UTC) | Toujours calculable si t valide; valeur discrète |
| day_of_week / entier 0..6 | Jour UTC, lundi=0 | Garde/week-end ne sont pas intrinsèquement anormaux |
| hour_sin / réel | sin(2π hour/24) | Représentation circulaire |
| hour_cos / réel | cos(2π hour/24) | Complément du sinus; seul ne distingue pas toutes les heures |
| time_since_last_attempt / réel s | (t−dernier t antérieur dans Hᵤ)/1000 | 0 si aucun; confond alors nouveau compte et écart nul |
| hour_deviation / réel heures | S3–S4 : abs(hour−moyenne arithmétique); S5–S6 : distance circulaire à la moyenne circulaire de Hᵤ | 0 si vide; voir correction ci-dessous |
| unusual_ip / binaire | IP présente, réussites antérieures >0, aucune depuis cette IP dans Hᵤ | 0 sans référence; historique des réussites uniquement |
| ip_frequency / réel [0,1] | Réussites passées depuis IP / toutes les réussites de Hᵤ | 0 si aucune; le dénominateur inclut les réussites dont l’IP manque |
| ip_change / binaire | IP actuelle et précédente présentes et différentes | 0 si référence absente; changement légitime possible |
| unique_ips_24h / entier | Cardinal des IP connues dans Wᵤ,24h ∪ {IP courante si présente} | 0 si toutes absentes; pas un nombre de machines |
| history_size / entier | card(Hᵤ(t)) | 0; maturité de référence, pas âge global du compte |
| account_activity_days / réel jours | (t−plus ancien événement conservé dans Hᵤ)/86 400 000 | 0; étendue temporelle des 30 derniers jours, pas nombre de jours actifs |
| missing_subject / binaire | 1 si identifiant absent | Ne pas fusionner tous les inconnus en un faux compte |
| missing_ip / binaire | 1 si IP absente | Nécessite une convention de normalisation IPv4/IPv6 |

Source de référence : [extracteur natif archivé](evidence/S3/experiments/ml/public_dataset/src/events.py); [correction circulaire](evidence/S5/experiments/ml/corrected_dataset/src/generator.py). Les minima/maxima/moyennes/médianes et distributions par classe effectivement sauvegardés sont conservés dans les CSV descriptifs de chaque étude, accessibles dans l’[index des preuves](EVIDENCE_INDEX.md). Il n’existe pas de statistiques communes valables pour tous les datasets.

### Correction circulaire

θⱼ=2πhⱼ/24; S=Σsin θⱼ, C=Σcos θⱼ; μ=atan2(S,C).

`hour_deviation = 24/(2π) × abs(((θ−μ+π) mod 2π)−π)`.

Les historiques 23 h et 1 h ont une moyenne circulaire de 0 h; l’événement à minuit est à distance 0 h, et non 12 h comme avec la moyenne arithmétique. La distance corrigée est entre 0 et 12 h. Si le vecteur moyen est quasi nul (`hypot(S,C) ≤ 10⁻⁹ × n`) ou si n=0, le code rend 0 : convention de repli, pas habitude certaine. Le calcul utilise l’heure entière, pas les minutes. L’expiration retire les contributions anciennes.

## S2 : représentation UEBA de 15 caractéristiques

| Groupe | Variables et particularités |
| --- | --- |
| Local (6) | failures, attempts, failure_rate, hour_sin, hour_cos, log_gap=log(1+min(gap_s,86400)); absence de précédent : gap_s=86400 |
| Volume (4) | failures_1h, failures_24h, attempts_24h, pace_ratio=min(10, attempts_24h/(1+history_size/exposure_days)); 0 si historique froid |
| Habitudes (3) | hour_distance=acos(projection normalisée sur la direction habituelle)/π; history_log=log(1+nombre de réussites historiques); cold=1 si moins de cinq réussites historiques |
| Réseau (2) | unusual_ip, ip_frequency calculées à partir des réussites antérieures |

Ces noms proches ne garantissent pas les mêmes formules que S3–S6. L’[implémentation S2](evidence/S2/experiments/ml/src/ueba.py) fait foi, notamment pour les transformations logarithmiques et la gestion des ex æquo temporels. Le coût est lié aux fenêtres actives et aux historiques de réussites, pas seulement au nombre de features.

## S4–S5 : 25e caractéristique

`users_per_ip_10min` / entier = nombre de sujets distincts vus depuis cette IP dans [t−10 min,t[, plus le sujet courant s’il n’y figure pas. Exemple : trois comptes historiques distincts, dont le compte courant, donnent 3 et non 4. Coût : contexte global par IP, impossible à reconstituer à partir d’un échantillon aléatoire de comptes. Deux comptes partageant un proxy ne constituent pas une preuve de compromission.

## S6 : groupes A, B et C

A = quatre historiques (`failures_10min,attempts_10min,hour,unusual_ip`). B = noyau natif 24 + quatre comptes utilisateur supplémentaires + deux indicateurs = **30**. C = B + users_per_ip_10min + douze comptes/taux IP = **43**. Les fenêtres utilisateur 10 et 60 min déjà disponibles ne sont pas dupliquées dans B.

| Famille | Définition | Exemple, manque et interprétation |
| --- | --- | --- |
| user_attempts_1min, user_attempts_5min | Aᵤ,1min et Aᵤ,5min | Incluent l’événement; 1 au démarrage |
| user_failures_1min, user_failures_5min | Fᵤ,1min et Fᵤ,5min | Incluent son résultat; pas un label d’attaque |
| ip_attempts_1min / 5min / 10min / 60min | 1+nombre d’événements antérieurs de l’IP dans la fenêtre | Le contexte porte sur tous les comptes du flux |
| ip_failures_1min / 5min / 10min / 60min | r+nombre d’erreurs antérieures de l’IP | Un proxy mal configuré peut créer le même signal |
| ip_distinct_users_1min / 5min / 60min | Cardinal des utilisateurs antérieurs ∪ utilisateur courant | La version 10 min est users_per_ip_10min |
| ip_failure_rate | ip_failures_5min / ip_attempts_5min | 0 si IP absente; même niveau de bruit que les événements |
| new_ip_since_success | Dernière réussite du compte ≤30 jours, IP présente et différente de celle de cette réussite | Ce n’est pas une IP jamais vue : une seconde IP régulière suffit |
| failure_then_success | Succès courant ET au moins un échec du compte dans les cinq minutes précédentes | Ne signifie ni séquence immédiatement consécutive, ni attaque confirmée |

Source : [features S6](evidence/S6/experiments/ml/behavioral_features/src/features.py). Les champs sensibles, identifiants, IP brutes, rôles, profils, incidents, scénarios et paramètres cachés servent à l’audit des simulations, jamais à l’entrée des modèles. User-Agent/OS/GeoIP ne sont pas requis dans ces groupes; la collecte applicative ne fournit pas ces enrichissements comme un contrat garanti.

## Sélection et redondances

L’importance Gini additionne la baisse d’impureté pondérée de chaque séparation utilisant une feature. Elle favorise les variables offrant beaucoup de seuils; deux variables corrélées se partagent le crédit de façon instable. La permutation mesure la baisse de l’AP lorsque l’on perturbe une colonne sur une validation distincte; des redondances peuvent masquer son utilité, et une importance négative peut relever du bruit. Une importance supervisée n’établit pas l’utilité pour Isolation Forest.

S3 compare notamment top3/5/8/12 et toutes; S4 compare quatre/top5/top10/toutes, avec sélection dans les folds. S5 conserve le top10 S4 pour isoler les corrections. S6 compare des groupes préétablis A/B/C et produit un classement diagnostique Gini/permutation; il ne faut pas le décrire comme une nouvelle validation croisée de tous les sous-ensembles.

Top10 S4, dans l’ordre du contrat figé : **failure_rate_10min, failures_1h, ip_frequency, time_since_last_attempt, failures_10min, failures_24h, attempts_10min, historical_failure_rate, attempts_1h, unusual_ip**. Les classements réels complets sont dans les CSV `ranking`, `feature_importance` et `feature_ranking`, pas dans un classement universel reconstruit.

## Limites de disponibilité et de coût

Une file temporelle peut traiter les comptes de fenêtres en coût amorti faible, mais les utilisateurs/IP distincts exigent des compteurs avec expiration. La mémoire croît avec les entités et événements dans les fenêtres; elle n’est pas constante à l’échelle d’un hôpital. Les retards, corrections d’horodatage, durées de conservation et redémarrages exigent un état persistant avant déploiement. NAT, DHCP, VPN, IPv6 temporaires, reverse proxies et postes partagés interdisent d’identifier une personne ou une machine par la seule IP. Une IP absente ou nouvelle n’est jamais une preuve autonome d’attaque.
