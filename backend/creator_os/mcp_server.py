"""MCP server: lets a chat assistant (Claude Desktop) write the scripts.

Claude Desktop starts this process (stdio) and the model in the chat, running
under the user's own Claude plan, does the writing: it reads the verified facts
for a run, writes the script and submits it. Everything else (research,
fact-check, quality gate, voice, rendering, QA, compliance) runs in the normal
AI Creator OS server, which must be running. This process is only a client of
that server's API, authenticated with the owner token from backend/.env.

Uploading is deliberately NOT exposed here: approving and publishing happen only
in the dashboard, after the owner has watched the video.

Run: python -m creator_os.mcp_server   (from backend/, or with PYTHONPATH=backend)"""
from __future__ import annotations

import os
import time
from pathlib import Path

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

BACKEND = Path(__file__).resolve().parents[1]
MAX_WAIT_S = 45  # keep each tool call well under client timeouts

INSTRUCTIONS = """AI Creator OS makes YouTube explainer videos (one long video + Shorts) on this computer.
You are the scriptwriter. Workflow:
1. list_topics to see available topics (or let the user pick one).
2. start_video(topic_slug) creates a run; research and fact-checking take a few seconds, then it returns the script brief.
3. Write the script yourself from ONLY the verified facts in the brief, following its rules and script_format exactly,
   then call submit_script(run_id, script). If it returns errors, fix them and submit again.
4. Production (voice, motion graphics, rendering, QA) takes several minutes. Follow it with get_run_status(run_id, wait_seconds=45).
   If the quality review sends the script back, the status becomes awaiting_script again: call get_script_brief,
   address feedback_from_quality_review, and resubmit.
5. When the status is awaiting_approval, tell the user to watch and approve the video in the dashboard. You cannot upload."""

server = MCPServer(name="ai-creator-os", title="AI Creator OS", instructions=INSTRUCTIONS, version="0.1.0")


# ----------------------------------------------------------------------------- HTTP client
def _base_url() -> str:
    from creator_os.config import get_settings

    return get_settings().mcp_api_url.rstrip("/")


def _api() -> httpx.Client:
    from creator_os.config import get_settings

    token = get_settings().owner_token.get_secret_value()
    return httpx.Client(base_url=_base_url(), headers={"Authorization": f"Bearer {token}"} if token else {}, timeout=30)


def _call(method: str, path: str, **kw) -> dict | list:
    c = _api()
    try:
        r = c.request(method, path, **kw)
    except httpx.TransportError as e:
        raise ToolError(f"The AI Creator OS server is not reachable at {_base_url()} ({type(e).__name__}). Start it first: "
                        "in backend/, activate the venv and run `uvicorn creator_os.api.main:app --port 8000`.") from e
    finally:
        c.close()
    if r.status_code == 401:
        raise ToolError("The server rejected the owner token. Check CREATOR_OS_OWNER_TOKEN in backend/.env matches the running server.")
    if r.status_code >= 400:
        try:
            body = r.json()
        except ValueError:
            body = {"detail": r.text[:300]}
        detail = body.get("detail", "")
        if body.get("errors"):
            detail += " Fix these and call submit_script again:\n- " + "\n- ".join(body["errors"])
        raise ToolError(f"HTTP {r.status_code}: {detail}")
    return r.json()


NEXT_STEP = {
    "queued": "Waiting for the worker. Call get_run_status(run_id, wait_seconds=45).",
    "running": "Production is running. Call get_run_status(run_id, wait_seconds=45) to follow it.",
    "awaiting_script": "Call get_script_brief(run_id), write the script from the verified facts, then submit_script.",
    "awaiting_approval": "Finished. Ask the user to watch the video and Shorts and approve them in the dashboard (Publishing page). Uploading happens only there.",
    "completed": "Run is complete.",
    "failed": "The run failed; see 'error'. Start a new run, or the user can resume it from the dashboard.",
    "paused": "The run is paused; the user can resume it from the dashboard.",
    "cancelled": "The run was cancelled.",
}


def _summary(run: dict) -> dict:
    state = run.get("state") or {}
    out = {"run_id": run["id"], "status": run["status"], "current_step": run.get("current_step"), "error": run.get("error"),
           "topic": (state.get("topic") or {}).get("title"), "next_step": NEXT_STEP.get(run["status"], ""),
           "dashboard": f"{_base_url()}/#/"}
    if state.get("quality"):
        out["quality_review"] = {"passed": state["quality"].get("passed"), "issues": state["quality"].get("issues"),
                                 "metrics": state["quality"].get("metrics")}
    if state.get("videos"):
        out["videos"] = state["videos"]
        out["dashboard"] = f"{_base_url()}/#/publishing"
    return out


def _wait(run_id: str, seconds: float, until=lambda st: st not in ("queued", "running")) -> dict:
    deadline = time.monotonic() + max(0.0, min(seconds, MAX_WAIT_S))
    while True:
        run = _call("GET", f"/api/runs/{run_id}")
        if until(run["status"]) or time.monotonic() >= deadline:
            return run
        time.sleep(2)


# ----------------------------------------------------------------------------- tools
@server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def list_topics() -> dict:
    """List video topics that have curated research, with their score and whether each was already produced."""
    data = _call("GET", "/api/topics")
    return {"topics": [{"slug": t["slug"], "title": t["title"], "category": t.get("category"), "angle": t.get("angle"),
                        "status": t.get("status")} for t in data["candidates"]]}


@server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False))
def start_video(topic_slug: str = "", niche: str = "") -> dict:
    """Start producing a video where you (the assistant) write the script. Give a topic_slug from list_topics,
    or a niche keyword, or neither for the best-scoring unproduced topic. Returns the script brief when research
    and fact-checking are done (usually seconds), otherwise the run status to follow with get_run_status."""
    body = {"script_source": "chat", **({"topic_slug": topic_slug} if topic_slug else {}), **({"niche": niche} if niche else {})}
    run_id = _call("POST", "/api/runs", json=body)["run_id"]
    run = _wait(run_id, MAX_WAIT_S)
    if run["status"] == "awaiting_script":
        return {"run_id": run_id, "status": "awaiting_script", "brief": _call("GET", f"/api/runs/{run_id}/script-brief")}
    return _summary(run)


@server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def get_script_brief(run_id: str) -> dict:
    """Get the verified facts, rules, required JSON format and any quality-review feedback for a run that is
    waiting for its script (status awaiting_script)."""
    return _call("GET", f"/api/runs/{run_id}/script-brief")


@server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False))
def submit_script(run_id: str, script: dict) -> dict:
    """Submit the script you wrote for a run in awaiting_script. `script` must follow script_format from the brief:
    {"title", "sections": [{"id", "title", "beats": [{"fact_ids": [...], "text": "..."}]}],
     "shorts": [{"title", "hook", "fact_ids": [...], "payoff"}]}.
    The script is checked first; if anything is wrong, the error lists what to fix. On success production continues."""
    _call("POST", f"/api/runs/{run_id}/script", json={"script": script})
    return _summary(_wait(run_id, 5))


@server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def get_run_status(run_id: str, wait_seconds: int = 0) -> dict:
    """Status of a run: current step, quality review, errors and what to do next. With wait_seconds (max 45),
    waits while the run is queued or running so you can follow production without polling rapidly."""
    return _summary(_wait(run_id, wait_seconds))


@server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def list_runs(limit: int = 10) -> dict:
    """Most recent runs with status and current step."""
    runs = _call("GET", "/api/runs", params={"limit": max(1, min(limit, 50))})
    return {"runs": [{"run_id": r["id"], "status": r["status"], "current_step": r.get("current_step"), "created_at": r.get("created_at"),
                      "params": {k: v for k, v in (r.get("params") or {}).items() if not k.startswith("_")}} for r in runs]}


@server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=True, openWorldHint=False))
def cancel_run(run_id: str) -> dict:
    """Cancel a run that is queued, running, paused, failed or waiting for a script or approval. Files are kept."""
    r = _call("POST", f"/api/runs/{run_id}/cancel")
    return {"run_id": run_id, "status": r["status"]}


def main() -> None:
    os.chdir(BACKEND)  # backend/.env and the relative paths in it are resolved from here
    server.run("stdio")


if __name__ == "__main__":
    main()
