import os
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.database import Database
from app.core.schema import assets, facilities, lines, workspaces


def test_postgres_rejects_cross_workspace_relationships():
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires a migrated PostgreSQL database")
    db = Database(url)
    try:
        with db.engine.connect() as conn:
            tx = conn.begin()
            first, second, facility, line = (uuid4() for _ in range(4))
            conn.execute(
                workspaces.insert(),
                [{"id": first, "name": "first"}, {"id": second, "name": "second"}],
            )
            conn.execute(facilities.insert().values(id=facility, workspace_id=first, name="site"))
            conn.execute(
                lines.insert().values(
                    id=line, workspace_id=first, name="line", facility_id=facility
                )
            )
            with pytest.raises(IntegrityError):
                with conn.begin_nested():
                    conn.execute(
                        assets.insert().values(
                            workspace_id=second, line_id=line, name="test", external_id="test"
                        )
                    )
            tx.rollback()
    finally:
        db.close()
