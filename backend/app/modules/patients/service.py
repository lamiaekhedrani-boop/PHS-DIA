from uuid import UUID

from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from app.core.abac import can_manage_patient
from app.core.rbac import Role
from app.modules.users import service as users

from . import repository
from .models import Patient
from .schemas import PatientInput, PatientResponse


def serialize(patient: Patient) -> PatientResponse:
    return PatientResponse(
        id=patient.id, firstName=patient.first_name, lastName=patient.last_name,
        birthDate=patient.birth_date, sex=patient.sex, information=patient.information,
        createdBy=patient.created_by, createdAt=patient.created_at,
    )


def require_administrative_role(db: Session, actor, request: Request, patient_id: UUID | None = None):
    if actor.role not in {Role.ADMIN_HOSP, Role.ASSISTANT}:
        users.record_denial(db, actor.id, request, patient_id)
        raise HTTPException(403, "Accès réservé aux rôles administratifs.")


def authorized_patient(db: Session, actor, request: Request, patient_id: UUID) -> Patient:
    require_administrative_role(db, actor, request, patient_id)
    patient = repository.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(404, "Dossier introuvable.")
    if not can_manage_patient(actor.role, actor.id, patient.created_by):
        users.record_denial(db, actor.id, request, patient_id)
        raise HTTPException(403, "Vous ne pouvez accéder qu’aux dossiers que vous avez créés.")
    return patient


def list_for_actor(db: Session, actor, request: Request):
    require_administrative_role(db, actor, request)
    creator = actor.id if actor.role == Role.ASSISTANT else None
    return [serialize(patient) for patient in repository.list_patients(db, creator)]


def search_for_actor(db, actor, request, search, assigned, limit, offset):
    require_administrative_role(db, actor, request)
    creator = actor.id if actor.role == Role.ASSISTANT else None
    return repository.search_patients(db, creator, (search or "").strip() or None, assigned, limit, offset)


def save(db: Session, actor, request: Request, data: PatientInput, patient_id: UUID | None = None):
    require_administrative_role(db, actor, request, patient_id)
    patient = authorized_patient(db, actor, request, patient_id) if patient_id else Patient(created_by=actor.id)
    patient.first_name = data.firstName
    patient.last_name = data.lastName
    patient.birth_date = data.birthDate
    patient.sex = data.sex
    patient.information = data.information
    db.add(patient)
    db.flush()
    users.record_success(db, actor.id, request, "patient_modifie" if patient_id else "patient_cree", patient.id)
    result = serialize(patient)
    db.commit()
    return result


def clinical_identity(db: Session, patient_id: UUID):
    patient = repository.get_patient(db, patient_id)
    return patient.id, patient.first_name, patient.last_name
