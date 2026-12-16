"""Produit la synthèse et la note de revue à partir des résultats mesurés."""
from .runtime import OUT, ROOT

import csv
import json
import re


def read(path):
    return json.loads(path.read_text()) if path.exists() else None


def percentage(value):
    return "indéfini" if value is None else f"{100 * value:.2f} %"


def metrics_line(name, m):
    return (f"| {name} | {percentage(m['recall'])} | {percentage(m['precision'])} | "
            f"{percentage(m['f1'])} | {percentage(m['fpr'])} | {percentage(m['ap'])} | "
            f"{m['tn']:,} / {m['fp']:,} / {m['fn']:,} / {m['tp']:,} |")


METRICS_HEAD = ("| Périmètre | Rappel | Précision | F1 | FPR | AP | TN / FP / FN / TP |\n"
                "|---|---:|---:|---:|---:|---:|---:|")


def generate():
    reports = ROOT / "reports"
    full, pilot = OUT / "full", OUT / "pilot"
    archive = read(OUT / "download.json")
    manifest = read(full / "data.json")
    peek = read(pilot / "data.json")
    frozen = read(full / "frozen.json")
    final = read(full / "final.json")
    retrain = read(full / "retraining.json")
    campaign = read(full / "candidates.json")
    stage1 = read(pilot / "smoke_fitting.json")
    notebooks = read(OUT / "notebooks.json")
    cohorts = read(full / "cohorts.json")
    lines = [
        "# Étude d'authentification publique RBA pour PHS-DIA",
        "L'objectif est d'estimer la possibilité de détecter des événements associés à des IP annotées, "
        "avec un contrat reconstituable à partir des journaux Keycloak, puis d'étudier un réentraînement temporel sans labels.",
        "RBA v1.0.0, CC BY 4.0, a été resynthétisé à partir du trafic d'un service SSO norvégien. "
        "Les auteurs décrivent des IP, des identifiants de navigateur et des horaires artificiels. Les résultats ne décrivent pas "
        "une population hospitalière. L'annotation Attack IP est associée à une adresse présente dans une référence d'attaquants. "
        "ATO est une annotation de prise de contrôle identifiée par l'équipe de réponse aux incidents. "
        "Le groupe sans annotation positive reste de légitimité inconnue. "
        "[Dataset officiel](https://zenodo.org/records/6782156) · [Article de Wiefling et al.](https://doi.org/10.1145/3546069)",
        "## Acquisition et qualité",
    ]
    if archive:
        lines.append(f"L'archive vérifiée contient {archive['bytes']:,} octets, téléchargés en {archive['seconds']:.2f} s. "
                     f"SHA-256 `{archive['sha256']}`.")
    if not manifest:
        lines.append("Le manifeste exhaustif est indisponible. Les résultats ci-dessous concernent le pilote uniquement.")
    data = manifest or peek
    if data:
        s = data["profile"]
        lines.append(f"Le périmètre mesuré contient **{s['rows']:,}** événements de {s['users']['count']:,} utilisateurs "
                     f"et {s['ips']:,} IP normalisées, du {s['start']} au {s['end']}. "
                     f"Il comprend {s['successful']:,} succès et {s['failed']:,} échecs, "
                     f"**{s['attack']:,} Attack IP** et **{s['ato']:,} ATO**.")
        lines.append(f"Les annotations positives impliquent {s['positive_entities']['attack']['ips']:,} IP et "
                     f"{s['positive_entities']['attack']['users']:,} utilisateurs pour Attack IP, et "
                     f"{s['positive_entities']['ato']['ips']:,} IP et {s['positive_entities']['ato']['users']:,} utilisateurs pour ATO. "
                     f"Le profil relève {s['coincident_events']:,} répétitions du quadruplet normalisé sans l'identifiant, "
                     f"et {s['coincident_rows_conflicting_labels']:,} lignes coïncidentes dont les labels diffèrent. "
                     "Les identifiants source distincts restent distincts. Les coïncidences ne prouvent pas des doublons métier.")
        if manifest:
            lines.append("Le nombre audité dans le CSV téléchargé est inférieur aux « plus de 33 millions » "
                         "indiqués sur la fiche Zenodo. Le rapport retient le comptage de l'archive vérifiée.")
        lines.append("Les nombres mensuels, les colonnes exactes, les valeurs absentes et la distribution des historiques sont "
                     "dans le manifeste JSON et dans le notebook 01.")
        lines.append("## Partitions")
        lines.append("| Rôle | Début UTC inclus | Fin UTC exclue | Lignes | Comptes | Attack IP | ATO |\n"
                     "|---|---|---|---:|---:|---:|---:|\n" +
                     "\n".join(f"| {p} | {d['start']} | {d['end_exclusive']} | {d['rows']:,} | {d['users']:,} | "
                               f"{(d['attack'] or 0):,} | {(d['ato'] or 0):,} |" for p,d in data["partitions"].items()))
    if manifest:
        counts = manifest["profile"]["users"]
        max_events = counts["max_events"]
        concentration = max_events / manifest["profile"]["rows"]
        lines.append(f"L'identifiant le plus fréquent regroupe **{max_events:,} événements ({percentage(concentration)})**. "
                     "Sa signification doit être confirmée auprès de la source. Cette concentration limite la généralisation "
                     "d'une métrique calculée par ligne. Les diagnostics D3 et D4 distinguent cet identifiant des autres comptes.")
    if manifest and cohorts:
        d3_ips = cohorts["partitions"]["D3"]["attack"]["ip"]
        dominant = cohorts["dominant_subject"]
        lines.append(f"Une IP concentre jusqu'à {cohorts['attack']['max_positives_per_ip']:,} lignes Attack IP. "
                     f"{cohorts['ips_with_both_attack_values']:,} IP portent les deux valeurs Attack IP. "
                     f"D3 compte {d3_ips['positive_distinct']:,} IP positives distinctes, dont {d3_ips['seen_d1']:,} "
                     f"déjà présentes dans D1. L'identifiant dominant comporte {dominant['successful']:,} succès et "
                     f"{dominant['attack']:,} lignes Attack IP. Le signal appris peut refléter ce groupe et les adresses "
                     "réutilisées entre périodes. [Diagnostics d'identité](results/full/cohorts.json)")
    if manifest:
        scarcity = [part for part, value in manifest["partitions"].items() if (value["ato"] or 0) < 650]
        if scarcity:
            lines.append("Le panel de 650 prises de contrôle distinctes n'est pas réalisable dans les périodes suivantes : "
                         + ", ".join(scarcity) + ". Attack IP reste la cible principale. ATO est décrit séparément.")
    lines += [
        "Les coupures visent 40/15/15/15/15 % après warm-up, sans diviser un même instant. "
        "Le fitting et le sous-échantillonnage interviennent après l'extraction causale. "
        "D5 représente 7,5 % de fitting, 3,75 % de calibration et 3,75 % de test sur la population après warm-up. "
        "L'indépendance est chronologique. Les utilisateurs et IP peuvent réapparaître entre périodes.",
        "## Caractéristiques et entraînement",
        "Les 24 caractéristiques natives, leurs formules, l'expérience enrichie par appareil et les biais de sélection sont "
        "décrits dans [le contrat](FEATURE_SELECTION.md). Les seuils D2 plafonnent le FPR estimé sur les événements sans "
        "annotation positive au moyen des budgets de 1, 3, 5 et 10 %. Les panels D2, D3, D5 utilisent l'inverse de la "
        "probabilité d'inclusion par strate. Les effectifs pondérés sont des estimations et peuvent différer des effectifs exacts. "
        "Le panel D3 équilibré est une analyse de discrimination sur un sous-échantillon fixe. "
        "Les fractions de fitting utilisent l'étiquette uniquement pour constituer les panels, en tirant sans remplacement. "
        "La campagne distingue 0 % d'IP annotées, plusieurs fractions mixtes et un échantillonnage sans labels.",
    ]
    if stage1:
        lines += ["### Pilote de fitting", METRICS_HEAD]
        lines += [metrics_line(f"D3 pilote, {k}/1320 IP annotées au fitting", item["d3"]["metrics"]["0.05"])
                  for k, item in stage1["runs"].items()]
        lines.append("Ce pilote couvre moins d'un jour, avec l'historique disponible sur le préfixe. Ses résultats ne servent pas à sélectionner V1.")
    lines.append("### Sélection et benchmark")
    if campaign:
        rows = campaign["results"]
        fitted = {name: row for name, row in rows.items() if row["state"] == "fitted"}
        lines.append(f"La campagne a exécuté {len(fitted)} candidats et enregistré {len(rows)-len(fitted)} configurations insuffisantes. "
                     "Les paramètres, seuils D2, métriques complètes, temps, empreintes et résultats D3 équilibrés figurent dans "
                     "[candidates.json](results/full/candidates.json).")
    if frozen:
        lines.append(f"Le candidat gelé est **{frozen['name']}**, avec {', '.join(frozen['features'])}. "
                     f"Il applique le seuil `{frozen['thresholds']['0.05']:.9f}` appris sur D2. "
                     "L'éligibilité à 5 % est jugée sur D3, puis les candidats éligibles sont triés par rappel, précision et FPR.")
        params = frozen["parameters"]
        lines.append(f"V1 utilise {params['n_estimators']} arbres, max_samples={params['max_samples']}, "
                     f"contamination={params['contamination']}, graine {params['random_state']} et n_jobs=1. "
                     f"Le fitting prend {frozen['fit_seconds']:.3f} s sur {frozen['fit_rows']:,} événements.")
        if frozen["benchmark"]["metrics"]["0.05"]["fpr"] > .05:
            lines.append("Aucun candidat natif ne satisfait la contrainte D3. Ce candidat minimise le dépassement selon le protocole.")
        lines += [METRICS_HEAD, metrics_line("D2 calibré", frozen["validation"]["metrics"]["0.05"]),
                  metrics_line("D3 pondéré", frozen["benchmark"]["metrics"]["0.05"]),
                  metrics_line("D3 équilibré", frozen["benchmark_balanced"]["metrics"]["0.05"])]
        ranking_file = full / "feature_ranking.csv"
        if ranking_file.exists():
            with ranking_file.open() as stream:
                top = [r["feature"] for r in csv.DictReader(stream)
                       if r["method"] == "foret_permutation_AP" and int(r["rang"]) <= 5]
            lines.append(f"Premiers rangs par permutation de la forêt sur D2 : {', '.join(top)}. "
                         "Voir [l'arbre appris](results/full/arbre.png), [les classements](results/full/feature_ranking.csv), "
                         "[la comparaison supervisée](results/full/supervised.json) et "
                         "[les utilisateurs et IP absents de D1](results/full/d3_groups.json).")
        if campaign:
            rows = campaign["results"]
            pairs = [(rows.get(f"features_natif_{fraction}"), rows.get(f"features_appareil_{fraction}"))
                     for fraction in (0, .05)]
            if all(a and b and a["state"] == b["state"] == "fitted" for a,b in pairs):
                lines += ["### Apport du type d'appareil", METRICS_HEAD]
                for index, (a,b) in enumerate(pairs):
                    fraction = (0, 5)[index]
                    lines.extend(metrics_line(f"{name}, fitting {fraction} % annoté", row["benchmark"]["metrics"]["0.05"])
                                 for name,row in (("natif",a),("appareil",b)))
                lines.append("Le gain doit être lu avec le FPR, la précision et le coût d'une collecte dédiée. "
                             "L'expérience appareil n'intervient pas dans la sélection V1 et reste à confirmer "
                             "sur des attributs Keycloak réellement collectés.")
    else:
        lines.append("Le classement supervisé et le gel d'un candidat sur le jeu complet restent en attente de calcul.")
    lines.append("## Test final D4")
    if final:
        m = final["metrics"]
        lines += [METRICS_HEAD, metrics_line("D4 exhaustif", m)]
        lines.append(f"Accuracy {percentage(m['accuracy'])}, balanced accuracy {percentage(m['balanced_accuracy'])}, "
                     f"F2 {percentage(m['f2'])}, FNR {percentage(m['fnr'])} et ROC-AUC {percentage(m['roc_auc'])}. "
                     f"L'inférence D4 a pris {final['inference_seconds']:.2f} s, le traitement complet {final['total_seconds']:.2f} s, "
                     f"pour un pic RSS de {final['peak_rss_mib']:.1f} Mio.")
        goals = [(m["recall"], .80, "rappel"), (m["precision"], .65, "précision"), (m["f1"], .70, "F1")]
        missed = [name for value, target, name in goals if value is None or value < target]
        if m["fpr"] is None or m["fpr"] > .05:
            missed.append("FPR")
        lines.append("Objectifs manqués : " + ", ".join(missed) + "." if missed else "Les quatre objectifs sont atteints sur D4.")
        groups = final.get("errors_by_group", {})
        if groups:
            lines.append("| Groupe D4 | Rappel | FPR | FN | FP |\n|---|---:|---:|---:|---:|\n" +
                         "\n".join(f"| {key} | {percentage(value['tp']/(value['tp']+value['fn']) if value['tp']+value['fn'] else None)} | "
                                    f"{percentage(value['fp']/(value['fp']+value['tn']) if value['fp']+value['tn'] else None)} | "
                                    f"{value['fn']:,} | {value['fp']:,} |" for key,value in groups.items()))
        lines.append("Analyse des erreurs apparentes par échec courant, IP inhabituelle et historique court dans "
                     "[final.json](results/full/final.json). Le seuil est resté celui figé avant D4.")
    else:
        lines.append("Le résultat exhaustif D4 est indisponible. Aucune métrique du pilote ne lui est attribuée.")
    lines.append("## Réentraînement")
    if retrain:
        lines += [METRICS_HEAD]
        for name, item in retrain["models"].items():
            lines.extend(metrics_line(f"{name} {part}", item[part]["metrics"]["0.05"]) for part in ("D3","D5c"))
        lines.append("Décisions simulées : " + ", ".join(f"{name} {item['decision']}, fitting {item['fit_seconds']:.3f} s, "
                     f"seuil D5b {item['thresholds']['0.05']:.6f}" for name,item in retrain["models"].items() if "decision" in item)
                     + ". Voir [la dérive et les seuils](results/full/retraining.json).")
    else:
        lines.append("La comparaison V1/V2 sur D5c est indisponible.")
    if manifest:
        lines.append(f"La préparation complète a pris {manifest['total_seconds']:.2f} s, avec un pic de "
                     f"{manifest['peak_rss_mib']:.1f} Mio et une base SQLite de {manifest['database_bytes']:,} octets.")
    if notebooks:
        lines.append(f"Les {len(notebooks['notebooks'])} notebooks ont été exécutés en {notebooks['total_seconds']:.2f} s. "
                     "Le contenu produit reflète le périmètre calculé au moment de cette exécution.")
    lines += [
        "## Limites et décisions pour PHS-DIA",
        "L'annotation IP dépend de la connaissance d'une adresse, et les observations de la même IP ne constituent pas autant "
        "d'incidents indépendants. Les erreurs sont relatives à l'annotation RBA. Une estimation hospitalière exige un benchmark "
        "dédié, une revue humaine et des journaux dont la couverture est vérifiée. "
        "Les précédents résultats M1/M6 portaient sur des scénarios synthétiques, avec d'autres cibles et d'autres contrats. "
        "Ils servent de repères historiques seulement.",
        "Faire valider l'amendement des entrées et métriques d'EF-49 à EF-51, la durée d'historique, "
        "la politique de retard et de collecte des IP, le budget d'alertes ainsi que le futur protocole d'annotation. "
        "Toute activation exige une décision ADMIN_SYS et un benchmark adapté. "
        "[Compatibilité Keycloak](KEYCLOAK_COMPATIBILITY.md) · [Réentraînement](RETRAINING_STRATEGY.md) · [Ressources](RESOURCE_USAGE.md)",
    ]
    body = re.sub(r"(?m)(?<=\|)\n\n(?=\|)", "\n", "\n\n".join(lines)) + "\n"
    (reports / "PUBLIC_DATASET_STUDY.md").write_text(body)
    review = [
        "# Revue scientifique et applicative de l'étude PHS-DIA",
        "Demande de revue : examiner la définition des deux cibles, la causalité des caractéristiques, la portée des poids "
        "d'inclusion, le contrôle des IP inconnues, le choix du seuil, la faisabilité du réentraînement et la transférabilité. "
        "Les annexes sont dans le même répertoire. Les tableaux ci-dessous sont issus des fichiers calculés disponibles.",
        "## Repères de revue",
        "- Git local : `experiment/ml-public-dataset` depuis `9b61c56`. Étude scientifique antérieure `5f9e1b7`.\n"
        "- Résultats antérieurs communiqués : M1 rappel 21,06 %, FPR 5,39 %. M6 rappel 22,35 %, FPR 3,42 %.\n"
        "- Les workflows en ligne utilisent déjà un verrou et une décision ADMIN_SYS. Le CSV actuel exige une cible synthétique "
        "pour l'évaluation. Modifier ce flux est une phase applicative ultérieure.\n"
        "- Les métriques du pilote, les métriques pondérées du développement et les métriques exactes D4 correspondent à des "
        "populations différentes. Les seuils sont choisis hors de la population de test.\n"
        "- D5 calibre avec les annotations disponibles de RBA. En l'absence d'annotation, un seuil par quantile fixe uniquement "
        "le taux d'alertes. Le rapport applicatif décrit une estimation future avec revue humaine.\n"
        "- Vérifier la prévalence par fenêtre et le nombre d'IP positives distinctes avant de conclure à la stabilité. Les points "
        "de coupure utilisent le temps et les volumes, les labels guident ensuite la sélection D2/D3.\n"
        "- La politique interroge le gain du groupe enrichi avant d'envisager une collecte supplémentaire. La sélection V1 "
        "est limitée aux variables natives.",
        "## Résultats et décisions à examiner",
        body.split("\n\n", 1)[1],
        "## Annexes à joindre si nécessaire",
        "[Formules et théorie](FEATURE_SELECTION.md) · [Keycloak](KEYCLOAK_COMPATIBILITY.md) · "
        "[Réentraînement](RETRAINING_STRATEGY.md) · [Mesures](RESOURCE_USAGE.md)",
    ]
    (reports / "CHATGPT_REVIEW.md").write_text("\n\n".join(review) + "\n")


if __name__ == "__main__":
    generate()
