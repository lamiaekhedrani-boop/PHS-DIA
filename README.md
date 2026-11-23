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

## Audit des dépendances du frontend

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
