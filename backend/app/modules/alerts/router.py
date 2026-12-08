from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy import text

from app.core.database import get_db
from app.modules.auth.dependencies import system_admin
from app.modules.users import service as users

router = APIRouter(prefix="/alerts", tags=["Alertes"], dependencies=[Depends(system_admin)])


@router.get("")
def alerts(severity: Literal["Haute", "Moyenne", "Faible"] | None = None, rule: str | None = None,
           since: datetime | None = None, limit: Annotated[int, Query(ge=1, le=1000)] = 100,
           db=Depends(get_db)):
    rows = db.execute(text("""
        SELECT a.id, a.event_id AS "eventId", a.rule, a.severity, a.handled_at AS "handledAt",
            coalesce(u.id::text, e.subject) AS actor, e.occurred_at AS date, e.kind, e.model_score AS score
        FROM alerts a JOIN auth_events e ON e.id = a.event_id LEFT JOIN users u ON u.keycloak_id::text = e.subject
        WHERE (CAST(:severity AS text) IS NULL OR a.severity = :severity)
          AND (CAST(:rule AS text) IS NULL OR a.rule = :rule)
          AND (CAST(:since AS timestamptz) IS NULL OR e.occurred_at >= :since)
        ORDER BY e.occurred_at DESC, a.id LIMIT :limit
    """), dict(severity=severity, rule=rule, since=since, limit=limit)).mappings().all()
    return [dict(row) for row in rows]


@router.get("/{alert_id}")
def detail(alert_id: UUID, db=Depends(get_db)):
    result = db.execute(text("""
        SELECT a.id, a.event_id AS "eventId", a.rule, a.severity, a.handled_at AS "handledAt",
            coalesce(u.id::text, e.subject) AS actor, e.occurred_at AS date, e.kind, e.ip, e.error, e.model_score AS score
        FROM alerts a JOIN auth_events e ON e.id = a.event_id LEFT JOIN users u ON u.keycloak_id::text = e.subject WHERE a.id = :id
    """), {"id": alert_id}).mappings().one_or_none()
    if result is None:
        raise HTTPException(404, "Alerte introuvable.")
    return dict(result)


@router.put("/{alert_id}/acknowledge", status_code=204)
def acknowledge(alert_id: UUID, request: Request, actor=Depends(system_admin), db=Depends(get_db)):
    result = db.execute(text("""
        UPDATE alerts SET handled_at = now() WHERE id = :id AND handled_at IS NULL RETURNING id
    """), {"id": alert_id}).scalar()
    if result:
        users.record_success(db, actor.id, request, "alerte_acquittee", alert_id)
        db.commit()
    else:
        detail(alert_id, db)
    return Response(status_code=204)
