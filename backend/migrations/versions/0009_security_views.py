from alembic import op
import sqlalchemy as sa

revision = "0009_security_views"
down_revision = "0008_ml_evaluation"


def upgrade():
    op.add_column("auth_events", sa.Column("model_version", sa.Integer(), nullable=True))
    op.add_column("auth_events", sa.Column("model_threshold", sa.Double(), nullable=True))
    op.add_column("alerts", sa.Column("handled_by", sa.Uuid(), nullable=True))
    op.create_foreign_key("fk_alerts_handled_by", "alerts", "users", ["handled_by"], ["id"])
    op.create_index("ix_auth_events_kind_time", "auth_events", ["kind", "occurred_at", "id"])
    op.create_index("ix_user_audit_time", "user_audit", ["occurred_at", "chain_position"])


def downgrade():
    op.drop_index("ix_user_audit_time", table_name="user_audit")
    op.drop_index("ix_auth_events_kind_time", table_name="auth_events")
    op.drop_constraint("fk_alerts_handled_by", "alerts", type_="foreignkey")
    op.drop_column("alerts", "handled_by")
    op.drop_column("auth_events", "model_threshold")
    op.drop_column("auth_events", "model_version")
