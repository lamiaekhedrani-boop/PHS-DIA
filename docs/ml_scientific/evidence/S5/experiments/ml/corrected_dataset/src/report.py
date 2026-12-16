"""Synthèse en français des résultats mesurés, sans refaire les fits."""
import json
from pathlib import Path

from .common import CONFIG, DATA, OLD, OUT, ROOT
import pandas as pd


def load(path):
    return json.loads(path.read_text())


def pct(value):
    return "indéf." if value is None else f"{100 * value:.2f} %".replace(".", ",")


def num(value):
    return f"{value:.2f}".replace(".", ",") if value is not None else "indéf."


def table(headers, rows):
    return "\n".join(["| "+" | ".join(headers)+" |","|"+"---|"*len(headers)]
                     +["| "+" | ".join(map(str,row))+" |" for row in rows])


def run():
    manifest = load(OUT/"datasets.json")
    panels = manifest["panels"]
    result = load(OUT/"comparison.json")
    resource = load(OUT/"resources.json")
    archive = load(OLD/"results/frozen.json")
    old_candidates = load(OLD/"results/candidates.json")
    old_final = load(OLD/"results/final.json")["panels"]["D4b"]["metrics"]
    stats = pd.read_csv(OUT/"distributions.csv")
    red = pd.read_csv(OUT/"redundancies.csv")
    collision = pd.read_csv(OUT/"collisions.csv")
    total = sum(d["rows"] for d in panels.values())
    raw_count = sum(d["raw_rows"] for d in panels.values())
    size = sum(path.stat().st_size for path in DATA.glob("*.gz"))
    lines = [
        "# Correction ciblée du générateur synthétique PHS-DIA",
        "Branche `experiment/ml-corrected-dataset`, base `1efe6a4`. Analyse initiale dans "
        "[DATASET_ANALYSIS.md](../../supervised_boosting/reports/DATASET_ANALYSIS.md). "
        "Les anciennes études, leurs données, leurs modèles et leurs résultats ont été conservés. "
        "Les nouveaux artefacts expérimentaux sont dans ce répertoire.",
        "## Protocole contrôlé",
        "**L’expérience appariée isole l’effet conjoint des deux corrections de caractéristiques.** Le bras avant conserve "
        "le remappage IP et la distance horaire linéaire de 1efe6a4. Le bras après utilise le nouveau remappage et la distance "
        "circulaire. Les deux bras observent les mêmes événements, utilisateurs, incidents, statuts, instants, scénarios, "
        "bruit, prévalences et identifiants d’échantillonnage. Les nouveautés de simulation sont communes. "
        "Ce protocole ne mesure ni l’effet isolé de chaque correctif ni celui de chaque modification du générateur. "
        "L’étude archivée est présentée séparément comme repère, car elle n’a ni ces cohortes ni cette calibration ni ces flux complets.",
        "Les sites sont disjoints au sein d’une cohorte. Les cohortes couvrent des périodes distinctes et utilisent des comptes et incidents "
        "distincts. Les IP numériques peuvent être réutilisées entre cohortes. Il n’y a aucun état d’historique transféré entre elles. "
        "Chaque cohorte possède 30 jours nominaux de warm-up et 36 jours nominaux évaluables, avec des débordements temporels "
        "autorisés jusqu’à la dernière tentative d’un incident. Les historiques et fenêtres sont calculés avant tirage. "
        "D1 fournit le fitting V1 et D2 le seuil V1. D3 est le benchmark historique. D4a et D4b sont deux tests complets indépendants. "
        "D5a fournit le fitting V2, D5b le seuil V2 et D5c le test de réentraînement. Les alertes D3, D4 et D5c "
        "sont calculées à partir de seuils déjà fixés. Le budget cible de validation est de 5 % de FPR, avec score strictement supérieur au seuil.",
        "## Corrections et paramètres",
        "1. **IP.** Le remappage corrigé utilise `198.18.site.(10+2×rang_local+canal)` pour les deux IP régulières, "
        "avec rang local 0–7 et canal 0 ou 1. Les IP ponctuelles utilisent `198.19.site.octet`. Le NAT volontaire utilise "
        "`198.18.site.1`. La probabilité de NAT par session reste 23 %, puis 36 % en D5. Le bras avant conserve "
        "`198.18.site.(10+dernier_octet modulo 220)` hors NAT, ce qui effaçait le canal régulier.",
        "2. **Heure.** Le contrat après utilise les heures UTC des événements antérieurs dans [t−30 j,t). "
        "Pour chaque heure h, θ = 2πh/24. La moyenne circulaire vaut atan2(Σ sin θ, Σ cos θ). "
        "La distance est la valeur absolue de la différence angulaire ramenée dans [−π,π), puis convertie en heures. "
        "Elle est nulle lorsque l’historique est vide ou le vecteur moyen presque nul. L’exemple 23 h, 1 h, puis 0 h "
        "donne une distance de 0 h en circulaire et de 12 h en linéaire. Les heures restent discrètes comme dans la recette d’origine.",
        "3. **Bruit.** L’issue est remplacée par un tirage uniforme LOGIN ou LOGIN_ERROR avec une probabilité de base "
        "q et une seconde chance r réservée aux sessions rares légitimes. Pour ce scénario la probabilité totale "
        "de remplacement vaut q+(1−q)r. Un remplacement ne change pas forcément l’issue. Les niveaux fixés sont "
        "bas (0 %, 0 %), référence (10 %, 12 %, issus de 1efe6a4), haut (20 %, 24 %). Les tirages sont appariés. "
        "Les modèles et seuils sont entraînés seulement au niveau référence. La sensibilité mesure un changement de bruit "
        "à l’évaluation, sans choisir un niveau sur les performances. Elle n’estime pas la robustesse à un réentraînement avec chaque bruit.",
        "4. **Sessions.** Le rythme reste fondé sur bureau, garde, mobile, la propension d’activité U[0,58 ; 0,94], "
        "la cadence U[1,8 ; 4,5] et la propension d’échec U[0,07 ; 0,22]. Le nombre de sessions d’un jour actif est "
        "1 + Bernoulli(p) + Bernoulli(p/3), avec p individuel U[0,20 ; 0,65]. La deuxième session est décalée de "
        "±3 à ±6 heures, la troisième de +7 à +10 heures sur l’horloge nominale. La réduction modulo 24 peut changer "
        "leur ordre effectif. Les intervalles ordinaires restent uniformes de 12 à 90 s. Les rôles restent descriptifs.",
        "5. **Incidents.** Chaque session éligible a une probabilité nominale positive de 1 % ou 5 % selon la cohorte. "
        "Après ce tirage, les poids rafale / faible volume / combinée / répartie / indiscernable sont "
        "30 / 30 / 16,5 / 13,5 / 10 %. Les paramètres de volume, d’heure, de risque d’échec et d’IP ponctuelle "
        "des scénarios précédents sont repris. L’activité répartie comporte au moins deux tentatives et s’étend sur "
        "1 à 3 jours de décalage, sous le même identifiant d’incident. Une session indiscernable garde le mécanisme "
        "observable de l’ordinaire. Les labels proviennent des scénarios. La classe observable exclut les indiscernables.",
        "6. **Audit.** Les fichiers `data/D*_raw.csv.gz` conservent les identifiants d’événement, d’incident et de compte "
        "synthétique, site, IP avant et après, temps, scénario, label, warm-up, NAT, canal, probabilités et tirages "
        "d’issue, ainsi que les types LOGIN/LOGIN_ERROR pour chaque bruit. Les CSV dérivés conservent les 25 caractéristiques "
        "et les mêmes identifiants. Le manifeste enregistre paramètres et empreintes des données brutes et des dérivées. "
        "Ces fichiers locaux sont ignorés par Git. [Configuration](../config.json) · [Manifeste](../results/datasets.json) · "
        "[Générateur et extracteur](../src/generator.py)",
        "## Prévalence avant échantillonnage",
        f"{raw_count:,} événements bruts et {total:,} événements après warm-up ont été conservés. "
        "La probabilité nominale concerne les sessions. La prévalence par événement est différente, notamment "
        "parce que les rafales produisent davantage de tentatives et que les incidents durent parfois plusieurs jours.",
        table(["Jeu","Graine","IP uniques avant → après","Bruts","Comptes","Sites","Évaluables",
               "Nominal sessions","Positifs","Prévalence événements","Incidents positifs","Prévalence incidents","Positifs observables"],
              [[n,m["spec"][0],f'{m["regular_ip_count"]["avant"]} → {m["regular_ip_count"]["apres"]}',
                m["raw_rows"],m["raw_users"],m["sites"],m["rows"],pct(m["spec"][3]),m["positives"],
                pct(m["positives"]/m["rows"]),m["positive_incidents"],pct(m["positive_incidents"]/m["incidents"]),
                m["observables"]] for n,m in panels.items()]),
        "Les 670 normales et 650 anomalies de D1 et D5a ont été obtenues sans duplication, après calcul de toutes "
        "les features. Isolation Forest applique ensuite le même sous-échantillonnage de recette que l’ancienne étude, "
        "sur 705 lignes par fit, avec 5 % ou 50 % d’anomalies désignées pour former le panel. L’ajustement ne reçoit "
        "pas les labels. Gradient Boosting utilise les 1 320 lignes et les dix variables déjà retenues sur 1efe6a4, "
        "dont ni hour_deviation ni users_per_ip_10min. L’effet direct de la circularité ne concerne donc que les "
        "Isolation Forest dans cette comparaison. Gradient Boosting peut être affecté par les variables IP conservées. "
        "Hyperparamètres réutilisés : Isolation Forest 60 arbres, max_samples=256, contamination=0,05, "
        "n_jobs=1. Gradient Boosting 100 arbres, learning_rate=0,1, max_depth=3, min_samples_leaf=10. Graine 42.",
        "## Distributions, constantes et collisions",
    ]
    rows=[]
    for (panel,arm),group in stats.groupby(["panel","arm"]):
        count=(red.panel.eq(panel)&red.arm.eq(arm)).sum()
        cross=collision[(collision.panel==panel)&(collision.arm==arm)]
        rows.append([panel,arm,", ".join(group[group.distinct==1].feature),int(count),
                     *[f'{int(row.vectors)} ({int(row.rows)} lignes)' for row in cross.itertuples()]])
    lines.append(table(["Panel","Bras","Constantes","Paires avec ρ absolu ≥ 0,90","Collisions 25 features","Collisions top 10"],rows))
    lines.append("Une collision signifie qu’un vecteur float32 identique contient des labels opposés. "
                 "L’intersection des distributions par caractéristique est estimée sur les fréquences discrètes "
                 "ou sur au plus 20 classes de quantiles communs. Ce chevauchement est marginal. "
                 "[Distributions complètes](../results/distributions.csv) · [Paires redondantes](../results/redundancies.csv) · "
                 "[Collisions](../results/collisions.csv)")
    rows=[]
    for feature in ("hour_deviation","ip_change","ip_frequency","unusual_ip","users_per_ip_10min","failure_rate_10min"):
        for row in stats[(stats.panel=="D1")&(stats.feature==feature)].itertuples():
            rows.append([feature,row.arm,num(row.mean),num(row.max),num(row.median_normal),
                         num(row.median_anomaly),pct(row.overlap)])
    lines.append(table(["Feature D1","Bras","Moyenne","Max.","Médiane normale","Médiane anormale","Chevauchement"],rows))
    lines.extend([
        "## Résultats V1 sur séquences complètes",
        "On distingue métriques par événement et par incident. Un incident est détecté dès sa première tentative alertée. "
        "Le délai est mesuré depuis sa première tentative enregistrée dans le flux jusqu’à l’alerte, et résumé parmi les "
        "incidents détectés. La proportion détectée en dix minutes, calculée en incluant les non-détectés "
        "via le dénominateur complet, est dans les résultats détaillés. Pour les épisodes, les alertes d’un même compte "
        "distantes d’au plus 30 minutes sont regroupées transitivement. Un faux épisode ne contient aucune alerte sur "
        "une tentative réellement positive. Le dénominateur est le nombre de jours calendaires UTC couverts par le flux.",
    ])
    rows=[]
    for key,item in result.items():
        if not key.endswith("_V1"):
            continue
        for panel,z in item["panels"].items():
            if panel=="D5c":
                continue
            m,i,o,e=z["all"],z["incidents"]["all"],z["incidents"]["observable"],z["episodes"]
            rows.append([key[:-3],panel,pct(m["recall"]),pct(z["observable"]["recall"]),pct(m["precision"]),
                         pct(m["fpr"]),pct(m["ap"]),pct(i["recall"]),pct(o["recall"]),
                         num(i["median_delay_s"]),num(i["p90_delay_s"]),num(e["false_per_calendar_day"])])
    lines.append(table(["Recette et bras","Panel","Rappel événements tous","Rappel événements observables","Précision",
                        "FPR","AP","Rappel incidents tous","Rappel incidents observables","Délai médian s",
                        "Délai P90 s","Faux épisodes/j"],rows))
    lines.append("L’évaluation des événements observables retire les positifs indiscernables de son dénominateur "
                 "et ne les requalifie pas en normales. Le seuil est le même pour les deux vues. Le rappel par incident "
                 "est calculé sans dupliquer les tentatives. Les détails des matrices, courbes résumées par AP et AUC, "
                 "scénarios, délais et seuils de validation sont dans [comparison.json](../results/comparison.json).")
    lines.append("Pour Gradient Boosting Top 10, le bras corrigé perd 1,23 point de rappel événementiel et 4,76 points de "
                 "rappel par incident sur D4a. Il gagne 1,21 point de rappel événementiel et 0,45 point de rappel par "
                 "incident sur D4b. Les faux épisodes passent de 7,92 à 8,61 par jour sur D4a et de 7,95 à 8,05 sur D4b. "
                 "Les corrections rétablissent la sémantique des caractéristiques, avec des effets de performance mixtes. "
                 "Isolation Forest à 5 % garde le même rappel événementiel D4a et dépasse légèrement le budget de FPR après correction.")
    lines.append("### Comparaison avec l’archive 1efe6a4")
    lines.append(table(["Recette historique","Panel archivé","Rappel","Précision","FPR"],[
        [n,"D3 équilibré",pct(old_candidates[n]["D3"]["recall"]),pct(old_candidates[n]["D3"]["precision"]),
         pct(old_candidates[n]["D3"]["fpr"])] for n in ("M1_IF_5pct","M1_IF_50pct",archive["name"])]
        +[[archive["name"],"D4b à 5 % échantillonné",pct(old_final["recall"]),pct(old_final["precision"]),pct(old_final["fpr"])] ]))
    lines.append("L’archive n’a testé que le Gradient Boosting choisi sur D4b. Elle ne donne aucun rappel par incident, délai "
                 "ou faux épisode sur une séquence complète comparable. Les chiffres historiques ne sont pas une estimation "
                 "de l’effet causal de la correction. [Archive supervisée](../../supervised_boosting/reports/SUPERVISED_ML_STUDY.md)")
    lines.append("### Sensibilité au bruit, seuils de référence inchangés")
    rows=[]
    for key,item in result.items():
        if not (key.startswith("apres_") and key.endswith("_V1")):
            continue
        for panel in ("D4a","D4b"):
            for noise in ("low","reference","high"):
                z=item["panels"][panel] if noise=="reference" else item["sensitivity"][f"{panel}_{noise}"]
                m=z["all"]
                rows.append([key[6:-3],panel,noise,pct(m["recall"]),pct(m["fpr"]),
                             pct(z["incidents"]["all"]["recall"]),num(z["episodes"]["false_per_calendar_day"])])
    lines.append(table(["Recette corrigée","Panel","Bruit","Rappel événements","FPR","Rappel incidents","Faux épisodes/j"],rows))
    noise_rows=[]
    for panel in ("D4a","D4b"):
        raw=pd.read_csv(DATA/f"{panel}_raw.csv.gz",usecols=["warmup","base_error","type_low","type_reference","type_high"])
        raw=raw[~raw.warmup]
        for noise in ("low","reference","high"):
            error=raw[f"type_{noise}"]=="LOGIN_ERROR"
            noise_rows.append([panel,noise,pct(error.mean()),pct((error!=raw.base_error).mean())])
    lines.append(table(["Flux","Bruit","Échecs observés","Issues effectivement modifiées par le bruit"],noise_rows))
    lines.append("Sur D4a avec Gradient Boosting corrigé, le FPR passe de 3,43 % à 4,47 %, puis à 6,18 % "
                 "du niveau bas au niveau haut. Le rappel événementiel descend de 33,74 % à 25,51 %. "
                 "Le taux réalisé de changement d’issue augmente de 0 % à 11,93 %. Le niveau de référence reste celui "
                 "du protocole initial malgré les écarts mesurés.")
    lines.append("## Réentraînement sur D5")
    rows=[]
    for key,item in result.items():
        for panel in ("D3","D5c"):
            z=item["panels"][panel]
            m=z["all"]
            rows.append([key,panel,pct(m["recall"]),pct(m["precision"]),pct(m["f1"]),pct(m["fpr"]),
                         pct(z["incidents"]["all"]["recall"]),num(z["episodes"]["false_per_calendar_day"])])
    lines.append(table(["Recette","Test","Rappel événements","Précision","F1","FPR","Rappel incidents","Faux épisodes/j"],rows))
    lines += [
        "Aucun V2 n’est retenu sous le budget D5c de FPR ≤ 5 %. Le Gradient Boosting corrigé passe de 25,10 % "
        "à 23,08 % de rappel événementiel et de 4,72 % à 5,14 % de FPR. "
        "V2 est une simulation. Le Gradient Boosting utilise les labels synthétiques D5a. Les journaux Keycloak seuls "
        "ne fournissent pas ces labels. Le calibrage D5b s’appuie également sur la vérité synthétique disponible. "
        "Il faut des annotations indépendantes pour mesurer le rappel en exploitation.",
        "## Ressources, tests et limites",
        f"Machine i5-1145G7, quatre cœurs, huit threads et 14 Gio de RAM totale. Environ 9 Gio étaient disponibles au départ. "
        f"Le budget était de {resource['budget_mib']} Mio. La génération et l’extraction ont pris "
        f"{num(manifest['seconds'])} s avec {num(manifest['peak_rss_mib'])} Mio de pic RSS. "
        f"La comparaison a pris {num(resource['seconds'])} s, dont {num(resource['cpu_seconds'])} s CPU, avec "
        f"{num(resource['peak_rss_mib'])} Mio de pic RSS et {resource['fits']} fits séquentiels. "
        f"Les données compressées occupent {num(size/1024**2)} Mio. Aucun Docker, aucune activation et aucun accès au modèle applicatif.",
        "Sept tests vérifient le remappage et le NAT intentionnel, le passage de minuit et l’expiration, "
        "le contrôle du bruit, les sessions multiples et les incidents multijours, l’isolement des partitions et "
        "les tailles équilibrées, la reproduction des features depuis les traces sauvegardées, le délai et les épisodes, "
        "ainsi que les empreintes des huit anciens CSV et de l’artefact V1 historique. "
        "[Tests](../tests/test_corrected.py) · [Mesures](../results/resources.json)",
        "Les sites sont simulés, les classes viennent de règles de génération et des scénarios restent "
        "observationnellement incompatibles avec une séparation parfaite. Les seuils dépendent du changement de "
        "population entre fenêtres. Les métriques de délai sont censurées pour les incidents non détectés, et une "
        "médiane faible n’implique pas une couverture élevée. Le calcul d’épisodes dépend du regroupement choisi. "
        "Les proportions observées sont propres à deux graines de test et à leurs durées, sans intervalle de confiance. "
        "Les indicateurs d’IP et de sujet absents demeurent constants parce que cette simulation ne cible pas les journaux partiels. "
        "L’évaluation mesure un post-traitement causal par temps d’événement, sans simuler les retards d’ingestion. "
        "Le SDD §5 et EF-52 du SRS restent à respecter avant toute modification du pipeline applicatif.",
        "Commandes, depuis ce répertoire avec l’environnement Python 3.12 de l’étude précédente :\n\n"
        "```bash\n"
        "source /tmp/phs-public-venv/bin/activate\n"
        "python -c 'from src.generator import generate; generate()'\n"
        "python -m unittest discover -s tests -v\n"
        "python -c 'from src.study import controlled, diagnostics; controlled(); diagnostics()'\n"
        "python -m src.report\n"
        "```",
    ]
    (ROOT/"reports"/"CORRECTED_DATASET_STUDY.md").write_text("\n\n".join(lines)+"\n")


if __name__ == "__main__":
    run()
