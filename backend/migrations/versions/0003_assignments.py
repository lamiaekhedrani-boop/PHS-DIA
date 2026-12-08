from alembic import op
import sqlalchemy as sa

revision = "0003_assignments"
down_revision = "0002_patients"


def upgrade():
    op.create_table(
        "assignments",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("patient_id", sa.Uuid(), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("doctor_id", sa.Uuid(), sa.ForeignKey("users.id")),
        sa.Column("service_id", sa.String(40)),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("(doctor_id IS NULL) <> (service_id IS NULL)", name="ck_assignment_target"),
    )
    op.create_index("ix_assignments_patient_id", "assignments", ["patient_id"])
    for target in ("doctor", "service"):
        column = f"{target}_id"
        op.create_index(f"uq_active_{target}_assignment", "assignments", ["patient_id", column],
                        unique=True, postgresql_where=sa.text(f"ended_at IS NULL AND {column} IS NOT NULL"))


def downgrade():
    op.drop_table("assignments")
