from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from .models import User, UserAudit


def lock_writes(db: Session):
    # Sérialise les changements qui concernent les deux référentiels.
    db.execute(text("SELECT pg_advisory_xact_lock(7311406)"))


def by_subject(db: Session, subject: UUID) -> User | None:
    return db.scalar(select(User).where(User.keycloak_id == subject))


def list_users(db: Session):
    return db.scalars(select(User).order_by(User.username)).all()


def audit(db: Session, actor: UUID, action: str, result: str, ip: str | None, resource: UUID | None = None):
    db.add(UserAudit(actor_id=actor, resource_id=resource, action=action, result=result, ip=ip))
