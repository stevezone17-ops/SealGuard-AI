import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert

from app.api.auth import CurrentUser, database, mutation
from app.core.schema import (
    invitations,
    memberships,
    permissions,
    role_permissions,
    roles,
    users,
    workspaces,
)

router = APIRouter(prefix="/api/v1/workspaces", tags=["workspaces"])
ROLE_GRANTS = {
    "owner": ("read", "configure", "manage", "operate", "inspect"),
    "admin": ("read", "configure", "manage", "operate", "inspect"),
    "engineer": ("read", "configure", "operate", "inspect"),
    "operator": ("read", "operate"),
    "viewer": ("read",),
}


class WorkspaceName(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=128)]


class Invitation(BaseModel):
    email: Annotated[str, Field(min_length=3, max_length=254)]
    role: Literal["admin", "engineer", "operator", "viewer"]


class JoinWorkspace(BaseModel):
    token: Annotated[str, Field(min_length=43, max_length=43)]


def grant(connection, workspace_id, user_id, permission):
    role = connection.scalar(
        select(memberships.c.role).where(
            memberships.c.workspace_id == workspace_id, memberships.c.user_id == user_id
        )
    )
    if role is None:
        raise HTTPException(404)
    if permission not in ROLE_GRANTS.get(role, ()):
        raise HTTPException(403)
    return role


def require(workspace_id: UUID, request: Request, user: CurrentUser, permission="read"):
    with database(request).engine.connect() as connection:
        return grant(connection, workspace_id, user["id"], permission)


@router.get("")
def list_workspaces(
    request: Request, user: CurrentUser, limit: Annotated[int, Field(ge=1, le=100)] = 50
):
    with database(request).engine.connect() as connection:
        rows = (
            connection.execute(
                select(workspaces.c.id, workspaces.c.name, memberships.c.role)
                .join(memberships, memberships.c.workspace_id == workspaces.c.id)
                .where(memberships.c.user_id == user["id"])
                .order_by(workspaces.c.id)
                .limit(limit)
            )
            .mappings()
            .all()
        )
    return {"workspaces": [dict(row) for row in rows]}


@router.post("", status_code=201, dependencies=[Depends(mutation)])
def create_workspace(request: Request, user: CurrentUser, payload: WorkspaceName):
    with database(request).engine.begin() as connection:
        for role, grants in ROLE_GRANTS.items():
            connection.execute(insert(roles).values(name=role).on_conflict_do_nothing())
            for permission in grants:
                connection.execute(
                    insert(permissions).values(name=permission).on_conflict_do_nothing()
                )
                connection.execute(
                    insert(role_permissions)
                    .values(role=role, permission=permission)
                    .on_conflict_do_nothing()
                )
        workspace_id = connection.scalar(
            workspaces.insert().values(name=payload.name).returning(workspaces.c.id)
        )
        connection.execute(
            memberships.insert().values(workspace_id=workspace_id, user_id=user["id"], role="owner")
        )
    return {"id": workspace_id, "name": payload.name}


@router.get("/{workspace_id}")
def detail(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as connection:
        role = grant(connection, workspace_id, user["id"], "read")
        name = connection.scalar(select(workspaces.c.name).where(workspaces.c.id == workspace_id))
    return {"id": workspace_id, "name": name, "role": role}


@router.patch("/{workspace_id}", dependencies=[Depends(mutation)])
def rename(workspace_id: UUID, request: Request, user: CurrentUser, payload: WorkspaceName):
    with database(request).engine.begin() as connection:
        if grant(connection, workspace_id, user["id"], "manage") != "owner":
            raise HTTPException(403)
        connection.execute(
            update(workspaces).where(workspaces.c.id == workspace_id).values(name=payload.name)
        )
    return {"id": workspace_id, "name": payload.name}


@router.get("/{workspace_id}/members")
def members(workspace_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.connect() as connection:
        grant(connection, workspace_id, user["id"], "manage")
        rows = (
            connection.execute(
                select(users.c.id, users.c.email, memberships.c.role)
                .join(memberships, memberships.c.user_id == users.c.id)
                .where(memberships.c.workspace_id == workspace_id)
                .order_by(users.c.id)
                .limit(100)
            )
            .mappings()
            .all()
        )
    return {"members": [dict(row) for row in rows]}


@router.post("/{workspace_id}/invitations", status_code=202, dependencies=[Depends(mutation)])
def invite(workspace_id: UUID, request: Request, user: CurrentUser, payload: Invitation):
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    with database(request).engine.begin() as connection:
        role = grant(connection, workspace_id, user["id"], "manage")
        if role != "owner" and payload.role == "admin":
            raise HTTPException(403)
        connection.execute(
            insert(invitations)
            .values(
                workspace_id=workspace_id,
                email=payload.email.strip().casefold(),
                role=payload.role,
                expires_at=datetime.now(UTC) + timedelta(days=3),
                token_digest=digest,
            )
            .on_conflict_do_update(
                index_elements=[invitations.c.workspace_id, invitations.c.email],
                set_={
                    "token_digest": digest,
                    "role": payload.role,
                    "expires_at": datetime.now(UTC) + timedelta(days=3),
                },
            )
        )
    return {"token": token}


@router.post("/{workspace_id}/join", dependencies=[Depends(mutation)])
def join(workspace_id: UUID, request: Request, user: CurrentUser, payload: JoinWorkspace):
    with database(request).engine.begin() as connection:
        invitation = connection.execute(
            delete(invitations)
            .where(
                invitations.c.workspace_id == workspace_id,
                invitations.c.email == user["email"],
                invitations.c.token_digest == hashlib.sha256(payload.token.encode()).hexdigest(),
                invitations.c.expires_at > datetime.now(UTC),
            )
            .returning(invitations.c.role)
        ).scalar_one_or_none()
        if invitation is None:
            raise HTTPException(404)
        connection.execute(
            insert(memberships)
            .values(workspace_id=workspace_id, user_id=user["id"], role=invitation)
            .on_conflict_do_nothing(
                index_elements=[memberships.c.workspace_id, memberships.c.user_id]
            )
        )
    return {"joined": True}


@router.delete("/{workspace_id}/members/{member_id}", dependencies=[Depends(mutation)])
def remove_member(workspace_id: UUID, member_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as connection:
        role = grant(connection, workspace_id, user["id"], "manage")
        target = connection.scalar(
            select(memberships.c.role)
            .where(memberships.c.workspace_id == workspace_id, memberships.c.user_id == member_id)
            .with_for_update()
        )
        if target is None:
            raise HTTPException(404)
        if target == "owner" or (target == "admin" and role != "owner"):
            raise HTTPException(403)
        connection.execute(
            delete(memberships).where(
                memberships.c.workspace_id == workspace_id, memberships.c.user_id == member_id
            )
        )
    return {"removed": True}


@router.post("/{workspace_id}/owner/{member_id}", dependencies=[Depends(mutation)])
def transfer(workspace_id: UUID, member_id: UUID, request: Request, user: CurrentUser):
    with database(request).engine.begin() as connection:
        connection.scalar(
            select(workspaces.c.id).where(workspaces.c.id == workspace_id).with_for_update()
        )
        if grant(connection, workspace_id, user["id"], "manage") != "owner":
            raise HTTPException(403)
        target = connection.scalar(
            select(memberships.c.id)
            .where(memberships.c.workspace_id == workspace_id, memberships.c.user_id == member_id)
            .with_for_update()
        )
        if target is None or member_id == user["id"]:
            raise HTTPException(409)
        connection.execute(
            update(memberships)
            .where(memberships.c.workspace_id == workspace_id, memberships.c.user_id == user["id"])
            .values(role="admin")
        )
        connection.execute(
            update(memberships).where(memberships.c.id == target).values(role="owner")
        )
    return {"transferred": True}
