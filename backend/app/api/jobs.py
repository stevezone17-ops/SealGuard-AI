from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert

from app.api.auth import CurrentUser, database, mutation
from app.api.workspaces import grant
from app.core.schema import jobs

router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}/jobs", tags=["jobs"])


class JobRequest(BaseModel):
    kind: Literal["report", "export", "simulation"]
    idempotency_key: Annotated[str, Field(min_length=1, max_length=64)]


@router.post("", status_code=202, dependencies=[Depends(mutation)])
def enqueue(workspace_id: UUID, request: Request, user: CurrentUser, payload: JobRequest):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        key = (
            jobs.c.workspace_id == workspace_id,
            jobs.c.actor_id == user["id"],
            jobs.c.idempotency_key == payload.idempotency_key,
        )
        conn.execute(
            insert(jobs)
            .values(
                workspace_id=workspace_id,
                actor_id=user["id"],
                kind=payload.kind,
                idempotency_key=payload.idempotency_key,
                state="queued",
                payload={},
            )
            .on_conflict_do_nothing(constraint="uq_job_key")
        )
        row = (
            conn.execute(select(jobs.c.id, jobs.c.kind, jobs.c.state).where(*key)).mappings().one()
        )
        if row["kind"] != payload.kind:
            raise HTTPException(409)
    return dict(row)


@router.get("")
def list_jobs(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as conn:
        grant(conn, workspace_id, user["id"], "read")
        rows = conn.execute(
            select(jobs)
            .where(jobs.c.workspace_id == workspace_id, jobs.c.actor_id == user["id"])
            .order_by(jobs.c.created_at.desc(), jobs.c.id)
            .limit(50)
        ).mappings()
        return {"jobs": [dict(row) for row in rows]}


@router.post("/{job_id}/cancel", dependencies=[Depends(mutation)])
def cancel(workspace_id: UUID, job_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as conn:
        grant(conn, workspace_id, user["id"], "inspect")
        changed = conn.scalar(
            update(jobs)
            .where(
                jobs.c.workspace_id == workspace_id,
                jobs.c.id == job_id,
                jobs.c.actor_id == user["id"],
                jobs.c.state == "queued",
            )
            .values(state="cancelled")
            .returning(jobs.c.id)
        )
    if changed is None:
        raise HTTPException(404)
    return {"id": changed, "state": "cancelled"}
