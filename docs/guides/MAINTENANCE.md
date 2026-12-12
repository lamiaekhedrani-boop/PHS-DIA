# Sauvegarde, restauration et maintenance

[Documentation](../README.md) · [Installation](INSTALLATION_DEPLOIEMENT.md) · [Recette et rollback](../PERMANENT_DEPLOYMENT_VALIDATION.md)

Les procédures ci-dessous sont des opérations de maintenance à planifier. Elles ne sont pas exécutées pendant la rédaction du Lot8A. Le volume permanent n’est jamais une cible de test de restauration.

## Points de sauvegarde existants

| Emplacement local protégé, hors Git | Preuve |
| --- | --- |
| `/home/monol/.local/state/phs-dia/lot7b-pre-e6471ee` | Volume froid, dumps `phs_app`/`phs_iam`, globals, `.env`, configuration et images d’avant migration. Restauration distincte, comptes de lignes, `pg_amcheck`, intégrité et empreintes vérifiés au Lot7 |
| `/home/monol/.local/state/phs-dia/lot7b-post-7ee8fc9` | Dumps logiques postmigration, Compose et inventaire conteneurs. Catalogue et empreintes vérifiés; restauration complète de ce second point non rejouée |

Répertoires 0700, fichiers 0600. Les dumps IAM comprennent comptes, mots de passe hashés, secrets/configurations MFA, clients et realm; les dumps app comprennent datasets et métadonnées nécessaires à la reconstruction ML. Les inventaires conteneurs et `.env` peuvent contenir des secrets. Ne jamais les afficher dans une capture, les joindre à un rapport public ou les indexer dans Git. Une empreinte correcte ne remplace pas une restauration testée.

## Préparer une nouvelle sauvegarde cohérente

Mesurer l’espace et vérifier la cible, les images et l’absence d’une autre instance PostgreSQL sur le volume. Geler les opérations utilisateurs. Pour un point coordonné des deux bases, arrêter frontend, backend (collecteur compris) et Keycloak, puis dumper les deux bases avec PostgreSQL encore démarré. Chaque `pg_dump` est cohérent pour sa base; deux dumps pendant des écritures IAM/métier concurrentes ne garantissent pas un instant commun.

Exemple pour la révision actuelle, après préparation de la fenêtre :

```bash
cd /home/monol/Projets/PHS-DIA-app
PHS_PERMANENT_ENV_FILE=/home/monol/Projets/PHS-DIA/.env
# Choisir un répertoire privé neuf, jamais un point de sauvegarde existant.
PHS_BACKUP_DIR=/home/monol/.local/state/phs-dia/backup-manuel-neuf
umask 077
test ! -e "$PHS_BACKUP_DIR"
mkdir -m 700 "$PHS_BACKUP_DIR"
docker compose --env-file "$PHS_PERMANENT_ENV_FILE" -p phs-dia-dev-7b2 -f compose.yaml -f infra/deploy/compose.permanent.yaml stop frontend backend keycloak
docker exec phs-dia-dev-7b2-postgres-1 pg_dump -U postgres -Fc phs_app > "$PHS_BACKUP_DIR/phs_app.dump"
docker exec phs-dia-dev-7b2-postgres-1 pg_dump -U postgres -Fc phs_iam > "$PHS_BACKUP_DIR/phs_iam.dump"
docker exec phs-dia-dev-7b2-postgres-1 pg_dumpall -U postgres --globals-only > "$PHS_BACKUP_DIR/globals.sql"
docker exec -i phs-dia-dev-7b2-postgres-1 pg_restore -l < "$PHS_BACKUP_DIR/phs_app.dump" >/dev/null
docker exec -i phs-dia-dev-7b2-postgres-1 pg_restore -l < "$PHS_BACKUP_DIR/phs_iam.dump" >/dev/null
```

À chaque erreur, conserver les fichiers et le code de sortie, et décider de reprendre le service ou de corriger avant toute migration. Dans la même fenêtre, copier `.env` avec permissions 0600, Compose et overlays, configuration Nginx, thème et import realm, référence du commit et inventaire des IDs d’images. Sauvegarder les images locales si elles ne sont pas disponibles par une référence durable. L’export de realm seul n’est pas un substitut au dump IAM pour conserver tous les éléments de restauration.

Pour une copie froide, arrêter aussi PostgreSQL et lire le volume en lecture seule, comme lors du Lot7. Ne jamais archiver les fichiers de données pendant qu’un PostgreSQL les modifie. Une fois le point établi et contrôlé, reprendre la nouvelle révision avec le `up -d --no-build --pull never` du guide d’installation. Générer un manifeste SHA-256 depuis le répertoire de sauvegarde et le vérifier **depuis ce répertoire**.

## Restaurer sur une cible distincte

1. Vérifier les SHA-256, versions PostgreSQL et images sauvegardées. Choisir un volume et un nom de conteneur neufs, réseau isolé et aucun port public.
2. Restaurer l’archive froide dans le volume neuf, puis démarrer un seul PostgreSQL de même version majeure. Ce volume contient déjà les rôles et bases du point sauvegardé.
3. Pour éprouver aussi les dumps, créer des bases neuves de contrôle avec propriétaires `phs_app` et `phs_iam`, puis `pg_restore --exit-on-error -1` sur ces bases. Ne pas utiliser `--clean` contre une base existante. Une restauration purement logique sur cluster vierge doit traiter préalablement les globals et leurs secrets.
4. Comparer les nombres de lignes par table, identités, credentials et MFA par empreintes, affectations/entrées et états ML. Vérifier `pg_amcheck`, la chaîne d’audit, Alembic et la reconstruction du modèle s’il existe. Tester les migrations proposées sur cette copie.
5. Documenter les résultats avant tout changement permanent. La réussite de `pg_restore -l` seule prouve seulement la lecture du catalogue.

Le [rapport permanent](../PERMANENT_DEPLOYMENT_VALIDATION.md) conserve la commande de restauration froide utilisée et les limites du rollback. Une restauration ou un export peut afficher des données sensibles : ne conserver que des résultats agrégés dans les rapports.

## Retour arrière et modèles

Après migration Keycloak, l’ancien binaire 26.6.4 ne doit pas lire la base IAM migrée. Arrêter la révision actuelle, sauvegarder les nouvelles écritures, puis reconstruire une cible avec la sauvegarde pré-migration, ses anciennes images et un réseau libre. La bascule de port local n’a lieu qu’après recette de cette cible. Les anciens conteneurs, conservés arrêtés, pointent toujours vers le volume migré; les redémarrer n’effectue pas un rollback.

Aucun modèle actif n’est présent aujourd’hui. Si un modèle est un jour approuvé, sauvegarder ensemble `ml_datasets`, `ml_models`, rapports, empreintes, contrat, recette, seuil et version Scikit-learn. L’estimateur est reconstruit à partir de ces éléments; ne pas considérer un fichier de modèle isolé ou un dump incomplet comme suffisant. Aucun modèle ne doit être activé automatiquement à une restauration.

## Surveillance et entretien

- Vérifier `/health`, le statut réel de collecte, les erreurs IAM et l’intégrité métier avec un ADMIN_SYS autorisé. Le bouton d’actualisation du dashboard est nécessaire après un changement de statut non rafraîchi.
- Examiner les avis HIGH et la version JDK avant toute mise à jour ciblée. La mitigation JVM reste temporaire; ne pas la retirer sans validation du correctif fournisseur.
- Les tables de journaux PostgreSQL n’ont pas de purge automatique. Le SDD décrit une politique de conservation, pas une implémentation de rotation. Préparer une procédure d’archivage/ancrage avant toute suppression.
- Une désynchronisation IAM/app doit être diagnostiquée; réenregistrer le profil complet depuis un autre ADMIN_SYS lorsque la cause est traitée. La compensation d’un compte orphelin exige une action IAM autorisée; ne pas contourner en modifiant directement les tables internes Keycloak.
- Toute modification de secret enregistré nécessite une rotation coordonnée; remplacer `.env` seul ne met pas à jour le stockage IAM/SQL.

Commandes interdites sur les données livrées : suppression de volumes, `down -v`, `docker system prune`, réimport de realm ou réinitialisation de comptes pour faciliter une recette.
