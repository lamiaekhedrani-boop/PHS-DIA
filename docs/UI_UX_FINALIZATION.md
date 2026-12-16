# PHS-DIA — Harmonisation des interfaces et du thème Keycloak

Revue visuelle en attente. Référence `e9532d0` sur `feat/application-finalization`. La revue du Lot 6 a servi de point de départ, notamment le faux état d’indisponibilité du dashboard hospitalier et la densité de la page ML. Le rapport non commité du Lot 6 avait disparu avec le worktree temporaire. Les constats de recette conservés, les captures versionnées des lots 3 et 4 et les sources ont servi à reconstituer le point de comparaison. Les exigences et frontières des modules proviennent du [SRS](specifications/SRS_PHS-DIA_v1.0.pdf) et du [SDD](specifications/SDD_PHS-DIA_v1.0.pdf).

## Design System et navigation

Les composants réutilisent la palette Digital Health, la police système, les échelles d’espacement, les états sémantiques et les thèmes de `tokens.css`. Les CSS Modules définissent la présentation par composant. Aucun paquet n’a été ajouté.

| Composants | Changements |
| --- | --- |
| WorkspaceShell | Sidebar visible à partir de 1024 px, réduction en rail d’icônes, navigation mobile modale et fil d’Ariane. Les entrées continuent à provenir des listes du rôle connecté. |
| RowActions | Bouton et popover natif, accessible via Tab, Entrée et Échap. Les actions restent hors du flux des lignes et des conteneurs défilants. |
| DataTable et PageSize | Pagination locale ou serveur sans double découpage, avec tailles 8, 16 et 32. Les requêtes envoient la taille réelle au backend. |
| SearchableSelect | Recherche textuelle et select natif, avec identifiants partiels utiles pour les homonymes. La valeur soumise reste l’identifiant complet. |
| Identifier | Aperçu court, valeur complète au survol et nom accessible, copie et retour annoncé. |
| Card, Badge, Button, Modal, Field et Notice | Composants réutilisés pour conserver les mécanismes de focus et les états existants. |

Le thème système reste disponible. Dans le compte connecté, les choix d’apparence utilisent trois aperçus et des boutons radio natifs. Le rôle et l’état sont en lecture seule. La console de compte Keycloak n’est pas exposée dans le proxy actuel. Aucun lien de changement de mot de passe autonome n’a donc été ajouté.

## Corrections par espace

- **ADMIN_SYS.** Le tableau de bord distingue l’état courant, la période et les données d’activité. Quatre indicateurs, une répartition par sévérité, les connexions et les tableaux récents utilisent les agrégats serveur. Les deux journaux proposent des onglets par source, une pagination serveur et des libellés français pour les événements les plus courants, avec le code original en infobulle. L’interface ne relaie aucun nom ni texte clinique dans le journal métier.
- **Alertes.** Détail structuré en événement, origine, analyse ML et acquittement. Le score est affiché avec quatre décimales au plus et sa valeur complète figure dans l’infobulle. La décision affichée compare le score brut au seuil conservé. Le score applicatif est l’opposé de la fonction de décision Isolation Forest, et le backend déclenche l’alerte ML si le score est strictement supérieur à zéro. La présence d’une règle peut expliquer une alerte même si le score reste sous le seuil. Les champs historiques manquants restent indiqués comme indisponibles.
- **ADMIN_HOSP et ASSISTANT.** Chargement initial explicite, raccourci vers les dossiers sans affectation, nom du patient puis identifiant secondaire, séparations des affectations actives et closes, recherche des patients et cibles. Les filtres et restrictions existants restent appliqués côté serveur.
- **MEDECIN.** Nom du patient en titre clinique, UUID secondaire, filtre par type dans la chronologie, et libellé métier du contenu. Les entrées restent datées et signées, et l’édition reste limitée à l’auteur affecté.
- **ML.** Contrat CSV affiché dans l’ordre accepté, modèle actif identifié, limites des jeux synthétiques explicitées. Les métriques, matrices et écarts continuent de provenir de l’API. Le fitting, la comparaison et l’approbation suivent le workflow applicatif existant. Aucune modification d’algorithme ou réévaluation scientifique.
- **IP de recette.** Le lot 1 a établi la chaîne des en-têtes de transfert et la liste de proxies de confiance. Sur loopback, un collecteur et un proxy conteneurisés peuvent faire apparaître une adresse de passerelle ou de réseau privé, qui ne désigne pas nécessairement un poste individuel. Ces IP sont affichées telles qu’enregistrées. Aucun seuil ou contrôle réseau n’a changé. Voir [validation du collecteur](KEYCLOAK_AUDIT_VALIDATION.md).

## Thème Keycloak

Le thème `phs-dia` est monté en lecture seule dans `/opt/keycloak/themes/phs-dia`. Keycloak 26.6.4 hérite de `keycloak.v2`, avec le CSS de ce parent chargé avant la feuille PHS-DIA. Les formulaires et templates natifs restent fournis par le parent. Les changements concernent le logo typographique, la palette adaptative et la composition en deux colonnes sur ordinateur. Aucun script de connexion ni mécanisme de rôle n’a été créé. Le thème suit le réglage du système, car Keycloak et React n’échangent pas la préférence locale. [Documentation des thèmes Keycloak](https://www.keycloak.org/ui-customization/themes).

Le JSON d’import sélectionne le thème pour un realm neuf. Pour le realm existant de recette, le paramètre `loginTheme` seul a été mis à jour avec l’interface d’administration interne. Pour un realm déjà importé, monter les fichiers, redémarrer Keycloak et sélectionner **Realm settings → Themes → Login theme → phs-dia**. La procédure inverse consiste à sélectionner le thème précédent. Les politiques MFA, clients, utilisateurs et secrets restent en place.

## Reproduction isolée

```bash
cd /tmp/phs-dia-lot1
docker compose --env-file /tmp/phs-dia-lot2.env -f compose.yaml -f infra/qa/compose.audit.yaml -p phs-dia-lot1 up -d --build
(cd frontend && npm ci && npm run lint && npm run typecheck && npm run build && npm test)
docker exec phs-dia-lot1-backend-1 alembic check
```

Utiliser les identifiants de recette déjà créés. Les captures et le scénario connecté utilisent un compte synthétique neuf créé par `backend/tests/security_views_fixture.py --admin-only`. Les identifiants initiaux sont transmis par fichier temporaire en mode 0600. Les mots de passe, champs MFA et jetons sont exclus des captures et des fichiers Git.

## Écarts restant pour la revue

- Les alertes et journaux affichent le nom de compte professionnel quand l’identifiant correspond à un compte connu de l’ADMIN_SYS. Les autres identifiants restent copiables. Le dictionnaire de libellés est partiel, avec repli sur le code brut.
- Les formulaires et notifications réutilisent les composants existants. La standardisation intégrale des zones Annuler/Enregistrer et l’introduction éventuelle de squelettes ou notifications flottantes restent à évaluer. La revue ne remplace pas un audit exhaustif WCAG.
- Les captures avant proviennent de la [supervision du Lot 3](captures/lot3/lot3-dashboard.png), du [dossier administratif du Lot 4](captures/lot4/administration.png) et de la [chronologie du Lot 4](captures/lot4/clinique.png). Les jeux de données de ces captures et de la recette actuelle évoluent avec les opérations de test.

## Captures après

| Interface | Clair | Sombre |
| --- | --- | --- |
| Connexion Keycloak | [Capture](captures/lot6b/keycloak-light.png) | [Capture](captures/lot6b/keycloak-dark.png) |
| Supervision ADMIN_SYS | [Capture](captures/lot6b/ADMIN_SYS-light.png) | [Capture](captures/lot6b/ADMIN_SYS-dark.png) |
| Dashboard ADMIN_HOSP | [Capture](captures/lot6b/ADMIN_HOSP-light.png) | [Capture](captures/lot6b/ADMIN_HOSP-dark.png) |
| Dashboard ASSISTANT | [Capture](captures/lot6b/ASSISTANT-light.png) | [Capture](captures/lot6b/ASSISTANT-dark.png) |
| Dashboard MEDECIN | [Capture](captures/lot6b/MEDECIN-light.png) | [Capture](captures/lot6b/MEDECIN-dark.png) |
| Modèles et comparaison | [Capture](captures/lot6b/models-light.png) | [Capture](captures/lot6b/models-dark.png) |

Vues métier en clair — [dossiers administratifs](captures/lot6b/administration.png) et [chronologie clinique](captures/lot6b/clinique.png).

La navigation de revue reste disponible sur [http://localhost:18881](http://localhost:18881). Le volume isolé du Lot 2 est conservé. La pile permanente est arrêtée. Les comptes de revue existants et les dossiers synthétiques restent disponibles.

## Vérifications

- Suite frontend avec Chromium sur données de démonstration, 11 tests réussis. Lint, TypeScript et build réussis. Une première exécution avait un seuil de largeur incorrect dans le test de la galerie. L’attendu a été rétabli avec le seuil de la galerie.
- Backend, 6 tests de sécurité réussis, et `alembic check` sans changement attendu. Le code backend et la configuration ML sont inchangés.
- Une première exécution connectée a échoué sur un sélecteur de formulaire devenu ambigu à la suite de l’ajout du filtre clinique. Le scénario a été recentré sur la modale.
- Les pages d’erreur et d’expiration conservent les gabarits natifs et bénéficient des styles communs. Les cas d’expiration réelle et de saisie d’un OTP sur un compte déjà enrôlé sont distincts de la recette d’enrôlement et restent hors de cette vérification.
- Recette connectée finale, 83 secondes. Connexion OIDC avec PKCE S256, mot de passe initial changé, enrôlement TOTP des administrateurs, déconnexion multi-onglets, contrôle des refus d’accès, parcours métier, affichage des métriques persistées. Les dashboards, le formulaire de connexion et l’écran ML tiennent à 320, 768 et 1440 px en clair et sombre. Le scénario a ouvert le menu d’actions avec Entrée, rejoint la commande avec Tab, puis vérifié le retour du focus après Échap.
- Le contrôle de contraste a d’abord relevé un logo blanc sur fond clair, causé par une règle prioritaire de PatternFly. La feuille du thème impose maintenant la couleur texte propre à chaque thème sur ce seul élément.

```bash
mkdir -p /tmp/phs-ui-captures
docker cp backend/tests/security_views_fixture.py phs-dia-lot1-backend-1:/tmp/security_views_fixture.py
umask 077
docker exec -e PYTHONPATH=/srv phs-dia-lot1-backend-1 python /tmp/security_views_fixture.py --admin-only > /tmp/phs-ui-browser.env
PHS_TEST_SECURITY_LOT5=1 PHS_TEST_SECURITY_VIEWS=1 PHS_TEST_BUSINESS_LOT4=1 PHS_UI_REVIEW_DIR=/tmp/phs-ui-captures node --env-file=/tmp/phs-dia-lot2.env --env-file=/tmp/phs-ui-browser.env --test frontend/integration/auth.mjs
```
