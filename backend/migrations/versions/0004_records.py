from alembic import op
import sqlalchemy as sa

revision = "0004_records"
down_revision = "0003_assignments"


def upgrade():
    op.create_table(
        "medical_entries",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("patient_id", sa.Uuid(), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("author_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_medical_entries_author_id", "medical_entries", ["author_id"])
    op.create_index("ix_medical_entries_patient_id", "medical_entries", ["patient_id"])


def downgrade():
    op.drop_table("medical_entries")
