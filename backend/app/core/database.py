from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker


class Database:
    def __init__(self, url: str):
        parsed = make_url(url)
        if parsed.drivername != "postgresql+psycopg":
            raise ValueError("Expected the postgresql+psycopg driver")
        self.engine = create_engine(
            parsed,
            pool_size=5,
            max_overflow=5,
            pool_timeout=5,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 3, "options": "-c statement_timeout=5000"},
            hide_parameters=True,
        )
        self.sessions = sessionmaker(self.engine, expire_on_commit=False)

    def ready(self, revision: str | None = None) -> bool:
        try:
            with self.engine.connect() as connection:
                if revision is not None:
                    actual = connection.scalar(text("SELECT version_num FROM alembic_version"))
                    return actual == revision
                return connection.scalar(text("SELECT 1")) == 1
        except SQLAlchemyError:
            return False

    def close(self) -> None:
        self.engine.dispose()
