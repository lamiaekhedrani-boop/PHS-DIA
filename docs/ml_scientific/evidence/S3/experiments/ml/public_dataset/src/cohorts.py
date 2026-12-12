"""Diagnostics agrégés des identifiants et annotations. Aucun identifiant n'est exporté."""
from datetime import datetime

from .prepare import connect
from .runtime import DATA, OUT, save
from .study import dominant_subject, read_json


def run():
    out = OUT / "full"
    manifest = read_json(out / "data.json")
    with connect(DATA / "full" / "events.sqlite") as db:
        histogram = db.execute("""SELECT n, count(*) FROM
                   (SELECT count(*) AS n FROM event WHERE subject IS NOT NULL GROUP BY subject)
                   GROUP BY n ORDER BY n""").fetchall()
        stats = {"user_activity_histogram": dict(histogram), "partitions": {}}
        fields = ("rows", "successful", "attack", "ato")
        subject = dominant_subject(db)
        stats["dominant_subject"] = dict(zip(fields, db.execute(
            "SELECT count(*),sum(success),sum(attack),sum(ato) FROM event WHERE subject=?",
            (subject,)).fetchone(), strict=True))
        times = {part: tuple(round(datetime.fromisoformat(row[key]).timestamp() * 1000)
                            for key in ("start", "end_exclusive"))
                 for part, row in manifest["partitions"].items()}
        for label in ("attack", "ato"):
            by_ip = db.execute(f"""SELECT count(*), coalesce(max(n),0) FROM
                    (SELECT count(*) AS n FROM event NOT INDEXED WHERE {label}=1 AND ip IS NOT NULL GROUP BY ip)""").fetchone()
            stats[label] = {"positive_ip_count": by_ip[0], "max_positives_per_ip": by_ip[1]}
            for part, bounds in times.items():
                queries = {}
                for entity, index in (("ip", "by_ip"), ("subject", "by_subject")):
                    queries[entity] = db.execute(f"""
                        SELECT count(*), sum(seen) FROM (
                          SELECT DISTINCT e.{entity}, EXISTS(
                            SELECT 1 FROM event AS d INDEXED BY {index}
                            WHERE d.{entity}=e.{entity} AND d.t>=? AND d.t<?
                          ) AS seen
                          FROM event AS e WHERE e.t>=? AND e.t<?
                          AND e.{label}=1 AND e.{entity} IS NOT NULL
                        )
                        """, (*times["D1"], *bounds)).fetchone()
                stats["partitions"].setdefault(part, {})[label] = {
                    entity: {"positive_distinct": count, "seen_d1": seen or 0}
                    for entity, (count, seen) in queries.items()
                }
        contradictory = db.execute("""
             SELECT count(*) FROM (
               SELECT ip FROM event WHERE ip IS NOT NULL GROUP BY ip HAVING min(attack)<>max(attack)
             )
             """).fetchone()[0]
        stats["ips_with_both_attack_values"] = contradictory
    save(out / "cohorts.json", stats)


if __name__ == "__main__":
    run()
