"""Operator-pinned local model inventory. No dynamic origins or model paths."""
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    name: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._ /-]{0,95}$")
    revision: str = Field(pattern=r"^[a-zA-Z0-9._-]{1,80}$")
    engine: Literal["llama.cpp", "transformers"]
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    devices: list[Literal["cpu","cuda"]] = Field(min_length=1, max_length=2)
    max_output: int = Field(ge=1,le=512)


class Grant(Profile):
    workspaces: list[str] = Field(min_length=1, max_length=100, repr=False)

    @model_validator(mode="after")
    def unique(self):
        if (len(set(self.devices)) != len(self.devices)
                or len(set(self.workspaces)) != len(self.workspaces)
                or any(str(UUID(w)) != w for w in self.workspaces)):
            raise ValueError("Invalid local model scope")
        return self


class Inventory(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    profiles: list[Grant] = Field(max_length=32)  # Empty pinned inventory retires all deployments.

    @model_validator(mode="after")
    def distinct(self):
        if len(set(p.digest for p in self.profiles)) != len(self.profiles):
            raise ValueError("Duplicate artifact")
        return self


def unique(items):
    record = {}
    for key, value in items:
        if key in record:
            raise ValueError("Duplicate inventory key")
        record[key] = value
    return record


def configured():
    return "THINKFRAME_LOCAL_REGISTRY_FILE" in os.environ or "THINKFRAME_LOCAL_REGISTRY_SHA256" in os.environ


def approved_inventory() -> Inventory:
    if not configured():
        raise ValueError("No registered inventory")
    path = Path(os.environ.get("THINKFRAME_LOCAL_REGISTRY_FILE",""))
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise ValueError("Missing model inventory")
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw)>65536 or hashlib.sha256(raw).hexdigest()!=os.getenv("THINKFRAME_LOCAL_REGISTRY_SHA256"):
        raise ValueError("Local inventory changed")
    return Inventory.model_validate(json.loads(raw, object_pairs_hook=unique))


def inventory(workspace: UUID) -> list[Profile]:
    if not configured():
        return []
    rows=approved_inventory()
    return [Profile.model_validate(row.model_dump(exclude={"workspaces"}))
            for row in rows.profiles if str(workspace) in row.workspaces]


def permitted(profile: Profile) -> bool:
    return (profile.engine == os.getenv("THINKFRAME_LOCAL_ENGINE")
            and profile.digest == os.getenv("THINKFRAME_LOCAL_ARTIFACT_SHA256")
            and os.getenv("THINKFRAME_LOCAL_DEVICE","cpu") in profile.devices)


class LegacyRoute(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    mode: Literal["legacy"] = "legacy"
    alias: Literal["thinkframe-local"] = "thinkframe-local"


class RegisteredRoute(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    mode: Literal["registered"] = "registered"
    alias: str
    engine: Literal["llama.cpp","transformers"]
    artifact_digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    inventory_digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    revision: str = Field(pattern=r"^[a-zA-Z0-9._-]{1,80}$")
    device: Literal["cpu","cuda"]
    device_identity: str
    max_output: int = Field(ge=1,le=512)

    @model_validator(mode="after")
    def bound(self):
        if self.alias != route_alias(self.engine,self.artifact_digest,self.device,self.device_identity):
            raise ValueError("Local model route identity mismatch")
        return self


ModelRoute = Annotated[LegacyRoute | RegisteredRoute, Field(discriminator="mode")]
ROUTE = TypeAdapter(ModelRoute)
GPU_ID = re.compile(r"GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def route_alias(engine, digest, device, identity):
    if engine not in {"llama.cpp","transformers"} or not re.fullmatch(r"[0-9a-f]{64}",digest):
        raise ValueError("Invalid artifact identity")
    if not ((device=="cpu" and identity=="cpu") or
            (device=="cuda" and GPU_ID.fullmatch(identity) and identity!="GPU-00000000-0000-0000-0000-000000000000")):
        raise ValueError("Explicit local device identity required")
    return "thinkframe-local-"+digest+"-"+("llama" if engine=="llama.cpp" else "transformers")+"-"+identity


def deployment_identity():
    engine=os.environ["THINKFRAME_LOCAL_ENGINE"]
    digest=os.environ["THINKFRAME_LOCAL_ARTIFACT_SHA256"]
    device=os.getenv("THINKFRAME_LOCAL_DEVICE","cpu")
    identity="cpu" if device=="cpu" else os.environ["THINKFRAME_GPU_UUID"]
    return engine,digest,device,identity


def active_route(workspace: UUID, maximum: int = 1) -> ModelRoute:
    if not configured():
        return LegacyRoute()
    profiles=[p for p in inventory(workspace) if permitted(p) and maximum<=p.max_output]
    if len(profiles)!=1:
        raise ValueError("Local model unavailable for this workspace or output limit")
    engine,digest,device,identity=deployment_identity()
    return RegisteredRoute(alias=route_alias(engine,digest,device,identity),engine=engine,
        artifact_digest=digest,inventory_digest=os.environ["THINKFRAME_LOCAL_REGISTRY_SHA256"],
        revision=profiles[0].revision,device=device,device_identity=identity,max_output=profiles[0].max_output)


def wire_model(workspace: UUID | None = None, maximum: int = 1) -> str:
    if workspace is not None:
        return active_route(workspace,maximum).alias
    if not configured():
        return "thinkframe-local"
    return route_alias(*deployment_identity())


def specialist_identity():
    return {"alias":wire_model(),"inventory_digest":os.environ["THINKFRAME_LOCAL_REGISTRY_SHA256"] if configured() else None}



def eligible_deployment_routes():
    """Only advertise the approved workspaces of the one deployed listener.
    The worker never supplies a new artifact, device or endpoint from a job.
    """
    rows=approved_inventory()
    profiles=[p for p in rows.profiles if permitted(p)]
    if len(profiles)!=1:
        raise ValueError("No approved active deployment")
    profile=profiles[0]
    engine,digest,device,identity=deployment_identity()
    route=RegisteredRoute(alias=route_alias(engine,digest,device,identity),engine=engine,
        artifact_digest=digest,inventory_digest=os.environ["THINKFRAME_LOCAL_REGISTRY_SHA256"],
        revision=profile.revision,device=device,device_identity=identity,max_output=profile.max_output)
    return route,profile.workspaces
