# Audit de préparation de livraison — Lot8E

[Bilan global](../FINAL_PROJECT_REPORT.md) · [Checklist](../RELEASE_CHECKLIST.md) · [Notes](../RELEASE_NOTES.md) · [Proposition de PR](../PULL_REQUEST_FINAL.md)

## Preuves et périmètre

| Fichier | Origine / portée |
| --- | --- |
| [repository_audit.json](repository_audit.json) | Blobs/historique accessibles au point 7f507de, cinq secrets locaux connus comparés sans affichage; dix candidats triés comme faux positifs, tailles/chemins et ascendance |
| [github_metadata.json](github_metadata.json) | Lectures gh autorisées : main distant, visibilité privée et anciennes PR; aucune modification distante |
| [initial_audit_provenance.json](initial_audit_provenance.json) | Copie initialement exacte de l’audit non suivi; retrait éditorial du lien de pilotage tracé séparément, original préservé; document historique du 10/12/2026 |
| [INVENTORY.md](INVENTORY.md), [inventory.json](inventory.json) | Emplacements, versions et états des 26 groupes de livrables |
| [CONFORMITY.md](CONFORMITY.md), [functional_status.json](functional_status.json), [nonfunctional_status.json](nonfunctional_status.json) |53 EF,18 ENF,16 EI et cinq EA, sans nouvelle conformité ou nouvelle recette |
| [link_audit.json](link_audit.json) | Contrôle historique des liens/ancres au Lot8E; 18 références d’archives alors non résolues. Le contrôle éditorial actuel est fourni séparément |
| [validation_checks.json](validation_checks.json) | Contrôles finaux des nouveaux fichiers, ignore, versions, liens et préservation des expérimentations |

L’audit ne certifie pas une absence universelle de secrets ou de vulnérabilités. Les images ne sont pas toutes OCRisées; les avis/scans et revues de capture existants sont réutilisés. Les fichiers.env et sauvegardes privées ne sont pas copiés. Les outils n’appellent ni Docker, ni l’application, ni les estimateurs ML.

## Reproduction du contrôle historique

Les commandes de cette section correspondent à l’état du Lot8E. Leurs résultats datés sont conservés. Les gardes de périmètre des anciens validateurs dépendent de cette édition; elles ne constituent pas un contrôle générique de toute réédition documentaire. Pour l’édition actuelle, utiliser la section « Contrôle éditorial actuel » ci-dessous.

Les commandes ci-dessous sont des contrôles documentaires en lecture seule sur les sources et l’historique; leurs résultats sont écrits seulement sous docs/release. Les comparaisons de préservation utilisent le relevé initial privé sous `/tmp/lot8e-preservation.json` lorsqu’il est présent. Les métadonnées GitHub sont datées et ne sont pas rafraîchies automatiquement.

```bash
python3 tools/release/build_inventory.py
python3 tools/release/build_report_tables.py
python3 tools/release/audit_links.py
python3 tools/release/validate_release.py
git diff --check
```

Le contrôle historique complet a déjà été exécuté et ses preuves conservées. Il peut être relancé après de nouveaux commits avec `python3 tools/release/audit_repository.py`; il ne publie rien. Une relance ajoute potentiellement de nouveaux candidats à qualifier et ne doit pas être interprétée comme une approbation automatique. Aucune recette applicative ou nouveau scan d’image n’est déclenché par ces scripts.

Les commandes de **publication** sont uniquement dans la checklist, explicitement suspendues à une autorisation ultérieure. Aucun push, merge, rebase, tag ou suppression n’est exécuté dans ce lot.

## Contrôle éditorial actuel

```bash
python3 tools/release/audit_links.py
python3 tools/release/validate_editorial.py
git diff --check
```

Les résultats sont distincts des preuves historiques : [liens actuels](editorial_link_audit.json), [validation éditoriale](editorial_validation.json), [résolution des références](editorial_link_resolutions.json). Aucun parcours applicatif, état de conteneur ou résultat scientifique n’est requalifié par ces contrôles.
