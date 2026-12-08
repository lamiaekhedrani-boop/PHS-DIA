from alembic import context

from app.core.database import Base, engine
from app.modules.users import models  # Charge les tables du module pour la comparaison Alembic.

with engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
