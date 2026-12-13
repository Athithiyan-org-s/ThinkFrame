"""Opt-in GitHub public profile OAuth. No private repository or write scopes."""
import asyncio
import base64
from hashlib import sha256
import hmac
import json
import os
import re
import secrets
from urllib.parse import unquote, urlencode, urlsplit
from uuid import UUID

import asyncpg
from fastapi import HTTPException, Request
import httpx
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from typing import Literal

from knowledge_context import authorize_workspace
from offline_api import Bearer
from worker_secret import worker_secret


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    workspace_id: UUID
    operation: Literal["status", "start", "callback", "sync", "disconnect"]
    revision: int | None = Field(default=None, ge=0, le=2147483646)
    state: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{43}$", repr=False)
    code: SecretStr | None = Field(default=None, max_length=256)


class Status(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_id: UUID
    revision: int
    login: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9-]{1,39}$")
    public_repos: int | None = Field(default=None, ge=0)
    synced_at: str | None = None
    authorize_url: str | None = None


class Profile(BaseModel):
    id: int = Field(strict=True, gt=0)
    login: str = Field(pattern=r"^[a-zA-Z0-9-]{1,39}$")
    public_repos: int = Field(strict=True, ge=0)


def options():
    url = urlsplit(worker_secret("THINKFRAME_GITHUB_DSN"))
    user = unquote(url.username or "")
    if (url.scheme not in {"postgres", "postgresql"} or not url.password
            or not re.fullmatch("[a-zA-Z0-9.-]+", url.hostname or "")
            or not re.fullmatch(r"thinkframe_github_login(?:_[a-z0-9_]+)?(?:\.[a-z0-9]+)?", user)
            or not re.fullmatch("/[a-zA-Z0-9_-]+", url.path) or url.query or url.fragment):
        raise ValueError()
    return dict(host=url.hostname, user=user, password=unquote(url.password), port=url.port or 5432,
                database=url.path[1:], ssl="verify-full", timeout=3, command_timeout=4,
                statement_cache_size=0)


async def exchange(http, method, url, **kwargs):
    async with http.stream(method, url, **kwargs) as response:
        if response.status_code != 200:
            raise ValueError()
        raw = bytearray()
        async for part in response.aiter_bytes():
            if len(part) + len(raw) > 65536:
                raise ValueError()
            raw.extend(part)
        return json.loads(raw)


def b64(value):
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


async def manage(body, actor, db):
    async def call(action, version=None, *, state=None, token=None, profile=None):
        value = await db.fetchval(
            "select private.github_profile($1,$2,$3,$4,$5,$6,$7)", body.workspace_id,
            actor, action, version, state, token, json.dumps(profile) if profile else None,
        )
        return json.loads(value)

    def status(data, url=None):
        return Status(workspace_id=body.workspace_id, authorize_url=url, **data)

    if body.operation in ("status", "disconnect"):
        return status(await call(body.operation, body.revision))
    client_id = os.environ["THINKFRAME_GITHUB_CLIENT_ID"]
    secret = worker_secret("THINKFRAME_GITHUB_CLIENT_SECRET")
    callback = os.environ["THINKFRAME_GITHUB_CALLBACK"]
    if (not re.fullmatch(r"https://[a-z0-9.-]+(?::[0-9]{1,5})?/api/ai/github/callback", callback)
            or len(secret) < 20 or not re.fullmatch("[a-zA-Z0-9_-]{6,80}", client_id)):
        raise ValueError()
    state = secrets.token_urlsafe(32) if body.operation == "start" else body.state
    if body.operation in ("start", "callback"):
        if not state:
            raise ValueError()
        digest = sha256(state.encode()).hexdigest()
        verifier = b64(hmac.digest(secret.encode(), f"{actor}:{body.workspace_id}:{state}".encode(), "sha256"))
        if body.operation == "start":
            data = await call("start", body.revision, state=digest)
            url = "https://github.com/login/oauth/authorize?" + urlencode({
                "client_id": client_id, "redirect_uri": callback, "state": state, "scope": "",
                "code_challenge": b64(sha256(verifier.encode()).digest()), "code_challenge_method": "S256",
            })
            return status(data, url)

    async with httpx.AsyncClient(timeout=5, follow_redirects=False, trust_env=False,
                                 headers={"Accept":"application/json", "User-Agent":"ThinkFrame"}) as http:
        if body.operation == "callback" and body.code:
            version = (await call("consume", state=digest))["revision"]
            grant = await exchange(http, "POST", "https://github.com/login/oauth/access_token", data={
                "client_id":client_id, "client_secret":secret, "redirect_uri":callback,
                "code":body.code.get_secret_value(), "code_verifier":verifier,
            })
            if grant.get("scope") != "" or grant.get("token_type") != "bearer":
                raise ValueError()
            token = grant["access_token"]
            action = "connect"
        elif body.operation == "sync":
            version = body.revision
            token = (await call("credential", version))["token"]
            action = "sync"
        else:
            raise ValueError()
        if not re.fullmatch(r"gho_[a-zA-Z0-9]{20,240}", token):
            raise ValueError()
        profile = Profile.model_validate(await exchange(http, "GET", "https://api.github.com/user",
            headers={"Authorization": "Bearer " + token}))
        return status(await call(action, version, token=token if action == "connect" else None,
                                 profile=profile.model_dump()))


def install_github(app, credentials, authenticated_user, client):
    @app.post("/v1/github-profile", response_model=Status)
    async def github(request: Request, authorization: Bearer):
        if os.getenv("THINKFRAME_GITHUB_PROFILE_ENABLED") != "true":
            raise HTTPException(404, "Unavailable")
        origin, headers = credentials(authorization)
        try:
            async with asyncio.timeout(18), client(origin) as upstream:
                data = bytearray()
                async for chunk in request.stream():
                    if len(data) + len(chunk) > 2048:
                        raise HTTPException(413, "Invalid input")
                    data.extend(chunk)
                body = Action.model_validate_json(bytes(data))
                actor = await authenticated_user(upstream, headers)
                await authorize_workspace(upstream, headers, body.workspace_id, actor)
                db = await asyncpg.connect(**options())
                try:
                    if not await db.fetchval("""
                        select current_setting('log_parameter_max_length',true)='0'
                          and current_setting('log_parameter_max_length_on_error',true)='0'
                          and coalesce(current_setting('pgaudit.log_parameter',true),'off')='off'
                    """):
                        raise ValueError()
                    result = await manage(body, actor, db)
                finally:
                    await db.close(timeout=1)
                await authorize_workspace(upstream, headers, body.workspace_id, actor)
                return result
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(503, "GitHub connection not confirmed") from None
