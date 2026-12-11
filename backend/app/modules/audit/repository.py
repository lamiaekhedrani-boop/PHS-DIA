from sqlalchemy import text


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


def business_events(db, *, actor, action, target, since, until, limit, offset):
    return db.execute(text("""
        SELECT id, occurred_at AS date, actor_id AS actor, action, resource_id AS target, result, ip
        FROM user_audit
        WHERE (CAST(:actor AS uuid) IS NULL OR actor_id = :actor)
          AND (CAST(:target AS uuid) IS NULL OR resource_id = :target)
          AND (CAST(:action AS text) IS NULL OR action = :action)
          AND (CAST(:since AS timestamptz) IS NULL OR occurred_at >= :since)
          AND (CAST(:until AS timestamptz) IS NULL OR occurred_at < :until)
        ORDER BY chain_position DESC LIMIT :limit OFFSET :offset
    """), dict(actor=actor, action=action, target=target, since=since, until=until, limit=limit, offset=offset)).mappings().all()


def authentication_events(db, *, actor, kind, since, until, limit, offset):
    return db.execute(text("""
        SELECT e.id, e.occurred_at AS date, e.kind, coalesce(u.id::text, e.subject, '') AS actor,
            CASE e.kind WHEN 'LOGIN' THEN 'Connexion réussie'
                WHEN 'LOGIN_ERROR' THEN 'Échec de connexion' WHEN 'LOGOUT' THEN 'Déconnexion'
                ELSE e.kind END AS action,
            'Keycloak' AS target, e.ip, e.error, e.model_score
        FROM auth_events e LEFT JOIN users u ON u.keycloak_id::text = e.subject
        WHERE (CAST(:actor AS uuid) IS NULL OR u.id = :actor)
          AND (CAST(:kind AS text) IS NULL OR e.kind = :kind)
          AND (CAST(:since AS timestamptz) IS NULL OR e.occurred_at >= :since)
          AND (CAST(:until AS timestamptz) IS NULL OR e.occurred_at < :until)
        ORDER BY e.occurred_at DESC, e.id LIMIT :limit OFFSET :offset
    """), dict(actor=actor, kind=kind, since=since, until=until, limit=limit, offset=offset)).mappings().all()
