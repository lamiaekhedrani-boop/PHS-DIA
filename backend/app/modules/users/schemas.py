from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

from app.core.rbac import Role

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Username = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, pattern=r"^[a-zA-Z0-9._-]{1,120}$")]


class AccountProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: Username
    email: str
    firstName: Name
    lastName: Name
    role: Role


class UserInput(AccountProfile):
    email: Annotated[EmailStr, Field(max_length=120)]

    @field_validator("email")
    @classmethod
    def normalize_email(cls, email: str) -> str:
        return email.lower()


class Account(AccountProfile):
    id: UUID
    status: Literal["Actif", "Désactivé", "Synchronisation requise"]


class CreatedAccount(BaseModel):
    account: Account
    temporaryPassword: str


class AccountStatus(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    active: bool
