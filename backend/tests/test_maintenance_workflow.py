import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_assignment_schedule_completion_activity_and_permissions(tmp_path):
    url = os.getenv("SEALGUARD_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires migrated PostgreSQL")
    settings = Settings(environment="test", data_root=tmp_path, database_url=url)
    with (
        TestClient(create_app(settings)) as owner,
        TestClient(create_app(settings)) as operator,
        TestClient(create_app(settings)) as viewer,
        TestClient(create_app(settings)) as outsider,
    ):
        identities = []
        for client in (owner, operator, viewer, outsider):
            credentials = {
                "email": f"{uuid4().hex}@example.test",
                "password": "workflow-only long passphrase",
            }
            assert client.post("/api/v1/auth/register", json=credentials).status_code == 202
            assert client.post("/api/v1/auth/login", json=credentials).status_code == 200
            identities.append((client.get("/api/v1/auth/me").json()["id"], credentials["email"]))
        workspace = owner.post("/api/v1/workspaces", json={"name": "Maintenance workflow"}).json()[
            "id"
        ]
        base = f"/api/v1/workspaces/{workspace}"
        for client, identity, role in (
            (operator, identities[1], "operator"),
            (viewer, identities[2], "viewer"),
        ):
            invitation = owner.post(
                base + "/invitations", json={"email": identity[1], "role": role}
            ).json()
            assert client.post(base + "/join", json=invitation).status_code == 200
        asset = owner.post(
            base + "/assets", json={"name": "Synthetic fixture", "external_id": "hydraulic-001"}
        ).json()["id"]
        now = datetime.now(UTC)
        payload = {
            "asset_id": asset,
            "title": "Research maintenance record",
            "assignee_id": identities[1][0],
            "priority": "high",
            "scheduled_at": now.isoformat(),
            "due_at": (now + timedelta(days=1)).isoformat(),
            "notes": "Test fixture only",
        }
        created = owner.post(base + "/work-orders", json=payload)
        assert created.status_code == 201
        route = base + "/work-orders/" + created.json()["id"]
        assert owner.patch(route, json={"priority": "urgent"}).status_code == 200
        assert viewer.patch(route, json={"status": "in_progress"}).status_code == 403
        assert outsider.get(route + "/activity").status_code == 404
        assert owner.patch(route, json={"assignee_id": identities[3][0]}).status_code == 422
        assert owner.patch(route, json={"assignee_id": identities[2][0]}).status_code == 422
        assert (
            owner.patch(route, json={"due_at": (now - timedelta(days=1)).isoformat()}).status_code
            == 422
        )
        assert owner.patch(route, json={"scheduled_at": "2026-12-16T12:00:00"}).status_code == 422
        assert operator.patch(route, json={"priority": "low"}).status_code == 403
        assert operator.patch(route, json={"status": "closed"}).status_code == 409
        assert operator.patch(route, json={"status": "in_progress"}).status_code == 200
        assert (
            operator.patch(
                route,
                json={"status": "closed", "completion_information": "Synthetic review completed"},
            ).status_code
            == 200
        )
        record = owner.get(base + "/work-orders").json()["orders"][0]
        assert record["priority"] == "urgent" and record["notes"] == "Test fixture only"
        assert record["completed_by"] == identities[1][0] and record["completed_at"]
        assert record["completion_information"] == "Synthetic review completed"
        assert owner.patch(route, json={"status": "in_progress"}).status_code == 409
        events = owner.get(route + "/activity").json()["events"]
        assert len(events) == 4 and events[0]["action"] == "created"
        assert events[-1]["actor_id"] == identities[1][0]
        eligible = owner.get(base + "/maintenance-members").json()["members"]
        assert {row["user_id"] for row in eligible} == {identities[0][0], identities[1][0]}
        canceled = owner.post(
            base + "/work-orders", json={"asset_id": asset, "title": "Cancel fixture"}
        ).json()["id"]
        assert (
            owner.patch(base + "/work-orders/" + canceled, json={"status": "canceled"}).status_code
            == 200
        )
        assert viewer.post(base + "/work-orders", json=payload).status_code == 403
