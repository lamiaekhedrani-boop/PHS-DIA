from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import system_admin

from . import repository, service
from .schemas import Account, AccountStatus, CreatedAccount, UserInput

router = APIRouter(prefix="/users", tags=["Comptes"])


def write_db(db: Session = Depends(get_db)):
    repository.lock_writes(db)
    yield db


@router.get("", response_model=list[Account])
def list_accounts(actor: Account = Depends(system_admin), db: Session = Depends(get_db)):
    return service.list_accounts(db)


@router.post("", status_code=201, response_model=CreatedAccount)
def create(data: UserInput, request: Request, response: Response,
           actor: Account = Depends(system_admin), db: Session = Depends(write_db)):
    response.headers["Cache-Control"] = "no-store"
    return service.create(db, data, actor, request)


@router.put("/{user_id}", response_model=Account)
def edit(user_id: UUID, data: UserInput, request: Request,
         actor: Account = Depends(system_admin), db: Session = Depends(write_db)):
    return service.update(db, user_id, actor, request, data=data)


@router.put("/{user_id}/status", response_model=Account)
def set_status(user_id: UUID, status: AccountStatus, request: Request,
               actor: Account = Depends(system_admin), db: Session = Depends(write_db)):
    return service.update(db, user_id, actor, request, active=status.active)
