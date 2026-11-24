# PHS-DIA

Plateforme hospitalière sécurisée avec détection intelligente des anomalies.

## Phase 0

Depuis la racine du dépôt, avec npm et une version compatible de Node.js (20.19+ sur la branche 20, 22.13+ sur la branche 22, ou 24+) :

```sh
cd frontend
npm ci
npm run dev
```

Le serveur de développement écoute sur `http://127.0.0.1:5173`. Aucune variable d’environnement n’est requise. Le fichier `frontend/.env.example` documente la configuration publique. Toute variable préfixée par `VITE_` est accessible dans le navigateur. Les fichiers `.env` locaux sont ignorés par Git.

Depuis `frontend/`, exécuter `npm run lint`, `npm run typecheck`, `npm test` et `npm run build`. Utiliser `npm run preview` pour servir le build sur `http://127.0.0.1:4173`.

## Intégration continue du frontend

Le workflow **CI frontend** s’exécute pour les pull requests ciblant `main` et les pushs sur `main`. Depuis `frontend/`, le runner Ubuntu 24.04 avec Node.js 24 LTS lance `npm ci`, le lint, le typage, les tests, le build et l’audit npm. Les tests utilisent le Chrome préinstallé sur le runner. Si son exécutable est introuvable, l’étape échoue. Le workflow dispose uniquement d’un accès en lecture au contenu du dépôt et ne déclenche aucun déploiement.

Sur GitHub, ouvrir l’onglet **Actions**, sélectionner **CI frontend**, puis ouvrir l’exécution et l’étape à examiner pour consulter ses logs.

## Audit des dépendances du frontend

La CI utilise `npm audit --audit-level=high` sur les dépendances de production et de développement. Les vulnérabilités de gravité élevée ou critique font échouer l’étape. Les niveaux inférieurs restent visibles dans le rapport.

Exécuter `npm audit` depuis `frontend/`. L’override npm limite à `@typescript-eslint/typescript-estree` le remplacement de sa dépendance transitive `minimatch` 10.2.6 par la version 11.0.9, que la chaîne ESLint utilise également. L’override corrige [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249), qui affecte les versions 7.0.0 à 11.0.0. Lors d’une mise à jour de TypeScript ESLint, réexaminer l’override et valider l’arbre avec `npm ls minimatch`, puis relancer le lint, le typage, les tests, le build et l’audit.

## Organisation du frontend

- `src/main.tsx` monte React dans le navigateur.
- `src/app/` compose l’application et ses écrans.
- `src/pages/` contient les écrans par fonctionnalité.
- `src/components/` contient les composants réutilisables.
- `src/styles/` contient les styles globaux et les variables de la palette Digital Health. Les styles propres aux écrans et composants restent dans leurs fichiers CSS Modules.

Le SDD décrit les autres répertoires à ajouter lorsque les fonctionnalités correspondantes seront mises en œuvre.

## Spécifications

- [SRS v1.0](docs/specifications/SRS_PHS-DIA_v1.0.pdf)
- [SDD v1.0](docs/specifications/SDD_PHS-DIA_v1.0.pdf)

## Phase 1 — Design system Digital Health

L’écran d’accueil présente la navigation responsive et des exemples interactifs de saisie et de chargement. Le sélecteur « Thème » propose les modes clair, sombre et système. Le mode système suit l’apparence du navigateur. Le choix est conservé lorsque le stockage local est disponible.

Le test navigateur utilise Chrome installé localement. Depuis `frontend/`, exécuter :

```sh
PHS_DIA_CHROME=/usr/bin/google-chrome npm test
```

Le test contrôle les thèmes, le clavier, le menu mobile et l’absence de débordement horizontal à 320, 768 et 1280 px. Pour produire quatre captures (ordinateur et mobile, en modes clair et sombre), définir aussi `PHS_DIA_CAPTURE_DIR` avec le chemin d’un répertoire existant. Le test navigateur est ignoré si `PHS_DIA_CHROME` est absent.
