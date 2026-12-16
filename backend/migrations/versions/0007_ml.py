from alembic import op

revision = "0007_ml"
down_revision = "0006_detection"


def upgrade():
    op.execute("""
        CREATE TABLE ml_datasets (
            id uuid PRIMARY KEY, name text NOT NULL, size integer NOT NULL, actor uuid NOT NULL REFERENCES users(id),
            imported_at timestamptz NOT NULL DEFAULT now(), samples jsonb NOT NULL
        );
        CREATE TABLE ml_models (
            version integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            dataset_id uuid NOT NULL REFERENCES ml_datasets(id), created_at timestamptz NOT NULL DEFAULT now(),
            train double precision NOT NULL, test double precision NOT NULL,
            status text NOT NULL CHECK (status IN ('Entraîné', 'Actif', 'Archivé', 'Rejeté'))
        );
        CREATE UNIQUE INDEX uq_ml_active ON ml_models (status) WHERE status = 'Actif';
    """)


def downgrade():
    op.execute("DROP TABLE ml_models; DROP TABLE ml_datasets")
