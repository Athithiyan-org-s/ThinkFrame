"""Operator-pinned local model inventory. No dynamic origins or model paths."""
import hashlib
import json
import os
from pathlib import Path
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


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
    profiles: list[Grant] = Field(min_length=1,max_length=32)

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


def inventory(workspace: UUID) -> list[Profile]:
    if not configured():
        return []
    path = Path(os.environ.get("THINKFRAME_LOCAL_REGISTRY_FILE",""))
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise ValueError("Missing model inventory")
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw)>65536 or hashlib.sha256(raw).hexdigest()!=os.getenv("THINKFRAME_LOCAL_REGISTRY_SHA256"):
        raise ValueError("Local inventory changed")
    rows = Inventory.model_validate(json.loads(raw, object_pairs_hook=unique))
    return [Profile.model_validate(row.model_dump(exclude={"workspaces"}))
            for row in rows.profiles if str(workspace) in row.workspaces]


def permitted(profile: Profile) -> bool:
    return (profile.engine == os.getenv("THINKFRAME_LOCAL_ENGINE")
            and profile.digest == os.getenv("THINKFRAME_LOCAL_ARTIFACT_SHA256")
            and os.getenv("THINKFRAME_LOCAL_DEVICE","cpu") in profile.devices)


def wire_model(workspace: UUID | None = None, maximum: int = 1) -> str:
    if not configured():
        return "thinkframe-local"
    if workspace is not None and not any(permitted(p) and maximum<=p.max_output for p in inventory(workspace)):
        raise ValueError("Local model unavailable for this workspace or output limit")
    return "thinkframe-local-" + os.environ["THINKFRAME_LOCAL_ARTIFACT_SHA256"]
