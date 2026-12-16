from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response

from app.core.database import get_db
from app.modules.auth.dependencies import current_user
from app.modules.patients import service as patients

from . import service
from .schemas import AssignmentInput, AssignmentResponse, Kind, Target

router = APIRouter(tags=["Affectations"])


@router.get("/assignment-targets/{kind}", response_model=list[Target])
def targets(kind: Kind, request: Request, actor=Depends(current_user), db=Depends(get_db)):
    return service.targets(db, actor, request, kind)


@router.get("/patients/{patient_id}/assignments", response_model=list[AssignmentResponse])
def history(patient_id: UUID, request: Request, actor=Depends(current_user), db=Depends(get_db)):
    patients.authorized_patient(db, actor, request, patient_id)
    return service.history(db, patient_id)


@router.post("/patients/{patient_id}/assignments", status_code=201, response_model=AssignmentResponse)
def create(patient_id: UUID, data: AssignmentInput, request: Request, actor=Depends(current_user), db=Depends(get_db)):
    return service.change(db, actor, request, patient_id, data)


@router.delete("/patients/{patient_id}/assignments/{assignment_id}", status_code=204)
def remove(patient_id: UUID, assignment_id: UUID, request: Request, actor=Depends(current_user), db=Depends(get_db)):
    service.remove(db, actor, request, patient_id, assignment_id)
    return Response(status_code=204)
