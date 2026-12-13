# PHS-DIA — Checklist de livraison

**Lot8E · état documentaire du 13 décembre 2026 · aucune publication autorisée à ce stade**

Cocher une opération de préparation ne signifie ni qu’elle a été exécutée sur le permanent, ni que la publication est approuvée. Les preuves sont dans le [rapport final](FINAL_PROJECT_REPORT.md), l’[inventaire](release/INVENTORY.md) et les [contrôles](release/validation_checks.json).

## 1. Terminé dans le dépôt local

- [x] Branche `feat/application-finalization`, départ 7f507de et arbre initial propre vérifiés.
- [x] AGENTS/checkpoint et documents de référence consultés; aucune fonctionnalité modifiée.
- [x] Livraison applicative locale et preuves de recette identifiées; absence de modèle actif permanente explicitement conservée.
- [x] Code backend/frontend/infra identique à50ad8e1; aucune répétition de recette sans nécessité.
- [x] SRS/SDD v1 conservés, v2 et 28 UML livrés; six guides techniques, guide utilisateur/PDF et dossier ML scientifique présents.
- [x]53 EF et 18 ENF synthétisées avec limites;16 EI et cinq EA conservées. Aucun statut de conformité totale.
- [x] Démonstration principale/secours et cycle ML manuel préparés, non exécutés.
- [x] CSV S1 existant projeté au format applicatif disponible, 34 907 octets; aucun entraînement ni génération nouvelle.
- [x] Audit des fichiers et de l’historique : aucun secret confirmé; dix candidats revus comme faux positifs; limites de méthode explicites.
- [x] Aucun blob≥1 Mio, sauvegarde sensible, modèle binaire ou temporaire suivi détecté au point d’audit.
- [x] Protection `.gitignore` complétée pour sauvegardes/archives/modèles et sorties temporaires, sans ignorer les livrables légitimes.
- [x] Audit initial retrouvé, copié exactement et identifié comme historique; original non suivi préservé.
- [x] Liens actuels contrôlés;18 liens absents d’archives scientifiques laissés intacts et signalés.
- [x] Métadonnées GitHub lues sans modification; main distant observé égal au main local, dépôt privé, PR nº4 encore ouverte.
- [x] PR finale préparée dans [PULL_REQUEST_FINAL.md](PULL_REQUEST_FINAL.md), sans création distante.
- [x] Rapports, index et checkpoint actualisés; examen des diffs/index puis commit local des livrables de ce lot.

Le résultat final des contrôles d’index/whitespace et le hash du commit local sont fournis dans le bilan de livraison. Ils ne constituent pas une autorisation de push.

## 2. Intervention de l’utilisatrice encore nécessaire

- [ ] Lire le bilan et donner **une autorisation explicite de publication GitHub** de la branche applicative.
- [ ] Décider du traitement de la PR frontend nº4 (conserver, clôturer ou signaler remplacée); ne pas la fusionner automatiquement.
- [ ] Arbitrer individuellement les sept propositions [P-01..P-07](DECISIONS_A_VALIDER.md), ou confirmer leur maintien en attente dans le dossier publié. Leur absence d’arbitrage n’est pas cachée.
- [ ] Effectuer personnellement la démonstration et noter ses résultats; aucune réussite live n’est préremplie.
- [ ] Si souhaité, réaliser personnellement le cycle ML manuel. L’absence d’actif reste l’état valide de référence tant qu’aucune décision n’est prise.
- [ ] Avant diffusion élargie, décider de la licence/modalité de redistribution et vérifier les conditions des contributions/attributions; aucun fichier LICENSE n’est ajouté automatiquement.
- [ ] Avant tout autre périmètre que le local, traiter IAM durable, TLS, HIGH/JVM, réconciliation et qualification des performances dans des travaux autorisés séparément.

## 3. Contrôles à faire seulement après autorisation de publication

Les commandes suivantes sont **recommandées pour plus tard**. Elles ne sont pas exécutées au Lot8E. Elles ne modifient pas la pile applicative. `fetch` actualise les références distantes locales; le push et la création de PR écrivent sur GitHub et nécessitent l’accord explicite annoncé.

### 3.1 Vérifier de nouveau les références

```bash
cd /home/monol/Projets/PHS-DIA-app
git status --short
git branch --show-current
git log -1 --oneline
# Exiger la bonne branche et un worktree propre avant publication.
test "$(git branch --show-current)" = feat/application-finalization
test -z "$(git status --porcelain)"
# Après autorisation seulement : actualisation distante, sans prune.
git fetch origin
git log --left-right --oneline origin/main...feat/application-finalization
git merge-base --is-ancestor origin/main feat/application-finalization
git diff --check origin/main...feat/application-finalization
git diff --stat origin/main...feat/application-finalization
```

Arrêter le parcours si une commande de garde échoue. Si main a évolué hors de l’ascendance, examiner les écarts et demander une décision : ne pas lancer automatiquement un merge/rebase ou une réécriture. Relire la liste des fichiers et le contrôle de confidentialité si de nouveaux changements sont intervenus après l’audit. Aucune commande de push de toutes les branches n’est nécessaire.

### 3.2 Publier uniquement la branche applicative

Après accord et contrôles précédents :

```bash
git push --set-upstream origin feat/application-finalization
```

Cette commande conserve l’historique et ne fusionne pas main. Les branches expérimentales et fichiers non suivis locaux ne sont pas sélectionnés par ce push. Vérifier la sortie de la commande et ne pas utiliser de force push.

### 3.3 Préparer la revue finale sans doublon

```bash
gh pr list --repo lamiaekhedrani-boop/PHS-DIA --state open --head feat/application-finalization
# Seulement si aucune PR de cette branche n’existe déjà et après accord de publication :
gh pr create --repo lamiaekhedrani-boop/PHS-DIA --base main --head feat/application-finalization --draft --title "Finaliser PHS-DIA : application sécurisée locale et dossier de livraison" --body-file docs/PULL_REQUEST_FINAL.md
```

Si une PR existe déjà, la consulter et décider de son actualisation au lieu d’en créer une autre. La proposition est un brouillon pour revue, pas une approbation des sept arbitrages. Les liens de la description pointent sur la branche et deviennent accessibles après son push. Attendre les vérifications CI réellement exécutées puis traiter les éventuels échecs. Aucune commande de merge ou de suppression de branche n’est fournie pour ce lot.

## 4. Conditions restant exclues

Aucune exposition publique de l’application, aucune migration/redémarrage permanent, rotation de secrets, récupération privilégiée, activation expérimentale ou suppression de volume n’est impliquée par la publication du code. Le dépôt a été observé privé; aucun changement de visibilité n’est autorisé ici. Les sauvegardes privées, dumps IAM, fichiers.env et fichiers locaux de credentials ne doivent pas être joints à la PR.

La fusion éventuelle, un tag de version et une diffusion externe restent des décisions distinctes. La checklist n’affirme ni certification ni aptitude à une exploitation hospitalière réelle.
