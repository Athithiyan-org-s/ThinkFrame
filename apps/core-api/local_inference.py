"""Bounded operator-provisioned local model adapter; never a hosted-provider fallback."""
import asyncio
import json
import os
from pathlib import Path
from typing import Literal
from uuid import UUID

import httpx
from pydantic import BaseModel, ConfigDict, Field
from local_registry import ModelRoute, active_route, wire_model
from provider_contracts import Message

ORIGIN = "http://127.0.0.1:8040"
MODEL = "thinkframe-local"


class LocalChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workspace_id: UUID
    messages: list[Message] = Field(min_length=1, max_length=16)
    max_output_tokens: int = Field(strict=True, ge=1, le=512, default=256)


class LocalChatResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: Literal["thinkframe-local"] = MODEL
    text: str = Field(min_length=1, max_length=32768, repr=False)
    finish_reason: Literal["stop", "length"]
    prompt_tokens: int = Field(ge=0, le=4096)
    completion_tokens: int = Field(ge=1, le=512)
    cost_status: Literal["local_no_provider_charge"] = "local_no_provider_charge"


class LocalUnavailable(Exception):
    pass


def enabled():
    return os.getenv("THINKFRAME_LOCAL_INFERENCE_ENABLED") == "true"


def model_token():
    # Read at most one bounded secret; never return this value to a caller.
    try:
        with Path(os.environ["THINKFRAME_LOCAL_MODEL_TOKEN_FILE"]).open("rb") as stream:
            raw=stream.read(259)
        if len(raw)>258:
            raise ValueError
        key=raw.decode("ascii").strip()
        if not 32<=len(key)<=256 or any(not c.isalnum() and c not in "-_" for c in key):
            raise ValueError
        return key
    except (OSError,KeyError,ValueError):
        raise LocalUnavailable("LOCAL_CONFIGURATION_UNAVAILABLE") from None


async def require_listener(client, alias, key):
    """Confirm the registered alias before sending any workspace text."""
    if alias == MODEL:
        return 4096
    engine = os.getenv("THINKFRAME_LOCAL_ENGINE")
    endpoint = "/v1/models" if engine == "llama.cpp" else "/health"
    async with asyncio.timeout(3), client.stream("GET",endpoint,headers={
        "Authorization":"Bearer "+key,"Accept-Encoding":"identity",
    }) as response:
        if response.status_code != 200:
            raise LocalUnavailable("LOCAL_PROFILE_UNAVAILABLE")
        raw = bytearray()
        async for chunk in response.aiter_bytes():
            if len(raw) + len(chunk) > 65536:
                raise LocalUnavailable("LOCAL_PROFILE_UNAVAILABLE")
            raw.extend(chunk)
    data = json.loads(raw)
    if engine == "llama.cpp":
        entries = data.get("data")
        matched = isinstance(entries,list) and len(entries)==1 and entries[0].get("id")==alias
    else:
        matched = data.get("status")=="ok" and data.get("model")==alias
    if not matched:
        raise LocalUnavailable("LOCAL_PROFILE_UNAVAILABLE")
    # llama-server runs with at most 4096 tokens per slot. Limit this by
    # training context as well. Transformers reports the loaded engine limit.
    context=entries[0].get("meta",{}).get("n_ctx_train") if engine=="llama.cpp" else data.get("context")
    if type(context) is not int or context<128:
        raise LocalUnavailable("LOCAL_CONTEXT_UNAVAILABLE")
    return min(context,4096)


class LocalInference:
    def __init__(self):
        slots = os.getenv("THINKFRAME_LOCAL_INFERENCE_SLOTS", "1")
        self.capacity = asyncio.Semaphore(2 if slots == "2" else 1)

    async def health(self) -> Literal["disabled","ready","unavailable"]:
        if not enabled():
            return "disabled"
        return "ready" if await self.listener_context() else "unavailable"

    async def listener_context(self) -> int | None:
        if not enabled():
            return None
        try:
            alias=wire_model()
            key=model_token()
            async with asyncio.timeout(3),httpx.AsyncClient(
                base_url=ORIGIN,trust_env=False,follow_redirects=False,timeout=2) as client:
                context=await require_listener(client,alias,key)
                async with client.stream("GET","/health",headers={
                    "Authorization":"Bearer "+key,"Accept-Encoding":"identity",
                }) as response:
                    if response.status_code!=200:
                        return None
                    raw=bytearray()
                    async for chunk in response.aiter_bytes():
                        if len(raw)+len(chunk)>4096:
                            return None
                        raw.extend(chunk)
                result=json.loads(raw)
                if isinstance(result,dict) and result.get("status")=="ok" and result.get("model",alias)==alias:
                    return context
        except (LocalUnavailable,TimeoutError,httpx.HTTPError,ValueError,TypeError,KeyError,AttributeError,RecursionError):
            pass
        return None

    async def execute(self, request: LocalChatRequest, *, expected_route: ModelRoute | None = None, reauthorize=None):
        if not enabled():
            raise LocalUnavailable("LOCAL_DISABLED")
        if sum(len(m.content.encode("utf-8")) for m in request.messages) > 8192:
            raise LocalUnavailable("LOCAL_CONTEXT_EXCEEDED")
        if not any(m.role == "user" for m in request.messages):
            raise LocalUnavailable("LOCAL_INVALID_REQUEST")
        try:
            route = active_route(request.workspace_id,request.max_output_tokens)
            if expected_route is not None and route != expected_route:
                raise LocalUnavailable("LOCAL_ROUTE_CHANGED")
            alias = route.alias
        except (ValueError, OSError, KeyError, RecursionError):
            raise LocalUnavailable("LOCAL_MODEL_RESTRICTED") from None
        # Operator-provisioned secret, not a provider API key or user input.
        key=model_token()
        try:
            async with asyncio.timeout(60), self.capacity, httpx.AsyncClient(
                base_url=ORIGIN, trust_env=False, follow_redirects=False,
                timeout=httpx.Timeout(60, connect=2)) as client:
                context=await require_listener(client,alias,key)
                if request.max_output_tokens>=context:
                    raise LocalUnavailable("LOCAL_CONTEXT_EXCEEDED")
                if reauthorize is not None:
                    await reauthorize()
                if active_route(request.workspace_id,request.max_output_tokens)!=route:
                    raise LocalUnavailable("LOCAL_ROUTE_CHANGED")
                async with client.stream("POST", "/v1/chat/completions", headers={
                    "Authorization": "Bearer " + key, "Accept-Encoding": "identity",
                }, json={
                    "model": alias, "messages": [m.model_dump() for m in request.messages],
                    "max_tokens": request.max_output_tokens, "stream": False, "n": 1,
                    "cache_prompt": False,
                }) as response:
                    if response.status_code != 200:
                        raise LocalUnavailable("LOCAL_MODEL_UNAVAILABLE")
                    raw = bytearray()
                    async for chunk in response.aiter_bytes():
                        if len(raw) + len(chunk) > 256 * 1024:
                            raise LocalUnavailable("LOCAL_RESPONSE_LIMIT")
                        raw.extend(chunk)
                value = json.loads(raw)
                choices = value["choices"]
                usage = value["usage"]
                if value.get("model") != alias or len(choices) != 1:
                    raise ValueError
                choice = choices[0]
                message = choice["message"]
                if message.get("role") != "assistant" or message.get("tool_calls") or message.get("function_call"):
                    raise ValueError
                if type(usage["completion_tokens"]) is not int or not 1 <= usage["completion_tokens"] <= request.max_output_tokens:
                    raise ValueError
                if type(usage["prompt_tokens"]) is not int or usage["prompt_tokens"] + usage["completion_tokens"] > context:
                    raise ValueError
                return LocalChatResult(text=message["content"], finish_reason=choice["finish_reason"],
                    prompt_tokens=usage["prompt_tokens"], completion_tokens=usage["completion_tokens"])
        except (TimeoutError, httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            raise LocalUnavailable("LOCAL_MODEL_UNAVAILABLE") from None


class BoundLocalInference:
    """Reuse the worker's semaphore while pinning every call to the saved route."""
    def __init__(self,runtime,route,reauthorize=None):
        self.runtime=runtime
        self.route=route
        self.reauthorize=reauthorize

    async def execute(self,request):
        return await self.runtime.execute(request,expected_route=self.route,reauthorize=self.reauthorize)
