from uuid import UUID

from sqlalchemy import select

from app.core.pagination import page
from sqlalchemy.orm import Session

from .models import Patient


def list_patients(db: Session, creator: UUID | None = None):
    query = select(Patient).order_by(Patient.created_at.desc(), Patient.id)
    if creator is not None:
        query = query.where(Patient.created_by == creator)
    return db.scalars(query).all()


def get_patient(db: Session, patient_id: UUID) -> Patient | None:
    return db.get(Patient, patient_id)


def search_patients(db, creator, search, assigned, limit, offset):
    return page(db, """
        SELECT p.id, p.first_name AS "firstName", p.last_name AS "lastName",
               p.birth_date AS "birthDate", p.sex, p.information, p.created_by AS "createdBy",
               p.created_at AS "createdAt"
        FROM patients p
        WHERE (CAST(:creator AS uuid) IS NULL OR p.created_by = :creator)
          AND (CAST(:search AS text) IS NULL OR position(lower(:search) in lower(
              concat_ws(' ', p.first_name, p.last_name, p.id::text))) > 0)
          AND (CAST(:assigned AS boolean) IS NULL OR :assigned = EXISTS (
              SELECT 1 FROM assignments a WHERE a.patient_id = p.id AND a.ended_at IS NULL
          ))
    """, '"createdAt" DESC, id', dict(creator=creator, search=search, assigned=assigned),
        limit, offset, paged=True)
