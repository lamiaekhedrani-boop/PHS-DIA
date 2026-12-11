from sqlalchemy import text

from app.core.pagination import page


def integrity(db):
    return db.execute(text("""
        WITH chain AS (
            SELECT chain_position, previous_digest, digest,
                lag(digest, 1, repeat('0', 64)) OVER (ORDER BY chain_position) AS expected_previous,
                row_number() OVER (ORDER BY chain_position) AS expected_position,
                audit_digest(user_audit, previous_digest) AS expected_digest
            FROM user_audit
        )
        SELECT count(*) AS entries, coalesce(bool_and(
            chain_position = expected_position AND previous_digest = expected_previous AND digest = expected_digest
        ), true) AS valid FROM chain
    """)).mappings().one()


def business_events(db, *, actor, user, action, target, result, ip, since, until, limit, offset, paged):
    return page(db, """
        SELECT a.id, a.occurred_at AS date, a.actor_id AS actor, a.action, a.resource_id AS target,
               a.result, a.ip, 'application' AS source, a.chain_position
        FROM user_audit a LEFT JOIN users u ON u.id = a.actor_id
        WHERE (CAST(:actor AS uuid) IS NULL OR a.actor_id = :actor)
          AND (CAST(:user AS text) IS NULL OR position(lower(:user) in lower(
               concat_ws(' ', u.username, u.first_name, u.last_name, a.actor_id::text))) > 0)
          AND (CAST(:target AS uuid) IS NULL OR a.resource_id = :target)
          AND (CAST(:action AS text) IS NULL OR a.action = :action)
          AND (CAST(:result AS text) IS NULL OR a.result = :result)
          AND (CAST(:ip AS text) IS NULL OR a.ip = :ip)
          AND (CAST(:since AS timestamptz) IS NULL OR a.occurred_at >= :since)
          AND (CAST(:until AS timestamptz) IS NULL OR a.occurred_at < :until)
    """, "date DESC, chain_position DESC", dict(actor=actor, user=user, target=target, action=action,
              result=result, ip=ip, since=since, until=until), limit, offset, paged)


def authentication_events(db, *, actor, user, kind, result, ip, since, until, limit, offset, paged):
    return page(db, """
        SELECT e.id, e.occurred_at AS date, e.kind, coalesce(u.id::text, e.subject, '') AS actor,
            CASE e.kind WHEN 'LOGIN' THEN 'Connexion réussie'
                WHEN 'LOGIN_ERROR' THEN 'Échec de connexion' WHEN 'LOGOUT' THEN 'Déconnexion'
                ELSE e.kind END AS action,
            'Keycloak' AS target, e.ip, e.error, e.model_score
        FROM auth_events e LEFT JOIN users u ON u.keycloak_id::text = e.subject
        WHERE (CAST(:actor AS uuid) IS NULL OR u.id = :actor OR e.subject = CAST(:actor AS text))
          AND (CAST(:user AS text) IS NULL OR position(lower(:user) in lower(
               concat_ws(' ', u.username, u.first_name, u.last_name, u.id::text, e.subject))) > 0)
          AND (CAST(:kind AS text) IS NULL OR e.kind = :kind)
          AND (CAST(:result AS text) IS NULL OR (:result = 'Autorisé' AND e.kind = 'LOGIN')
                                           OR (:result = 'Refusé' AND e.kind = 'LOGIN_ERROR'))
          AND (CAST(:ip AS text) IS NULL OR e.ip = :ip)
          AND (CAST(:since AS timestamptz) IS NULL OR e.occurred_at >= :since)
          AND (CAST(:until AS timestamptz) IS NULL OR e.occurred_at < :until)
    """, "date DESC, id DESC", dict(actor=actor, user=user, kind=kind, result=result, ip=ip,
              since=since, until=until), limit, offset, paged)


def summary(db, since, until):
    return dict(db.execute(text("""
        WITH events AS MATERIALIZED (
            SELECT * FROM auth_events WHERE occurred_at >= :since AND occurred_at < :until
        ), alert_rows AS MATERIALIZED (
            SELECT a.id, a.rule, a.severity, a.handled_at, e.occurred_at AS date
            FROM events e JOIN alerts a ON a.event_id=e.id
        )
        SELECT (SELECT count(*) FROM events) AS events,
            (SELECT count(*) FROM events WHERE kind='LOGIN') AS success,
            (SELECT count(*) FROM events WHERE kind='LOGIN_ERROR') AS failures,
            (SELECT count(*) FROM events WHERE model_score IS NOT NULL) AS scored,
            (SELECT count(DISTINCT subject) FROM events WHERE kind='LOGIN') AS "activeUsers",
            (SELECT count(*) FROM users WHERE active) AS "activeAccounts",
            (SELECT count(*) FROM alert_rows WHERE handled_at IS NULL) AS pending,
            (SELECT count(*) FROM alert_rows WHERE handled_at IS NOT NULL) AS handled,
            coalesce((SELECT jsonb_object_agg(severity, n) FROM
                (SELECT severity,count(*) AS n FROM alert_rows GROUP BY severity) s), '{}') AS severity,
            coalesce((SELECT jsonb_agg(to_jsonb(d) ORDER BY day) FROM (
                SELECT (occurred_at AT TIME ZONE 'UTC')::date AS day,
                    count(*) FILTER (WHERE kind='LOGIN') AS success,
                    count(*) FILTER (WHERE kind='LOGIN_ERROR') AS failures
                FROM events GROUP BY 1) d), '[]') AS days,
            coalesce((SELECT jsonb_agg(to_jsonb(r) ORDER BY date DESC,id DESC) FROM (
                SELECT id, occurred_at AS date, kind, subject AS actor
                FROM events ORDER BY date DESC,id DESC LIMIT 5
            ) r), '[]') AS "recentEvents",
            coalesce((SELECT jsonb_agg(to_jsonb(r) ORDER BY date DESC,id DESC) FROM
                (SELECT * FROM alert_rows ORDER BY date DESC,id DESC LIMIT 5) r), '[]') AS recent
    """), dict(since=since, until=until)).mappings().one())
