from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rbac import Role
from app.core.security import Identity, authenticate
from app.modules.users import service


def current_user(request: Request, identity: Identity = Depends(authenticate), db: Session = Depends(get_db)):
    account = service.resolve_identity(db, identity)
    if account is None:
        service.record_denial(db, identity.subject, request)
        raise HTTPException(401, "Session invalide ou compte indisponible.", {"WWW-Authenticate": "Bearer"})
    return account


def system_admin(request: Request, account=Depends(current_user), db: Session = Depends(get_db)):
    if account.role != Role.ADMIN_SYS:
        service.record_denial(db, account.id, request)
        raise HTTPException(403, "Accès réservé à l’administration système.")
    return account
