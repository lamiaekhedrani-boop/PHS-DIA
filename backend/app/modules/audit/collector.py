from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import engine
from app.modules.detection import service as detection
from app.modules.users.keycloak import Keycloak

def normalize(raw):
    keys = ("time", "type", "userId", "ipAddress", "error", "sessionId", "clientId")
    fingerprint = sha256(json.dumps([raw.get(key) for key in keys], separators=(",", ":")).encode()).hexdigest()
    return dict(id=raw.get("id") or fingerprint, occurred_at=datetime.fromtimestamp(raw["time"] / 1000, timezone.utc),
                kind=raw["type"], subject=raw.get("userId"), ip=raw.get("ipAddress"), error=raw.get("error"))


def collect():
    with Session(engine()) as db:
        if not db.scalar(text("SELECT pg_try_advisory_xact_lock(7311408)")):
            return False
        latest = db.scalar(text("SELECT max(occurred_at) FROM auth_events"))
        cutoff = (latest or datetime.now(timezone.utc) - timedelta(days=30)) - timedelta(days=1)
        with Keycloak() as iam:
            events = []
            first = 0
            while True:
                batch = iam.request("GET", "/events", params={
                    "dateFrom": cutoff.date().isoformat(), "first": first, "max": 100,
                }).json()
                events.extend(batch)
                if len(batch) < 100:
                    break
                first += len(batch)
        for event in sorted(map(normalize, events), key=lambda item: (item["occurred_at"], item["id"])):
            inserted = db.execute(text("""
                INSERT INTO auth_events (id, occurred_at, kind, subject, ip, error)
                VALUES (:id, :occurred_at, :kind, :subject, :ip, :error)
                ON CONFLICT (id) DO NOTHING RETURNING id
            """), event).scalar()
            if inserted:
                detection.evaluate(db, event)
        db.commit()
        return True


# Publication atomique du dernier résultat et de la dernière réussite.
_collection_state: tuple[bool, datetime | None] = (False, None)


def run_collection():
    global _collection_state
    try:
        completed = collect()
    except Exception:
        _collection_state = (False, _collection_state[1])
        raise
    if completed:
        _collection_state = (True, datetime.now(timezone.utc))


def status():
    succeeded, last_success = _collection_state
    available = (
        succeeded and last_success is not None
        and datetime.now(timezone.utc) - last_success < timedelta(minutes=3)
    )
    return {"available": available, "lastSuccessAt": last_success}
