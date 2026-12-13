"""Caller-scoped export approvals and the isolated, single-destination consumer."""
import asyncio
import hashlib
import hmac
import ipaddress
import json
import logging
import os
import re
import time
from datetime import datetime
from typing import Literal
from urllib.parse import unquote, urlsplit
from uuid import UUID

import asyncpg
import httpx
from pydantic import BaseModel, ConfigDict, Field

from worker_secret import worker_secret


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Delivery(Record):
    operation: Literal["delivery"]
    kind: Literal["artifact"]
    workspace_id: UUID
    action: Literal["list", "request", "review", "approve", "reject", "queue", "revoke"]
    id: UUID | None = None
    artifact: UUID | None = None
    revision: int | None = Field(default=None, ge=1, le=100)
    content: dict[str, str] | None = Field(default=None, repr=False, max_length=2)
    digest: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    host: str | None = Field(default=None, max_length=253)
    consent: Literal[True] | None = None


class Entry(Record):
    workspace_id: UUID
    id: UUID
    author: UUID
    reviewer: UUID | None
    artifact: UUID
    revision: int
    saved_at: datetime
    digest: str = Field(pattern="^[0-9a-f]{64}$")
    host: str
    state: Literal["pending","approved","rejected","revoked","queued","sending","accepted","unknown","expired"]
    created_at: datetime
    expires_at: datetime
    decided_at: datetime | None
    queued_at: datetime | None
    sent_at: datetime | None
    closed_at: datetime | None


class Inbox(Record):
    actor_id: UUID
    workspace_id: UUID
    admin: bool
    destination: str | None
    body: str | None = Field(repr=False, max_length=32000)
    entries: list[Entry] = Field(max_length=50)

    def matches(self, cmd: Delivery, actor: UUID):
        if self.actor_id != actor or self.workspace_id != cmd.workspace_id:
            return False
        if cmd.action != "list" and (len(self.entries) != 1 or self.entries[0].id != cmd.id):
            return False
        if any(e.workspace_id != self.workspace_id or (e.author != actor and not self.admin)
               for e in self.entries):
            return False
        return self.body is None or (
            cmd.action == "review" and hashlib.sha256(self.body.encode()).hexdigest() == self.entries[0].digest
        )


def enabled():
    return (os.getenv("THINKFRAME_APPROVALS_ENABLED") == "true"
            and os.getenv("THINKFRAME_ARTIFACT_DELIVERY") == "true")


def connection():
    url = urlsplit(worker_secret("THINKFRAME_DELIVERY_DSN"))
    user = unquote(url.username or "")
    if (url.scheme not in {"postgres", "postgresql"} or not url.password
            or not re.fullmatch(r"thinkframe_delivery_login(?:_[a-z0-9_]+)?(?:\.[a-z0-9]+)?", user)
            or not re.fullmatch("[a-zA-Z0-9.-]+", url.hostname or "")
            or not re.fullmatch("/[a-zA-Z0-9_-]+", url.path) or url.query or url.fragment):
        raise ValueError("Invalid delivery database configuration")
    return asyncpg.connect(host=url.hostname, user=user, password=unquote(url.password), port=url.port or 5432,
                           database=url.path[1:], ssl="verify-full", timeout=3, command_timeout=4,
                           statement_cache_size=0)


async def consume(workspace, host, address, key):
    db = await connection()
    try:
        # This autocommitted claim is never replayed, including on process exit.
        raw = await db.fetchval("select private.take_artifact($1,$2)", workspace, host)
        if not raw:
            return False
        job = json.loads(raw)
        identifier = UUID(job["id"])
        claim = UUID(job["claim"])
        data = job["body"].encode()
        if (job["host"] != host or job["workspace"] != str(workspace) or len(data) > 32000
                or hashlib.sha256(data).hexdigest() != job["digest"]):
            raise ValueError("Mismatched artifact")
        timestamp = str(int(time.time()))
        signed = (timestamp + "." + str(identifier) + ".").encode() + data
        headers = {
            "Host": host, "Content-Type":"application/json", "Idempotency-Key":str(identifier),
            "X-ThinkFrame-Time":timestamp, "X-ThinkFrame-Signature":hmac.digest(key, signed, "sha256").hex(),
        }
        accepted = False
        try:
            # Pin the destination address, verify the hostname with TLS and never follow redirects.
            async with asyncio.timeout(8), httpx.AsyncClient(trust_env=False, follow_redirects=False) as http:
                async with http.stream("POST", f"https://{address}/thinkframe/artifacts", headers=headers,
                                       extensions={"sni_hostname":host}, content=data) as response:
                    accepted = 200 <= response.status_code < 300
        except (TimeoutError, httpx.HTTPError):
            pass
        await db.execute("select private.finish_artifact($1,$2,$3)", identifier, claim, accepted)
        return True
    finally:
        await db.close(timeout=1)


async def main():
    if not enabled():
        raise RuntimeError("Delivery disabled")
    workspace = UUID(os.environ["THINKFRAME_DELIVERY_WORKSPACE"])
    host = os.environ["THINKFRAME_DELIVERY_HOST"]
    address = ipaddress.IPv4Address(os.environ["THINKFRAME_DELIVERY_IP"])
    key = worker_secret("THINKFRAME_DELIVERY_KEY").encode("ascii")
    if (not address.is_global or address.is_multicast or len(key) < 32 or len(host) > 253
            or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host)):
        raise RuntimeError("Invalid destination or signing key")
    while True:
        try:
            async with asyncio.timeout(18):
                handled = await consume(workspace, host, address, key)
            await asyncio.sleep(2 if handled else 15)
        except Exception:
            logging.warning("Artifact delivery unavailable")
            await asyncio.sleep(30)


if __name__ == "__main__":
    asyncio.run(main())
