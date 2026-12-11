from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class PatientInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    firstName: Name
    lastName: Name
    birthDate: date
    sex: Literal["Féminin", "Masculin", "Autre", "Non renseigné"]
    information: str = Field(max_length=4000)

    @field_validator("birthDate")
    @classmethod
    def validate_birth_date(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("La date de naissance doit être passée ou présente.")
        return value


class PatientResponse(PatientInput):
    id: UUID
    createdBy: UUID
    createdAt: datetime


class PatientPage(BaseModel):
    items: list[PatientResponse]
    total: int
