"""Construct an advisory plan over retained intake and existing route discovery."""
from dataclasses import asdict
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID

from fastapi import HTTPException

from agent_plan import Plan
from capability_policy import restriction_reason
from graph_adaptation import canonical
from local_run_contracts import enabled
from objective_assessment import assess_objective
from offline_api import rpc

if TYPE_CHECKING:
    from objective_intake import Intake

NON_TEXT = {"audio", "video", "image", "workflow"}


def plan_tasks(intake: "Intake", root: UUID, *, can_delegate: bool):
    assessment = assess_objective(intake.instructions, permit_specialists=can_delegate)
    if intake.deliverables:
        requirements = [item.model_dump() for item in intake.deliverables]
        specialize = can_delegate and any(item["after"] for item in requirements if item["required"])
    else:
        requirements = [{
            "id": f"output_{index + 1}",
            "outcome": item.clause,
            "completion": "Provide the requested output and identify unresolved evidence.",
            "required": item.required,
            "after": [f"output_{parent + 1}" for parent in item.after],
        } for index, item in enumerate(assessment.deliverables)]
        specialize = assessment.strategy == "assess_team"
    # Only split individually addressable jobs. A single model call can satisfy
    # several requirements and avoids a planner and a synthesis call.
    if not specialize or not 2 <= len(requirements) <= 12:
        tasks = [{"id": "answer", "action": "local", "after": [],
                  "deliverables": [item["id"] for item in requirements]}]
        strategy = "direct"
    else:
        tasks = [{"id": item["id"], "action": "local", "after": item["after"],
                  "deliverables": [item["id"]]} for item in requirements]
        predecessors = {parent for item in requirements for parent in item["after"]}
        finish_id = "final_answer"
        while any(item["id"] == finish_id for item in tasks):
            finish_id += "_"
        tasks.append({"id": finish_id, "action": "local",
                      "after": [item["id"] for item in tasks if item["id"] not in predecessors],
                      "deliverables": [item["id"] for item in requirements]})
        strategy = "dependent" if all(tasks[index]["after"] for index in range(1, len(tasks))) else (
            "mixed" if any(item["after"] for item in tasks[:-1]) else "parallel"
        )
    graph = Plan.from_proposal({"version": 1, "tasks": [
        {key: task[key] for key in ("id", "action", "after")} for task in tasks
    ]}, step_limit=15)
    sinks = {item.task_id for item in graph.tasks} - {
        parent for item in graph.tasks for parent in item.dependencies
    }
    if sinks != {tasks[-1]["id"]} or set(tasks[-1]["deliverables"]) != {item["id"] for item in requirements}:
        raise HTTPException(409, "The proposal does not preserve every deliverable")
    return {"strategy": strategy, "tasks": tasks, "requirements": requirements,
            "assessment": asdict(assessment), "objective_id": str(root)}


def exact_direct_prompt(intake: "Intake", answers):
    """Preserve caller constraints and answers in the exact route-preview payload."""
    if not any((intake.deliverables, intake.constraints, intake.exclusions, answers)):
        return intake.instructions
    return canonical({
        "objective": intake.instructions,
        "deliverables": [item.model_dump() for item in intake.deliverables],
        "constraints": intake.constraints, "exclusions": intake.exclusions,
        "clarification": answers,
    })


async def propose_intake(upstream, headers, actor, workspace, root, intake: "Intake", answers):
    from hybrid_routes import RouteCommand, local_candidates, media_capabilities
    from neural_media import capacity_view
    from tool_registry import enabled as tools_enabled
    from workflow_runtime import enabled as workflows_enabled

    capacity = await capacity_view(upstream, headers, workspace, actor)
    workflow = workflows_enabled() and "workflow_run" not in capacity["denied"]
    agents = not restriction_reason(capacity, "agents")
    text_ready = enabled() and "local_chat" not in capacity["denied"]
    plan = plan_tasks(intake, root, can_delegate=text_ready and agents)
    blockers = []
    if len(plan["requirements"]) > 12:
        blockers.append("deliverable_review_required")
    if intake.sources:
        blockers.append("exact_source_review_required")
    if any(item["intent"] in NON_TEXT for item in plan["assessment"]["deliverables"]):
        blockers.append("specialized_operation_review_required")
    # Physical time and storage caps have no reservation in this advisory plan.
    if any(value is not None for value in (
        intake.ceilings.cpu_millis, intake.ceilings.gpu_millis, intake.ceilings.artifact_bytes
    )):
        blockers.append("resource_review_required")
    if not text_ready:
        blockers.append("local_text_unavailable")
    if plan["strategy"] != "direct":
        blockers.append("graph_operation_review_required")
    now = datetime.now(timezone.utc)
    seconds = min(300, int((intake.deadline - now).total_seconds())) if intake.deadline else 300
    if seconds < 30:
        blockers.append("deadline_too_close")
    prompt = exact_direct_prompt(intake, answers)
    maximum = min(256, intake.ceilings.local_output_tokens or 256)
    if len(prompt.encode()) > 2000:
        blockers.append("context_payload_exceeds_route_limit")

    routes = []
    if not blockers:
        inventory = await rpc(upstream, headers, "intelligence_inventory", {
            "p_workspace": str(workspace), "p_hosted": False, "p_source": None,
        }, dict)
        if (inventory.get("workspace_id"), inventory.get("actor_id")) != (str(workspace), str(actor)):
            raise HTTPException(502, "Objective route discovery scope changed")
        inventory.update(denied=capacity["denied"], listeners=capacity["listeners"],
                         execution_policy=capacity["execution_policy"])
        body = RouteCommand(operation="preview", workspace_id=workspace, id=root,
                            objective=prompt, max_output=maximum, seconds=seconds)
        for route in await local_candidates(body, actor, prompt, inventory, True):
            if intake.models and route["model"] not in intake.models:
                continue
            measured = route.get("context_input_bound")
            within = intake.ceilings.local_input_tokens is None or (
                measured is not None and measured <= intake.ceilings.local_input_tokens
            )
            routes.append({"model": route["model"], "state": route["state"] if within else "blocked",
                           "reason": route["reason"] if within else "Objective local input ceiling exceeded",
                           "input_tokens": measured, "output_ceiling": maximum,
                           "context": route.get("context"), "processor": (route.get("deployment") or {}).get("device")})
        if not any(route["state"] == "eligible" for route in routes):
            blockers.append("no_eligible_local_route")
    plan.update(
        capabilities={
            "local_text": "available_for_review" if any(route["state"] == "eligible" for route in routes)
            else "unknown" if text_ready else "unavailable",
            "gemini": "requires_separate_transfer_review" if intake.privacy == "review_hosted" else "privacy_restricted",
            "workflow": workflow, "approved_tools": workflow and tools_enabled() and not restriction_reason(capacity, "tools"),
            "knowledge": workflow and not restriction_reason(capacity, "knowledge"),
            "media": media_capabilities(workspace, True, capacity),
        },
        routes=routes, blockers=blockers, execution_authorized=False,
        observed_at=now.isoformat(),
    )
    return plan
