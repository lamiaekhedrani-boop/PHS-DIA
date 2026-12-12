# Compatibilité avec la collecte Keycloak

| RBA | Événement Keycloak | PostgreSQL |
|---|---|---|
| User ID | userId | auth_events.subject, nullable |
| IP Address | ipAddress | auth_events.ip, nullable |
| Login Timestamp | time en millisecondes Unix | auth_events.occurred_at, avec fuseau |
| Login Successful | LOGIN / LOGIN_ERROR | auth_events.kind |

Le collecteur persiste aussi l'identifiant, l'erreur et, après inférence, éventuellement le score. Aucun User-Agent, type d'appareil, navigateur ni OS n'est persisté. Le groupe enrichi demande une collecte dédiée. Évaluer d'abord le contenu réel de l'API d'événements de la version déployée. Une extension côté serveur ou une collecte au point d'entrée devrait garder un identifiant de corrélation, des accès restreints et des attributs minimisés. Le type déduit d'un User-Agent reste une déclaration du client.

Les échecs pour compte inconnu peuvent manquer de `userId`. Le service actuel ignore tout événement sans sujet pour la détection. Le contrat étudié conserve les tentatives anonymes sans les agréger sous un compte fictif. Il faut mesurer leur couverture en environnement de recette. L'indexation réseau d'un compte inconnu demanderait une conception spécifique. Les IP sont normalisées avec IPv4 et IPv6 compressées, y compris le rabattement des IPv4 mappées. Les adresses invalides deviennent absentes.

Nginx écrit `X-Forwarded-For` à partir de `$remote_addr`. Une chaîne de proxy supplémentaire, un accès direct à Keycloak ou une configuration différente de confiance des proxys peuvent changer l'adresse enregistrée. La vérification en recette doit comparer l'IP du client contrôlé, celle du proxy et l'événement généré. Les horodatages sont convertis en UTC. RBA fournit des chaînes sans zone, interprétées ici comme UTC par convention expérimentale. Consigner la convention de l'éditeur si elle est confirmée.

La collecte trie chaque lot, déduplique par identifiant Keycloak, ou par empreinte de sept champs si l'identifiant manque, avec contrainte primaire PostgreSQL. Deux événements distincts ayant les mêmes sept valeurs peuvent être fusionnés en mode de repli. Un verrou transactionnel sérialise les collecteurs. Le point de reprise utilise le maximum des instants persistés avec un jour de recouvrement et un filtre par date. Une arrivée tardive peut modifier un historique reconstruit sans réévaluer les scores déjà émis. La pagination par offset et les insertions concurrentes côté Keycloak méritent un contrôle de complétude.

Le realm versionné fixe `eventsExpiration` à 2 592 000 secondes. La détection SQL lit jusqu'à 30 jours. Ces deux éléments ne démontrent pas une purge en PostgreSQL. Confirmer la durée réellement disponible, la purge, les reprises, les trous de collecte et le fuseau appliqué par le serveur. Le calcul en ligne devrait appliquer une politique d'arrivée tardive versionnée, avec délai de stabilisation ou snapshots basés sur la disponibilité effective des événements. L'historique expérimental suppose une disponibilité à l'instant de l'événement.

Références locales : `backend/app/modules/audit/{collector,models}.py`, `backend/app/modules/detection/service.py`, `frontend/deploy/default.conf`, `infra/keycloak/phs-dia-realm.json`. Les observations décrivent le code et la configuration versionnée. Les conteneurs arrêtés n'ont pas permis une vérification de bout en bout.

Le fichier RBA lu pendant le pilote comporte les en-têtes exacts `index`, `Login Timestamp`, `User ID`, `Round-Trip Time [ms]`, `IP Address`, `Country`, `Region`, `City`, `ASN`, `User Agent String`, `Browser Name and Version`, `OS Name and Version`, `Device Type`, `Login Successful`, `Is Attack IP` et `Is Account Takeover`. Les lignes CSV sont lues en texte. L'identifiant source est converti en entier, les identifiants de compte décimaux sont conservés comme chaînes opaques et les trois colonnes booléennes sont converties strictement. Les horodatages observés sont des chaînes ISO avec millisecondes. Les champs géographiques, ASN, RTT et User-Agent ne sont pas convertis pour le fitting. Le profil distingue champs vides et codes de manque représentés par un tiret.
