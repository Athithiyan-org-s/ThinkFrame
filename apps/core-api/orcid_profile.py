"""Researcher attribution. Never use an ORCID iD to authorize workspace access."""
import asyncio
from datetime import datetime
from hashlib import sha256
import json
import os
import re
import secrets
from typing import Literal
from urllib.parse import urlencode, urlsplit
from uuid import UUID

from fastapi import HTTPException, Request
import httpx
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from github_profile import broker_options, exchange, profile_connection
from knowledge_context import authorize_workspace
from offline_api import Bearer
from public_citation import DOI_PATTERN
from worker_secret import worker_secret

IDENTIFIER = r"^[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]$"
capacity = asyncio.Semaphore(3)


class Command(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    workspace_id: UUID
    operation: Literal["status", "start", "callback", "disconnect", "works"]
    revision: int | None = Field(default=None, ge=0, le=2147483646)
    state: str | None = Field(default=None, pattern=r"^[a-zA-Z0-9_-]{43}$", repr=False)
    code: SecretStr | None = Field(default=None, max_length=256)


class Work(BaseModel):
    doi: str = Field(pattern=DOI_PATTERN)
    title: str = Field(max_length=240)


class Status(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_id: UUID
    actor_id: UUID
    revision: int = Field(ge=0)
    researcher: str | None = Field(default=None, pattern=IDENTIFIER)
    linked_at: datetime | None = None
    authorize_url: str | None = None
    works: list[Work] | None = Field(default=None, max_length=10)


def checked_id(value):
    if not isinstance(value, str) or not re.fullmatch(IDENTIFIER, value):
        raise ValueError()
    digits = value.replace("-", "")
    total = 0
    for digit in digits[:-1]:
        total = (total + int(digit)) * 2
    if digits[-1] != "0123456789X"[(12 - total % 11) % 11]:
        raise ValueError()
    return value


async def public_works(http, researcher):
    url = "https://pub.orcid.org/v3.0/" + checked_id(researcher) + "/works"
    # Public works only. Do not transmit the authentication token.
    async with http.stream("GET", url, headers={"Accept": "application/vnd.orcid+json",
                                                "Accept-Encoding": "identity"}) as response:
        if response.status_code != 200 or response.headers.get("content-encoding", "identity") != "identity":
            raise ValueError()
        raw = bytearray()
        async for part in response.aiter_raw():
            if len(raw) + len(part) > 1048576:
                raise ValueError()
            raw.extend(part)
    record = json.loads(raw)
    if record.get("path") != "/" + researcher + "/works":
        raise ValueError()
    found = {}
    for group in record["group"]:
        for summary in group["work-summary"]:
            if summary.get("visibility") != "PUBLIC":
                continue
            title = " ".join(summary["title"]["title"]["value"].split())[:240]
            if not title or not title.isprintable():
                continue
            for identifier in (summary.get("external-ids") or {}).get("external-id", []):
                doi = identifier.get("external-id-value")
                if (identifier.get("external-id-type") == "doi"
                        and identifier.get("external-id-relationship") == "self"
                        and isinstance(doi, str) and re.fullmatch(DOI_PATTERN, doi)):
                    found.setdefault(doi.lower(), Work(title=title, doi=doi))
                    if len(found) == 10:
                        return list(found.values())
    return list(found.values())


async def manage(body, actor, authorize):
    config = broker_options(urlsplit(worker_secret("THINKFRAME_ORCID_DSN")), "thinkframe_orcid_login")

    async def call(action, revision=None, digest=None, researcher=None):
        await authorize()
        db = await profile_connection(config)
        try:
            raw = await db.fetchval("select private.orcid_identity($1,$2,$3,$4,$5,$6)",
                                    body.workspace_id, actor, action, revision, digest, researcher)
            return Status(workspace_id=body.workspace_id, actor_id=actor, **json.loads(raw))
        finally:
            await db.close(timeout=1)

    if body.operation in ("status", "disconnect"):
        return await call(body.operation, body.revision)
    async with httpx.AsyncClient(timeout=6, trust_env=False, follow_redirects=False,
                                 headers={"User-Agent": "ThinkFrame", "Accept": "application/json"}) as http:
        if body.operation == "works":
            link = await call("status")
            if not link.researcher or body.revision != link.revision:
                raise HTTPException(409, "Refresh researcher identity")
            works = await public_works(http, link.researcher)
            if await call("status") != link:
                raise HTTPException(409, "Researcher identity changed")
            return link.model_copy(update={"works": works})
        callback = os.environ["THINKFRAME_ORCID_CALLBACK"]
        client_id = os.environ["THINKFRAME_ORCID_CLIENT_ID"]
        secret = worker_secret("THINKFRAME_ORCID_CLIENT_SECRET")
        if (not re.fullmatch(r"https://[a-z0-9.-]+(?::[0-9]{1,5})?/api/ai/orcid/callback", callback)
                or not re.fullmatch(r"APP-[A-Za-z0-9]{12,32}", client_id) or len(secret) < 16):
            raise ValueError()
        if body.operation == "start":
            state = secrets.token_urlsafe(32)
            pending = await call("start", body.revision, sha256(state.encode()).hexdigest())
            url = "https://orcid.org/oauth/authorize?" + urlencode({
                "client_id": client_id, "redirect_uri": callback, "scope": "/authenticate",
                "response_type": "code", "state": state,
            })
            return pending.model_copy(update={"authorize_url": url})
        if not body.state or not body.code or not body.code.get_secret_value():
            raise ValueError()
        fence = await call("consume", digest=sha256(body.state.encode()).hexdigest())
        grant = await exchange(http, "POST", "https://orcid.org/oauth/token", data={
            "client_id": client_id, "client_secret": secret, "grant_type": "authorization_code",
            "code": body.code.get_secret_value(), "redirect_uri": callback,
        })
        if (grant.get("scope", "").strip() != "/authenticate"
                or grant.get("token_type", "").lower() != "bearer" or not grant.get("access_token")):
            raise ValueError()
        researcher = checked_id(grant["orcid"])
        grant.clear()
        return await call("connect", fence.revision, researcher=researcher)


def install_orcid(app, credentials, authenticated_user, client):
    @app.post("/v1/orcid-profile", response_model=Status)
    async def profile(request: Request, authorization: Bearer):
        if os.getenv("THINKFRAME_ORCID_ENABLED") != "true":
            raise HTTPException(404, "Unavailable")
        origin, headers = credentials(authorization)
        try:
            async with asyncio.timeout(18), client(origin) as upstream:
                raw = bytearray()
                async for part in request.stream():
                    if len(raw) + len(part) > 2048:
                        raise HTTPException(413, "Invalid input")
                    raw.extend(part)
                body = Command.model_validate_json(bytes(raw))
                actor = await authenticated_user(upstream, headers)

                async def authorize():
                    await authorize_workspace(upstream, headers, body.workspace_id, actor)

                async with capacity:
                    result = await manage(body, actor, authorize)
                    await authorize()
                    return result
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(503, "Researcher connection not confirmed") from None
