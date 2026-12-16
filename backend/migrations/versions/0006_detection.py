from alembic import op

revision = "0006_detection"
down_revision = "0005_audit_chain"


def upgrade():
    op.execute("""
        CREATE TABLE auth_events (
            id text PRIMARY KEY, occurred_at timestamptz NOT NULL, subject text,
            kind text NOT NULL, ip text, error text, model_score double precision
        );
        CREATE INDEX ix_auth_events_subject_time ON auth_events (subject, occurred_at);
        CREATE INDEX ix_auth_events_time ON auth_events (occurred_at);
        CREATE TABLE alerts (
            id uuid PRIMARY KEY, event_id text NOT NULL REFERENCES auth_events (id),
            rule text NOT NULL, severity text NOT NULL, handled_at timestamptz,
            UNIQUE (event_id, rule)
        );
    """)


def downgrade():
    op.execute("DROP TABLE alerts; DROP TABLE auth_events")
