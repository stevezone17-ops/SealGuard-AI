"""Fail-closed authentication and session regression cases."""

import hashlib
import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import update

from app.api.auth import (
    PasswordChange,
    PasswordConfirmation,
    Profile,
    password_hash,
    password_matches,
)
from app.core.config import Settings
from app.core.schema import sessions, users
from app.main import create_app


@pytest.mark.parametrize("encoded", [None, "", "x:y", "00:00", ":", "a" * 10000])
def test_malformed_hash_fails_closed(encoded):
    assert not password_matches("long test password", encoded)


def test_hash_round_trip_and_wrong_password():
    encoded = password_hash("long test password")
    assert password_matches("long test password", encoded)
    assert not password_matches("wrong test password", encoded)


@pytest.mark.parametrize(
    "schema,payload",
    [
        (Profile, {"display_name": "Test"}),
        (PasswordConfirmation, {"current_password": "long test password"}),
        (
            PasswordChange,
            {"current_password": "long test password", "new_password": "new test password"},
        ),
    ],
)
def test_auth_mutations_reject_mass_assignment(schema, payload):
    with pytest.raises(ValidationError):
        schema.model_validate({**payload, "active": True, "role": "owner"})


def test_expired_replayed_and_corrupt_sessions(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires isolated migrated PostgreSQL")
    app = create_app(
        Settings(
            environment="test", data_root=tmp_path, database_url=url, embedded_job_worker=False
        )
    )
    credentials = {"email": uuid4().hex + "@example.test", "password": "long test password"}
    with TestClient(app) as client:
        prefix = "/api/v1/auth"
        assert client.post(prefix + "/register", json=credentials).status_code == 202
        assert client.post(prefix + "/login", json=credentials).status_code == 200
        token = client.cookies.get("sealguard_session")
        digest = hashlib.sha256(token.encode()).hexdigest()
        with app.state.database.engine.begin() as conn:
            conn.execute(
                update(sessions)
                .where(sessions.c.token_digest == digest)
                .values(expires_at=datetime.now(UTC) - timedelta(seconds=1))
            )
        assert client.get(prefix + "/me").status_code == 401
        assert client.post(prefix + "/login", json=credentials).status_code == 200
        replay = client.cookies.get("sealguard_session")
        assert replay != token
        assert client.post(prefix + "/logout").status_code == 200
        client.cookies.set("sealguard_session", replay)
        assert client.get(prefix + "/me").status_code == 401
        with app.state.database.engine.begin() as conn:
            conn.execute(
                update(users)
                .where(users.c.email == credentials["email"])
                .values(password_hash="malformed")
            )
        assert client.post(prefix + "/login", json=credentials).status_code == 401
