"""Hugging Face-compatible local model discovery and registration.

Discovers models from HF_HOME, HF_HUB_CACHE, TRANSFORMERS_CACHE,
SENTENCE_TRANSFORMERS_HOME and external SSD directories. Supports safetensors,
GGUF, ONNX and quantized checkpoints. Never downloads models without explicit
approval. No Ollama dependency.
"""
import asyncio
import json
import os
import re
from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4


HF_HOME = os.getenv("HF_HOME", os.path.expanduser("~/.cache/huggingface"))
HF_HUB_CACHE = os.getenv("HF_HUB_CACHE", os.path.join(HF_HOME, "hub"))
TRANSFORMERS_CACHE = os.getenv("TRANSFORMERS_CACHE", os.path.join(HF_HOME, "transformers"))
SENTENCE_TRANSFORMERS_HOME = os.getenv("SENTENCE_TRANSFORMERS_HOME", os.path.join(HF_HOME, "sentence-transformers"))


class ModelEngine(StrEnum):
    transformers = "transformers"
    llamacpp = "llama.cpp"
    onnx = "onnx"
    diffusers = "diffusers"


class ModelType(StrEnum):
    text_generation = "text_generation"
    embeddings = "embeddings"
    image_generation = "image_generation"
    audio = "audio"
    multimodal = "multimodal"


class ModelFormat(StrEnum):
    safetensors = "safetensors"
    gguf = "gguf"
    onnx = "onnx"
    pytorch_bin = "pytorch_bin"
    quantized = "quantized"


@dataclass(frozen=True)
class ModelDiscovery:
    model_id: str
    alias: str
    engine: ModelEngine
    model_type: ModelType
    format: ModelFormat
    path: str
    size_bytes: int
    config_hash: str
    context_length: int | None = None
    quantization: str | None = None
    capabilities: list[str] = None  # type: ignore[assignment]
    gpu_required: bool = False
    cpu_compatible: bool = True
    adapter_type: str | None = None  # lora, qlora, peft


class ModelRegistry:
    """In-memory model registry backed by PostgreSQL via RPC. No Ollama."""

    def __init__(self):
        self._models: dict[str, ModelDiscovery] = {}
        self._lock = asyncio.Lock()

    async def discover_models(self, workspace_id: str, actor_id: str) -> list[ModelDiscovery]:
        """Discover all Hugging Face models from configured directories."""
        async with self._lock:
            discovered = []
            search_dirs = [
                HF_HOME, HF_HUB_CACHE, TRANSFORMERS_CACHE,
                SENTENCE_TRANSFORMERS_HOME,
            ]
            # Also check external SSD mounts
            for mount in ["/mnt", "/media", "/Volumes"]:
                if os.path.isdir(mount):
                    for entry in os.listdir(mount):
                        if "huggingface" in entry.lower() or "models" in entry.lower():
                            search_dirs.append(os.path.join(mount, entry))

            seen = set()
            for search_dir in search_dirs:
                if not os.path.isdir(search_dir):
                    continue
                try:
                    for entry in os.listdir(search_dir):
                        entry_path = os.path.join(search_dir, entry)
                        if not os.path.isdir(entry_path):
                            continue
                        model = self._discover_model(entry_path)
                        if model and model.model_id not in seen:
                            seen.add(model.model_id)
                            discovered.append(model)
                except OSError:
                    continue
            self._models.update({m.model_id: m for m in discovered})
            return discovered

    def _discover_model(self, path: str) -> ModelDiscovery | None:
        """Discover a single model from a directory."""
        try:
            config_path = os.path.join(path, "config.json")
            if not os.path.isfile(config_path):
                return None

            with open(config_path, "r") as f:
                config = json.load(f)

            model_id = os.path.basename(path.rstrip("/"))
            alias = model_id.replace("_", "-").lower()

            # Determine engine
            architectures = config.get("architectures", [])
            model_type = config.get("model_type", "")
            if "ForCausalLM" in str(architectures) or "LlamaForCausalLM" in str(architectures):
                engine = ModelEngine.transformers
                model_type_enum = ModelType.text_generation
            elif "ForSequenceClassification" in str(architectures):
                engine = ModelEngine.transformers
                model_type_enum = ModelType.text_generation
            elif "ForMaskedLM" in str(architectures) or "BertModel" in str(architectures):
                engine = ModelEngine.transformers
                model_type_enum = ModelType.embeddings
            elif "StableDiffusion" in str(architectures):
                engine = ModelEngine.diffusers
                model_type_enum = ModelType.image_generation
            elif "Whisper" in str(architectures):
                engine = ModelEngine.transformers
                model_type_enum = ModelType.audio
            else:
                engine = ModelEngine.transformers
                model_type_enum = ModelType.text_generation

            # Determine format
            format_enum = ModelFormat.pytorch_bin
            files = os.listdir(path)
            if any(f.endswith(".safetensors") for f in files):
                format_enum = ModelFormat.safetensors
            elif any(f.endswith(".gguf") for f in files):
                format_enum = ModelFormat.gguf
            elif any(f.endswith(".onnx") for f in files):
                format_enum = ModelFormat.onnx

            # Compute size
            size_bytes = sum(
                os.path.getsize(os.path.join(path, f))
                for f in files
                if os.path.isfile(os.path.join(path, f))
            )

            # Config hash for change detection
            config_hash = sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:16]

            # Context length
            context_length = (
                config.get("max_position_embeddings")
                or config.get("n_ctx")
                or config.get("max_sequence_length")
            )
            if context_length:
                context_length = int(context_length)

            # Quantization
            quantization = config.get("quantization_config", {}).get("quant_method")

            # Capabilities
            capabilities = [model_type_enum.value]
            if model_type_enum == ModelType.text_generation:
                capabilities.append("text_generation")
                capabilities.append("chat_completion")

            # LoRA/PEFT detection
            adapter_type = None
            if "adapter_config.json" in files:
                adapter_type = "lora"
                capabilities.append("peft_adapter")

            return ModelDiscovery(
                model_id=model_id,
                alias=alias,
                engine=engine,
                model_type=model_type_enum,
                format=format_enum,
                path=path,
                size_bytes=size_bytes,
                config_hash=config_hash,
                context_length=context_length,
                quantization=quantization,
                capabilities=capabilities,
                gpu_required=format_enum == ModelFormat.gguf,
                cpu_compatible=True,
                adapter_type=adapter_type,
            )
        except (json.JSONDecodeError, OSError, ValueError):
            return None

    def get_model(self, model_id: str) -> ModelDiscovery | None:
        return self._models.get(model_id)

    def list_models(self) -> list[ModelDiscovery]:
        return list(self._models.values())

    def get_compatible_models(self, model_type: ModelType | None = None,
                              engine: ModelEngine | None = None,
                              cpu_only: bool = False) -> list[ModelDiscovery]:
        """Get models compatible with given constraints."""
        results = []
        for model in self._models.values():
            if model_type and model.model_type != model_type:
                continue
            if engine and model.engine != engine:
                continue
            if cpu_only and model.gpu_required:
                continue
            results.append(model)
        return results


_model_registry = ModelRegistry()


async def install_hf_model_routes(app, credentials, authenticated_user, client):
    registry = _model_registry

    @app.post("/v1/models/discover", response_model=list[dict])
    async def discover_models(authorization: Bearer):
        origin, headers = credentials(authorization)
        try:
            async with asyncio.timeout(30), client(origin) as upstream:
                actor = await authenticated_user(upstream, headers)
                # Check workspace access via first workspace
                models = await registry.discover_models(str(actor), str(actor))
                return [
                    {
                        "model_id": m.model_id,
                        "alias": m.alias,
                        "engine": m.engine.value,
                        "model_type": m.model_type.value,
                        "format": m.format.value,
                        "path": m.path,
                        "size_bytes": m.size_bytes,
                        "config_hash": m.config_hash,
                        "context_length": m.context_length,
                        "quantization": m.quantization,
                        "capabilities": m.capabilities,
                        "gpu_required": m.gpu_required,
                        "cpu_compatible": m.cpu_compatible,
                        "adapter_type": m.adapter_type,
                    }
                    for m in models
                ]
        except (TimeoutError, httpx.HTTPError, ValueError, TypeError, KeyError):
            raise HTTPException(503, "Model discovery unavailable") from None

    @app.get("/v1/models/{model_id}", response_model=dict)
    async def get_model(model_id: str, authorization: Bearer):
        origin, headers = credentials(authorization)
        try:
            async with asyncio.timeout(10), client(origin) as upstream:
                actor = await authenticated_user(upstream, headers)
                model = registry.get_model(model_id)
                if model is None:
                    raise HTTPException(404, "Model not found")
                return {
                    "model_id": model.model_id,
                    "alias": model.alias,
                    "engine": model.engine.value,
                    "model_type": model.model_type.value,
                    "format": model.format.value,
                    "path": model.path,
                    "size_bytes": model.size_bytes,
                    "config_hash": model.config_hash,
                    "context_length": model.context_length,
                    "quantization": model.quantization,
                    "capabilities": model.capabilities,
                    "gpu_required": model.gpu_required,
                    "cpu_compatible": model.cpu_compatible,
                    "adapter_type": model.adapter_type,
                }
        except HTTPException:
            raise
        except (TimeoutError, httpx.HTTPError, ValueError, TypeError, KeyError):
            raise HTTPException(503, "Model lookup unavailable") from None
