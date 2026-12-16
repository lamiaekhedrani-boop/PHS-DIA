from alembic import context

from app.core.database import Base, engine
from app.modules.users import models  # Charge les tables du module pour la comparaison Alembic.
from app.modules.patients import models as patients_models
from app.modules.assignments import models as assignment_models
from app.modules.records import models as records_models
from app.modules.audit import models as audit_models
from app.modules.alerts import models as alert_models
from app.modules.ml import models as ml_models

with engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
