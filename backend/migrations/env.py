from alembic import context

from app.core.config import Settings
from app.core.database import Database
from app.core.schema import metadata

settings = Settings()
if settings.database_url is None:
    raise RuntimeError("SEALGUARD_DATABASE_URL is required for migrations")
database = Database(settings.database_url.get_secret_value())
try:
    if context.is_offline_mode():
        context.configure(dialect_name="postgresql", target_metadata=metadata, literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
    else:
        with database.engine.connect() as connection:
            context.configure(connection=connection, target_metadata=metadata)
            with context.begin_transaction():
                context.run_migrations()
finally:
    database.close()
