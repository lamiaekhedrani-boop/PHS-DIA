# PHS-DIA

Plateforme hospitalière sécurisée avec détection intelligente des anomalies.

## Lancer le frontend

Depuis la racine du dépôt, avec npm et une version compatible de Node.js (20.19+ sur la branche 20, 22.13+ sur la branche 22, ou 24+) :

```sh
cd frontend
npm ci
npm run dev
```

Le serveur de développement écoute sur `http://127.0.0.1:5173`. Aucune variable d’environnement n’est requise. Le fichier `frontend/.env.example` documente la configuration publique. Toute variable préfixée par `VITE_` est accessible dans le navigateur. Les fichiers `.env` locaux sont ignorés par Git.

Ouvrir `http://127.0.0.1:5173/` pour afficher directement le tableau de bord métier de démonstration. Le bouton de menu ou le logo ouvre la navigation. Dans le menu du profil, **Paramètres** permet de choisir le thème et le rôle de démonstration. Le rôle sélectionné est conservé au rechargement dans le même onglet. Utiliser exclusivement des données fictives. Les modifications métier restent en mémoire pendant la session et sont réinitialisées au rechargement.

La galerie de composants est accessible en développement sur `/#/composants`.

| Rôle | Parcours disponible |
| --- | --- |
| Administrateur système | Tableau de bord de sécurité, comptes, événements Keycloak et audit métier, alertes, imports CSV et décisions sur les modèles simulés |
| Administrateur hospitalier | Tableau de bord, dossiers administratifs et gestion des affectations de tous les patients |
| Assistant administratif | Tableau de bord personnel, dossiers créés par le profil courant et leurs affectations |
| Médecin | Patients actuellement affectés, historique médical, ajout d’entrées et modification de ses propres entrées |

Pour tester l’import CSV, enregistrer les lignes suivantes dans un fichier `demo.csv`.

```csv
connexions,is_anomaly
1,0
40,1
```

Le build de production exclut les écrans de démonstration, le sélecteur de rôle et les données synthétiques. Ses routes protégées affichent un refus d’accès jusqu’à l’intégration de l’authentification réelle. Les contrôles des services mock servent aux scénarios de démonstration. L’authentification et les contrôles RBAC et ABAC seront appliqués par Keycloak et le backend.

Depuis `frontend/`, exécuter les vérifications suivantes.

```sh
npm run lint
npm run typecheck
npx playwright install --no-shell chromium
npm test
npm run build
npm audit --audit-level=high
```

Utiliser `npm run preview` pour servir le build sur `http://127.0.0.1:4173`.

## Intégration continue du frontend

Le workflow **CI frontend** s’exécute pour les pull requests ciblant `main` et les pushs sur `main`. Depuis `frontend/`, le runner Ubuntu 24.04 avec Node.js 24 LTS lance `npm ci`, le lint, le typage, les tests, le build et l’audit npm. Le workflow installe Chromium avec Playwright. La version de Playwright est fixée dans le fichier de verrouillage npm et détermine la révision de Chromium. Le workflow dispose uniquement d’un accès en lecture au contenu du dépôt et ne déclenche aucun déploiement.

Sur GitHub, ouvrir l’onglet **Actions**, sélectionner **CI frontend**, puis ouvrir l’exécution et l’étape à examiner pour consulter ses logs.

## Audit des dépendances du frontend

La CI utilise `npm audit --audit-level=high` sur les dépendances de production et de développement. Les vulnérabilités de gravité élevée ou critique font échouer l’étape. Les niveaux inférieurs restent visibles dans le rapport.

Exécuter `npm audit` depuis `frontend/`. L’override npm limite à `@typescript-eslint/typescript-estree` le remplacement de sa dépendance transitive `minimatch` 10.2.6 par la version 11.0.9, que la chaîne ESLint utilise également. L’override corrige [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249), qui affecte les versions 7.0.0 à 11.0.0. Lors d’une mise à jour de TypeScript ESLint, réexaminer l’override et valider l’arbre avec `npm ls minimatch`, puis relancer le lint, le typage, les tests, le build et l’audit.

## Organisation du frontend

- `src/main.tsx` monte React dans le navigateur.
- `src/app/` compose l’application et ses écrans.
- `src/api/` définit les contrats des trois services métier.
- `src/auth/` définit les libellés de rôle et `src/routes/` la navigation accessible par espace.
- `src/mocks/` contient les données synthétiques et les implémentations de démonstration.
- `src/hooks/`, `src/types/` et `src/utils/` regroupent la gestion des actions, les modèles typés et les fonctions de formatage.
- `src/pages/` contient les écrans par fonctionnalité.
- `src/components/` contient les composants réutilisables.
- `src/styles/` contient les styles globaux et les variables de la palette Digital Health. Les styles propres aux écrans et composants restent dans leurs fichiers CSS Modules.

Le SDD décrit les autres répertoires à ajouter lorsque les fonctionnalités correspondantes seront mises en œuvre.

## Spécifications

- [SRS v1.0](docs/specifications/SRS_PHS-DIA_v1.0.pdf)
- [SDD v1.0](docs/specifications/SDD_PHS-DIA_v1.0.pdf)

## Phase 1 — Design system Digital Health

L’écran d’accueil présente la navigation responsive et des exemples interactifs de saisie et de chargement. Le sélecteur « Thème » propose les modes clair, sombre et système. Le mode système suit l’apparence du navigateur. Le choix est conservé lorsque le stockage local est disponible.

Le test navigateur utilise la version de Chromium associée à Playwright. Depuis `frontend/`, exécuter les commandes suivantes après `npm ci`.

```sh
npx playwright install --no-shell chromium
npm test
```

Le test contrôle les thèmes, le clavier, le menu mobile, les parcours des quatre rôles, le responsive (320, 768, 1280 et 1920 px dans les deux thèmes) et l’exclusion des mocks du build. Définir aussi `PHS_DIA_CAPTURE_DIR` avec le chemin d’un répertoire existant pour enregistrer les captures du design system et des quatre tableaux de bord.
