import csv
import json
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text

from app.modules.users import service as users
from .pipeline import FEATURES, fit, parse_csv


def dataset_rows(db):
    return db.execute(text("""
        SELECT id, name, size, actor, imported_at AS date, jsonb_array_length(samples) AS rows
        FROM ml_datasets ORDER BY imported_at DESC
    """)).mappings().all()


def model_rows(db):
    return db.execute(text("""
        SELECT version, dataset_id AS "datasetId", created_at AS date, train, test, status
        FROM ml_models ORDER BY version DESC
    """)).mappings().all()


def import_dataset(db, actor, request, name, content):
    if not name.lower().endswith(".csv") or len(content.encode()) > 2_000_000:
        raise HTTPException(422, "Un CSV synthétique de 2 Mo maximum est requis.")
    try:
        samples = parse_csv(content)
    except (ValueError, csv.Error) as exc:
        raise HTTPException(422, "Dataset invalide. Respectez les colonnes, limites et classes indiquées.") from exc
    dataset_id = uuid4()
    db.execute(text("""
        INSERT INTO ml_datasets (id, name, size, actor, samples)
        VALUES (:id, :name, :size, :actor, CAST(:samples AS jsonb))
    """), dict(id=dataset_id, name=name, size=len(content.encode()), actor=actor.id, samples=json.dumps(samples)))
    users.record_success(db, actor.id, request, "dataset_importe", dataset_id)
    db.commit()
    return {"id": dataset_id}


def train(db, actor, request, dataset_id):
    samples = db.scalar(text("SELECT samples FROM ml_datasets WHERE id = :id"), {"id": dataset_id})
    if samples is None:
        raise HTTPException(404, "Dataset introuvable.")
    _, training, testing = fit(tuple(map(tuple, samples)))
    version = db.execute(text("""
        INSERT INTO ml_models (dataset_id, train, test, status)
        VALUES (:id, :train, :test, 'Entraîné') RETURNING version
    """), dict(id=dataset_id, train=training, test=testing)).scalar_one()
    users.record_success(db, actor.id, request, f"modele_{version}_entraine", dataset_id)
    db.commit()
    return {"version": version}


def decide(db, actor, request, version, approve):
    db.execute(text("SELECT pg_advisory_xact_lock(7311409)"))
    row = db.execute(text("SELECT dataset_id, status FROM ml_models WHERE version = :version"),
                     {"version": version}).one_or_none()
    if row is None or row.status != "Entraîné":
        raise HTTPException(409, "Cette version ne peut plus être évaluée.")
    if approve:
        db.execute(text("UPDATE ml_models SET status = 'Archivé' WHERE status = 'Actif'"))
    db.execute(text("UPDATE ml_models SET status = :status WHERE version = :version"),
               dict(version=version, status="Actif" if approve else "Rejeté"))
    users.record_success(db, actor.id, request, f"modele_{version}_{'valide' if approve else 'rejete'}", row.dataset_id)
    db.commit()


def infer(db, values):
    row = db.execute(text("""
        SELECT m.version, d.samples FROM ml_models m JOIN ml_datasets d ON d.id = m.dataset_id
        WHERE m.status = 'Actif'
    """)).one_or_none()
    if row is None:
        return None
    model, _, _ = fit(tuple(map(tuple, row.samples)))
    score = -float(model.decision_function([[values[key] for key in FEATURES]])[0])
    return row.version, score
