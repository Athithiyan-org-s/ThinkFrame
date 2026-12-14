"""Caller-scoped submission, read, and cancellation of durable pure-tool workflows."""
import asyncio
import os
import re
from local_run_contracts import local_database
from redis_coordination import signal_job
from typing import Annotated, Literal
from uuid import UUID
from datetime import datetime

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from durable_worker import DurableJob
from knowledge_context import authorize_workspace
from local_agent import SPECIALTIES
from offline_api import Bearer, rpc
from workflow_runtime import WorkflowPlan, enabled
from neural_media import NeuralCommand, NeuralView, execute_neural
from media_render_contracts import RenderCommand, RenderRow
from tool_registry import CAPABILITIES, ToolCapability, ToolName, enabled as tools_enabled


class Submit(WorkflowPlan):
    operation: Literal["submit"]
    workspace_id: UUID
    id: UUID


class ReadCancel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["read","cancel"]
    workspace_id: UUID
    id: UUID


class ListRuns(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["list"]
    workspace_id: UUID


class ProgressRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["progress"]
    workspace_id: UUID
    id: UUID


class StepActivity(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,39}$")
    tool: ToolName
    state: Literal["pending","completed","skipped","unavailable"]


class Progress(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_id: UUID
    actor_id: UUID
    id: UUID
    state: Literal["queued","running","succeeded","failed","cancelled","reconciliation_required"]
    attempt: int = Field(ge=0, le=5)
    nodes: list[StepActivity] = Field(min_length=1, max_length=8)


class CatalogRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["catalog"]
    workspace_id: UUID


class MediaList(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["media_list"]
    workspace_id: UUID


class MediaReserve(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["media_reserve"]
    workspace_id: UUID
    title: str = Field(min_length=1, max_length=120)
    mime: Literal["image/png","image/jpeg","image/webp","image/bmp","audio/wav","audio/mpeg","audio/aiff","audio/flac","audio/ogg","audio/mp4","video/mp4","video/webm","video/quicktime","video/x-matroska","text/vtt","application/x-subrip"]


class MediaItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_id: UUID
    actor_id: UUID
    title: str = Field(min_length=1, max_length=120)
    created_at: datetime
    path: str = Field(pattern=r"^[0-9a-f-]{36}/[0-9a-f-]{36}/[0-9a-f-]{36}[.](png|jpg|webp|bmp|mp4|webm|mov|mkv|wav|mp3|aiff|flac|ogg|m4a|srt|vtt)$")


class SpeechCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["speech"]
    workspace_id: UUID
    action: Literal["submit","list","cancel","erase"]
    id: UUID | None = None
    path: str | None = Field(default=None,pattern=r"^[a-f0-9-]{36}/[a-f0-9-]{36}/[a-f0-9-]{36}\.(wav|aiff|mp3|flac|ogg|m4a|mp4|mov|webm|mkv)$")
    consent: bool = Field(default=False,strict=True)


class SpeechJob(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: UUID
    workspace_id: UUID
    actor_id: UUID
    path: str = Field(pattern=r"^[a-f0-9-]{36}/[a-f0-9-]{36}/[a-f0-9-]{36}\.(wav|aiff|mp3|flac|ogg|m4a|mp4|mov|webm|mkv)$")
    model: str = Field(pattern=r"^[a-f0-9]{64}$")
    state: Literal["queued","running","succeeded","failed","cancelled","reconciliation_required"]
    expires_at: datetime
    text: str | None = Field(max_length=4096,repr=False)


class WorkflowTemplate(WorkflowPlan):
    id: Literal["text-summary", "json-inventory"]
    title: str = Field(min_length=1, max_length=80)
    version: Literal[1] = 1


class CapabilityCatalog(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_id: UUID
    tools: list[ToolCapability]
    templates: list[WorkflowTemplate]
    local_specialties: dict[str, str]


TEMPLATES = [
    WorkflowTemplate(id="text-summary", title="Fingerprint text statistics", plan=[
        {"id": "measure", "tool": "text_stats", "input": ""},
        {"id": "digest", "tool": "sha256", "from_node": "measure"},
    ]),
    WorkflowTemplate(id="json-inventory", title="Top-level JSON keys", plan=[
        {"id": "fields", "tool": "json_keys", "input": "{}"},
    ]),
]


class CancelStatus(BaseModel):
    status: Literal["CANCEL_REQUESTED","CANCELLED","SUCCEEDED","FAILED","RECONCILIATION_REQUIRED"]


Command = Annotated[ProgressRequest | NeuralCommand | RenderCommand | SpeechCommand | Submit | ReadCancel | ListRuns | CatalogRequest | MediaList | MediaReserve, Field(discriminator="operation")]


def install_workflow_routes(app,credentials,authenticated_user,client):
    @app.post("/v1/workflows",response_model=NeuralView | Progress | DurableJob | list[DurableJob] | CancelStatus | CapabilityCatalog | list[MediaItem] | list[SpeechJob] | list[RenderRow],
              response_model_exclude_none=False)
    async def workflow(body: Command,authorization: Bearer):
        if not enabled() or not tools_enabled():
            raise HTTPException(404,"NOT_FOUND")
        origin,headers=credentials(authorization)
        params={"p_workspace":str(body.workspace_id)}
        try:
            async with asyncio.timeout(10),client(origin) as upstream:
                actor=await authenticated_user(upstream,headers)
                if isinstance(body, ProgressRequest):
                    await authorize_workspace(upstream, headers, body.workspace_id, actor)
                    activity = await rpc(upstream,headers,"workflow_activity",
                                         {**params,"p_id":str(body.id)}, Progress)
                    if ((activity.workspace_id,activity.actor_id,activity.id)!=(body.workspace_id,actor,body.id)
                            or len(set(item.id for item in activity.nodes))!=len(activity.nodes)):
                        raise HTTPException(502,"Invalid workflow activity")
                    return activity
                if isinstance(body,NeuralCommand):
                    if not local_database(origin) or os.getenv("THINKFRAME_MEDIA_STORAGE_ENABLED")!="true":
                        raise HTTPException(404,"Local media storage unavailable")
                    await authorize_workspace(upstream,headers,body.workspace_id,actor)
                    return await execute_neural(body,upstream,headers,actor)
                if isinstance(body,RenderCommand):
                    if not local_database(origin) or os.getenv("THINKFRAME_MEDIA_STORAGE_ENABLED")!="true":
                        raise HTTPException(404,"Local media rendering unavailable")
                    await authorize_workspace(upstream,headers,body.workspace_id,actor)
                    rows=await rpc(upstream,headers,"media_render_jobs",{
                        **params,"p_id":str(body.id) if body.id else None,"p_action":body.action,
                        "p_design":body.design.model_dump(mode="json") if body.design else None,
                        "p_consent":body.consent},list[RenderRow])
                    if (len(rows)>20 or len({row.id for row in rows})!=len(rows)
                            or any(row.workspace_id!=body.workspace_id or row.actor_id!=actor
                                   or (body.action!="read" and row.artifact is not None) for row in rows)
                            or body.action in ("submit","read") and (len(rows)!=1 or rows[0].id!=body.id)):
                        raise HTTPException(502,"Invalid media render scope")
                    if body.action=="submit":
                        if rows[0].mime!=("image/bmp" if body.design.kind=="graphic" else "audio/wav"):
                            raise HTTPException(502,"Invalid media render type")
                        await signal_job()
                    if body.action=="read" and rows[0].state=="succeeded" and rows[0].artifact is None:
                        raise HTTPException(502,"Missing retained artifact")
                    return rows
                if isinstance(body, SpeechCommand):
                    if not local_database(origin) or os.getenv("THINKFRAME_MEDIA_STORAGE_ENABLED")!="true":
                        raise HTTPException(404, "Speech storage unavailable")
                    await authorize_workspace(upstream, headers, body.workspace_id, actor)
                    digest = os.getenv("THINKFRAME_SPEECH_DIGEST","")
                    prefix = f"{body.workspace_id}/{actor}/"
                    if body.action=="submit":
                        if (os.getenv("THINKFRAME_LOCAL_SPEECH")!="true"
                                or os.getenv("THINKFRAME_SPEECH_WORKSPACE")!=str(body.workspace_id)
                                or not re.fullmatch("[0-9a-f]{64}",digest)):
                            raise HTTPException(404,"Speech unavailable")
                        if not body.path or not body.path.startswith(prefix) or not body.consent:
                            raise HTTPException(403,"Private audio and explicit consent required")
                    rows=await rpc(upstream,headers,"speech_jobs",{
                        **params,"p_id":str(body.id) if body.id else None, "p_action":body.action,
                        "p_path":body.path,"p_model":digest if body.action=="submit" else None,
                        "p_consent":body.consent},list[SpeechJob])
                    if (len(rows)>20 or len({row.id for row in rows})!=len(rows)
                            or any(row.actor_id!=actor or row.workspace_id!=body.workspace_id
                                   or not row.path.startswith(prefix) or row.text is not None and row.state!="succeeded"
                                   for row in rows)):
                        raise HTTPException(502,"Invalid speech history")
                    if body.action=="submit":
                        if not any((row.id,row.path,row.model)==(body.id,body.path,digest) for row in rows):
                            raise HTTPException(502,"Invalid speech submission")
                        await signal_job()
                    return rows
                if isinstance(body, (MediaList, MediaReserve)):
                    if os.getenv("THINKFRAME_MEDIA_STORAGE_ENABLED") != "true":
                        raise HTTPException(404, "Media storage disabled")
                    await authorize_workspace(upstream, headers, body.workspace_id, actor)
                    title = extension = None
                    if isinstance(body, MediaReserve):
                        title = body.title.strip()
                        extension = {"image/jpeg":"jpg","audio/mpeg":"mp3","audio/mp4":"m4a","video/quicktime":"mov",
                            "video/x-matroska":"mkv","application/x-subrip":"srt"}.get(body.mime,body.mime.split("/")[1])
                    items = await rpc(upstream, headers, "media_library",
                                      {**params, "p_title":title, "p_extension":extension}, list[MediaItem])
                    if (len(items)>20 or (extension and len(items)!=1) or any(
                            item.actor_id!=actor or item.workspace_id!=body.workspace_id or
                            not item.path.startswith(f"{body.workspace_id}/{actor}/") or
                            (extension and not item.path.endswith("."+extension)) for item in items)):
                        raise HTTPException(502, "Invalid media scope")
                    return items
                if isinstance(body, CatalogRequest):
                    await authorize_workspace(upstream, headers, body.workspace_id, actor)
                    return CapabilityCatalog(
                        workspace_id=body.workspace_id,
                        templates=TEMPLATES, tools=[v for v in CAPABILITIES.values() if v.name!="render_media"],
                        local_specialties=(SPECIALTIES if os.getenv("THINKFRAME_LOCAL_INFERENCE_ENABLED") == "true" else {}),
                    )
                if isinstance(body,ListRuns):
                    data=await rpc(upstream,headers,"list_tool_workflows",params,list[DurableJob])
                    if len(data)>10 or len({j.id for j in data})!=len(data) or any(
                        j.id!=j.resource_id or j.workspace_id!=body.workspace_id
                        or j.actor_id!=actor or j.kind!="workflow_run" for j in data):
                        raise HTTPException(502,"Invalid workflow history")
                    return data
                params["p_id"]=str(body.id)
                if isinstance(body,Submit):
                    if any(n.tool=="render_media" for n in body.plan):
                        raise HTTPException(400,"Use the private media render operation")
                    data=await rpc(upstream,headers,"submit_tool_workflow",
                        {**params,"p_plan":[n.model_dump(exclude_none=True) for n in body.plan]},DurableJob)
                else:
                    data=await rpc(upstream,headers,"read_tool_workflow",params,DurableJob)
                if (data.id,data.resource_id,data.workspace_id,data.actor_id,data.kind)!=(
                    body.id,body.id,body.workspace_id,actor,"workflow_run"):
                    raise HTTPException(502,"Invalid workflow scope")
                if body.operation=="cancel":
                    value=await rpc(upstream,headers,"cancel_durable_job",params,str)
                    if value not in {"CANCEL_REQUESTED","CANCELLED","SUCCEEDED","FAILED","RECONCILIATION_REQUIRED"}:
                        raise HTTPException(502,"Invalid cancellation result")
                    return CancelStatus(status=value)
                return data
        except (TimeoutError,httpx.HTTPError,ValueError,TypeError,KeyError):
            raise HTTPException(503,"Workflow service unavailable") from None
