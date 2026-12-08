from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = "0008_ml_evaluation"
down_revision = "0007_ml"


def upgrade():
    op.add_column("ml_models", sa.Column("evaluation", JSONB, nullable=True))


def downgrade():
    op.drop_column("ml_models", "evaluation")
