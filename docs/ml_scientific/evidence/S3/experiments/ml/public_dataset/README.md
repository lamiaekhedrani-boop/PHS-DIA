# Étude publique RBA pour PHS-DIA

Cette expérience indépendante utilise les événements resynthétisés RBA de Wiefling, Jørgensen, Thunem et Lo Iacono. L'étude vise la détection rétrospective des événements associés à une IP annotée dans la source. Une prise de contrôle de compte annotée est une cible distincte. Voir [Zenodo, version 1.0.0, CC BY 4.0](https://zenodo.org/records/6782156) et [publication associée](https://doi.org/10.1145/3546069).

## Exécution locale

Depuis ce répertoire, avec Python 3.12 et au moins 15 Gio libres pour la préparation complète :

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data/raw/rba data/processed artifacts
curl -fL -C - -o data/raw/rba/rba-dataset.zip.part https://zenodo.org/records/6782156/files/rba-dataset.zip
python -m src prepare --pilot 50000
python - <<'PY'
from src.prepare import MD5
from src.runtime import ARCHIVE, digest
partial = ARCHIVE.with_suffix(".zip.part")
if digest(partial, "md5") != MD5:
    raise SystemExit("Empreinte Zenodo incorrecte.")
partial.rename(ARCHIVE)
PY
python -m src.pilot
python -m unittest discover -s tests -v
/usr/bin/time -v python -m src prepare
/usr/bin/time -v python -m src compare
/usr/bin/time -v python -m src final
/usr/bin/time -v python -m src retrain
python -m src.cohorts
python -m src notebooks
python -m src.report
```

Réutiliser l'archive vérifiée lorsqu'elle existe déjà. Le pilote lit un préfixe ZIP64 lorsque l'archive complète n'est pas encore disponible. Les résultats de ce préfixe servent uniquement à valider la chaîne technique. La préparation complète vérifie le MD5 officiel, calcule le SHA-256, traite le CSV compressé par lots, et matérialise événements et index en SQLite sur disque. Aucun CSV brut décompressé n'est créé.

Chaque partition chronologique réserve son rôle. Les identifiants et labels restent en dehors de la matrice. D1 sert au fitting, D2 à sélectionner des caractéristiques et à calibrer des seuils, D3 à choisir le candidat. Les scores D4 sont calculés pour toute la population après gel. D5a, D5b et D5c sont trois périodes distinctes de fitting sans labels, calibration et test. Une exécution D4 terminée bloque les nouvelles évaluations D4 dans le même répertoire. Le manifeste fixe les empreintes des entrées et de l'artefact.

Les fichiers de comparaison sont écrits après chaque candidat. Une relance de `compare` peut réutiliser les candidats lorsque les données, le code, la version et les artefacts concordent. Une ingestion interrompue laisse une base SQLite partielle. Une nouvelle ingestion exige de déplacer cette base expérimentale avant de relancer la commande. Les notebooks consomment les sorties légères et ne refont pas le fitting. Ils affichent un état d'indisponibilité lorsqu'une phase est incomplète.

## Lecture des résultats

- [Étude et résultats](reports/PUBLIC_DATASET_STUDY.md)
- [Formules et sélection par arbres](reports/FEATURE_SELECTION.md)
- [Compatibilité Keycloak](reports/KEYCLOAK_COMPATIBILITY.md)
- [Stratégie de réentraînement](reports/RETRAINING_STRATEGY.md)
- [Ressources et coût](reports/RESOURCE_USAGE.md)
- [Note de revue](reports/CHATGPT_REVIEW.md)

Les données, les fichiers de scores et les modèles sont ignorés par Git. Les artefacts Joblib sont chargés uniquement depuis la campagne locale, après vérification d'empreinte. Cette étude n'installe aucun modèle dans PHS-DIA.
