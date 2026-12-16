from alembic import op

revision = "0005_audit_chain"
down_revision = "0004_records"


def upgrade():
    op.execute("""
        ALTER TABLE user_audit ADD COLUMN chain_position bigint,
            ADD COLUMN previous_digest text, ADD COLUMN digest text;
        CREATE FUNCTION audit_digest(item user_audit, prior text) RETURNS text
        LANGUAGE sql STABLE SET TimeZone = 'UTC' AS $$
            SELECT encode(sha256(convert_to(jsonb_build_array(
                prior, item.chain_position, item.id, item.actor_id, item.resource_id,
                item.action, item.result, item.ip, item.occurred_at
            )::text, 'UTF8')), 'hex')
        $$;
        DO $$
        DECLARE item user_audit; prior text := repeat('0', 64); position bigint := 0;
        BEGIN
            FOR item IN SELECT * FROM user_audit ORDER BY occurred_at, id LOOP
                position := position + 1;
                item.chain_position := position;
                UPDATE user_audit SET chain_position = position, previous_digest = prior,
                    digest = audit_digest(item, prior) WHERE id = item.id
                    RETURNING digest INTO prior;
            END LOOP;
        END $$;
        ALTER TABLE user_audit ALTER COLUMN chain_position SET NOT NULL,
            ALTER COLUMN previous_digest SET NOT NULL, ALTER COLUMN digest SET NOT NULL,
            ADD CONSTRAINT uq_user_audit_chain_position UNIQUE (chain_position);
        CREATE FUNCTION append_audit_chain() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            PERFORM pg_advisory_xact_lock(7311407);
            SELECT chain_position + 1, digest INTO NEW.chain_position, NEW.previous_digest
                FROM user_audit ORDER BY chain_position DESC LIMIT 1;
            NEW.chain_position := coalesce(NEW.chain_position, 1);
            NEW.previous_digest := coalesce(NEW.previous_digest, repeat('0', 64));
            NEW.digest := audit_digest(NEW, NEW.previous_digest);
            RETURN NEW;
        END $$;
        CREATE FUNCTION protect_audit_chain() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'Le journal d’audit est en ajout seul.';
        END $$;
        CREATE TRIGGER user_audit_append BEFORE INSERT ON user_audit
            FOR EACH ROW EXECUTE FUNCTION append_audit_chain();
        CREATE TRIGGER user_audit_protect BEFORE UPDATE OR DELETE OR TRUNCATE ON user_audit
            FOR EACH STATEMENT EXECUTE FUNCTION protect_audit_chain();
    """)


def downgrade():
    op.execute("""
        DROP TRIGGER user_audit_protect ON user_audit;
        DROP TRIGGER user_audit_append ON user_audit;
        DROP FUNCTION protect_audit_chain();
        DROP FUNCTION append_audit_chain();
        DROP FUNCTION audit_digest(user_audit, text);
        ALTER TABLE user_audit DROP COLUMN chain_position,
            DROP COLUMN previous_digest, DROP COLUMN digest;
    """)
