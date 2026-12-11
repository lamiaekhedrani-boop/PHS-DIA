from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.modules.patients import service as patients
from app.modules.users import service as users
from . import repository
from .models import Assignment
from .schemas import AssignmentResponse, Target

SERVICES = {"cardiologie": "Cardiologie", "pediatrie": "Pédiatrie", "medecine": "Médecine générale"}


def targets(db, actor, request, kind):
    patients.require_administrative_role(db, actor, request)
    choices = SERVICES if kind == "service" else users.active_doctors(db)
    return [Target(id=str(key), label=label) for key, label in choices.items()]


def history(db, patient_id):
    return [serialize(db, item) for item in repository.for_patient(db, patient_id)]


def serialize(db, item):
    if item.doctor_id:
        kind, key, label = "doctor", str(item.doctor_id), users.display_name(db, item.doctor_id)
    else:
        kind, key, label = "service", item.service_id, SERVICES.get(item.service_id, "Service indisponible")
    return AssignmentResponse(id=item.id, kind=kind, targetId=key, label=label,
                              start=item.started_at, end=item.ended_at)


def end_assignment(db, patient_id, assignment_id, kind=None):
    item = db.get(Assignment, assignment_id, with_for_update=True)
    if not item or item.patient_id != patient_id or item.ended_at is not None:
        raise HTTPException(404, "Affectation active introuvable.")
    if kind and (kind == "doctor") != (item.doctor_id is not None):
        raise HTTPException(422, "Le remplacement doit conserver le type d’affectation.")
    item.ended_at = datetime.now(timezone.utc)


def change(db, actor, request, patient_id, data):
    patients.authorized_patient(db, actor, request, patient_id)
    choices = targets(db, actor, request, data.kind)
    if data.targetId not in {option.id for option in choices}:
        raise HTTPException(422, "Cible d’affectation indisponible.")
    if data.previousId:
        end_assignment(db, patient_id, data.previousId, data.kind)
        db.flush()
    item = Assignment(patient_id=patient_id,
                      doctor_id=UUID(data.targetId) if data.kind == "doctor" else None,
                      service_id=data.targetId if data.kind == "service" else None)
    db.add(item)
    try:
        db.flush()
        users.record_success(db, actor.id, request, "affectation_modifiee" if data.previousId else "affectation_creee", patient_id)
        result = serialize(db, item)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Cette affectation est déjà active.") from exc
    return result


def remove(db, actor, request, patient_id, assignment_id):
    patients.authorized_patient(db, actor, request, patient_id)
    end_assignment(db, patient_id, assignment_id)
    users.record_success(db, actor.id, request, "affectation_retiree", patient_id)
    db.commit()


active_assignment = repository.active_assignment
active_for_doctor = repository.active_for_doctor
has_active_assignment = repository.has_active_assignment
