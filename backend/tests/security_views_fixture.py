"""Recette synthétique Lot 3 réservée à la pile QA sur le port 18881."""
import argparse
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from fastapi import Request
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import engine
from app.modules.alerts.models import alerts
from app.modules.audit.models import auth_events
from app.modules.users import service
from app.modules.users.models import User
from app.modules.users.schemas import UserInput


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--admin-only", action="store_true")
    args = parser.parse_args()
    if settings().issuer != "http://localhost:18881/iam/realms/phs-dia":
        raise SystemExit("Cette fixture est réservée à la pile isolée.")
    prefix = "lot4" if args.admin_only else "lot3"
    name = f"{prefix}-admin-{uuid4().hex[:10]}"
    request = Request({"type": "http", "client": ("192.0.2.101", 0)})
    with Session(engine()) as db:
        actor = db.scalar(select(User).where(User.username == "lot1-admin"))
        created = service.create(db, UserInput(username=name, email=f"{name}@example.org",
            firstName="Recette", lastName="Sécurité", role="ADMIN_SYS"), service.account(actor), request)
        if not args.admin_only:
            for index in range(25):
                event = f"lot3-event-{index:02}"
                date = datetime(2026, 2, 1, tzinfo=timezone.utc) + timedelta(days=index // 2)
                event_insert = insert(auth_events).values(
                    id=event, occurred_at=date, subject=str(actor.keycloak_id) if index == 0 else None,
                    kind="LOGIN" if index % 2 else "LOGIN_ERROR", ip="192.0.2.101",
                    model_score=0.125 if index == 0 else None, model_version=3 if index == 0 else None,
                    model_threshold=0 if index == 0 else None,
                )
                if index == 0:
                    event_insert = event_insert.on_conflict_do_update(
                        index_elements=[auth_events.c.id], set_={"model_score": event_insert.excluded.model_score},
                    )
                else:
                    event_insert = event_insert.on_conflict_do_nothing()
                db.execute(event_insert)
                db.execute(insert(alerts).values(id=UUID(int=3000 + index), event_id=event,
                    severity="Haute" if index == 0 else "Moyenne", rule="Règle de recette Lot 3"
                ).on_conflict_do_nothing())
            db.execute(insert(alerts).values(id=UUID(int=3100), event_id="lot3-event-00",
                severity="Moyenne", rule="Isolation Forest · version 3").on_conflict_do_nothing())
            db.commit()
    print(f"PHS_ADMIN_USERNAME={name}")
    print(f"PHS_ADMIN_PASSWORD={created.temporaryPassword}")


if __name__ == "__main__":
    main()
