from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.read_filters import Limit, Offset
from app.modules.auth.dependencies import current_user

from . import service
from .schemas import PatientInput, PatientPage, PatientResponse

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=list[PatientResponse] | PatientPage)
def list_patients(request: Request, search: Annotated[str | None, Query(max_length=120)] = None,
                  assigned: bool | None = None, paged: bool = False,
                  limit: Limit = 100, offset: Offset = 0,
                  actor=Depends(current_user), db: Session = Depends(get_db)):
    if paged:
        return service.search_for_actor(db, actor, request, search, assigned, limit, offset)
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
