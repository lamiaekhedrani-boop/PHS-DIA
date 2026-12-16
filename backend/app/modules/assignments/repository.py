from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Assignment


def for_patient(db: Session, patient_id: UUID):
    return db.scalars(select(Assignment).where(Assignment.patient_id == patient_id)
                      .order_by(Assignment.started_at.desc(), Assignment.id)).all()


def active_for_doctor(db: Session, doctor_id: UUID):
    return db.scalars(select(Assignment).where(
        Assignment.doctor_id == doctor_id, Assignment.ended_at.is_(None),
    ).order_by(Assignment.started_at.desc(), Assignment.id)).all()


def active_assignment(db: Session, patient_id: UUID, doctor_id: UUID):
    return db.scalar(select(Assignment).where(
        Assignment.patient_id == patient_id, Assignment.doctor_id == doctor_id,
        Assignment.ended_at.is_(None),
    ).with_for_update(read=True))


def has_active_assignment(db: Session, patient_id: UUID, doctor_id: UUID) -> bool:
    return active_assignment(db, patient_id, doctor_id) is not None
