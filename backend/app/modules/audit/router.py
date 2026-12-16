from datetime import datetime, timedelta
from ipaddress import IPv4Address, IPv6Address
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.database import get_db
from app.core.read_filters import Limit, Offset, validate_period
from app.modules.auth.dependencies import system_admin
from . import collector, repository

router = APIRouter(prefix="/audit", tags=["Audit"], dependencies=[Depends(system_admin)])


@router.get("/integrity")
def integrity(db=Depends(get_db)):
    return dict(repository.integrity(db))


Search = Annotated[str | None, Query(min_length=1, max_length=120)]
Outcome = Literal["Autorisé", "Refusé"]
Address = IPv4Address | IPv6Address


@router.get("/business")
def business(actor: UUID | None = None, user: Search = None, action: Search = None,
             target: UUID | None = None, result: Outcome | None = None, ip: Address | None = None,
             since: datetime | None = None, until: datetime | None = None,
             limit: Limit = 100, offset: Offset = 0, paged: bool = False, db=Depends(get_db)):
    validate_period(since, until)
    return repository.business_events(db, actor=actor, user=user, action=action, target=target,
        result={"Autorisé": "succes", "Refusé": "refuse"}.get(result), ip=str(ip) if ip else None,
        since=since, until=until, limit=limit, offset=offset, paged=paged)


@router.get("/authentication")
def authentication(actor: UUID | None = None, user: Search = None, kind: Search = None,
                   result: Outcome | None = None, ip: Address | None = None,
                   since: datetime | None = None, until: datetime | None = None,
                   limit: Limit = 100, offset: Offset = 0, paged: bool = False, db=Depends(get_db)):
    validate_period(since, until)
    return repository.authentication_events(db, actor=actor, user=user, kind=kind, result=result,
        ip=str(ip) if ip else None, since=since, until=until, limit=limit, offset=offset, paged=paged)


@router.get("/summary")
def summary(since: datetime, until: datetime, db=Depends(get_db)):
    validate_period(since, until)
    if until - since > timedelta(days=93):
        raise HTTPException(422, "Choisissez une période de 93 jours au maximum.")
    return repository.summary(db, since, until)


@router.get("/collection-status")
def collection_status():
    return collector.status()
