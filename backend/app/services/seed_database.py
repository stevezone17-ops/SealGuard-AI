from app.api.workspaces import seed_roles
from app.core.config import Settings
from app.core.database import Database

if __name__ == "__main__":
    url = Settings().database_url
    if url is None:
        raise SystemExit("Set SEALGUARD_DATABASE_URL before seeding roles")
    database = Database(url.get_secret_value())
    try:
        with database.engine.begin() as connection:
            seed_roles(connection)
    finally:
        database.close()
