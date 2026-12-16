from sqlalchemy import CheckConstraint, Column, DateTime, Double, ForeignKey, Identity, Index, Integer, Table, Text, Uuid, func, text
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base

datasets = Table(
    "ml_datasets", Base.metadata,
    Column("id", Uuid, primary_key=True),
    Column("name", Text, nullable=False),
    Column("size", Integer, nullable=False),
    Column("actor", Uuid, ForeignKey("users.id"), nullable=False),
    Column("imported_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("samples", JSONB, nullable=False),
)

models = Table(
    "ml_models", Base.metadata,
    Column("version", Integer, Identity(always=True), primary_key=True),
    Column("dataset_id", Uuid, ForeignKey("ml_datasets.id"), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("train", Double, nullable=False),
    Column("test", Double, nullable=False),
    Column("status", Text, nullable=False),
    Column("evaluation", JSONB),
    CheckConstraint("status IN ('Entraîné', 'Actif', 'Archivé', 'Rejeté')"),
    Index("uq_ml_active", "status", unique=True, postgresql_where=text("status = 'Actif'")),
)
