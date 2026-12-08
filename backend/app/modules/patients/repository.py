from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Patient


def list_patients(db: Session, creator: UUID | None = None):
    query = select(Patient).order_by(Patient.created_at.desc(), Patient.id)
    if creator is not None:
        query = query.where(Patient.created_by == creator)
    return db.scalars(query).all()


def get_patient(db: Session, patient_id: UUID) -> Patient | None:
    return db.get(Patient, patient_id)
