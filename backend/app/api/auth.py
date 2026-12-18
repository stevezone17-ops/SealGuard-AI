"""Opaque, revocable PostgreSQL-backed browser sessions."""

import hashlib
import hmac
import json
import logging
import re
import secrets
from datetime import UTC, datetime, timedelta
from threading import Lock
from time import monotonic
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import delete, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.schema import memberships, sessions, users

COOKIE = "sealguard_session"
SESSION_SECONDS = 8 * 3600
router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


def password_hash(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode(), salt=salt, n=2**15, r=8, p=1, maxmem=64 * 1024**2)
    return f"{salt.hex()}:{derived.hex()}"


def password_matches(password, encoded):
    # Persisted legacy/corrupt values are untrusted too. Keep rejection bounded
    # and perform the normal derivation so malformed hashes cannot crash login.
    valid = isinstance(encoded, str) and re.fullmatch(r"[0-9a-f]{32}:[0-9a-f]{128}", encoded)
    candidate = encoded if valid else DUMMY
    return hmac.compare_digest(
        password_hash(password, bytes.fromhex(candidate.split(":")[0])), candidate
    ) and bool(valid)


DUMMY = password_hash("unavailable-account")


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: Annotated[str, Field(max_length=254)]
    password: Annotated[str, Field(min_length=12, max_length=128)]

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        value = value.strip().casefold()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Invalid email address")
        return value


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: Annotated[str, Field(min_length=1, max_length=100)]


class PasswordConfirmation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current_password: Annotated[str, Field(min_length=12, max_length=128)]


class PasswordChange(PasswordConfirmation):
    new_password: Annotated[str, Field(min_length=12, max_length=128)]


class LoginBudget:
    def __init__(self):
        self.entries = {}
        self.lock = Lock()

    def take(self, key):
        now = monotonic()
        with self.lock:
            self.entries = {k: (t, n) for k, (t, n) in self.entries.items() if now - t < 60}
            if key not in self.entries and len(self.entries) >= 2048:
                return False
            start, count = self.entries.get(key, (now, 0))
            if count >= 10:
                return False
            self.entries[key] = start, count + 1
            return True


def database(request):
    result = request.app.state.database
    if result is None:
        raise HTTPException(503)
    return result


def research_inference(request: Request):
    if request.app.state.database is not None:
        raise HTTPException(404)


def mutation(request: Request):
    origin = request.headers.get("origin")
    if origin and origin not in request.app.state.settings.cors_origins:
        raise HTTPException(403)
    if request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403)


def token_digest(request):
    token = request.cookies.get(COOKIE, "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        raise HTTPException(401)
    return hashlib.sha256(token.encode()).hexdigest()


def current_user(request: Request):
    digest = token_digest(request)
    with database(request).engine.connect() as db:
        user = (
            db.execute(
                select(users.c.id, users.c.email, users.c.display_name)
                .join(sessions, sessions.c.user_id == users.c.id)
                .where(
                    sessions.c.token_digest == digest,
                    sessions.c.expires_at > datetime.now(UTC),
                    users.c.active.is_(True),
                )
            )
            .mappings()
            .one_or_none()
        )
    if user is None:
        raise HTTPException(401)
    return dict(user)


CurrentUser = Annotated[dict, Depends(current_user)]


def bounded(request):
    host = request.client.host if request.client else "unknown"
    if not request.app.state.login_budget.take(host):
        logging.getLogger(__name__).warning(
            json.dumps(
                {"event": "authentication_throttled", "request_id": request.state.request_id}
            )
        )
        raise HTTPException(429, headers={"Retry-After": "60"})


@router.post("/register", status_code=202, dependencies=[Depends(mutation)])
def register(request: Request, payload: Credentials):
    db = database(request)
    bounded(request)
    encoded = password_hash(payload.password)
    with db.engine.begin() as conn:
        conn.execute(
            pg_insert(users)
            .values(email=payload.email, password_hash=encoded)
            .on_conflict_do_nothing(index_elements=[users.c.email])
        )
    return {"accepted": True}


@router.post("/login", dependencies=[Depends(mutation)])
def login(request: Request, response: Response, payload: Credentials):
    db = database(request)
    bounded(request)
    with db.engine.begin() as conn:
        account = (
            conn.execute(select(users).where(users.c.email == payload.email).with_for_update())
            .mappings()
            .one_or_none()
        )
        matches = password_matches(payload.password, account["password_hash"] if account else DUMMY)
        if not account or not account["active"] or not matches:
            raise HTTPException(401)
        token = secrets.token_urlsafe(32)
        conn.execute(
            delete(sessions).where(
                sessions.c.user_id == account["id"], sessions.c.expires_at <= datetime.now(UTC)
            )
        )
        conn.execute(
            insert(sessions).values(
                user_id=account["id"],
                token_digest=hashlib.sha256(token.encode()).hexdigest(),
                expires_at=datetime.now(UTC) + timedelta(seconds=SESSION_SECONDS),
            )
        )
    response.set_cookie(
        COOKIE,
        token,
        httponly=True,
        samesite="strict",
        secure=request.app.state.settings.environment == "production",
        max_age=SESSION_SECONDS,
        path="/",
    )
    return {"authenticated": True}


@router.get("/me")
def me(user: CurrentUser):
    return user


@router.patch("/me", dependencies=[Depends(mutation)])
def profile(request: Request, user: CurrentUser, payload: Profile):
    with database(request).engine.begin() as conn:
        conn.execute(
            update(users).where(users.c.id == user["id"]).values(display_name=payload.display_name)
        )
    return {**user, "display_name": payload.display_name}


@router.post("/logout", dependencies=[Depends(mutation)])
def logout(request: Request, response: Response):
    with database(request).engine.begin() as conn:
        conn.execute(delete(sessions).where(sessions.c.token_digest == token_digest(request)))
    response.delete_cookie(COOKIE, path="/")
    return {"authenticated": False}


def revoke(request, user, password, values):
    with database(request).engine.begin() as conn:
        encoded = conn.scalar(
            select(users.c.password_hash).where(users.c.id == user["id"]).with_for_update()
        )
        if not encoded or not password_matches(password, encoded):
            raise HTTPException(401)
        if values.get("active") is False and conn.scalar(
            select(memberships.c.id)
            .where(memberships.c.user_id == user["id"], memberships.c.role == "owner")
            .limit(1)
        ):
            raise HTTPException(409)
        conn.execute(update(users).where(users.c.id == user["id"]).values(**values))
        conn.execute(delete(sessions).where(sessions.c.user_id == user["id"]))


@router.post("/change-password", dependencies=[Depends(mutation)])
def change_password(
    request: Request, response: Response, user: CurrentUser, payload: PasswordChange
):
    revoke(
        request,
        user,
        payload.current_password,
        {"password_hash": password_hash(payload.new_password)},
    )
    response.delete_cookie(COOKIE, path="/")
    return {"changed": True}


@router.post("/deactivate", dependencies=[Depends(mutation)])
def deactivate(
    request: Request, response: Response, user: CurrentUser, payload: PasswordConfirmation
):
    revoke(request, user, payload.current_password, {"active": False})
    response.delete_cookie(COOKIE, path="/")
    return {"active": False}
