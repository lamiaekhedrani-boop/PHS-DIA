# Ressources et périmètre

| Mesure initiale | Valeur |
|---|---|
| RAM totale / disponible | 14 Gio / 11 Gio |
| Swap | 4 Gio, 0 utilisé |
| CPU | Intel Core i5-1145G7, 4 cœurs, 8 threads, 8 vus par nproc |
| Espace libre | 47 Gio sur le projet, 7,4 Gio sur /tmp (tmpfs) |
| Python | 3.14.4 système, environnement du projet créé avec Python 3.12 dans /tmp |
| Bibliothèques | Scikit-learn 1.8.0, pandas 2.3.3, Matplotlib 3.10.8, NumPy 2.5.5 |
| Docker | Tous les conteneurs inspectés à l'état Exited |
| Archive téléchargée | 1 093 700 330 octets, 266,375 s |
| CSV dans l'archive | 9 052 907 531 octets selon le répertoire ZIP, lu de manière progressive |
| Pilote | 50 000 lignes, ingestion 1,76 s, préparation 5,21 s, pic 86,95 Mio |
| Budget | 2 048 Mio initialement, réduit au quart de MemAvailable si nécessaire |

L'expérience limite les bibliothèques numériques à deux threads et Scikit-learn à `n_jobs=1`. Les lignes brutes et les index résident sur disque. La lecture commence par 25 000 lignes, descend à 5 000 si le pic franchit 55 % du budget, et interrompt le travail à 85 % du budget ou sous 512 Mio disponibles. SQLite utilise un cache de 64 Mio et ses tables temporaires sur disque. Les fichiers CSV de features sont échantillonnés seulement après constitution des historiques. D4 est inféré par lots avec scores mappés sur disque. Les mesures par phase se trouvent dans `results/full/data.json`, `resources_*.json` et `candidates.json`. Les pics RSS incluent l'interpréteur et les bibliothèques du processus correspondant. Les limites de threads ne constituent pas une mesure d'utilisation CPU. Les temps CPU sont fournis par le lanceur `/usr/bin/time -v` lorsqu'il est utilisé.

Le préfixe du pilote a été lu pendant le téléchargement. Les résultats du pilote illustrent le fonctionnement technique et ne valent que pour les premières heures observées. L'archive complète a été vérifiée contre le MD5 officiel avant renommage. Le SHA-256 calculé est dans `results/download.json`. Les tests techniques emploient des événements unitaires minimaux, indépendants des expériences sur RBA.

L'extraction texte couvre les exigences SRS EF-32 et EF-49 à EF-53 ainsi que le SDD §5. La légende et les étapes de la figure 7 du SDD sont lisibles dans l'extraction. Les figures 1 et 2 restent à inspecter visuellement si l'on doit valider tous les liens d'architecture et de déploiement. Elles ne sont pas utilisées pour inférer les champs effectivement persistés.

Le contrôle de parcours sur le préfixe a aussi exécuté les recettes de comparaison et le scoring exhaustif d'une petite période pilote. Ce contrôle a consommé 26,12 s CPU utilisateur et 0,56 s CPU système pour la comparaison, avec 234,65 Mio de pic RSS et zéro swap déclaré par `time -v`. Ce contrôle est distinct de la campagne complète. Le démarrage du noyau Jupyter en bac à sable a échoué sur l'ouverture de sockets locales. Le lancement autorisé hors bac à sable a permis d'exécuter les neuf notebooks.

## Mesures complètes

L'ingestion et les index ont pris 1 274,88 s. La préparation complète a pris 2 723,44 s, pour 439,81 Mio de pic RSS. La base SQLite indexée occupe 4 438 007 808 octets. La comparaison a utilisé 69,90 s CPU mesurées dans le processus principal, avec 290,63 Mio de pic RSS. Le test D4 a pris 293,35 s, dont 26,10 s pour le scoring Isolation Forest, avec 679,69 Mio de pic RSS. Le temps restant couvre le parcours de l'historique, le calcul des caractéristiques, les diagnostics et les métriques. Les scores et annotations temporaires D4 occupent environ 37,3 Mio en taille logique. Les temps CPU utilisateur/système, les mesures de RSS et les tailles logiques sont également disponibles dans [resources.json](results/resources.json). Le swap système est resté à zéro lors des mesures de suivi et les processus mesurés par `time -v` ont déclaré zéro swap.
