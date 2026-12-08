from sqlalchemy import Column, DateTime, Double, Index, Table, Text

from app.core.database import Base

auth_events = Table(
    "auth_events", Base.metadata,
    Column("id", Text, primary_key=True),
    Column("occurred_at", DateTime(timezone=True), nullable=False),
    Column("subject", Text),
    Column("kind", Text, nullable=False),
    Column("ip", Text),
    Column("error", Text),
    Column("model_score", Double),
    Index("ix_auth_events_subject_time", "subject", "occurred_at"),
    Index("ix_auth_events_time", "occurred_at"),
)
