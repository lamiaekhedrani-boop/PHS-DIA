from datetime import datetime, timezone

from fastapi import HTTPException

from app.core.abac import can_edit_entry
from app.core.rbac import Role
from app.modules.assignments import service as assignments
from app.modules.patients import service as patients
from app.modules.users import service as users
from . import repository
from .models import Entry
from .schemas import Activity, ClinicalPatient, EntryResponse, Record


def deny(db, actor, request, resource=None):
    users.record_denial(db, actor.id, request, resource)
    raise HTTPException(403, "Accès médical refusé.")


def available_assignments(db, actor, request):
    if actor.role != Role.MEDECIN:
        deny(db, actor, request)
    return assignments.active_for_doctor(db, actor.id)


def clinical_patient(db, assignment):
    patient_id, first, last = patients.clinical_identity(db, assignment.patient_id)
    return ClinicalPatient(id=patient_id, firstName=first, lastName=last, assignedAt=assignment.started_at)


def list_patients(db, actor, request):
    return [clinical_patient(db, item) for item in available_assignments(db, actor, request)]


def activity(db, actor, request):
    patient_ids = [item.patient_id for item in available_assignments(db, actor, request)]
    return [Activity(id=item.id, kind=item.kind, createdAt=item.created_at, patientId=item.patient_id)
            for item in repository.authored_activity(db, actor.id, patient_ids)]


def serialize(db, item):
    return EntryResponse(id=item.id, kind=item.kind, content=item.content, authorId=item.author_id,
                         author=users.display_name(db, item.author_id), createdAt=item.created_at, updatedAt=item.updated_at)


def read(db, actor, request, patient_id):
    if actor.role != Role.MEDECIN:
        deny(db, actor, request, patient_id)
    assignment = assignments.active_assignment(db, patient_id, actor.id)
    if not assignment:
        deny(db, actor, request, patient_id)
    history = assignments.history(db, patient_id)
    entries = [serialize(db, item) for item in repository.for_patient(db, patient_id)]
    doctors = {str(item.authorId): item.author for item in entries}
    doctors.update({item.targetId: item.label for item in history if item.kind == "doctor"})
    result = Record(patient=clinical_patient(db, assignment), entries=entries,
                    doctors=sorted(doctors.values()),
                    services=sorted({item.label for item in history if item.kind == "service"}))
    users.record_success(db, actor.id, request, "dossier_medical_consulte", patient_id)
    db.commit()
    return result


def save(db, actor, request, patient_id, data, entry_id=None):
    if actor.role != Role.MEDECIN or not assignments.has_active_assignment(db, patient_id, actor.id):
        deny(db, actor, request, patient_id)
    if entry_id:
        item = db.get(Entry, entry_id, with_for_update=True)
        if not item or item.patient_id != patient_id:
            raise HTTPException(404, "Entrée introuvable.")
        if not can_edit_entry(actor.role, actor.id, item.author_id, actively_assigned=True):
            deny(db, actor, request, entry_id)
        if data.kind != item.kind:
            raise HTTPException(422, "Le type d’une entrée médicale est immuable.")
        item.updated_at = datetime.now(timezone.utc)
    else:
        item = Entry(patient_id=patient_id, author_id=actor.id, kind=data.kind)
        db.add(item)
    item.content = data.content
    db.flush()
    users.record_success(db, actor.id, request, "entree_medicale_modifiee" if entry_id else "entree_medicale_creee", item.id)
    result = serialize(db, item)
    db.commit()
    return result
