import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_real_uncached_explanation_and_diagnostic_concurrency():
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    root = Path(__file__).resolve().parents[2] / "data"
    if not url or not (root / "models/registry.json").is_file():
        pytest.skip("Requires local frozen artifacts and migrated PostgreSQL")
    settings = Settings(
        environment="test", database_url=url, data_root=root, embedded_job_worker=False
    )
    with TestClient(create_app(settings)) as client:
        credentials = {
            "email": uuid4().hex + "@example.test",
            "password": "real-concurrency fixture passphrase",
        }
        client.post("/api/v1/auth/register", json=credentials)
        client.post("/api/v1/auth/login", json=credentials)
        workspace = client.post(
            "/api/v1/workspaces", json={"name": "Real attribution concurrency fixture"}
        ).json()["id"]
        base = f"/api/v1/workspaces/{workspace}"
        prediction = client.post(
            base + "/predict/ai4i",
            json={
                "product_type": "L",
                "air_temperature_k": 298.0,
                "process_temperature_k": 308.0,
                "rotational_speed_rpm": 1500,
                "torque_nm": 40.0,
                "tool_wear_min": 10,
            },
        ).json()["history_id"]
        with ThreadPoolExecutor(max_workers=4) as pool:
            responses = list(
                pool.map(lambda _: client.post(base + f"/explanations/{prediction}"), range(4))
            )
        assert all(response.status_code == 200 for response in responses)
        assert all(response.json() == responses[0].json() for response in responses)
        assert len(client.get(base + "/explanations").json()["items"]) == 1
        assert (
            client.post(base + f"/explanations/{prediction}?target_class=0").json()["status"]
            == "unsupported"
        )
        asset = client.post(
            base + "/assets",
            json={"name": "Concurrent fixture asset", "external_id": "hydraulic-001"},
        ).json()["id"]
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(
                pool.map(lambda _: client.post(base + f"/assets/{asset}/diagnostics"), range(4))
            )
        assert all(response.status_code == 200 for response in results)
        assert (
            len({response.json()["id"] for response in results}) == 4
        )  # deliberate append-only snapshots
