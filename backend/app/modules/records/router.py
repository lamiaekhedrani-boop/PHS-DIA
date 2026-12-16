from uuid import UUID

from fastapi import APIRouter, Depends, Request

from app.core.database import get_db
from app.modules.auth.dependencies import current_user
from . import service
from .schemas import Activity, ClinicalPatient, EntryInput, EntryResponse, Record

router = APIRouter(prefix="/records", tags=["Dossiers médicaux"])


@router.get("/patients", response_model=list[ClinicalPatient])
def patients(request: Request, actor=Depends(current_user), db=Depends(get_db)):
    return service.list_patients(db, actor, request)


@router.get("/activity", response_model=list[Activity])
def activity(request: Request, actor=Depends(current_user), db=Depends(get_db)):
    return service.activity(db, actor, request)


@router.get("/{patient_id}", response_model=Record)
def read(patient_id: UUID, request: Request, actor=Depends(current_user), db=Depends(get_db)):
    return service.read(db, actor, request, patient_id)


@router.post("/{patient_id}/entries", status_code=201, response_model=EntryResponse)
def create(patient_id: UUID, data: EntryInput, request: Request, actor=Depends(current_user), db=Depends(get_db)):
    return service.save(db, actor, request, patient_id, data)


@router.put("/{patient_id}/entries/{entry_id}", response_model=EntryResponse)
def edit(patient_id: UUID, entry_id: UUID, data: EntryInput, request: Request,
         actor=Depends(current_user), db=Depends(get_db)):
    return service.save(db, actor, request, patient_id, data, entry_id)
