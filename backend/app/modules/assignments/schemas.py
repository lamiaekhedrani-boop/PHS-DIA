from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

Kind = Literal["doctor", "service"]


class AssignmentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Kind
    targetId: str
    previousId: UUID | None = None


class AssignmentResponse(BaseModel):
    id: UUID
    kind: Kind
    targetId: str
    label: str
    start: datetime
    end: datetime | None


class Target(BaseModel):
    id: str
    label: str
