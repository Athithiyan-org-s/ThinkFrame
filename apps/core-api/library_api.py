"""Local, versioned project assets. Template installation only copies data."""
import asyncio
from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

from artifact_dispatch import Delivery, Inbox, enabled as delivery_enabled
from knowledge_context import authorize_workspace
from local_agent import AgentPolicy
from local_inference import enabled as inference_enabled
from local_run_contracts import local_database
from offline_api import Bearer, rpc
from tool_registry import enabled as tools_enabled
from workflow_runtime import WorkflowPlan, enabled as workflow_enabled


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AgentPreset(Record):
    policy: AgentPolicy | None = None
    objective: str = Field(min_length=1, max_length=2000, repr=False)
    max_output: int = Field(strict=True, ge=1, le=512)


class Artifact(Record):
    studio: Literal["creative", "documents", "coding", "research", "data"]
    text: str = Field(min_length=1, max_length=12000, repr=False)


class Scope(Record):
    workspace_id: UUID
    kind: Literal["workflow", "artifact", "agent"]


class Page(Scope):
    operation: Literal["browse", "market"]
    offset: int = Field(default=0, ge=0, le=30000)


class History(Scope):
    operation: Literal["history"]
    id: UUID
    offset: int = Field(default=0, ge=0, le=300)


class Target(Scope):
    id: UUID
    revision: int = Field(strict=True, ge=0, le=100)


class Change(Target):
    operation: Literal["publish", "withdraw", "delete"]


class Asset(Target):
    project: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=1, max_length=100)
    content: WorkflowPlan | AgentPreset | Artifact

    @model_validator(mode="after")
    def match_kind(self):
        expected = {"workflow": WorkflowPlan, "agent": AgentPreset, "artifact": Artifact}
        if not isinstance(self.content, expected[self.kind]) or not self.title.strip() or not self.project.strip():
            raise ValueError("Invalid asset")
        if isinstance(self.content, AgentPreset) and (
                not self.content.objective.strip() or len(self.content.objective.encode()) > 2000):
            raise ValueError("Invalid preset")
        return self


class Save(Asset):
    operation: Literal["save"]


class Version(Asset):
    actor_id: UUID
    created_at: datetime
    published: bool


class Board(Scope):
    operation: Literal["board"]
    kind: Literal["artifact"]
    action: Literal["list","create","read","rename","add","remove","task","move","discard","share","withdraw","delete","propose","accept","dismiss"]
    replacement: str | None = Field(default=None, max_length=12000, repr=False)
    board: UUID | None = None
    revision: int | None = Field(default=None, ge=1)
    person: UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    item: UUID | None = None
    version: int | None = Field(default=None, ge=1, le=100)
    consent: bool = Field(default=False, strict=True)
    state: Literal["planned","active","done"] | None = None
    due: date | None = None


class BoardInfo(Record):
    id: UUID
    name: str
    owner_id: UUID
    revision: int


class BoardTask(Record):
    id: UUID
    title: str
    assigned: UUID
    state: Literal["planned","active","done"]
    due: date | None = None


class EditProposal(Record):
    id: UUID
    author: UUID
    artifact: UUID
    version: int
    proposer: UUID
    replacement: str = Field(max_length=12000, repr=False)
    created_at: datetime


class BoardView(Record):
    edits: list[EditProposal] | None = Field(default=None, max_length=12)
    workspace_id: UUID
    actor_id: UUID
    boards: list[BoardInfo] = Field(max_length=100)
    members: list[UUID] | None = Field(default=None, max_length=25)
    tasks: list[BoardTask] | None = Field(default=None, max_length=100)
    artifacts: list[Version] | None = Field(default=None, max_length=20)


Command = Annotated[Delivery | Board | Page | History | Change | Save, Field(discriminator="operation")]


def install_library_routes(app, credentials, authenticated_user, client):
    @app.post("/v1/library", response_model=list[Version] | BoardView | Inbox, response_model_exclude_none=True)
    async def library(body: Command, authorization: Bearer):
        origin, headers = credentials(authorization)
        available = workflow_enabled() and tools_enabled() if body.kind == "workflow" else inference_enabled()
        if not local_database(origin) or not available:
            raise HTTPException(404, "Local library unavailable")
        try:
            async with asyncio.timeout(10), client(origin) as upstream:
                actor = await authenticated_user(upstream, headers)
                await authorize_workspace(upstream, headers, body.workspace_id, actor)
                if isinstance(body, Delivery):
                    if not delivery_enabled():
                        raise HTTPException(404, "Unavailable")
                    inbox = await rpc(upstream, headers, "artifact_delivery", {
                        "p_workspace": str(body.workspace_id),
                        "p_command": body.model_dump(mode="json", exclude_none=True),
                    }, Inbox)
                    if not inbox.matches(body, actor):
                        raise HTTPException(502, "Invalid delivery scope")
                    return inbox
                if isinstance(body, Board):
                    view = await rpc(upstream, headers, "project_board", {
                        "p_workspace": str(body.workspace_id),
                        "p_command": body.model_dump(mode="json", exclude_none=True),
                    }, BoardView)
                    if (view.workspace_id != body.workspace_id or view.actor_id != actor
                            or body.action not in ("list","delete") and
                                (len(view.boards)!=1 or view.boards[0].id!=body.board or actor not in (view.members or []))
                            or any(actor not in (e.author, e.proposer) or
                                   e.author not in (view.members or []) or e.proposer not in (view.members or [])
                                   for e in view.edits or [])
                            or any(row.workspace_id!=body.workspace_id or row.kind!="artifact"
                                   or row.actor_id not in (view.members or []) for row in view.artifacts or [])):
                        raise HTTPException(502, "Invalid project scope")
                    return view
                rows = await rpc(upstream, headers, "workspace_library", {
                    "p_workspace": str(body.workspace_id),
                    "p_command": body.model_dump(mode="json", exclude={"workspace_id"}, exclude_none=True),
                }, list[Version])
                if len(rows) > 30 or any(
                    row.workspace_id != body.workspace_id or row.kind != body.kind
                    or (not row.published if body.operation == "market" else row.actor_id != actor)
                    or (not isinstance(body, Page) and row.id != body.id)
                    for row in rows
                ):
                    raise HTTPException(502, "Invalid library response")
                return rows
        except (TimeoutError, httpx.HTTPError, ValueError):
            raise HTTPException(503, "Library unavailable") from None
