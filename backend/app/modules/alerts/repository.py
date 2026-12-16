from sqlalchemy import text

from app.core.pagination import page

LIST_FIELDS = """
    a.id, a.event_id AS "eventId", a.rule, a.severity, a.handled_at AS "handledAt",
    coalesce(u.id::text, e.subject) AS actor, e.occurred_at AS date, e.kind, e.model_score AS score,
    CASE WHEN a.rule LIKE 'Isolation Forest · version %' THEN 'ml' ELSE 'rule' END AS origin
"""
SOURCE = """
    FROM alerts a JOIN auth_events e ON e.id = a.event_id
    LEFT JOIN users u ON u.keycloak_id::text = e.subject
"""


def list_alerts(db, *, limit, offset, paged, **filters):
    return page(db, f"""
        SELECT {LIST_FIELDS} {SOURCE}
        WHERE (CAST(:severity AS text) IS NULL OR a.severity = :severity)
          AND (CAST(:rule AS text) IS NULL OR a.rule = :rule)
          AND (CAST(:origin AS text) IS NULL OR (:origin = 'ml') = (a.rule LIKE 'Isolation Forest · version %'))
          AND (CAST(:status AS text) IS NULL OR (:status = 'handled') = (a.handled_at IS NOT NULL))
          AND (CAST(:since AS timestamptz) IS NULL OR e.occurred_at >= :since)
          AND (CAST(:until AS timestamptz) IS NULL OR e.occurred_at < :until)
    """, "date DESC, id DESC", filters, limit, offset, paged)


def detail(db, alert_id):
    return db.execute(text(f"""
        SELECT {LIST_FIELDS}, e.ip, e.error, e.model_version AS "modelVersion",
            e.model_threshold AS threshold, a.handled_by AS "handledBy",
            (SELECT jsonb_agg(jsonb_build_object(
                'rule', linked.rule,
                'origin', CASE WHEN linked.rule LIKE 'Isolation Forest · version %' THEN 'ml' ELSE 'rule' END
            ) ORDER BY linked.rule) FROM alerts linked WHERE linked.event_id = a.event_id) AS detectors
        {SOURCE} WHERE a.id = :id
    """), {"id": alert_id}).mappings().one_or_none()


def mark_handled(db, alert_id, actor_id):
    return db.execute(text("""
        UPDATE alerts SET handled_at = now(), handled_by = :actor
        WHERE id = :id AND handled_at IS NULL RETURNING id
    """), {"id": alert_id, "actor": actor_id}).scalar()
