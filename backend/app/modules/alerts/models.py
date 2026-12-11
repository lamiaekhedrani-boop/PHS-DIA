from sqlalchemy import Column, DateTime, ForeignKey, Table, Text, UniqueConstraint, Uuid

from app.core.database import Base

alerts = Table(
    "alerts", Base.metadata,
    Column("id", Uuid, primary_key=True),
    Column("event_id", Text, ForeignKey("auth_events.id"), nullable=False),
    Column("rule", Text, nullable=False),
    Column("severity", Text, nullable=False),
    Column("handled_at", DateTime(timezone=True)),
    Column("handled_by", Uuid, ForeignKey("users.id", name="fk_alerts_handled_by")),
    UniqueConstraint("event_id", "rule"),
)
