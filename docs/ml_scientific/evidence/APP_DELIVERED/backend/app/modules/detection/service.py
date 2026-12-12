import logging
from datetime import timezone
from uuid import uuid4

from sqlalchemy import text
from app.modules.ml import service as ml

logger = logging.getLogger(__name__)


def features(db, event):
    row = db.execute(text("""
        SELECT count(*) FILTER (WHERE kind = 'LOGIN_ERROR' AND occurred_at >= :occurred_at - interval '10 minutes') AS failures,
            count(*) FILTER (WHERE kind IN ('LOGIN', 'LOGIN_ERROR') AND occurred_at >= :occurred_at - interval '10 minutes') AS attempts,
            count(*) FILTER (WHERE kind = 'LOGIN' AND ip = :ip
                AND occurred_at < :occurred_at) AS known_ip,
            count(*) FILTER (WHERE kind = 'LOGIN' AND occurred_at < :occurred_at) AS previous_logins
        FROM auth_events WHERE subject = :subject
            AND occurred_at <= :occurred_at AND occurred_at >= :occurred_at - interval '30 days'
    """), event).mappings().one()
    return {
        "failures": row.failures, "attempts": row.attempts, "hour": event["occurred_at"].astimezone(timezone.utc).hour,
        "unusual_ip": int(bool(event["ip"] and row.previous_logins and not row.known_ip)),
    }


def add_alert(db, event_id, label, severity):
    db.execute(text("""
        INSERT INTO alerts (id, event_id, rule, severity) VALUES (:id, :event, :rule, :severity)
        ON CONFLICT (event_id, rule) DO NOTHING
    """), dict(id=uuid4(), event=event_id, rule=label, severity=severity))


def evaluate(db, event):
    if event["kind"] not in {"LOGIN", "LOGIN_ERROR"} or not event["subject"]:
        return
    values = features(db, event)
    if event["kind"] == "LOGIN_ERROR" and values["failures"] >= 5:
        add_alert(db, event["id"], "Échecs répétés sur dix minutes", "Haute")
    if values["attempts"] >= 10:
        add_alert(db, event["id"], "Fréquence de tentatives élevée", "Haute")
    if event["kind"] == "LOGIN" and not 8 <= values["hour"] < 18:
        add_alert(db, event["id"], "Connexion hors plage 08–18 h (UTC)", "Moyenne")
    if event["kind"] == "LOGIN" and values["unusual_ip"]:
        add_alert(db, event["id"], "Adresse IP inhabituelle", "Moyenne")
    try:
        inference = ml.infer(db, values)
    except ValueError:
        logger.warning("Modèle actif incompatible lors de l’inférence.")
        return
    if inference is not None:
        version, score = inference
        db.execute(text("UPDATE auth_events SET model_score = :score, model_version = :version, model_threshold = 0 WHERE id = :id"),
                   dict(score=score, version=version, id=event["id"]))
        if score > 0:
            add_alert(db, event["id"], f"Isolation Forest · version {version}", "Moyenne")
