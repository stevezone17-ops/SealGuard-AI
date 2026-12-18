"""Actual PostgreSQL role, adapter and bounded concurrency tests using labeled fixtures."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from time import perf_counter, process_time
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.core.config import Settings
from app.core.schema import (
    alerts,
    explanations,
    inspections,
    memberships,
    models,
    predictions,
    visual,
)
from app.main import create_app


def test_roles_sources_concurrency_and_bounded_load(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(
        environment="test", data_root=tmp_path, database_url=url, embedded_job_worker=False
    )
    roles = ["owner", "admin", "engineer", "operator", "viewer", "outsider"]
    with ExitStack() as stack:
        clients = {role: stack.enter_context(TestClient(create_app(settings))) for role in roles}
        ids = {}
        for role, client in clients.items():
            credentials = {
                "email": uuid4().hex + "@example.test",
                "password": "acceptance-only long passphrase",
            }
            assert client.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
            ids[role] = UUID(client.get("/api/v1/auth/me").json()["id"])
        owner = clients["owner"]
        workspace = owner.post("/api/v1/workspaces", json={"name": "Acceptance fixture"}).json()[
            "id"
        ]
        base = f"/api/v1/workspaces/{workspace}"
        asset = owner.post(
            base + "/assets",
            json={"name": "Synthetic fixture pump", "external_id": "hydraulic-001"},
        ).json()["id"]
        engine = create_engine(url)
        with engine.begin() as conn:
            for role in roles[1:-1]:
                conn.execute(
                    memberships.insert().values(
                        workspace_id=UUID(workspace), user_id=ids[role], role=role
                    )
                )
            model = conn.scalar(
                models.insert()
                .values(
                    workspace_id=UUID(workspace),
                    artifact_key="ai4i",
                    digest="f" * 64,
                    metadata={"fixture": True},
                )
                .returning(models.c.id)
            )
            inspection = conn.scalar(
                inspections.insert()
                .values(workspace_id=UUID(workspace), asset_id=UUID(asset), kind="fixture")
                .returning(inspections.c.id)
            )
            result = {
                "model_id": "ai4i",
                "version": "fixture-v1",
                "predicted_class": 1,
                "input_values": {"fixture": True},
            }
            prediction = conn.scalar(
                predictions.insert()
                .values(
                    workspace_id=UUID(workspace),
                    model_id=model,
                    inspection_id=inspection,
                    result=result,
                )
                .returning(predictions.c.id)
            )
            explanation = {
                "status": "supported",
                "model_version": "fixture-v1",
                "records": [{"fixture": True}],
            }
            conn.execute(
                explanations.insert().values(
                    workspace_id=UUID(workspace),
                    prediction_id=prediction,
                    method_version="phase8-v1",
                    result=explanation,
                )
            )
            image = conn.scalar(
                visual.insert()
                .values(
                    workspace_id=UUID(workspace),
                    model_id=model,
                    inspection_id=inspection,
                    result={
                        "score": 2.0,
                        "threshold": 1.0,
                        "explanation_metadata": {"method": "fixture-patch-distance"},
                        "version": "fixture-v1",
                    },
                )
                .returning(visual.c.id)
            )
            alert = conn.scalar(
                alerts.insert()
                .values(
                    workspace_id=UUID(workspace),
                    asset_id=UUID(asset),
                    rule="pressure",
                    state="open",
                    evidence={"value": 160},
                )
                .returning(alerts.c.id)
            )
        second = owner.post("/api/v1/workspaces", json={"name": "Separate owned fixture"}).json()[
            "id"
        ]
        assert (
            owner.post(f"/api/v1/workspaces/{second}/explanations/{prediction}").status_code == 404
        )
        assert (
            owner.post(
                f"/api/v1/workspaces/{second}/recommendations/from-evidence",
                json={"prediction_id": str(prediction)},
            ).status_code
            == 404
        )
        route = base + "/recommendations/from-evidence"
        sources = {"prediction_id": str(prediction), "visual_id": str(image)}
        reads = [
            "/history/predictions",
            "/history/inspections",
            "/explanations",
            "/explanations/global",
            f"/assets/{asset}/diagnostics",
            "/alerts",
            f"/alerts/{alert}/events",
            "/recommendations",
            "/recommendations/notifications/inbox",
            "/work-orders",
            "/jobs",
        ]
        for role, client in clients.items():
            for suffix in reads:
                assert client.get(base + suffix).status_code == (
                    404 if role == "outsider" else 200
                ), (role, suffix)
            response = client.post(route, json=sources)
            expected = 404 if role == "outsider" else 403 if role in {"operator", "viewer"} else 200
            assert response.status_code == expected, role
            response = client.post(base + f"/explanations/{prediction}")
            assert response.status_code == expected, role
            response = client.post(base + f"/assets/{asset}/diagnostics")
            assert response.status_code == expected, role
        for role in ("owner", "admin", "engineer"):
            client = clients[role]
            source = client.post(base + f"/assets/{asset}/diagnostics").json()["id"]
            candidate = client.post(base + "/recommendations/from-diagnostic/" + source).json()[
                "id"
            ]
            assert (
                client.post(
                    base + f"/recommendations/{candidate}/review",
                    json={"decision": "rejected", "notes": "Authorized role fixture review"},
                ).status_code
                == 200
            )
        for role, client in clients.items():
            response = client.post(
                base + "/jobs", json={"kind": "report", "idempotency_key": "role-fixture-" + role}
            )
            assert response.status_code == (
                404 if role == "outsider" else 403 if role in {"operator", "viewer"} else 202
            )
            if response.status_code == 202:
                assert (
                    client.post(base + "/jobs/" + response.json()["id"] + "/cancel").status_code
                    == 200
                )
            prediction_request = client.post(
                base + "/predict/ai4i",
                json={
                    "product_type": "L",
                    "air_temperature_k": 298.0,
                    "process_temperature_k": 308.0,
                    "rotational_speed_rpm": 1500,
                    "torque_nm": 40.0,
                    "tool_wear_min": 10,
                },
            )
            assert prediction_request.status_code == (
                404 if role == "outsider" else 403 if role in {"operator", "viewer"} else 503
            )
        # Concurrent source generation converges on one persisted recommendation.
        with ThreadPoolExecutor(max_workers=4) as pool:
            generated = list(pool.map(lambda _: owner.post(route, json=sources), range(8)))
        assert all(response.status_code == 200 for response in generated)
        identifiers = {response.json()["id"] for response in generated}
        assert len(identifiers) == 1
        identifier = next(iter(identifiers))
        rec = base + "/recommendations/" + identifier
        for role in ("operator", "viewer", "outsider"):
            assert clients[role].post(
                rec + "/review", json={"decision": "accepted", "notes": "Unauthorized"}
            ).status_code == (404 if role == "outsider" else 403)
            assert clients[role].post(rec + "/work-order").status_code == (
                404 if role == "outsider" else 403
            )
        with ThreadPoolExecutor(max_workers=2) as pool:
            approval = list(
                pool.map(
                    lambda _: (
                        owner.post(
                            rec + "/review",
                            json={"decision": "accepted", "notes": "Fixture evidence review"},
                        ).status_code
                    ),
                    range(2),
                )
            )
        assert sorted(approval) == [200, 409]
        with ThreadPoolExecutor(max_workers=4) as pool:
            orders = list(
                pool.map(lambda _: owner.post(rec + "/work-order").json()["id"], range(8))
            )
        assert len(set(orders)) == 1
        # Cached explanation, notice updates and acknowledgements are idempotent.
        inbox = owner.get(base + "/recommendations/notifications/inbox").json()["items"]
        notification = next(row["id"] for row in inbox if row["recommendation_id"] == identifier)
        with ThreadPoolExecutor(max_workers=4) as pool:
            assert all(
                code == 200
                for code in pool.map(
                    lambda _: owner.post(base + f"/explanations/{prediction}").status_code, range(8)
                )
            )
            assert all(
                code == 200
                for code in pool.map(
                    lambda _: (
                        owner.post(
                            base + f"/recommendations/notifications/{notification}/read"
                        ).status_code
                    ),
                    range(8),
                )
            )
            assert all(
                code == 200
                for code in pool.map(
                    lambda _: owner.post(base + f"/alerts/{alert}/acknowledge").status_code,
                    range(8),
                )
            )
        assert len(owner.get(base + f"/alerts/{alert}/events").json()["events"]) == 1
        assert (
            clients["engineer"]
            .post(base + f"/recommendations/notifications/{notification}/read")
            .status_code
            == 404
        )
        assert (
            clients["viewer"]
            .post(
                base + f"/alerts/{alert}/investigation",
                json={"state": "investigating", "notes": "Denied"},
            )
            .status_code
            == 403
        )
        assert (
            clients["operator"]
            .post(
                base + f"/alerts/{alert}/investigation",
                json={"state": "investigating", "notes": "Operator investigation"},
            )
            .status_code
            == 200
        )
        results = {}
        cpu = process_time()
        for concurrency in (1, 2, 4):

            def query(_):
                tick = perf_counter()
                response = owner.get(base + "/recommendations")
                return response.status_code, (perf_counter() - tick) * 1000

            tick = perf_counter()
            with ThreadPoolExecutor(max_workers=concurrency) as pool:
                observed = list(pool.map(query, range(24)))
            elapsed = perf_counter() - tick
            times = sorted(value for _, value in observed)
            results[str(concurrency)] = {
                "n": 24,
                "median_ms": median(times),
                "p95_ms": times[22],
                "throughput_rps": 24 / elapsed,
                "errors": sum(code != 200 for code, _ in observed),
                "scope": "ASGI TestClient+middleware+PostgreSQL; no TCP",
            }
        results["cpu_seconds"] = process_time() - cpu
        try:
            import psutil

            results["sampled_rss_bytes"] = psutil.Process().memory_info().rss
        except ImportError:
            results["sampled_rss_bytes"] = None
        folder = Path(__file__).resolve().parents[2] / "data/phase8-acceptance"
        folder.mkdir(exist_ok=True)
        (folder / "security-load.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
        assert owner.get(base + "/recommendations").status_code == 200
        engine.dispose()
