"""Sonde SQL/collecteur synthétique, exclusivement dans le projet de recette."""
import json
import sys
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import engine
from app.modules.audit import collector
from app.modules.detection import service as detection
from app.modules.ml import service as ml

RULE_HOUR = "Connexion hors plage 08–18 h (UTC)"
RULE_IP = "Adresse IP inhabituelle"
RULE_FAILURE = "Échecs répétés sur dix minutes"
RULE_VOLUME = "Fréquence de tentatives élevée"
ORIGIN = datetime(2026, 1, 15, tzinfo=timezone.utc)


def event(name, subject, stamp, kind="LOGIN", ip="192.0.2.10"):
    return dict(id=f"TEST-Lot2-{name}", time=int(stamp.timestamp() * 1000), type=kind,
                userId=subject, ipAddress=ip)


def replay(raw):
    with patch.object(collector, "Keycloak") as iam:
        iam.return_value.__enter__.return_value.request.return_value.json.return_value = raw
        assert collector.collect()


def inspect(db, item):
    key = item["id"]
    score = db.scalar(text("SELECT model_score FROM auth_events WHERE id=:k"), {"k": key})
    alerts = sorted(db.scalars(text("SELECT rule FROM alerts WHERE event_id=:k"), {"k": key}))
    return {"event": key, "score": score, "alerts": alerts}


def rules_probe():
    raw = []
    targets = {}
    for hour in (7, 8, 17, 18):
        targets[f"h{hour}"] = event(f"h{hour}", f"lot2-hours-{hour}", ORIGIN.replace(hour=hour))
    before = ORIGIN.replace(hour=12)
    raw.append(event("known-ip", "lot2-ip", before - timedelta(days=30)))
    targets["ip"] = event("ip", "lot2-ip", before, ip="192.0.2.11")
    targets["missing"] = event("missing", "lot2-ip", before + timedelta(seconds=1), ip=None)
    targets["unknown"] = event("unknown", None, before)
    for i in range(10):
        item = event(f"attempt{i}", "lot2-attempts", before + timedelta(seconds=60 * i), "LOGIN_ERROR")
        raw.append(item)
        if i in (3, 4, 8, 9):
            targets[f"attempt{i}"] = item
    raw.append(event("edge", "lot2-edge", before - timedelta(minutes=10), "LOGIN_ERROR"))
    raw.append(event("outside", "lot2-edge", before - timedelta(minutes=10, milliseconds=1), "LOGIN_ERROR"))
    targets["edge"] = event("edge-current", "lot2-edge", before, "LOGIN_ERROR")
    for _ in range(2):
        replay([*raw, *targets.values()])
    with Session(engine()) as db:
        assert ml.active_row(db) is None
        rows = {k: inspect(db, v) for k, v in targets.items()}
        expected = {"h7": [RULE_HOUR], "h8": [], "h17": [], "h18": [RULE_HOUR],
                    "ip": [RULE_IP], "missing": [], "unknown": [], "attempt3": [],
                    "attempt4": [RULE_FAILURE], "attempt8": [RULE_FAILURE],
                    "attempt9": sorted([RULE_FAILURE, RULE_VOLUME]), "edge": []}
        assert {k: v["alerts"] for k, v in rows.items()} == expected, rows
        assert all(r["score"] is None for r in rows.values())
        total = db.scalar(text("SELECT count(*) FROM auth_events WHERE id LIKE 'TEST-Lot2-%'"))
        assert total == len({r["id"] for r in [*raw, *targets.values()]})
        edge = detection.features(db, collector.normalize(targets["edge"]))
        assert edge == {"failures": 2, "attempts": 2, "hour": 12, "unusual_ip": 0}
        print(json.dumps({"uniqueEvents": total, "results": rows, "windowBoundary": edge}, ensure_ascii=False))


def model_probe(phase):
    with Session(engine()) as db:
        active = ml.active_row(db)
        assert active is not None
        report = active.evaluation
        assert report["recipe"] == "unsupervised-v2" and report["threshold"] == 0
        assert db.scalar(text("SELECT count(*) FROM ml_models WHERE status='Actif'")) == 1
        if phase == "before":
            try:
                with db.begin_nested():
                    db.execute(text("UPDATE ml_models SET status='Actif' WHERE status='Archivé'"))
            except IntegrityError:
                pass
            else:
                raise AssertionError("La base accepte deux modèles actifs.")
        try:
            ml.load_estimator(active.samples, {**report, "sklearn": "incompatible-fixture"})
        except ValueError:
            pass
        else:
            raise AssertionError("Une version incompatible de Scikit-learn a été acceptée.")
        if phase == "before":
            dataset = db.scalar(text("SELECT dataset_id FROM ml_models WHERE version=:v"), {"v": active.version})
            with patch.object(ml, "estimator", side_effect=RuntimeError("échec de fitting simulé")):
                try:
                    ml.train(db, None, None, dataset)
                except RuntimeError as exc:
                    assert str(exc) == "échec de fitting simulé"
                    db.rollback()
                else:
                    raise AssertionError("Le fitting défaillant aurait dû lever une erreur.")
            assert ml.active_row(db).version == active.version
            assert db.scalar(text("SELECT count(*) FROM ml_models")) == 3
        # Même vecteur en entrée dans deux processus et deux séries de collectes SQL.
        prefix = f"score-{phase}"
        # Échecs en rafale de comptes synthétiques, avec et sans règle sur la tentative finale.
        for count, kind in ((28, "LOGIN_ERROR"), (1, "LOGIN")):
            tag = f"{prefix}-{count}"
            raw = [event(f"{tag}-{i}", f"lot2-{tag}", ORIGIN.replace(hour=2) + timedelta(seconds=i),
                         "LOGIN_ERROR" if i < count - 1 else kind, ip=None) for i in range(count)]
            replay(raw)
            target = raw[-1]
            observed = inspect(db, target)
            values = detection.features(db, collector.normalize(target))
            expected = ml.infer(db, values)
            assert expected == (active.version, observed["score"])
            if count == 28:
                assert observed["score"] > 0
                assert set(observed["alerts"]) == {RULE_FAILURE, RULE_VOLUME, f"Isolation Forest · version {active.version}"}
            else:
                assert RULE_HOUR in observed["alerts"]
            print(json.dumps({"phase": phase, "features": values, **observed}, ensure_ascii=False))
        # Cherche une fenêtre admissible hors seuils des règles, sans modifier le modèle.
        if phase == "before":
            model = ml.load_estimator(active.samples, report)
            vectors = [(f, n, h, 0) for n in range(1, 10) for f in range(min(n, 4) + 1)
                       for h in range(8, 18)]
            scores = -model.decision_function(vectors)
            i = int(scores.argmax())
            if scores[i] > 0:
                failures, attempts, hour, _ = vectors[i]
                raw = [event(f"score-alone-{j}", "lot2-score-alone",
                             ORIGIN.replace(hour=hour) + timedelta(seconds=j),
                             "LOGIN_ERROR" if j < failures else "LOGIN", ip=None)
                       for j in range(attempts)]
                replay(raw)
                replay(raw)
                observed = inspect(db, raw[-1])
                assert observed["alerts"] == [f"Isolation Forest · version {active.version}"]
                assert observed["score"] == float(scores[i])
                print(json.dumps(observed, ensure_ascii=False))
            else:
                print("Aucun score positif trouvé dans les fenêtres diurnes testées hors seuils des règles.")
        print(json.dumps({"version": active.version, "recipe": report["recipe"],
                          "sklearn": report["sklearn"], "datasetSha256": report["datasetSha256"]}))


if __name__ == "__main__":
    assert settings().issuer == "http://localhost:18881/iam/realms/phs-dia"
    phase = sys.argv[1]
    if phase == "rules":
        rules_probe()
    else:
        assert phase in {"before", "after"}
        model_probe(phase)
