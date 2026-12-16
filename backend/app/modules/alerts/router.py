from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response

from app.core.database import get_db
from app.core.read_filters import Limit, Offset, validate_period
from . import repository
from app.modules.auth.dependencies import system_admin
from app.modules.users import service as users

router = APIRouter(prefix="/alerts", tags=["Alertes"], dependencies=[Depends(system_admin)])


@router.get("")
def alerts(severity: Literal["Haute", "Moyenne", "Faible"] | None = None,
           rule: Annotated[str | None, Query(max_length=120)] = None,
           origin: Literal["rule", "ml"] | None = None,
           status: Literal["pending", "handled"] | None = None,
           since: datetime | None = None, until: datetime | None = None,
           limit: Limit = 100, offset: Offset = 0, paged: bool = False, db=Depends(get_db)):
    validate_period(since, until)
    return repository.list_alerts(db, limit=limit, offset=offset, paged=paged, severity=severity,
                                  rule=rule, origin=origin, status=status, since=since, until=until)


@router.get("/{alert_id}")
def detail(alert_id: UUID, db=Depends(get_db)):
    result = repository.detail(db, alert_id)
    if result is None:
        raise HTTPException(404, "Alerte introuvable.")
    return dict(result)


@router.put("/{alert_id}/acknowledge", status_code=204)
def acknowledge(alert_id: UUID, request: Request, actor=Depends(system_admin), db=Depends(get_db)):
    result = repository.mark_handled(db, alert_id, actor.id)
    if result:
        users.record_success(db, actor.id, request, "alerte_acquittee", alert_id)
        db.commit()
    else:
        detail(alert_id, db)
    return Response(status_code=204)
