"""Caller-scoped intake and clarification before reviewed graph execution."""
import asyncio
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID

import httpx
from fastapi import HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, StrictInt, TypeAdapter, model_validator

from knowledge_context import authorize_workspace
from local_run_contracts import local_database
from objective_assessment import assess_objective
from offline_api import Bearer, rpc

Key = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]{0,31}$")]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Note = Annotated[str, Field(min_length=1, max_length=400)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RequestedDeliverable(Strict):
    id: Key
    outcome: Note = Field(repr=False)
    completion: Note = Field(repr=False)
    required: bool = Field(default=True, strict=True)
    after: list[Key] = Field(default_factory=list, max_length=8)


class SourceReference(Strict):
    id: UUID
    kind: Literal["attachment", "document", "collection", "memory", "artifact", "image", "audio", "video",
                  "released_evidence", "workflow"]
    version: str = Field(min_length=1, max_length=128)
    digest: Digest


class MissingInput(Strict):
    id: Key
    question: Note = Field(repr=False)


class Ceilings(Strict):
    local_input_tokens: StrictInt | None = Field(default=None, ge=1, le=65536)
    local_output_tokens: StrictInt | None = Field(default=None, ge=1, le=5120)
    hosted_tokens: StrictInt | None = Field(default=None, ge=2, le=4001280)
    cpu_millis: StrictInt | None = Field(default=None, ge=1, le=3600000)
    gpu_millis: StrictInt | None = Field(default=None, ge=1, le=3600000)
    artifact_bytes: StrictInt | None = Field(default=None, ge=1, le=1073741824)


class Intake(Strict):
    instructions: str = Field(min_length=1, max_length=2400, repr=False)
    surface: Literal["chat", "agent_studio", "workflow", "productivity", "knowledge", "media"]
    deliverables: list[RequestedDeliverable] = Field(default_factory=list, max_length=12)
    constraints: list[Note] = Field(default_factory=list, max_length=8, repr=False)
    exclusions: list[Note] = Field(default_factory=list, max_length=8, repr=False)
    sources: list[SourceReference] = Field(default_factory=list, max_length=12, repr=False)
    missing_inputs: list[MissingInput] = Field(default_factory=list, max_length=8, repr=False)
    privacy: Literal["local_only", "review_hosted"] = "local_only"
    models: list[Key] = Field(default_factory=list, max_length=8)
    ceilings: Ceilings = Field(default_factory=Ceilings)
    deadline: datetime | None = None

    @model_validator(mode="after")
    def validate_scope(self):
        if (not self.instructions.strip() or "\x00" in self.instructions
                or len(self.instructions.encode()) > 2400
                or self.deadline and self.deadline.utcoffset() is None):
            raise ValueError("Invalid objective text or deadline")
        if (len({source.id for source in self.sources}) != len(self.sources)
                or len({item.id for item in self.missing_inputs}) != len(self.missing_inputs)
                or len(set(self.models)) != len(self.models)):
            raise ValueError("Duplicate input identity")
        known = set()
        required = set()
        for item in self.deliverables:
            if (item.id in known or len(set(item.after)) != len(item.after) or set(item.after) - known
                    or item.required and set(item.after) - required):
                raise ValueError("Invalid deliverable dependency")
            if item.required:
                required.add(item.id)
            known.add(item.id)
        if self.deliverables and not required:
            raise ValueError("At least one deliverable must be required")
        return self


class Command(Strict):
    workspace_id: UUID
    id: UUID


class Submit(Command):
    operation: Literal["submit"]
    intake: Intake = Field(repr=False)


class Read(Command):
    operation: Literal["read", "cancel", "resume"]


class Clarify(Command):
    operation: Literal["clarify"]
    request_id: UUID
    version: StrictInt = Field(ge=1, le=16)
    answers: dict[Key, Note] = Field(min_length=1, max_length=8, repr=False)


OBJECTIVE_COMMAND = TypeAdapter(Annotated[Submit | Read | Clarify, Field(discriminator="operation")])


def project(row, *, actor, workspace, objective_id):
    if (row.get("actor_id"), row.get("workspace_id"), row.get("id")) != (
        str(actor), str(workspace), str(objective_id)
    ):
        raise HTTPException(502, "Objective response scope changed")
    raw = row.get("intake")
    if raw is None:
        return row
    try:
        intake = Intake.model_validate(raw)
    except ValueError:
        raise HTTPException(502, "Stored objective contract unavailable") from None
    assessment = assess_objective(intake.instructions)
    return {**row, "assessment": asdict(assessment), "execution_authorized": False,
            "source_authorization": "review_required" if intake.sources else "not_requested"}


def install_objective_intake(app, credentials, authenticated_user, client):
    @app.post("/v1/intelligence/objectives")
    async def objective_intake(request: Request, response: Response, authorization: Bearer = None):
        response.headers["Cache-Control"] = "no-store"
        origin, headers = credentials(authorization)
        if not local_database(origin):
            raise HTTPException(404, "Private objective intake unavailable")
        try:
            raw = bytearray()
            async with asyncio.timeout(5):
                async for chunk in request.stream():
                    if len(raw) + len(chunk) > 32768:
                        raise HTTPException(413, "Objective request too large")
                    raw.extend(chunk)
            body = OBJECTIVE_COMMAND.validate_json(bytes(raw))
        except (ValueError, TimeoutError):
            raise HTTPException(400, "Invalid objective command") from None
        try:
            async with asyncio.timeout(10), client(origin) as upstream:
                actor = await authenticated_user(upstream, headers)
                await authorize_workspace(upstream, headers, body.workspace_id, actor)
                data = None
                request_id = None
                version = None
                if isinstance(body, Submit):
                    data = body.intake.model_dump(mode="json")
                    if body.intake.deadline:
                        data["deadline"] = body.intake.deadline.astimezone(timezone.utc).isoformat()
                elif isinstance(body, Clarify):
                    data = body.answers
                    request_id = str(body.request_id)
                    version = body.version
                row = await rpc(upstream, headers, "objective_intake", {
                    "p_workspace": str(body.workspace_id), "p_id": str(body.id),
                    "p_operation": body.operation, "p_data": data,
                    "p_request": request_id, "p_version": version,
                }, dict)
                return project(row, actor=actor, workspace=body.workspace_id, objective_id=body.id)
        except (TimeoutError, httpx.HTTPError):
            raise HTTPException(503, "Objective service unavailable. Read the objective before resubmitting.") from None
