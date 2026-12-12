"""MCP server: AI Creator OS as tools for the chat assistant you're signed in to.

Claude Desktop, Claude Code (VS Code or terminal) and the OpenAI Codex CLI / IDE
extension signed in with ChatGPT start this process (stdio). The model in the chat,
running on your own Claude or ChatGPT plan, does the language work:

* writes the script from the verified facts (start_video -> get_script_brief -> submit_script);
* answers any other language-model step the pipeline hands it, such as live research
  with web search, fact-checking verdicts and YouTube titles/tags
  (get_pending_llm_tasks -> answer_llm_task), when `assistant` is in CREATOR_OS_LLM_CHAIN.

Everything else (voice, rendering, QA, compliance) runs in the normal AI Creator OS
server, which must be running. This process is only a client of that server's API,
authenticated with the owner token from backend/.env.

Uploading and approving are deliberately NOT exposed: they happen only in the
dashboard, after the owner has watched the video.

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
CLIENT = os.environ.get("CREATOR_OS_MCP_CLIENT", "mcp")  # shown in the dashboard as who answered

INSTRUCTIONS = """AI Creator OS makes YouTube explainer videos (one long video + Shorts) on this computer. You do the writing and
thinking on the user's own plan; the local server does research bookkeeping, voice, rendering, QA and compliance.

Making a video:
1. get_system_status to see what's connected. list_topics shows curated topics; any other topic works too
   (start_video with topic_title, researched live with web search).
2. start_video(...) creates a run. It returns either the script brief (status awaiting_script) or pending
   LLM tasks (for example research or fact-checking a new topic).
3. LLM tasks: when get_run_status or start_video shows pending_llm_tasks, call get_pending_llm_tasks, do exactly what each
   task's instructions and prompt ask (use your web search when needs_web_search is true, and cite only real URLs you found),
   then answer_llm_task(task_id, answer). If reply_format is json, send only the JSON. If you can't do a task
   (for example no web search), call decline_llm_task so the pipeline falls back instead of waiting.
4. Script: write it from ONLY the verified facts in the brief, following its rules and script_format, then submit_script.
   If it returns errors, fix them and submit again.
5. Production takes several minutes. Follow it with get_run_status(run_id, wait_seconds=45), answering any LLM tasks
   that appear. If the quality review sends the script back, the status becomes awaiting_script again:
   call get_script_brief, address feedback_from_quality_review, and resubmit.
6. When the status is awaiting_approval, show the user get_video_package(run_id) and tell them to watch and approve the
   video in the dashboard. You cannot approve or upload."""

server = MCPServer(name="ai-creator-os", title="AI Creator OS", instructions=INSTRUCTIONS, version="0.2.0")


# ----------------------------------------------------------------------------- HTTP client
def _base_url() -> str:
    from creator_os.config import get_settings

    return get_settings().mcp_api_url.rstrip("/")


def _api() -> httpx.Client:
    from creator_os.config import get_settings

    token = get_settings().owner_token.get_secret_value()
    headers = {"X-Creator-OS-Client": CLIENT, **({"Authorization": f"Bearer {token}"} if token else {})}
    return httpx.Client(base_url=_base_url(), headers=headers, timeout=30)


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
    "awaiting_approval": "Finished. Show the user get_video_package(run_id) and ask them to watch and approve the video and Shorts in the "
                         "dashboard (Publishing page). Uploading happens only there.",
    "completed": "Run is complete.",
    "failed": "The run failed; see 'error'. resume_run(run_id) retries from the last completed step, or start a new run.",
    "paused": "The run is paused; resume_run(run_id) continues it.",
    "cancelled": "The run was cancelled.",
}
TASKS_WAITING = ("A pipeline step is waiting for you: call get_pending_llm_tasks(run_id), do each task, and answer it with "
                 "answer_llm_task (or decline_llm_task if you can't).")


def _summary(run: dict) -> dict:
    state = run.get("state") or {}
    tasks = run.get("pending_llm_tasks") or []
    out = {"run_id": run["id"], "status": run["status"], "current_step": run.get("current_step"), "error": run.get("error"),
           "topic": (state.get("topic") or {}).get("title"), "next_step": TASKS_WAITING if tasks else NEXT_STEP.get(run["status"], ""),
           "dashboard": f"{_base_url()}/#/"}
    if tasks:
        out["pending_llm_tasks"] = tasks
    if state.get("fact_check"):
        out["fact_check"] = {k: state["fact_check"].get(k) for k in ("method", "verified") if k in state["fact_check"]}
    if state.get("quality"):
        out["quality_review"] = {"passed": state["quality"].get("passed"), "issues": state["quality"].get("issues"),
                                 "metrics": state["quality"].get("metrics")}
    if state.get("videos"):
        out["videos"] = state["videos"]
        out["dashboard"] = f"{_base_url()}/#/publishing"
    return out


def _settled(run: dict) -> bool:
    return run["status"] not in ("queued", "running") or bool(run.get("pending_llm_tasks"))


def _wait(run_id: str, seconds: float, until=_settled) -> dict:
    deadline = time.monotonic() + max(0.0, min(seconds, MAX_WAIT_S))
    while True:
        run = _call("GET", f"/api/runs/{run_id}")
        if until(run) or time.monotonic() >= deadline:
            return run
        time.sleep(2)


# ----------------------------------------------------------------------------- tools: overview
RO = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)


@server.tool(annotations=RO)
def get_system_status() -> dict:
    """What is set up: which language-model provider each step will use, whether YouTube is connected, the run queue,
    and LLM tasks waiting for you."""
    ov = _call("GET", "/api/overview")
    prov = _call("GET", "/api/llm/providers")
    return {"llm_providers": [{k: p.get(k) for k in ("name", "available", "web_search", "billing")} for p in prov["providers"]],
            "llm_active": prov["active"], "youtube_connected": ov.get("youtube_connected"), "run_counts": ov.get("run_counts"),
            "current_run": ov.get("current_run"), "pending_llm_tasks": (ov.get("assistant") or {}).get("pending_tasks", 0),
            "dashboard": f"{_base_url()}/#/"}


@server.tool(annotations=RO)
def list_topics() -> dict:
    """List curated video topics (with verified research packs), their score and whether each was already produced.
    Any other topic can be started with start_video(topic_title=...)."""
    data = _call("GET", "/api/topics")
    return {"topics": [{"slug": t["slug"], "title": t["title"], "category": t.get("category"), "angle": t.get("angle"),
                        "status": t.get("status")} for t in data["candidates"]]}


# ----------------------------------------------------------------------------- tools: runs
@server.tool(annotations=WRITE)
def start_video(topic_slug: str = "", topic_title: str = "", angle: str = "", niche: str = "", write_script_myself: bool = True) -> dict:
    """Start producing a video. Pick ONE of: topic_slug from list_topics; topic_title (+ optional angle) for any new topic,
    which is researched live with web search; niche keyword; or nothing for the best unproduced curated topic.
    write_script_myself=true (default): you write the script (returns the brief when ready). false: the pipeline's own
    LLM chain writes it. Returns the brief, pending LLM tasks for you, or the run status to follow with get_run_status."""
    if topic_slug and topic_title:
        raise ToolError("Give either topic_slug or topic_title, not both.")
    body = {**({"script_source": "chat"} if write_script_myself else {}), **({"topic_slug": topic_slug} if topic_slug else {}),
            **({"topic_title": topic_title} if topic_title else {}), **({"topic_angle": angle} if angle else {}),
            **({"niche": niche} if niche else {})}
    run_id = _call("POST", "/api/runs", json=body)["run_id"]
    run = _wait(run_id, MAX_WAIT_S)
    if run["status"] == "awaiting_script":
        return {"run_id": run_id, "status": "awaiting_script", "brief": _call("GET", f"/api/runs/{run_id}/script-brief")}
    return _summary(run)


@server.tool(annotations=RO)
def get_script_brief(run_id: str) -> dict:
    """Get the verified facts, rules, required JSON format and any quality-review feedback for a run that is
    waiting for its script (status awaiting_script)."""
    return _call("GET", f"/api/runs/{run_id}/script-brief")


@server.tool(annotations=WRITE)
def submit_script(run_id: str, script: dict) -> dict:
    """Submit the script you wrote for a run in awaiting_script. `script` must follow script_format from the brief:
    {"title", "sections": [{"id", "title", "beats": [{"fact_ids": [...], "text": "..."}]}],
     "shorts": [{"title", "hook", "fact_ids": [...], "payoff"}]}.
    The script is checked first; if anything is wrong, the error lists what to fix. On success production continues."""
    _call("POST", f"/api/runs/{run_id}/script", json={"script": script})
    return _summary(_wait(run_id, 5))


@server.tool(annotations=RO)
def get_run_status(run_id: str, wait_seconds: int = 0) -> dict:
    """Status of a run: current step, LLM tasks waiting for you, quality review, errors and what to do next.
    With wait_seconds (max 45), waits while the run is queued or running and nothing needs you, so you can follow
    production without polling rapidly."""
    return _summary(_wait(run_id, wait_seconds))


@server.tool(annotations=RO)
def list_runs(limit: int = 10) -> dict:
    """Most recent runs with status and current step."""
    runs = _call("GET", "/api/runs", params={"limit": max(1, min(limit, 50))})
    return {"runs": [{"run_id": r["id"], "status": r["status"], "current_step": r.get("current_step"), "created_at": r.get("created_at"),
                      "params": {k: v for k, v in (r.get("params") or {}).items() if not k.startswith("_")}} for r in runs]}


@server.tool(annotations=RO)
def get_video_package(run_id: str) -> dict:
    """The finished videos of a run for the user to review: titles, descriptions, tags, durations, QA and compliance
    results, approval state, and where to watch and approve them (the dashboard)."""
    vids = [v for v in _call("GET", "/api/videos") if v.get("run_id") == run_id]
    if not vids:
        raise ToolError(f"Run {run_id} has no finished videos yet. Check get_run_status.")
    base = _base_url()
    out = []
    for v in sorted(vids, key=lambda v: (v["kind"] != "long", v.get("created_at") or "")):
        m = v.get("metadata") or {}
        out.append({"video_id": v["id"], "kind": v["kind"], "duration_s": v.get("duration_s"), "status": v.get("status"),
                    "approved": v.get("approved"), "title": m.get("title"), "description": m.get("description"), "tags": m.get("tags"),
                    "qa_passed": (v.get("qa") or {}).get("passed"), "compliance_passed": (v.get("compliance") or {}).get("passed")})
    return {"run_id": run_id, "videos": out, "review_and_approve_at": f"{base}/#/publishing",
            "note": "Only the owner can approve and upload, in the dashboard."}


@server.tool(annotations=WRITE)
def pause_run(run_id: str) -> dict:
    """Pause a run before its next step (the current step finishes first)."""
    r = _call("POST", f"/api/runs/{run_id}/pause")
    return {"run_id": run_id, "status": r["status"], "note": "If the run was running, it pauses before its next step."}


@server.tool(annotations=WRITE)
def resume_run(run_id: str) -> dict:
    """Resume a paused or failed run from its last completed step."""
    r = _call("POST", f"/api/runs/{run_id}/resume")
    return {"run_id": run_id, "status": r.get("status", "queued")}


@server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=True, openWorldHint=False))
def cancel_run(run_id: str) -> dict:
    """Cancel a run that is queued, running, paused, failed or waiting for a script or approval. Files are kept."""
    r = _call("POST", f"/api/runs/{run_id}/cancel")
    return {"run_id": run_id, "status": r["status"]}


# ----------------------------------------------------------------------------- tools: LLM tasks
@server.tool(annotations=RO)
def get_pending_llm_tasks(run_id: str = "", wait_seconds: int = 0) -> dict:
    """Language-model requests from pipeline steps that are waiting for you (research, fact-checking, SEO, scripts).
    Each has instructions, a prompt, reply_format (json or text) and needs_web_search. With wait_seconds (max 45),
    waits until one appears."""
    deadline = time.monotonic() + max(0.0, min(wait_seconds, MAX_WAIT_S))
    while True:
        tasks = _call("GET", "/api/llm-tasks", params={"status": "pending", **({"run_id": run_id} if run_id else {})})["tasks"]
        if tasks or time.monotonic() >= deadline:
            break
        time.sleep(2)
    return {"tasks": tasks, "how_to_answer": "Do what the prompt asks, then answer_llm_task(task_id, answer). For reply_format json, "
            "answer with the JSON object only. Use web search when needs_web_search is true and cite only URLs you really found."
            if tasks else "Nothing is waiting for you right now."}


@server.tool(annotations=WRITE)
def answer_llm_task(task_id: str, answer: str | dict | list) -> dict:
    """Answer a pending LLM task. For reply_format json pass the JSON (object, or a string containing only JSON);
    otherwise plain text. If the JSON doesn't parse, the error says so and you can answer again."""
    r = _call("POST", f"/api/llm-tasks/{task_id}/answer", json={"answer": answer})
    return {**r, "next_step": "Thanks. Follow the run with get_run_status(run_id, wait_seconds=45)."}


@server.tool(annotations=WRITE)
def decline_llm_task(task_id: str, reason: str) -> dict:
    """Decline a pending LLM task you can't do properly (for example it needs web search and you have none).
    The pipeline then falls back to its next provider instead of waiting."""
    return _call("POST", f"/api/llm-tasks/{task_id}/decline", json={"reason": reason})


# ----------------------------------------------------------------------------- prompts
@server.prompt(title="Make a video")
def make_video(topic: str = "") -> str:
    """Produce a YouTube explainer and its Shorts with AI Creator OS."""
    what = f'about "{topic}"' if topic else "on the best unproduced curated topic"
    return (f"Use the AI Creator OS tools to make a video {what}. Start with get_system_status and list_topics. "
            "If the topic isn't a curated one, start it with topic_title. Answer every pending LLM task, write the script yourself "
            "from the verified facts only, follow production until it is awaiting approval, then show me get_video_package. "
            "Don't try to approve or upload; I do that in the dashboard.")


def main() -> None:
    os.chdir(BACKEND)  # backend/.env and the relative paths in it are resolved from here
    server.run("stdio")


if __name__ == "__main__":
    main()
