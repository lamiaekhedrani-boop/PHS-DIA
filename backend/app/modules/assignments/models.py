from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Assignment(Base):
    __tablename__ = "assignments"
    __table_args__ = (
        CheckConstraint("(doctor_id IS NULL) <> (service_id IS NULL)", name="ck_assignment_target"),
        Index("uq_active_doctor_assignment", "patient_id", "doctor_id", unique=True,
              postgresql_where=text("ended_at IS NULL AND doctor_id IS NOT NULL")),
        Index("uq_active_service_assignment", "patient_id", "service_id", unique=True,
              postgresql_where=text("ended_at IS NULL AND service_id IS NOT NULL")),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(ForeignKey("patients.id"), index=True)
    doctor_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    service_id: Mapped[str | None] = mapped_column(String(40))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
