import os
from uuid import UUID

from alembic import op
import sqlalchemy as sa

revision = "0001_users"
down_revision = None


def upgrade():
    users = op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("keycloak_id", sa.Uuid(), nullable=False, unique=True),
        sa.Column("username", sa.String(120), nullable=False, unique=True),
        sa.Column("email", sa.String(120), nullable=False, unique=True),
        sa.Column("first_name", sa.String(120), nullable=False),
        sa.Column("last_name", sa.String(120), nullable=False),
        sa.Column("role", sa.String(16), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("synchronized", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_table(
        "user_audit",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("actor_id", sa.Uuid(), nullable=False),
        sa.Column("resource_id", sa.Uuid()),
        sa.Column("action", sa.String(40), nullable=False),
        sa.Column("result", sa.String(16), nullable=False),
        sa.Column("ip", sa.String(45)),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.bulk_insert(users, [{
        "id": UUID("a242c23c-bb50-4d51-8f92-dc4dc2e28c23"),
        "keycloak_id": UUID("66017c2b-29f2-4550-8657-19c403f14c3b"),
        "username": os.environ["PHS_ADMIN_USERNAME"],
        "email": os.environ["PHS_ADMIN_EMAIL"],
        "first_name": "Administration",
        "last_name": "Système",
        "role": "ADMIN_SYS",
        "active": True,
        "synchronized": True,
    }])


def downgrade():
    op.drop_table("user_audit")
    op.drop_table("users")
