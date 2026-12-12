"""HTTP mode for an hourly GPU machine (for example a RunPod Pod). UNTESTED ON A GPU.

Endpoints (all need `Authorization: Bearer $WORKER_TOKEN`, except /health):
  GET  /health                -> {"ok": true, "gpu": ..., "queued": n}
  POST /jobs {"input": spec}  -> {"id": ...}
  GET  /jobs/{id}             -> {"status": queued|running|completed|failed|cancelled, "gpu_seconds", "error"}
  GET  /jobs/{id}/video       -> the mp4
  POST /jobs/{id}/cancel      -> cancels a job that has not started (a running clip finishes)

Run it behind HTTPS (RunPod's proxy URL is https). Jobs live in memory; finished clips are
kept for JOB_TTL_S seconds (default 1800), like RunPod Serverless."""
from __future__ import annotations

import base64
import hmac
import os
import queue
import threading
import time
import uuid

import torch
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import Response

from generate import BadInput, generate

TOKEN = os.environ.get("WORKER_TOKEN", "")
TTL = int(os.environ.get("JOB_TTL_S", "1800"))
if not TOKEN:
    raise SystemExit("Set WORKER_TOKEN (a long random string; the same value goes in the app's GPU worker token).")

app = FastAPI()
jobs: dict[str, dict] = {}
q: "queue.Queue[str]" = queue.Queue()


def _auth(authorization: str | None):
    if not authorization or not hmac.compare_digest(authorization, f"Bearer {TOKEN}"):
        raise HTTPException(401, "bad token")


def _job(jid: str) -> dict:
    j = jobs.get(jid)
    if not j:
        raise HTTPException(404, "no such job")
    return j


def _runner():
    while True:
        jid = q.get()
        j = jobs.get(jid)
        if not j or j["status"] != "queued":
            continue
        j["status"], t0 = "running", time.time()
        try:
            out = generate(j.pop("input"))
            j.update(status="completed", video=base64.b64decode(out["video_b64"]))
        except BadInput as e:
            j.update(status="failed", error=f"bad input: {e}")
        except Exception as e:  # noqa: BLE001
            j.update(status="failed", error=f"{type(e).__name__}: {str(e)[:300]}")
        j.update(gpu_seconds=round(time.time() - t0, 1), done_at=time.time())
        for k in [k for k, v in jobs.items() if v.get("done_at", 1e18) < time.time() - TTL]:
            jobs.pop(k, None)


threading.Thread(target=_runner, daemon=True).start()


@app.get("/health")
def health():
    return {"ok": torch.cuda.is_available(), "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None, "queued": q.qsize()}


@app.post("/jobs")
def submit(body: dict, authorization: str | None = Header(None)):
    _auth(authorization)
    jid = uuid.uuid4().hex
    jobs[jid] = {"status": "queued", "input": body.get("input") or {}, "gpu_seconds": 0}
    q.put(jid)
    return {"id": jid}


@app.get("/jobs/{jid}")
def status(jid: str, authorization: str | None = Header(None)):
    _auth(authorization)
    j = _job(jid)
    return {"status": j["status"], "gpu_seconds": j.get("gpu_seconds", 0), "error": j.get("error", "")}


@app.get("/jobs/{jid}/video")
def video(jid: str, authorization: str | None = Header(None)):
    _auth(authorization)
    j = _job(jid)
    if j["status"] != "completed":
        raise HTTPException(409, "not finished")
    return Response(j["video"], media_type="video/mp4")


@app.post("/jobs/{jid}/cancel")
def cancel(jid: str, authorization: str | None = Header(None)):
    _auth(authorization)
    j = _job(jid)
    if j["status"] == "queued":
        j.update(status="cancelled", done_at=time.time())
    return {"status": j["status"]}
