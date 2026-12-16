"""Mesures séquentielles de recette, avec séries synthétiques annulées."""
from datetime import datetime, timedelta, timezone
from math import ceil
from time import perf_counter
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import engine
from app.modules.audit import collector, repository
from app.modules.detection import service as detection
from app.modules.ml import service as ml


def measure(name, repetitions, operation):
    samples = []
    result = None
    for _ in range(repetitions):
        start = perf_counter()
        result = operation()
        samples.append((perf_counter() - start) * 1000)
    samples.sort()
    p50, p95 = (samples[ceil(repetitions * p) - 1] for p in (.5, .95))
    print(f"{name} n={repetitions} p50={p50:.2f}ms p95={p95:.2f}ms max={samples[-1]:.2f}ms")
    return result


def main():
    if settings().issuer != "http://localhost:18881/iam/realms/phs-dia":
        raise SystemExit("Cette sonde est réservée à la pile de recette.")
    with Session(engine()) as db:
        previous = db.scalar(text("SELECT count(*) FROM auth_events"))
        rule_only = db.execute(text("""
            SELECT count(DISTINCT e.id), min(e.model_version), max(e.model_version)
            FROM auth_events e JOIN alerts a ON a.event_id=e.id
            WHERE e.model_score < e.model_threshold AND e.id NOT LIKE 'lot3-event-%'
            AND NOT EXISTS (SELECT 1 FROM alerts m WHERE m.event_id=e.id AND m.rule LIKE 'Isolation Forest%')
        """)).one()
        print("score négatif, règle seule, version min/max", tuple(rule_only))
    completed = measure("Collecte Keycloak, cycle courant", 1, collector.collect)
    with Session(engine()) as db:
        print("Collecte effectuée, lignes nouvelles", completed, db.scalar(text("SELECT count(*) FROM auth_events")) - previous)
        day = datetime(2025, 9, 10, tzinfo=timezone.utc)
        subject = str(uuid4())
        seed = uuid4().hex
        for volume in (100, 1000):
            db.execute(text("""
                INSERT INTO auth_events (id, occurred_at, kind, subject, ip)
                SELECT :prefix || index, CAST(:day AS timestamptz) + index * interval '1 second',
                       'LOGIN', :subject, '192.0.2.15'
                FROM generate_series(1, CAST(:size AS integer)) index
                ON CONFLICT (id) DO NOTHING
            """), dict(prefix=seed, day=day, subject=subject, size=volume))
            summary = measure(f"Agrégat SQL dashboard, {volume} événements", 20,
                              lambda: repository.summary(db, day, day + timedelta(days=1)))
            if summary["events"] != volume:
                raise RuntimeError("La période de la sonde contient d'autres événements.")
        current = {"id": seed + "-last", "occurred_at": day + timedelta(seconds=1000), "kind": "LOGIN",
                   "subject": subject, "ip": "192.0.2.15"}
        db.execute(text("""
            INSERT INTO auth_events (id, occurred_at, kind, subject, ip)
            VALUES (:id, :occurred_at, :kind, :subject, :ip)
        """), current)
        values = detection.features(db, current)
        inference = measure("Isolation Forest, premier appel", 1, lambda: ml.infer(db, values))
        if inference is not None:
            print("Version utilisée et signe du score de la sonde", inference[0], (inference[1] > 0) - (inference[1] < 0))
            measure("Isolation Forest, appels suivants", 20, lambda: ml.infer(db, values))
        def generate():
            with db.begin_nested() as savepoint:
                detection.evaluate(db, current)
                count = db.scalar(text("SELECT count(*) FROM alerts WHERE event_id = :id"), current)
                savepoint.rollback()
            return count
        print("Alertes générées puis annulées", measure("Détection et écriture SQL", 20, generate))
        db.rollback()


if __name__ == "__main__":
    main()
