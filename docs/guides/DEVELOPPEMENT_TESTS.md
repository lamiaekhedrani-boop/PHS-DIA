# Développement et tests

[Documentation](../README.md) · [Checklist de livraison](../RELEASE_CHECKLIST.md)

## Environnement et branches

Le worktree applicatif est `/home/monol/Projets/PHS-DIA-app`, branche `feat/application-finalization`. Le dépôt voisin contient les études ML; ne pas y déplacer ou supprimer des artefacts. Le Lot8A reste documentaire. Les prochaines fonctionnalités nécessitent une branche dédiée et une validation de phase, sans push/merge automatique.

Utiliser TypeScript strict et CSS Modules. Séparer interface, API, identité et logique métier; les autorisations réelles restent backend. Les dépendances directes sont dans [package.json](../../frontend/package.json) et [requirements.txt](../../backend/requirements.txt), les verrouillages dans [package-lock.json](../../frontend/package-lock.json) et [constraints.txt](../../backend/constraints.txt). Node 24 est utilisé par la CI; Python 3.12 est celui du Dockerfile backend. Aucun framework GPU requis.

## Frontend local

Depuis `frontend/` :

```bash
npm ci
npm run dev
# Vérifications lors d’un changement de code :
npm run lint
npm run typecheck
npm test
npm run build
```

Playwright nécessite sa révision de Chromium, à installer seulement si absente : `npx playwright install --no-shell chromium`. L’installation de dépendances système n’est pas nécessaire dans le Lot8A. `npm test` exécute les tests Node/Chromium de démonstration et de structure; les recettes connectées sont des fichiers `.mjs` lancés explicitement, pas la totalité de cette commande. Le serveur Vite est sur `127.0.0.1:5173`, le preview sur `127.0.0.1:4173`.

Ne pas confondre la sélection d’un rôle en démonstration avec une fonctionnalité d’authentification. Les données mocks ne sont pas persistantes et ne doivent jamais être présentées comme des données réelles. Le build Docker sélectionne le mode OIDC; un simple `npm run dev` ne teste pas la chaîne IAM.

## Backend isolé

Depuis `backend/`, pour créer un environnement de développement si aucun compatible n’existe :

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c constraints.txt
.venv/bin/python -m unittest discover -s tests -v
```

Cette suite comprend des fittings Isolation Forest légers sur données synthétiques; elle ne doit pas être exécutée lorsque la phase interdit tout entraînement. Elle n’a pas été relancée pour la rédaction du Lot8A. Ne pas réinstaller pip dans l’image runtime permanente, où il a été retiré.

Les migrations se trouvent dans [versions](../../backend/migrations/versions/). Sur une base de test préparée et correctement configurée, `alembic current`, `alembic heads` et `alembic check` consultent l’état. `alembic upgrade head` modifie la base : réserver ce dernier à une migration autorisée après restauration de contrôle. Le backend l’exécute déjà à son démarrage Docker.

## Recettes connectées : choisir le scénario

| Commande/flag de [auth.mjs](../../frontend/integration/auth.mjs) | Effets / précaution |
| --- | --- |
| Sans options métier supplémentaires | Comptes synthétiques, OIDC/MFA, rôles, révocation et logout; modifie la cible |
| `PHS_TEST_BUSINESS_LOT4=1` | Recette hospitalière complète avec assistants/médecins, dossiers et affectations fictifs |
| `PHS_TEST_BUSINESS=1` | Ancien parcours incluant import, entraînement et activation ML; **isolé uniquement**, pas de recette permanente sans autorisation distincte |
| `PHS_TEST_DETECTION_ML=1` | Fixtures et cycle de vie ML de test; isolé uniquement |
| `PHS_TEST_AUDIT=1`, `PHS_TEST_SECURITY_VIEWS=1` | Supposent des fixtures et configurations de recette spécifiques |
| `PHS_TEST_SECURITY_LOT5=1` | Contrôles supplémentaires de sécurité, avec comptes synthétiques |
| `PHS_TEST_SESSION_LOT7` | Durées réduites sur cible isolée uniquement; restauration des durées requise |

[ keycloak-lot7b.mjs](../../frontend/integration/keycloak-lot7b.mjs) est une sonde de copie de contrôle : crée deux comptes administrateurs synthétiques, les enrôle, teste mauvais/bons OTP et les conserve désactivés. [lot7b_otp_env.py](../../tools/lot7b_otp_env.py) lit uniquement la base de contrôle `candidate_iam`; il ne doit pas être détourné vers la base permanente. La valeur interne OTP Keycloak doit être encodée en Base32 pour le générateur de la sonde; ne jamais afficher cette valeur.

Un fichier `--env-file` doit être local, ignoré et protégé (0600). Il contient les identifiants de la cible choisie. Les fichiers temporaires historiques sous `/tmp` ne sont pas des dépendances reproductibles garanties après redémarrage. Les recréer de manière autorisée depuis les scripts versionnés ou la procédure IAM; ne pas transmettre les mots de passe par des canaux non protégés.

Exemple de syntaxe, **sur une pile de test isolée préparée**, avec son fichier de configuration :

```bash
PHS_TEST_BUSINESS=0 PHS_TEST_BUSINESS_LOT4=1 node --env-file=/chemin/prive/recette.env --test frontend/integration/auth.mjs
```

Le chemin doit être remplacé par celui d’un fichier réellement préparé. Aucun test connecté n’est en lecture seule par défaut. Les scripts [backend/tests](../../backend/tests/) nommés `*_probe.py` et `*_fixture.py` peuvent injecter des événements ou modifier temporairement des droits : lire leurs préconditions avant usage. L’overlay QA historique n’est pas un clone automatique de la nouvelle configuration permanente.

## CI et vérification documentaire

[frontend-ci.yml](../../.github/workflows/frontend-ci.yml) vise les PR/pushs sur `main`, avec droits de lecture, Node 24, npm ci, lint, typage, Chromium, tests, build et audit npm. Aucune CI backend ou livraison automatique n’est définie dans ce workflow. Aucune nouvelle exécution distante n’a été consultée ou déclenchée au Lot8A.

Pour une modification documentaire, contrôler les liens/fichiers, les commandes contre les sources, les versions et les secrets; `git diff --check` complète ces contrôles. Les guides décrivent des commandes, pas de nouveaux résultats de tests. Les preuves applicatives validées restent dans les rapports de lots. Le guide utilisateur, les UML, les captures historiques et le dossier scientifique sont recensés dans l’[index documentaire](../README.md).
