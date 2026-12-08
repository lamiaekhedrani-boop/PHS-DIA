from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import current_user

from . import service
from .schemas import PatientInput, PatientResponse

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=list[PatientResponse])
def list_patients(request: Request, actor=Depends(current_user), db: Session = Depends(get_db)):
    return service.list_for_actor(db, actor, request)


@router.get("/{patient_id}", response_model=PatientResponse)
def read_patient(patient_id: UUID, request: Request, actor=Depends(current_user), db: Session = Depends(get_db)):
    return service.serialize(service.authorized_patient(db, actor, request, patient_id))


@router.post("", status_code=201, response_model=PatientResponse)
def create_patient(data: PatientInput, request: Request, actor=Depends(current_user), db: Session = Depends(get_db)):
    return service.save(db, actor, request, data)


@router.put("/{patient_id}", response_model=PatientResponse)
def edit_patient(patient_id: UUID, data: PatientInput, request: Request,
                 actor=Depends(current_user), db: Session = Depends(get_db)):
    return service.save(db, actor, request, data, patient_id)
