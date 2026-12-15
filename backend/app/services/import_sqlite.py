"""Replay Phase 5 telemetry into one explicitly authorized workspace."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import UUID

from app.core.config import Settings
from app.core.database import Database
from app.schemas.telemetry import ReceivedTelemetry
from app.services.postgres_telemetry import PostgresTelemetry


def import_telemetry(path: Path, repository: PostgresTelemetry) -> tuple[int, int]:
    source = f"{path.resolve(strict=True).as_uri()}?mode=ro"
    seen = inserted = 0
    with closing(sqlite3.connect(source, uri=True)) as connection:
        cursor = connection.execute("SELECT payload FROM telemetry ORDER BY id")
        while rows := cursor.fetchmany(500):
            records = [ReceivedTelemetry.model_validate_json(payload) for (payload,) in rows]
            inserted += repository.write(records)
            seen += len(records)
    return seen, inserted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("workspace", type=UUID)
    options = parser.parse_args()
    url = Settings().database_url
    if url is None:
        parser.error("Set SEALGUARD_DATABASE_URL")
    db = Database(url.get_secret_value())
    try:
        read, inserted = import_telemetry(options.source, PostgresTelemetry(db, options.workspace))
        print(f"read={read} inserted={inserted} duplicates={read - inserted}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
