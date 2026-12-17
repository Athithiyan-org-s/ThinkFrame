"""Caller-authenticated API for the fixed low-risk Rust tool registry."""
import asyncio

import httpx
from fastapi import HTTPException
from offline_api import Bearer
from tool_registry import ToolRegistry, ToolRequest, ToolResult, ToolUnavailable, enabled, CAPABILITIES
from workspace_entitlements import require_execution_entitlement

# Tools that require explicit approval before execution
APPROVAL_REQUIRED_TOOLS = {"render_media", "media_info", "json_keys"}


def install_tool_routes(app, credentials, authenticated_user, client):
    registry = ToolRegistry()

    @app.post("/v1/tools/execute", response_model=ToolResult)
    async def execute_tool(body: ToolRequest, authorization: Bearer):
        if not enabled() or body.name == "render_media":
            raise HTTPException(404, "NOT_FOUND")
        origin, headers = credentials(authorization)
        try:
            async with asyncio.timeout(8), client(origin) as upstream:
                user_id = await authenticated_user(upstream, headers)

                async def authorize(workspace_id):
                    response = await upstream.get("/rest/v1/workspace_members", headers=headers, params={
                        "select": "workspace_id,user_id,role,status",
                        "workspace_id": f"eq.{workspace_id}", "user_id": f"eq.{user_id}",
                        "status": "eq.active", "limit": "2",
                    })
                    if response.status_code != 200:
                        raise HTTPException(403, "Forbidden")
                    rows = response.json()
                    if (not isinstance(rows, list) or len(rows) != 1
                            or rows[0].get("workspace_id") != str(workspace_id)
                            or rows[0].get("user_id") != str(user_id)
                            or rows[0].get("status") != "active"
                            or rows[0].get("role") not in {"owner", "admin", "manager", "member"}):
                        raise HTTPException(403, "Forbidden")

                    await require_execution_entitlement(upstream, headers, workspace_id, user_id, "tools")

                    # Check tool execution approval for tools that require it
                    if body.name in APPROVAL_REQUIRED_TOOLS:
                        approval = await rpc(upstream, headers, "check_tool_approval", {
                            "p_workspace": str(workspace_id),
                            "p_actor": str(user_id),
                            "p_tool": body.name,
                            "p_digest": body.payload_digest or "",
                        }, dict)
                        if not approval.get("approved"):
                            raise HTTPException(403, f"Tool {body.name} requires explicit approval before execution")

                    return await registry.execute(body, authorize=authorize)
                return await registry.execute(body, authorize=authorize)
        except (ToolUnavailable, TimeoutError, httpx.HTTPError, ValueError, TypeError, AttributeError):
            raise HTTPException(503, "Tool unavailable") from None
