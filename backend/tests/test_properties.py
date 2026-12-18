"""Reproducible telemetry invariants and isolated failure injection."""

import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis import strategies as st
from sqlalchemy import select

from app.core.config import Settings
from app.core.database import Database
from app.core.schema import workspaces
from app.main import create_app
from app.schemas.telemetry import Telemetry
from app.services.mqtt import TOPIC
from app.services.telemetry import Ingestion


@settings(max_examples=40, derandomize=True, deadline=None)
@given(
    value=st.floats(min_value=-1e6, max_value=1e6, allow_nan=False, allow_infinity=False),
    sequence=st.integers(min_value=0, max_value=2**63 - 1),
)
def test_serialization_deduplication_and_topic_isolation(value, sequence):
    now = datetime(2026, 12, 18, tzinfo=UTC)
    event = Telemetry(
        version=1,
        asset_id="hydraulic-001",
        run_id="property",
        sensor_id="pressure",
        unit="bar",
        event_time=now,
        sequence=sequence,
        sample_hz=1.0,
        provenance="synthetic",
        quality="observed",
        value=value,
    )
    assert Telemetry.model_validate_json(event.model_dump_json()) == event
    ingestion = Ingestion()
    topic = f"{TOPIC}/{event.asset_id}/telemetry"
    ingestion.accept(topic, event.model_dump_json(), now=now)
    ingestion.accept(topic, event.model_dump_json(), now=now)
    assert ingestion.counters["accepted"] == 1
    assert ingestion.counters["duplicate"] == 1
    ingestion.accept(f"{TOPIC}/hydraulic-002/telemetry", event.model_dump_json(), now=now)
    assert ingestion.counters["rejected"] == 1
    future = event.model_copy(update={"event_time": now + timedelta(seconds=11), "sequence": 0})
    ingestion.accept(topic, future.model_dump_json(), now=now)
    assert ingestion.counters["rejected"] == 2


def test_database_unavailable_is_not_ready(tmp_path):
    # Closed loopback port; never interrupts the user's live database.
    url = "postgresql+psycopg://unavailable:synthetic@127.0.0.1:1/unavailable"
    app = create_app(
        Settings(
            environment="test", data_root=tmp_path, database_url=url, embedded_job_worker=False
        )
    )
    with TestClient(app) as client:
        response = client.get("/ready")
        assert response.status_code == 503
        assert "synthetic" not in response.text


def test_transaction_interruption_rolls_back():
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires isolated migrated PostgreSQL")
    database = Database(url)
    identifier = uuid4()
    try:
        with pytest.raises(RuntimeError, match="injected"):
            with database.engine.begin() as conn:
                conn.execute(workspaces.insert().values(id=identifier, name="Rollback fixture"))
                raise RuntimeError("injected transaction interruption")
        with database.engine.connect() as conn:
            assert conn.scalar(select(workspaces.c.id).where(workspaces.c.id == identifier)) is None
    finally:
        database.close()
