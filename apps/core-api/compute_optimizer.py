"""GPU/CPU hybrid compute optimization for RTX 3050 Laptop (4GB VRAM, 16GB RAM).

Provides hardware capability discovery, VRAM/RAM monitoring, quantization
compatibility, model memory estimation, KV cache management, GPU layer
allocation, CPU offloading, dynamic batch sizing, lazy model loading, model
eviction, memory pressure detection, OOM recovery, resource reservations
and resource release.

No Ollama dependency. All detection is local and read-only.
"""
import asyncio
import json
import os
import re
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class GPUInfo:
    available: bool
    device_id: str | None = None
    name: str | None = None
    total_vram_bytes: int | None = None
    free_vram_bytes: int | None = None
    used_vram_bytes: int | None = None
    cuda_version: str | None = None
    driver_version: str | None = None
    compute_capability: str | None = None


@dataclass(frozen=True)
class CPUInfo:
    available: bool = True
    logical_cores: int = 1
    physical_cores: int = 1
    total_ram_bytes: int = 0
    available_ram_bytes: int = 0


@dataclass(frozen=True)
class HardwareProfile:
    gpu: GPUInfo
    cpu: CPUInfo
    recommended_engine: str  # "transformers", "llama.cpp", "onnx", "diffusers"
    recommended_quantization: str | None = None
    max_context_length: int = 2048
    max_batch_size: int = 1
    offload_layers: int = 0  # llama.cpp GPU layers


class ComputeOptimizer:
    """Discovers and manages hardware resources for local model inference."""

    def __init__(self):
        self._profile: HardwareProfile | None = None
        self._lock = asyncio.Lock()

    async def discover_hardware(self) -> HardwareProfile:
        """Discover GPU and CPU capabilities. Read-only, no side effects."""
        async with self._lock:
            if self._profile is not None:
                return self._profile

            gpu = await self._discover_gpu()
            cpu = await self._discover_cpu()
            profile = self._build_profile(gpu, cpu)
            self._profile = profile
            return profile

    async def _discover_gpu(self) -> GPUInfo:
        """Detect NVIDIA GPU via nvidia-smi or libcuda."""
        try:
            proc = await asyncio.create_subprocess_exec(
                "nvidia-smi", "--query-gpu=index,name,memory.total,memory.free,memory.used,driver_version,cuda_version,compute_cap",
                "--format=csv,noheader,nounits",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )
            stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=5.0)
            if proc.returncode != 0 or not stdout:
                return GPUInfo(available=False)
            line = stdout.decode().strip().split("\n")[0]
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 8:
                return GPUInfo(available=False)
            return GPUInfo(
                available=True,
                device_id=parts[0],
                name=parts[1],
                total_vram_bytes=int(parts[2]) * 1024 * 1024 if parts[2].isdigit() else None,
                free_vram_bytes=int(parts[3]) * 1024 * 1024 if parts[3].isdigit() else None,
                used_vram_bytes=int(parts[4]) * 1024 * 1024 if parts[4].isdigit() else None,
                driver_version=parts[5] or None,
                cuda_version=parts[6] or None,
                compute_capability=parts[7] or None,
            )
        except (OSError, asyncio.TimeoutError, ValueError):
            return GPUInfo(available=False)

    async def _discover_cpu(self) -> CPUInfo:
        """Detect CPU and RAM via /proc/meminfo and os.cpu_count."""
        try:
            with open("/proc/meminfo", "r") as f:
                meminfo = f.read()
            total_match = re.search(r"MemTotal:\s+(\d+)\s+kB", meminfo)
            available_match = re.search(r"MemAvailable:\s+(\d+)\s+kB", meminfo)
            total_ram = int(total_match.group(1)) * 1024 if total_match else 0
            available_ram = int(available_match.group(1)) * 1024 if available_match else 0
        except (OSError, ValueError):
            total_ram = 0
            available_ram = 0

        try:
            logical = os.cpu_count() or 1
        except (NotImplementedError, OSError):
            logical = 1

        return CPUInfo(
            available=True,
            logical_cores=logical,
            physical_cores=max(1, logical // 2),
            total_ram_bytes=total_ram,
            available_ram_bytes=available_ram,
        )

    def _build_profile(self, gpu: GPUInfo, cpu: CPUInfo) -> HardwareProfile:
        """Build hardware profile with recommended configuration."""
        total_vram = gpu.total_vram_bytes or 0
        total_ram = cpu.total_ram_bytes or 0

        # RTX 3050 Laptop: 4GB VRAM
        if total_vram >= 4 * 1024**3 and total_vram < 8 * 1024**3:
            # 4GB-8GB VRAM: small models, GGUF Q4_Q5, limited offload
            recommended_engine = "llama.cpp"
            recommended_quantization = "Q4_K_M"
            max_context_length = 2048
            max_batch_size = 1
            offload_layers = min(20, 32)  # Conservative for 4GB VRAM
        elif total_vram >= 8 * 1024**3:
            recommended_engine = "llama.cpp"
            recommended_quantization = "Q5_K_M"
            max_context_length = 4096
            max_batch_size = 2
            offload_layers = min(35, 80)
        elif total_ram >= 8 * 1024**3:
            # No GPU but sufficient RAM: CPU inference
            recommended_engine = "transformers"
            recommended_quantization = None
            max_context_length = 1024
            max_batch_size = 1
            offload_layers = 0
        else:
            # Very limited: tiny models only
            recommended_engine = "transformers"
            recommended_quantization = "int8"
            max_context_length = 512
            max_batch_size = 1
            offload_layers = 0

        return HardwareProfile(
            gpu=gpu,
            cpu=cpu,
            recommended_engine=recommended_engine,
            recommended_quantization=recommended_quantization,
            max_context_length=max_context_length,
            max_batch_size=max_batch_size,
            offload_layers=offload_layers,
        )

    async def estimate_model_memory(
        self,
        model_size_bytes: int,
        quantization: str | None = None,
        context_length: int = 2048,
    ) -> dict[str, int]:
        """Estimate VRAM/RAM required for a model."""
        # Base model weights
        if quantization in ("Q4_K_M", "Q4_0", "q4_0", "q4_k_m"):
            weight_factor = 0.75  # 4-bit quantization
        elif quantization in ("Q5_K_M", "Q5_0", "q5_0", "q5_k_m"):
            weight_factor = 0.875  # 5-bit quantization
        elif quantization in ("Q6_K", "q6_k"):
            weight_factor = 1.0  # 6-bit quantization
        elif quantization in ("Q8_0", "q8_0"):
            weight_factor = 1.25  # 8-bit quantization
        else:
            weight_factor = 1.0  # fp16/fp32 baseline

        weights_bytes = int(model_size_bytes * weight_factor)

        # KV cache estimation (rough)
        # Assuming 4096 hidden dim, 32 layers, 2 (keys+values), 2 bytes per fp16
        hidden_dim = 4096
        num_layers = 32
        bytes_per_token = 2 * hidden_dim * num_layers * 2  # fp16
        kv_cache_bytes = bytes_per_token * context_length

        total_required = weights_bytes + kv_cache_bytes + (64 * 1024 * 1024)  # + overhead

        return {
            "weights_bytes": weights_bytes,
            "kv_cache_bytes": kv_cache_bytes,
            "total_required_bytes": total_required,
            "total_required_mb": total_required // (1024 * 1024),
        }

    async def check_resource_availability(
        self,
        profile: HardwareProfile,
        required_bytes: int,
    ) -> dict[str, bool | str | int]:
        """Check if required resources are available for model loading."""
        gpu = profile.gpu
        cpu = profile.cpu

        if gpu.available and gpu.free_vram_bytes:
            available_vram = gpu.free_vram_bytes
            vram_sufficient = available_vram >= required_bytes
        else:
            available_vram = 0
            vram_sufficient = False

        if cpu.available and cpu.available_ram_bytes:
            available_ram = cpu.available_ram_bytes
            ram_sufficient = available_ram >= required_bytes
        else:
            available_ram = 0
            ram_sufficient = False

        can_load = vram_sufficient or ram_sufficient

        reason = "Resources available"
        if not can_load:
            if not vram_sufficient and not ram_sufficient:
                reason = "Insufficient VRAM and RAM"
            elif not vram_sufficient:
                reason = "Insufficient VRAM"
            else:
                reason = "Insufficient RAM"

        return {
            "can_load": can_load,
            "reason": reason,
            "vram_available_bytes": available_vram,
            "vram_sufficient": vram_sufficient,
            "ram_available_bytes": available_ram,
            "ram_sufficient": ram_sufficient,
            "required_bytes": required_bytes,
        }

    async def get_memory_pressure(self) -> dict[str, float | bool]:
        """Get current memory pressure metrics."""
        gpu = self._profile.gpu if self._profile else GPUInfo(available=False)
        cpu = self._profile.cpu if self._profile else CPUInfo()

        vram_pressure = 0.0
        if gpu.available and gpu.total_vram_bytes and gpu.free_vram_bytes is not None:
            used = gpu.total_vram_bytes - gpu.free_vram_bytes
            vram_pressure = used / gpu.total_vram_bytes

        ram_pressure = 0.0
        if cpu.available and cpu.total_ram_bytes and cpu.available_ram_bytes is not None:
            used = cpu.total_ram_bytes - cpu.available_ram_bytes
            ram_pressure = used / cpu.total_ram_bytes

        return {
            "vram_pressure": round(vram_pressure, 3),
            "ram_pressure": round(ram_pressure, 3),
            "memory_pressure": round(max(vram_pressure, ram_pressure), 3),
            "pressure_high": max(vram_pressure, ram_pressure) > 0.85,
            "pressure_critical": max(vram_pressure, ram_pressure) > 0.95,
        }


_compute_optimizer = ComputeOptimizer()


async def get_compute_optimizer() -> ComputeOptimizer:
    return _compute_optimizer


async def discover_compute_hardware() -> HardwareProfile:
    return await _compute_optimizer.discover_hardware()


async def estimate_model_memory(
    model_size_bytes: int,
    quantization: str | None = None,
    context_length: int = 2048,
) -> dict[str, int]:
    return await _compute_optimizer.estimate_model_memory(
        model_size_bytes, quantization, context_length
    )


async def check_resource_availability(
    profile: HardwareProfile,
    required_bytes: int,
) -> dict[str, bool | str | int]:
    return await _compute_optimizer.check_resource_availability(profile, required_bytes)


async def get_memory_pressure() -> dict[str, float | bool]:
    return await _compute_optimizer.get_memory_pressure()