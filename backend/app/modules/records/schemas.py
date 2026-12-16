from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

Kind = Literal["Diagnostic", "Prescription", "Observation"]


class EntryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Kind
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10000)]


class EntryResponse(EntryInput):
    id: UUID
    authorId: UUID
    author: str
    createdAt: datetime
    updatedAt: datetime | None = None


class ClinicalPatient(BaseModel):
    id: UUID
    firstName: str
    lastName: str
    assignedAt: datetime


class Record(BaseModel):
    patient: ClinicalPatient
    entries: list[EntryResponse]
    doctors: list[str]
    services: list[str]


class Activity(BaseModel):
    id: UUID
    kind: Kind
    createdAt: datetime
    patientId: UUID
