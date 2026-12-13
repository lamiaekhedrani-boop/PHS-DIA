# Supports de démonstration — Lot8D

[Guide utilisateur](../GUIDE_UTILISATEUR.md) · [PDF](../GUIDE_UTILISATEUR.pdf) · [Scénario principal/secours](../GUIDE_DEMONSTRATION.md) · [Cycle ML manuel](../GUIDE_ACTIVATION_ML.md) · [Arbitrages](../DECISIONS_A_VALIDER.md)

## Contenu et conservation

- `fixtures/DEMO-S1-auth10m.csv` : copie légère des cinq colonnes applicatives du train synthétique S1 existant, sans génération/recalcul/rééchantillonnage. Aucune donnée utilisateur/patient réelle, aucun identifiant brut et aucun modèle entraîné.
- `fixtures/DEMO-S1-auth10m.provenance.json` : source et empreintes, dimensions, labels, période et limites. La source expérimentale reste inchangée dans son worktree; son hash correspond au manifeste scientifique archivé.
- `captures_manifest.json` : empreintes et références Git des 14 captures existantes Lot6B. Elles ne sont pas retouchées. Les compteurs, comptes et versions visibles sont historiques et ne décrivent pas l’état permanent courant.
- `pdf_checks.json` : images réellement chargées, tables et absence de requête HTTP pendant le rendu du guide.
- `validation_checks.json` : résultats des contrôles documentaires, projection CSV, propositions et confidentialité.

Aucun entraînement ou activation n’est réalisé au Lot8D. L’utilisatrice peut effectuer personnellement le cycle avec le guide dédié; une simple lecture de ces documents ne modifie pas la pile. Le scénario principal présente le cycle ML sans cliquer sur les actions mutantes.

## Reproduction documentaire locale

Les outils sont dans `tools/user_docs/`. Le rendu réutilise la CSS du dossier scientifique sans exécuter son pipeline; seule la bibliothèque Markdown est nécessaire au Python documentaire. Playwright/Chromium proviennent des outils frontend déjà installés. L’environnement temporaire employé pour cette livraison est `/tmp/phs-user-docs-venv`; s’il a disparu, utiliser un environnement documentaire équivalent contenant les dépendances épinglées, sans installer globalement.

Depuis `/home/monol/Projets/PHS-DIA-app` :

```bash
/tmp/phs-user-docs-venv/bin/python tools/user_docs/render.py
node tools/user_docs/print.mjs
pdftotext -layout docs/GUIDE_UTILISATEUR.pdf /tmp/phs-user-docs-html/GUIDE_UTILISATEUR.txt
pdfinfo docs/GUIDE_UTILISATEUR.pdf
python3 tools/user_docs/validate.py
git diff --check
```

Ces commandes n’appellent pas les API et n’entraînent aucun modèle. Le navigateur imprime seulement le HTML local; les accès HTTP sont bloqués. Les fichiers intermédiaires et images de revue restent dans `/tmp`. Le validateur compare également la copie CSV à sa source locale lorsqu’on reproduit la recette dans ce worktree; les seules empreintes ne suffisent pas à prouver une projection si cette source manque.

La création d’un compte, la saisie TOTP, les modifications de patient/affectation, l’acquittement, l’import, le fitting et l’activation décrits dans les guides sont des **actions futures de démonstration**, non des commandes de reproduction documentaire. Ne pas exécuter un script de recette générale pour les simuler automatiquement.
