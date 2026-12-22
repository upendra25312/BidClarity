from alembic import context
from sqlalchemy import create_engine

from bidclarity.core.settings import Settings
from bidclarity.persistence.database import metadata

engine = create_engine(Settings().db_url())
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()
