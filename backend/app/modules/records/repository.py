from sqlalchemy import select
from .models import Entry


def for_patient(db, patient_id):
    return db.scalars(select(Entry).where(Entry.patient_id == patient_id)
                      .order_by(Entry.created_at.desc(), Entry.id)).all()


def authored_activity(db, doctor_id, patient_ids):
    return db.scalars(select(Entry).where(Entry.author_id == doctor_id, Entry.patient_id.in_(patient_ids))
                      .order_by(Entry.created_at.desc(), Entry.id)).all()
