from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.database import get_db
from app.modules.auth.dependencies import system_admin
from . import collector, repository

router = APIRouter(prefix="/audit", tags=["Audit"], dependencies=[Depends(system_admin)])


@router.get("/integrity")
def integrity(db=Depends(get_db)):
    return dict(repository.integrity(db))


@router.get("/business")
def business(actor: UUID | None = None, action: str | None = None, target: UUID | None = None,
             since: datetime | None = None, until: datetime | None = None,
             limit: Annotated[int, Query(ge=1, le=1000)] = 100,
             offset: Annotated[int, Query(ge=0)] = 0, db=Depends(get_db)):
    return [dict(row) for row in repository.business_events(
        db, actor=actor, action=action, target=target, since=since, until=until, limit=limit, offset=offset,
    )]


@router.get("/authentication")
def authentication(actor: UUID | None = None, kind: str | None = None, since: datetime | None = None,
                   until: datetime | None = None, limit: Annotated[int, Query(ge=1, le=1000)] = 100,
                   offset: Annotated[int, Query(ge=0)] = 0, db=Depends(get_db)):
    return [dict(row) for row in repository.authentication_events(
        db, actor=actor, kind=kind, since=since, until=until, limit=limit, offset=offset,
    )]


@router.get("/collection-status")
def collection_status():
    return {"available": collector.available()}
