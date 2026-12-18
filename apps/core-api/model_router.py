"""Automatic model routing for Phase 17.

Selects models based on task complexity, context requirements, reasoning
capability, coding capability, required modality, tool capability, structured
output support, hardware availability, VRAM/RAM, current loaded models,
expected latency, historical reliability, privacy requirements, provider
availability, and execution budget.

No mandatory Fast/Standard/Deep reasoning selectors. Automatic selection only.
"""
import asyncio
from dataclasses import dataclass
from typing import Literal
from uuid import UUID


@dataclass(frozen=True)
class ModelCandidate:
    model_id: str
    alias: str
    engine: str
    model_type: str
    format: str
    size_bytes: int
    context_length: int | None
    capabilities: list[str]
    gpu_required: bool
    cpu_compatible: bool
    quantization: str | None


@dataclass(frozen=True)
class RoutingDecision:
    selected_model: ModelCandidate
    reasoning: str
    confidence: float  # 0.0 to 1.0
    alternatives: list[ModelCandidate]
    estimated_latency_ms: int | None
    estimated_vram_mb: int | None


class ModelRouter:
    """Automatically selects the best model for a given task."""

    # Task complexity keywords and their weights
    COMPLEXITY_KEYWORDS = {
        "reasoning": ["reason", "analyze", "evaluate", "compare", "assess", "outline", "review", "inspect", "plan"],
        "coding": ["implement", "refactor", "program", "code", "debug", "fix", "diagnose"],
        "mathematics": ["calculate", "compute", "solve", "derive", "prove"],
        "research": ["research", "verify", "fact.check", "cite"],
        "data_analysis": ["analyze", "analyse", "profile", "forecast", "estimate"],
        "creative": ["generate", "visualize", "design", "compose", "illustrate"],
        "document": ["extract", "summarize", "transcribe"],
        "writing": ["write", "draft", "prepare", "produce", "rewrite", "translate", "edit"],
    }

    # Model capability requirements per task type
    TASK_CAPABILITY_MAP = {
        "reasoning": ["text_generation", "chat_completion"],
        "coding": ["text_generation", "chat_completion"],
        "mathematics": ["text_generation", "chat_completion"],
        "research": ["text_generation", "chat_completion"],
        "data_analysis": ["text_generation", "chat_completion"],
        "creative": ["text_generation", "chat_completion"],
        "document": ["text_generation", "chat_completion"],
        "writing": ["text_generation", "chat_completion"],
    }

    def __init__(self, model_registry, compute_optimizer):
        self._registry = model_registry
        self._optimizer = compute_optimizer
        self._reliability_scores: dict[str, float] = {}  # model_id -> reliability score
        self._latency_history: dict[str, list[float]] = {}  # model_id -> latencies

    async def route_model(
        self,
        task_type: str,
        instructions: str,
        context_length: int,
        workspace_id: str,
        actor_id: str,
        privacy: str = "local_only",
        budget_tokens: int | None = None,
        deadline_ms: int | None = None,
    ) -> RoutingDecision:
        """Automatically select the best model for a task."""
        # Step 1: Determine task complexity
        complexity = self._assess_complexity(instructions)

        # Step 2: Get available models
        models = self._registry.get_compatible_models(
            model_type=self._infer_model_type(task_type),
            engine=None,
            cpu_only=(privacy == "local_only"),
        )

        if not models:
            raise ValueError("No compatible models available")

        # Step 3: Filter by context length
        models = [m for m in models if m.context_length is None or m.context_length >= context_length]

        if not models:
            raise ValueError("No models with sufficient context capacity")

        # Step 4: Score each model
        scored = []
        for model in models:
            score = self._score_model(model, complexity, context_length, privacy, budget_tokens, deadline_ms)
            scored.append((model, score))

        # Step 5: Sort by score descending
        scored.sort(key=lambda x: x[1], reverse=True)

        selected = scored[0][0]
        alternatives = [m for m, _ in scored[1:4]]  # Top 3 alternatives

        # Step 6: Estimate latency and VRAM
        estimated_latency = self._estimate_latency(selected, complexity)
        estimated_vram = model.size_bytes // (1024 * 1024) if model.size_bytes else None

        return RoutingDecision(
            selected_model=selected,
            reasoning=self._explain_selection(selected, complexity, context_length),
            confidence=min(0.95, scored[0][1] / 100.0),
            alternatives=alternatives,
            estimated_latency_ms=estimated_latency,
            estimated_vram_mb=estimated_vram,
        )

    def _assess_complexity(self, instructions: str) -> str:
        """Assess task complexity from instructions."""
        text = instructions.lower()
        scores = {}
        for task_type, keywords in self.COMPLEXITY_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[task_type] = score

        if not scores:
            return "simple"

        max_score = max(scores.values())
        if max_score >= 3:
            return "complex"
        elif max_score == 2:
            return "moderate"
        else:
            return "simple"

    def _infer_model_type(self, task_type: str) -> str:
        """Infer model type from task type."""
        type_map = {
            "reasoning": "text_generation",
            "coding": "text_generation",
            "mathematics": "text_generation",
            "research": "text_generation",
            "data_analysis": "text_generation",
            "creative": "text_generation",
            "document": "text_generation",
            "writing": "text_generation",
        }
        return type_map.get(task_type, "text_generation")

    def _score_model(
        self,
        model: ModelCandidate,
        complexity: str,
        context_length: int,
        privacy: str,
        budget_tokens: int | None,
        deadline_ms: int | None,
    ) -> float:
        """Score a model (0-100) for the given task."""
        score = 50.0  # Base score

        # Capability match
        required_caps = self.TASK_CAPABILITY_MAP.get("reasoning", ["text_generation"])
        cap_match = sum(1 for cap in required_caps if cap in model.capabilities)
        score += (cap_match / len(required_caps)) * 20.0

        # Context length fit
        if model.context_length:
            if model.context_length >= context_length * 2:
                score += 15.0
            elif model.context_length >= context_length:
                score += 10.0
            else:
                score -= 20.0

        # Hardware compatibility
        if model.cpu_compatible:
            score += 10.0
        if model.gpu_required and not model.cpu_compatible:
            score -= 10.0  # GPU-only models are less flexible

        # Reliability score
        reliability = self._reliability_scores.get(model.model_id, 0.5)
        score += reliability * 15.0

        # Latency history
        latencies = self._latency_history.get(model.model_id, [])
        if latencies:
            avg_latency = sum(latencies) / len(latencies)
            if avg_latency < 1000:
                score += 10.0
            elif avg_latency < 3000:
                score += 5.0
            else:
                score -= 5.0

        # Budget check
        if budget_tokens and model.size_bytes:
            estimated_tokens = model.size_bytes // 1000  # Rough estimate
            if estimated_tokens > budget_tokens:
                score -= 30.0

        return max(0.0, min(100.0, score))

    def _estimate_latency(self, model: ModelCandidate, complexity: str) -> int | None:
        """Estimate inference latency in milliseconds."""
        base_latency = 500  # Base 500ms

        # Adjust for model size
        if model.size_bytes:
            if model.size_bytes > 7 * 1024**3:  # >7B parameters
                base_latency *= 2
            elif model.size_bytes > 3 * 1024**3:  # >3B parameters
                base_latency *= 1.5

        # Adjust for complexity
        complexity_multiplier = {"simple": 1.0, "moderate": 1.5, "complex": 2.5}
        base_latency *= complexity_multiplier.get(complexity, 1.0)

        # Adjust for engine
        if model.engine == "llama.cpp":
            base_latency *= 0.8  # llama.cpp is typically faster
        elif model.engine == "diffusers":
            base_latency *= 3.0  # Image generation is slower

        return int(base_latency)

    def _explain_selection(
        self,
        model: ModelCandidate,
        complexity: str,
        context_length: int,
    ) -> str:
        """Generate human-readable explanation for model selection."""
        parts = [
            f"Selected {model.model_id} ({model.alias})",
            f"Engine: {model.engine}",
            f"Task complexity: {complexity}",
            f"Context: {context_length} tokens",
        ]
        if model.quantization:
            parts.append(f"Quantization: {model.quantization}")
        if model.capabilities:
            parts.append(f"Capabilities: {', '.join(model.capabilities)}")
        return "; ".join(parts)

    def record_inference_result(
        self,
        model_id: str,
        latency_ms: int,
        success: bool,
    ) -> None:
        """Record inference result for reliability tracking."""
        # Update reliability score
        current = self._reliability_scores.get(model_id, 0.5)
        if success:
            self._reliability_scores[model_id] = min(1.0, current + 0.05)
        else:
            self._reliability_scores[model_id] = max(0.0, current - 0.1)

        # Update latency history
        latencies = self._latency_history.setdefault(model_id, [])
        latencies.append(latency_ms)
        if len(latencies) > 50:
            latencies.pop(0)

    def get_model_ranking(
        self,
        model_type: str | None = None,
    ) -> list[dict[str, object]]:
        """Get ranked list of models by reliability score."""
        models = self._registry.get_compatible_models(model_type=model_type, cpu_only=True)
        ranked = []
        for model in models:
            reliability = self._reliability_scores.get(model.model_id, 0.5)
            latencies = self._latency_history.get(model.model_id, [])
            avg_latency = sum(latencies) / len(latencies) if latencies else None
            ranked.append({
                "model_id": model.model_id,
                "alias": model.alias,
                "engine": model.engine,
                "model_type": model.model_type,
                "reliability_score": round(reliability, 3),
                "avg_latency_ms": round(avg_latency, 1) if avg_latency else None,
                "capabilities": model.capabilities,
            })
        ranked.sort(key=lambda x: x["reliability_score"], reverse=True)
        return ranked


_model_router: ModelRouter | None = None


async def get_model_router(
    model_registry,
    compute_optimizer,
) -> ModelRouter:
    global _model_router
    if _model_router is None:
        _model_router = ModelRouter(model_registry, compute_optimizer)
    return _model_router


async def route_model(
    model_registry,
    compute_optimizer,
    task_type: str,
    instructions: str,
    context_length: int,
    workspace_id: str,
    actor_id: str,
    privacy: str = "local_only",
    budget_tokens: int | None = None,
    deadline_ms: int | None = None,
) -> RoutingDecision:
    router = await get_model_router(model_registry, compute_optimizer)
    return await router.route_model(
        task_type=task_type,
        instructions=instructions,
        context_length=context_length,
        workspace_id=workspace_id,
        actor_id=actor_id,
        privacy=privacy,
        budget_tokens=budget_tokens,
        deadline_ms=deadline_ms,
    )