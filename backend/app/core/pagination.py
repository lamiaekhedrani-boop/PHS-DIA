from sqlalchemy import text


def page(db, query, order, values, limit, offset, paged):
    # Query and order come exclusively from static repository SQL.
    params = {**values, "limit": limit, "offset": offset}
    listing = f"SELECT * FROM filtered ORDER BY {order} LIMIT :limit OFFSET :offset"
    if not paged:
        rows = db.execute(text(f"WITH filtered AS ({query}) {listing}"), params).mappings()
        return [dict(row) for row in rows]
    return dict(db.execute(text(f"""
        WITH filtered AS ({query})
        SELECT (SELECT count(*) FROM filtered) AS total,
               coalesce((SELECT jsonb_agg(to_jsonb(p) ORDER BY {order})
                         FROM ({listing}) p), '[]'::jsonb) AS items
    """), params).mappings().one())
