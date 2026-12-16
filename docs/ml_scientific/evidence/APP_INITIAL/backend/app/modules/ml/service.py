import csv
import json
from functools import lru_cache
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text

from app.modules.users import service as users
from .pipeline import (CURRENT, FEATURES, FEATURE_VERSION, LEGACY, PARAMETERS, comparison, estimator,
                       fingerprint, metadata, parse_csv, validate_independence)
import sklearn


def dataset_rows(db):
    return db.execute(text("""
        SELECT id, name, size, actor, imported_at AS date, jsonb_array_length(samples) AS rows
        FROM ml_datasets ORDER BY imported_at DESC
    """)).mappings().all()


def model_rows(db):
    return db.execute(text("""
        SELECT version, dataset_id AS "datasetId", created_at AS date, train, test, status, evaluation
        FROM ml_models ORDER BY version DESC
    """)).mappings().all()


def import_dataset(db, actor, request, name, content):
    if not name.lower().endswith(".csv") or len(content.encode()) > 2_000_000:
        raise HTTPException(422, "Un CSV synthétique de 2 Mo maximum est requis.")
    try:
        samples = parse_csv(content)
        validate_independence(samples)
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
    samples = tuple(map(tuple, samples))
    try:
        validate_independence(samples)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    db.execute(text("SELECT pg_advisory_xact_lock(7311409)"))
    active = active_row(db)
    candidate = estimator(samples, CURRENT)
    report = metadata(samples, candidate)
    report["activeVersion"] = active.version if active else None
    try:
        baseline = load_estimator(active.samples, active.evaluation) if active else None
    except ValueError:
        baseline = None
        report["comparisonState"] = "incompatible"
    else:
        report["comparisonState"] = "compared" if baseline else "no_active"
    report["benchmark"] = comparison(candidate, baseline)
    version = db.execute(text("""
        INSERT INTO ml_models (dataset_id, train, test, status, evaluation)
        VALUES (:id, :train, :test, 'Entraîné', CAST(:evaluation AS jsonb)) RETURNING version
    """), dict(id=dataset_id, train=report["train"]["accuracy"], test=report["test"]["accuracy"],
               evaluation=json.dumps(report))).scalar_one()
    users.record_success(db, actor.id, request, f"modele_{version}_entraine", dataset_id)
    db.commit()
    return {"version": version}


def decide(db, actor, request, version, approve):
    db.execute(text("SELECT pg_advisory_xact_lock(7311409)"))
    row = db.execute(text("SELECT dataset_id, status, evaluation FROM ml_models WHERE version = :version"),
                     {"version": version}).one_or_none()
    if row is None or row.status != "Entraîné":
        raise HTTPException(409, "Cette version ne peut plus être évaluée.")
    if approve:
        active = active_row(db)
        if row.evaluation is None or row.evaluation["activeVersion"] != (active.version if active else None):
            raise HTTPException(409, "La référence active a changé ou l’évaluation est ancienne. Réentraînez le candidat.")
        samples = db.scalar(text("SELECT samples FROM ml_datasets WHERE id = :id"), {"id": row.dataset_id})
        try:
            load_estimator(samples, row.evaluation)
        except ValueError as exc:
            raise HTTPException(409, "La recette du candidat ne peut pas être restaurée.") from exc
        db.execute(text("UPDATE ml_models SET status = 'Archivé' WHERE status = 'Actif'"))
    db.execute(text("UPDATE ml_models SET status = :status WHERE version = :version"),
               dict(version=version, status="Actif" if approve else "Rejeté"))
    users.record_success(db, actor.id, request, f"modele_{version}_{'valide' if approve else 'rejete'}", row.dataset_id)
    db.commit()


def active_row(db):
    return db.execute(text("""
        SELECT m.version, m.evaluation, d.samples FROM ml_models m JOIN ml_datasets d ON d.id = m.dataset_id
        WHERE m.status = 'Actif'
    """)).one_or_none()


@lru_cache(maxsize=4)
def verified_estimator(samples, recipe, digest):
    if fingerprint(samples) != digest:
        raise ValueError("Le dataset ne correspond plus à l’artefact enregistré.")
    return estimator(samples, recipe)


def load_estimator(samples, report):
    samples = tuple(map(tuple, samples))
    if report is None:
        return estimator(samples, LEGACY)
    if (report["featureVersion"] != FEATURE_VERSION or report["sklearn"] != sklearn.__version__
            or report["recipe"] != CURRENT or report["parameters"] != PARAMETERS
            or report["threshold"] != 0):
        raise ValueError("Artefact de reconstruction incompatible.")
    return verified_estimator(samples, report["recipe"], report["datasetSha256"])


def infer(db, values):
    row = active_row(db)
    if row is None:
        return None
    model = load_estimator(row.samples, row.evaluation)
    score = -float(model.decision_function([[values[key] for key in FEATURES]])[0])
    return row.version, score
