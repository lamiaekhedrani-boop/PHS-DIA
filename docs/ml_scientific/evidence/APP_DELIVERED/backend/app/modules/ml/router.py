from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from app.core.database import get_db
from app.modules.auth.dependencies import system_admin
from . import service
from .pipeline import synthetic_csv

router = APIRouter(prefix="/ml", tags=["Modèles"], dependencies=[Depends(system_admin)])


class DatasetInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    content: str = Field(max_length=2_000_000)


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    approve: bool


@router.get("/datasets")
def datasets(db=Depends(get_db)):
    return [dict(row) for row in service.dataset_rows(db)]


@router.get("/datasets/synthetic.csv")
def synthetic(seed: Annotated[int, Query(ge=0, le=4294967295)] = 42):
    return Response(synthetic_csv(seed), media_type="text/csv", headers={
        "Content-Disposition": 'attachment; filename="phs-dia-synthetique.csv"',
    })


@router.post("/datasets", status_code=201)
def import_dataset(data: DatasetInput, request: Request, actor=Depends(system_admin), db=Depends(get_db)):
    return service.import_dataset(db, actor, request, data.name, data.content)


@router.get("/models")
def models(db=Depends(get_db)):
    return [dict(row) for row in service.model_rows(db)]


@router.post("/datasets/{dataset_id}/train", status_code=201)
def train(dataset_id: UUID, request: Request, actor=Depends(system_admin), db=Depends(get_db)):
    return service.train(db, actor, request, dataset_id)


@router.put("/models/{version}/decision", status_code=204)
def decide(version: int, data: Decision, request: Request, actor=Depends(system_admin), db=Depends(get_db)):
    service.decide(db, actor, request, version, data.approve)
    return Response(status_code=204)
