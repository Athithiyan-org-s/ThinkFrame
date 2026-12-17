"""Python UI for explicit, caller-scoped AI core contracts.

The public web process never imports provider transports or database brokers.
Only the core may authorize or execute a request. Synthetic execution remains
restricted to the existing disposable GitHub-hosted environment.
"""

import json
import os
import re
from datetime import UTC, datetime, timedelta
from html import escape
from urllib.parse import quote, urlencode
from uuid import UUID, uuid4

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from web_stream import RunStreams, panel

MODELS = ("fixture/alpha", "fixture/beta", "fixture/slow")
TERMINAL = {"succeeded", "failed", "cancelled", "reconciliation_required"}
STATES = TERMINAL | {"queued", "running"}
PROVIDERS = ("gemini", "openrouter", "groq", "deepseek")
ROOT_RESOURCE_FIELDS = (
    ('local_input_tokens','local_input','Local input','tokens',1,1,65536),
    ('local_output_tokens','local_output','Local output','tokens',1,1,5120),
    ('gemini_total_tokens','gemini_total','Gemini total','tokens',1,2,4001280),
    ('media_requests','media_requests','Media requests','operations',1,1,14),
    ('media_wall_seconds','media_generation_wall','Media processing wall time','seconds',1000,1,3220),
    ('media_cpu_seconds','media_cpu_budget','Media CPU budget','seconds',1000,1,6160),
    ('media_storage_bytes','media_storage','Media storage','bytes',1,44,7340032),
)
MODALITIES = ("text", "image", "audio", "video", "file", "embeddings", "rerank", "speech", "transcription", "decisions")
FEATURES = {"media":"Private media", "creative": "Creative", "integrations": "Integrations", "research": "Research", "coding": "Coding", "documents": "Documents", "data": "Data analysis", "chat": "Chat", "compare": "Compare", "agents": "Agent Studio", "agent-teams": "Agent teams", "workflows": "Workflows", "approvals": "Approvals", "local-ai": "Local AI", "gemini-chat": "Gemini chat", "gemini-compare": "Gemini comparison", "gemini-agents": "Gemini Agent Studio", "gemini-context": "Gemini private context", "knowledge": "Knowledge and memory", "ai-settings": "Gemini connection", "activity": "Workspace activity", "usage": "Workspace usage", "team": "Workspace team", "settings": "Workspace settings"}
FEATURES["marketplace"] = "Templates and marketplace"
FEATURES["training"] = "Managed local training"


def neural_execution_label(facts,job):
    if not isinstance(facts,dict) or facts.get("job_id")!=job:
        return "Independent process release information unavailable."
    fields=("processing_state","release_state","publication_state","settlement_state")
    if any(not isinstance(facts.get(key),str) for key in fields):
        return "Independent process release information unavailable."
    label=" · ".join(name+": "+facts[key].replace("_"," ") for name,key in zip(
        ("Processing","Release","Publication","Settlement"),fields))
    label+=f" · {facts.get('confirmed_attempts','?')} of {facts.get('attempts','?')} attempts confirmed"
    label+=f"; {facts.get('primary_holds','?')} primary and {facts.get('delegated_holds','?')} delegated holds retained."
    if facts.get("reconciliation_required") is True:
        label+=" Reconciliation required; native release is not inferred."
    if facts.get("replacement_state")=="blocked":
        label+=" Replacement not authorized."
    return label


def e(value: object) -> str:
    return escape(str(value), quote=True)


def link(path: str, label: object) -> str:
    return f'<a href="{e(path)}">{e(label)}</a>'


def query(path: str, **params) -> str:
    return path + "?" + urlencode(params)


def invalid():
    raise HTTPException(400, "Invalid form or filter")


def bad_core():
    raise HTTPException(502, "Unexpected core response. Reload before retrying.")


def uid(value: object, *, upstream=False) -> str:
    try:
        if isinstance(value, str) and str(UUID(value)) == value:
            return value
    except ValueError:
        pass
    bad_core() if upstream else invalid()


def text(value: object, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value.encode("utf-8")) > limit:
        invalid()
    return value


def choice(value: object, choices) -> str:
    if value not in choices:
        invalid()
    return value


def integer(value: str, low: int, high: int) -> int:
    if not re.fullmatch(r"[0-9]{1,10}", value or "") or not low <= int(value) <= high:
        invalid()
    return int(value)


def exact(values: dict, *keys: str) -> None:
    if set(values) != set(keys):
        invalid()


def rows(value: object, maximum=100) -> list:
    if not isinstance(value, list) or len(value) > maximum or any(not isinstance(row, dict) for row in value):
        bad_core()
    return value


def record(value: object) -> dict:
    if not isinstance(value, dict):
        bad_core()
    return value


def bound(value: object, workspace: str, identifier: str | None = None) -> dict:
    row = record(value)
    if row.get("workspace_id") != workspace or (identifier is not None and row.get("id") != identifier):
        bad_core()
    uid(row.get("id"), upstream=True)
    return row


def input_box(label, name, value="", *, kind="text", limit=120, min_value=None, max_value=None):
    limits = f'maxlength="{limit}"' if kind != "number" else f'min="{min_value}" max="{max_value}" step="1"'
    return f'<label>{e(label)}<input name="{name}" type="{kind}" value="{e(value)}" {limits} required></label>'


def area(label, name, limit, value=""):
    return f'<label>{e(label)}<textarea name="{name}" maxlength="{limit}" rows="5" required>{e(value)}</textarea></label>'


def select(label, name, options, selected=None):
    return f'<label>{e(label)}<select name="{name}" required>' + "".join(
        f'<option value="{e(value)}"{" selected" if value == selected else ""}>{e(value)}</option>' for value in options
    ) + '</select></label>'


def confirm(label="Confirm action"):
    return f'<label><input type="checkbox" name="confirm" value="yes" required>{e(label)}</label>'


def listing(items):
    return '<ul>' + ''.join('<li>' + item + '</li>' for item in items) + '</ul>' if items else '<p>No records yet.</p>'


def offline_available():
    return (os.getenv("PYTHON_OFFLINE_EXECUTION_ENABLED") == "true"
            and os.getenv("RUNNER_ENVIRONMENT") == "github-hosted"
            and os.getenv("SUPABASE_URL", "").rstrip("/") in {"http://127.0.0.1:55433", "http://localhost:55433"})


def knowledge_available():
    return offline_available() or (os.getenv('PYTHON_SEMANTIC_KNOWLEDGE_ENABLED') == 'true'
        and os.getenv('PYTHON_OFFLINE_EXECUTION_ENABLED') != 'true')


def enabled(name):
    return os.getenv(name) == "true"


def gemini_status(value):
    row = record(value)
    if (set(row) != {"state", "revision", "model_id", "updated_at", "verified_until", "inference_enabled"}
            or row["state"] not in {"disconnected", "pending_verification", "credential_verified", "verification_expired"}
            or type(row["revision"]) is not int or not 0 <= row["revision"] <= 2147483647
            or row["inference_enabled"] is not False
            or (row["model_id"] is not None and (not isinstance(row["model_id"], str) or not re.fullmatch(r"models/[a-zA-Z0-9._-]{1,193}", row["model_id"])))):
        bad_core()
    return row


def install_ai_routes(app, auth, invoke, visible, *, render, form, hidden, csrf_value, read_form, redirect, invoke_local_stream=None, storage_transport=None):
    streams = RunStreams()

    async def access(request, workspace_id, *, admin=False):
        session = await auth.current(request)
        row = (await visible(session)).get(workspace_id)
        if row is None:
            raise HTTPException(404, "Workspace not found")
        if admin and row["role"] not in ("owner", "admin"):
            raise HTTPException(403, "Workspace administrator required")
        return session, row

    def workspace_path(workspace_id, suffix):
        return f"/app/workspaces/{workspace_id}/{suffix}"

    def importer(workspace,field="prompt"):
        if not knowledge_available():
            return ""
        return ('<details data-import-document="'+field+'" data-endpoint="'+workspace_path(workspace,"knowledge/office_preview")+'">'
                '<summary>Import a file as text</summary><p>Up to 32 KiB. UTF-8 text, Markdown, JSON and CSV stay in the browser for preview. '
                'Office files, PDFs and PNGs go to the configured private parser. PDF and image recognition require operator activation.</p>'
                '<label>Source file<input type="file" accept=".txt,.md,.csv,.json,.docx,.odt,.xlsx,.pptx,.pdf,.png"></label>'
                '<label><input type="checkbox" data-pictures>Include English OCR for up to three embedded DOCX, ODT or PPTX PNGs. Full images may contain hidden text.</label>'
                '<button disabled type="button">Preview text</button><output role="status"></output>'
                '<label>Editable preview<textarea maxlength="32768" rows="6"></textarea></label>'
                '<button data-insert disabled type="button">Use reviewed text</button></details>')

    def ui(request, title, content, *, row=None):
        if row is not None:
            content = '<p>Workspace: ' + e(row["workspaces"]["name"]) + '</p>' + content
        return render(title, content, csrf=csrf_value(request), private=True)

    def offline_notice(request, title, row):
        content = '<p role="status">Synthetic execution is disabled in this environment. Hosted inference is not enabled.</p>' + link('/app/ai-settings', 'Gemini connection settings')
        if title in ('Chat', 'Agent Studio') and enabled('THINKFRAME_LOCAL_INFERENCE_ENABLED'):
            content += '<p>Explicit local inference is available. It is not a hosted-model fallback.</p>'
            content += link('/app/local-ai', 'Open Local AI and local agent team')
            if durable_local_available():
                content += '<p>'+link(workspace_path(row['workspace_id'],'local-runs'),'Open saved local chat and agent team runs')+'</p>'
        if title == 'Chat' and enabled('THINKFRAME_GEMINI_CHAT_ENABLED') and enabled('PYTHON_GEMINI_BYOK_ENABLED'):
            content += '<p>'+link('/app/gemini-chat','Open explicitly authorized Gemini chat')+'</p>'
        return ui(request, title, content, row=row)

    def require_offline():
        if not offline_available():
            raise HTTPException(404, "Synthetic execution is disabled")

    def action(request, path, inputs, label):
        return form(path, csrf_value(request), inputs, label)

    async def command(session, endpoint, workspace, operation, **body):
        result = record(await invoke(session, "POST", endpoint, {"workspace_id": workspace, "operation": operation, **body}))
        if result.get("operation") != operation or "data" not in result:
            bad_core()
        return result["data"]

    async def run_data(session, workspace, run_id):
        result = bound(await invoke(session, "GET", query(f"/v1/offline/runs/{run_id}", workspace_id=workspace)), workspace, run_id)
        if result.get("kind") not in ("chat_response", "comparison") or result.get("state") not in STATES:
            bad_core()
        return result

    def run_links(workspace, values):
        result = []
        for value in rows(values, 50):
            row = bound(value, workspace)
            result.append(link(workspace_path(workspace, 'runs/' + row['id']), row.get('state', 'Run')) + ' · ' + e(str(row.get('prompt', ''))[:100]))
        return listing(result)

    @app.get('/app/workspaces/{workspace_id}/chat')
    async def chat(request: Request, workspace_id: UUID):
        session, row = await access(request, workspace_id)
        if not offline_available():
            if gemini_chat_enabled():
                return redirect(workspace_path(workspace_id, 'gemini-chat'))
            return offline_notice(request, 'Chat', row)
        workspace = str(workspace_id)
        path = workspace_path(workspace, 'chat')
        threads = rows(await invoke(session, 'GET', query('/v1/offline/threads', workspace_id=workspace), array=True))
        content = '<p>Disposable synthetic conversations only.</p>' + action(request, path + '/new', hidden('id', str(uuid4())) + input_box('Conversation title', 'title'), 'Create conversation')
        content += listing([link(path + '/' + bound(thread, workspace)['id'], thread.get('title', 'Conversation')) for thread in threads])
        return ui(request, 'Chat', content, row=row)

    @app.post('/app/workspaces/{workspace_id}/chat/new')
    async def new_thread(request: Request, workspace_id: UUID):
        require_offline()
        values = await read_form(request)
        exact(values, 'id', 'title')
        session, _ = await access(request, workspace_id)
        workspace, identifier = str(workspace_id), uid(values['id'])
        result = await invoke(session, 'POST', '/v1/offline/threads', {'workspace_id': workspace, 'id': identifier, 'title': text(values['title'], 120)})
        bound(result, workspace, identifier)
        return redirect(workspace_path(workspace, 'chat/' + identifier))

    @app.get('/app/workspaces/{workspace_id}/chat/{thread_id}')
    async def thread(request: Request, workspace_id: UUID, thread_id: UUID):
        require_offline()
        session, row = await access(request, workspace_id)
        workspace, identifier = str(workspace_id), str(thread_id)
        threads = rows(await invoke(session, 'GET', query('/v1/offline/threads', workspace_id=workspace), array=True))
        selected = next((item for item in threads if bound(item, workspace)['id'] == identifier), None)
        if selected is None:
            raise HTTPException(404, 'Conversation not found')
        runs = rows(await invoke(session, 'GET', query('/v1/offline/runs', workspace_id=workspace, thread_id=identifier), array=True), 50)
        if any(item.get('thread_id') != identifier or item.get('kind') != 'chat_response' for item in runs):
            bad_core()
        path = workspace_path(workspace, 'chat/' + identifier)
        inputs = hidden('id', str(uuid4())) + select('Synthetic model', 'model', MODELS) + area('Message', 'prompt', 4000)
        return ui(request, str(selected.get('title', 'Conversation')), '<p>Synthetic execution only.</p>' + run_links(workspace, runs) + action(request, path, inputs, 'Send message') + link(workspace_path(workspace, 'chat'), 'Back to conversations'), row=row)

    @app.post('/app/workspaces/{workspace_id}/chat/{thread_id}')
    async def chat_submit(request: Request, workspace_id: UUID, thread_id: UUID):
        require_offline()
        values = await read_form(request)
        exact(values, 'id', 'model', 'prompt')
        session, _ = await access(request, workspace_id)
        workspace, identifier = str(workspace_id), uid(values['id'])
        payload = {'workspace_id': workspace, 'id': identifier, 'thread_id': str(thread_id), 'prompt': text(values['prompt'], 4000), 'models': [choice(values['model'], MODELS)]}
        result = bound(await invoke(session, 'POST', '/v1/offline/runs', payload), workspace, identifier)
        if result.get('thread_id') != str(thread_id) or result.get('kind') != 'chat_response':
            bad_core()
        return redirect(workspace_path(workspace, 'runs/' + identifier))

    @app.get('/app/workspaces/{workspace_id}/compare')
    async def compare(request: Request, workspace_id: UUID):
        session, row = await access(request, workspace_id)
        if not offline_available():
            if gemini_chat_enabled():
                return redirect(workspace_path(workspace_id, 'gemini-compare'))
            return offline_notice(request, 'Compare', row)
        workspace = str(workspace_id)
        runs = rows(await invoke(session, 'GET', query('/v1/offline/runs', workspace_id=workspace), array=True), 50)
        content = '<p>Compare synthetic models only; no hosted inference.</p>' + action(request, workspace_path(workspace, 'compare'), hidden('id', str(uuid4())) + select('First model', 'first', MODELS, MODELS[0]) + select('Second model', 'second', MODELS, MODELS[1]) + select('Third model (optional)', 'third', ('none', *MODELS)) + area('Prompt', 'prompt', 4000), 'Compare models')
        return ui(request, 'Compare', 