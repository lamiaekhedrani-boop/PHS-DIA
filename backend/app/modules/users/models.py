from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, FetchedValue, Boolean, DateTime, Index, String, Text, UniqueConstraint, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    keycloak_id: Mapped[UUID] = mapped_column(Uuid, unique=True)
    username: Mapped[str] = mapped_column(String(120), unique=True)
    email: Mapped[str] = mapped_column(String(120), unique=True)
    first_name: Mapped[str] = mapped_column(String(120))
    last_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(16))
    active: Mapped[bool] = mapped_column(Boolean)
    synchronized: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class UserAudit(Base):
    __tablename__ = "user_audit"
    __table_args__ = (UniqueConstraint("chain_position", name="uq_user_audit_chain_position"),
                      Index("ix_user_audit_time", "occurred_at", "chain_position"))

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    actor_id: Mapped[UUID] = mapped_column(Uuid)
    resource_id: Mapped[UUID | None] = mapped_column(Uuid)
    action: Mapped[str] = mapped_column(String(40))
    result: Mapped[str] = mapped_column(String(16))
    ip: Mapped[str | None] = mapped_column(String(45))
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    chain_position: Mapped[int] = mapped_column(BigInteger, server_default=FetchedValue())
    previous_digest: Mapped[str] = mapped_column(Text, server_default=FetchedValue())
    digest: Mapped[str] = mapped_column(Text, server_default=FetchedValue())
