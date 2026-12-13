"""Local, versioned project assets. Template installation only copies data."""
import asyncio
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

from knowledge_context import authorize_workspace
from local_inference import enabled as inference_enabled
from local_run_contracts import local_database
from offline_api import Bearer, rpc
from tool_registry import enabled as tools_enabled
from workflow_runtime import WorkflowPlan, enabled as workflow_enabled


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AgentPreset(Record):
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


Command = Annotated[Page | History | Change | Save, Field(discriminator="operation")]


def install_library_routes(app, credentials, authenticated_user, client):
    @app.post("/v1/library", response_model=list[Version], response_model_exclude_none=True)
    async def library(body: Command, authorization: Bearer):
        origin, headers = credentials(authorization)
        available = workflow_enabled() and tools_enabled() if body.kind == "workflow" else inference_enabled()
        if not local_database(origin) or not available:
            raise HTTPException(404, "Local library unavailable")
        try:
            async with asyncio.timeout(10), client(origin) as upstream:
                actor = await authenticated_user(upstream, headers)
                await authorize_workspace(upstream, headers, body.workspace_id, actor)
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
