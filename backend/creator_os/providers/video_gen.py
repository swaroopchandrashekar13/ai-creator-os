"""AI video generation providers (optional, opt-in per run).

Everything that knows about a GPU provider or a video model lives in this module.
The default motion-graphics workflow never imports it, so it keeps working with
no GPU, no network and no key.

A provider runs one clip per job and exposes four calls:

    submit(spec)  -> job id          (spec: prompt, size, frames, optional start image)
    status(id)    -> JobStatus       (queued | running | completed | failed | cancelled)
    fetch(id, out)-> path of the mp4 (only after `completed`)
    cancel(id)    -> None            (best effort)

plus `health()` (free, no GPU time) and, for hourly machines, `ensure_started()`
and `stop()`.

Providers (CREATOR_OS_VIDEO_GEN_PROVIDER):

* ``runpod_serverless``: a RunPod Serverless endpoint running gpu-worker/ (pay per second,
  scales to zero). Uses https://api.runpod.ai/v2/<endpoint>/{run,status,cancel,health}.
* ``http_worker``: any machine running gpu-worker/ in server mode (an hourly GPU
  machine, your own box). Optional RunPod pod id lets the app start the machine
  when a run needs it and stop it when idle.
* ``mock``: a stand-in that makes short synthetic clips with ffmpeg, for tests and
  for trying the workflow without renting anything. Costs nothing.

Quality profiles (CREATOR_OS_VIDEO_GEN_PROFILES) name the model, size, steps and
the licence record that Compliance checks. Profiles are data, not code: add or edit
one in the environment without touching this file."""
from __future__ import annotations

import base64
import json
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

import httpx

from .. import secrets_store
from ..config import get_settings
from ..db import Setting, session, utcnow
from ..logging_setup import get_logger

log = get_logger("video_gen")

MAX_CLIP_BYTES = 200_000_000  # a 10 s clip is a few MB; anything this large is wrong

# --------------------------------------------------------------------------- profiles
# The licence records are what Compliance checks before upload. Check them against the
# model's own licence page before you rely on them; they were read on 2026-12-12.
DEFAULT_PROFILES: dict[str, dict] = {
    "fast": {
        "label": "Fast (LTX-2.5 distilled, 960x544)",
        "model": "Lightricks/LTX-2.5",
        "width": 960, "height": 544, "frames": 121, "fps": 24, "steps": 8, "guidance": 1.0,
        "est_gpu_s_per_clip": 90,
        "license": {"license": "LTX-2.x Community License", "commercial_use": True,
                    "conditions": "Free for organisations under $10M annual revenue; a paid licence is needed above that.",
                    "url": "https://huggingface.co/Lightricks/LTX-2.5"},
    },
    "standard": {
        "label": "Standard (Wan 2.2 5B, 1280x704)",
        "model": "Wan-AI/Wan2.2-TI2V-5B-Diffusers",
        "width": 1280, "height": 704, "frames": 121, "fps": 24, "steps": 40, "guidance": 5.0,
        "est_gpu_s_per_clip": 420,
        "license": {"license": "Apache-2.0", "commercial_use": True, "url": "https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B"},
    },
    "high": {
        "label": "High (Wan 2.2 14B, 1280x720, needs an 80 GB GPU)",
        "model": "Wan-AI/Wan2.2-T2V-A14B-Diffusers",
        "model_i2v": "Wan-AI/Wan2.2-I2V-A14B-Diffusers",
        "width": 1280, "height": 720, "frames": 81, "fps": 16, "steps": 40, "guidance": 4.0,
        "est_gpu_s_per_clip": 900,
        "license": {"license": "Apache-2.0", "commercial_use": True, "url": "https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B"},
    },
}

# Scene types whose keyframe is a picture rather than a chart: good start images ("auto").
PICTURE_SCENES = {"dot_map", "wave", "orbit"}

TERMINAL = {"completed", "failed", "cancelled"}


class VideoGenError(RuntimeError):
    """A provider call failed. `retryable` says whether trying again may help."""

    def __init__(self, msg: str, retryable: bool = True):
        super().__init__(msg)
        self.retryable = retryable


class ComputeUnavailable(VideoGenError):
    """No usable GPU: not configured, unreachable, or the machine would not start."""

    def __init__(self, msg: str):
        super().__init__(msg, retryable=True)


@dataclass
class JobStatus:
    state: str  # queued | running | completed | failed | cancelled
    gpu_seconds: float = 0.0
    error: str = ""
    output: dict = field(default_factory=dict)


def profiles() -> dict[str, dict]:
    """Built-in profiles, overridden or extended by CREATOR_OS_VIDEO_GEN_PROFILES."""
    out = {k: dict(v) for k, v in DEFAULT_PROFILES.items()}
    for name, p in (get_settings().video_gen_profiles or {}).items():
        out[name] = {**out.get(name, {}), **p}
    return out


def get_profile(name: str | None) -> tuple[str, dict]:
    ps = profiles()
    name = name or get_settings().video_gen_default_profile
    if name not in ps:
        raise ValueError(f"Unknown video profile '{name}'. Choose one of: {', '.join(sorted(ps))}")
    p = ps[name]
    missing = [k for k in ("model", "width", "height", "frames", "fps", "est_gpu_s_per_clip", "license") if k not in p]
    if missing:
        raise ValueError(f"Video profile '{name}' is missing {missing}")
    return name, p


def clip_spec(profile: dict, prompt: str, negative: str, vertical: bool, image_path: str | None, seed: int) -> dict:
    """The job input sent to the GPU worker (see gpu-worker/README.md)."""
    w, h = int(profile["width"]), int(profile["height"])
    if vertical:
        w, h = h, w
    spec = {"model": profile.get("model_i2v") if image_path and profile.get("model_i2v") else profile["model"],
            "prompt": prompt, "negative_prompt": negative, "width": w, "height": h, "num_frames": int(profile["frames"]),
            "fps": int(profile["fps"]), "steps": int(profile.get("steps", 30)), "guidance": float(profile.get("guidance", 5.0)), "seed": seed}
    if image_path:
        spec["image_b64"] = _image_b64(image_path, w, h)
    return spec


def _image_b64(path: str, w: int, h: int) -> str:
    """Resize/crop the start image to the clip size and send it as JPEG (well under the 10 MB request limit)."""
    from io import BytesIO

    from PIL import Image, ImageOps

    img = ImageOps.fit(Image.open(path).convert("RGB"), (w, h))
    buf = BytesIO()
    img.save(buf, "JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode()


def _save_output(output: dict, out: Path, client: httpx.Client, headers: dict | None = None) -> Path:
    """Worker output is {"video_b64": ...} or {"video_url": "https://..."}."""
    out.parent.mkdir(parents=True, exist_ok=True)
    if output.get("video_b64"):
        data = base64.b64decode(output["video_b64"])
    elif output.get("video_url"):
        url = output["video_url"]
        if urlparse(url).scheme != "https":
            raise VideoGenError("Worker returned a non-https video URL", retryable=False)
        r = client.get(url, headers=headers or {}, follow_redirects=True, timeout=300)
        r.raise_for_status()
        data = r.content
    else:
        raise VideoGenError("Worker finished without a video in its output", retryable=True)
    if not data or len(data) > MAX_CLIP_BYTES:
        raise VideoGenError(f"Clip size {len(data)} bytes is out of range", retryable=True)
    out.write_bytes(data)
    _check_video(out)
    return out


def _check_video(path: Path) -> None:
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(path)],
                       capture_output=True, text=True)
    try:
        ok = p.returncode == 0 and json.loads(p.stdout)["streams"]
    except (ValueError, KeyError):
        ok = False
    if not ok:
        path.unlink(missing_ok=True)
        raise VideoGenError("The returned file is not a playable video", retryable=True)


def _http_error(e: Exception, what: str) -> VideoGenError:
    if isinstance(e, httpx.HTTPStatusError):
        code = e.response.status_code
        if code in (401, 403):
            return VideoGenError(f"{what}: the GPU provider refused the key ({code}). Check it in Settings.", retryable=False)
        if code in (400, 404, 413, 422):
            return VideoGenError(f"{what}: request rejected ({code}): {e.response.text[:300]}", retryable=False)
        return VideoGenError(f"{what}: provider error {code}", retryable=True)
    return VideoGenError(f"{what}: {type(e).__name__}: {e}", retryable=True)


# --------------------------------------------------------------------------- providers
class Provider:
    name = "base"
    hourly = False  # billed while the machine runs (needs ensure_started/stop)

    def configured(self) -> tuple[bool, str]:
        return True, ""

    def health(self) -> dict:  # pragma: no cover - interface
        raise NotImplementedError

    def ensure_started(self) -> None:
        return None

    def stop(self) -> None:
        return None

    def submit(self, spec: dict) -> str:  # pragma: no cover - interface
        raise NotImplementedError

    def status(self, job_id: str) -> JobStatus:  # pragma: no cover - interface
        raise NotImplementedError

    def fetch(self, job_id: str, st: JobStatus, out: Path) -> Path:  # pragma: no cover - interface
        raise NotImplementedError

    def cancel(self, job_id: str) -> None:
        return None


class MockProvider(Provider):
    """Synthetic clips made locally with ffmpeg: no GPU, no network, $0. Set
    CREATOR_OS_VIDEO_GEN_MOCK_FAIL to a comma list of prompt substrings to make those
    jobs fail (used by the tests to exercise the fallback)."""

    name = "mock"

    def __init__(self):
        self.dir = get_settings().data_dir / "mock_gpu"
        self.dir.mkdir(parents=True, exist_ok=True)

    def health(self) -> dict:
        return {"ok": True, "detail": "stand-in GPU (local ffmpeg)"}

    def submit(self, spec: dict) -> str:
        jid = f"mock-{int(time.time() * 1000)}-{abs(hash(spec['prompt'])) % 10**8}-{spec['seed']}"
        fails = [s for s in get_settings().video_gen_mock_fail.split(",") if s.strip()]
        meta = {"spec": {k: v for k, v in spec.items() if k != "image_b64"}, "fail": any(s.strip() in spec["prompt"] for s in fails)}
        (self.dir / f"{jid}.json").write_text(json.dumps(meta), encoding="utf-8")
        return jid

    def status(self, job_id: str) -> JobStatus:
        f = self.dir / f"{job_id}.json"
        if not f.exists():
            return JobStatus("failed", error="unknown job")
        meta = json.loads(f.read_text(encoding="utf-8"))
        if meta.get("cancelled"):
            return JobStatus("cancelled")
        if meta["fail"]:
            return JobStatus("failed", error="mock failure")
        return JobStatus("completed", gpu_seconds=1.0)

    def fetch(self, job_id: str, st: JobStatus, out: Path) -> Path:
        spec = json.loads((self.dir / f"{job_id}.json").read_text(encoding="utf-8"))["spec"]
        out.parent.mkdir(parents=True, exist_ok=True)
        w, h = spec["width"] // 4 * 2, spec["height"] // 4 * 2  # small, even sizes keep tests fast
        dur = spec["num_frames"] / spec["fps"]
        hue = spec["seed"] * 37 % 360
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate={spec['fps']}:duration={dur:.3f}",
                        "-vf", f"hue=h={hue}", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(out)], check=True)
        return out

    def cancel(self, job_id: str) -> None:
        f = self.dir / f"{job_id}.json"
        if f.exists():
            meta = json.loads(f.read_text(encoding="utf-8"))
            meta["cancelled"] = True
            f.write_text(json.dumps(meta), encoding="utf-8")


RUNPOD_STATES = {"IN_QUEUE": "queued", "IN_PROGRESS": "running", "COMPLETED": "completed", "FAILED": "failed",
                 "CANCELLED": "cancelled", "TIMED_OUT": "failed"}


def _runpod_key() -> str:
    return secrets_store.resolve("runpod_api_key", get_settings().runpod_api_key.get_secret_value())


class RunPodServerless(Provider):
    """RunPod Serverless queue endpoint (pay per second while a worker runs)."""

    name = "runpod_serverless"

    def __init__(self, client: httpx.Client | None = None):
        st = get_settings()
        self.endpoint = st.runpod_endpoint_id.strip()
        self.base = f"https://api.runpod.ai/v2/{self.endpoint}"
        self.client = client or httpx.Client(timeout=60)

    def configured(self) -> tuple[bool, str]:
        if not self.endpoint:
            return False, "Set CREATOR_OS_RUNPOD_ENDPOINT_ID to your serverless endpoint id."
        if not _runpod_key():
            return False, "Add a RunPod API key (Settings, or CREATOR_OS_RUNPOD_API_KEY)."
        return True, ""

    def _h(self) -> dict:
        return {"authorization": _runpod_key(), "content-type": "application/json"}

    def health(self) -> dict:
        ok, why = self.configured()
        if not ok:
            raise ComputeUnavailable(why)
        try:
            r = self.client.get(f"{self.base}/health", headers=self._h())
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            err = _http_error(e, "health check")
            raise ComputeUnavailable(str(err)) from e
        j = r.json()
        return {"ok": True, "detail": f"workers {j.get('workers', {})}, jobs {j.get('jobs', {})}", "raw": j}

    def submit(self, spec: dict) -> str:
        try:
            r = self.client.post(f"{self.base}/run", headers=self._h(), json={"input": spec})
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            raise _http_error(e, "submit") from e
        jid = r.json().get("id")
        if not jid:
            raise VideoGenError("RunPod did not return a job id")
        return jid

    def status(self, job_id: str) -> JobStatus:
        try:
            r = self.client.get(f"{self.base}/status/{job_id}", headers=self._h())
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            raise _http_error(e, "status") from e
        j = r.json()
        state = RUNPOD_STATES.get(j.get("status", ""), "queued")
        out = j.get("output") if isinstance(j.get("output"), dict) else {}
        if state == "completed" and out.get("error"):
            state = "failed"
        err = str(j.get("error") or out.get("error") or "")[:500]
        return JobStatus(state, gpu_seconds=float(j.get("executionTime") or 0) / 1000.0, error=err, output=out)

    def fetch(self, job_id: str, st: JobStatus, out: Path) -> Path:
        return _save_output(st.output, out, self.client)

    def cancel(self, job_id: str) -> None:
        try:
            self.client.post(f"{self.base}/cancel/{job_id}", headers=self._h())
        except Exception as e:  # noqa: BLE001
            log.warning("cancel failed", extra={"data": {"job": job_id, "error": str(e)}})


class HTTPWorker(Provider):
    """gpu-worker/ in server mode on any machine. With CREATOR_OS_RUNPOD_POD_ID set,
    the app starts that RunPod pod when a run needs it (with a hard stop time as a
    safety net) and stops it after CREATOR_OS_VIDEO_GEN_IDLE_STOP_MINUTES idle."""

    name = "http_worker"

    def __init__(self, client: httpx.Client | None = None):
        st = get_settings()
        self.url = st.video_worker_url.rstrip("/")
        self.pod_id = st.runpod_pod_id.strip()
        self.hourly = bool(self.pod_id) or st.video_gen_hourly
        self.client = client or httpx.Client(timeout=60)

    def configured(self) -> tuple[bool, str]:
        if not self.url:
            return False, "Set CREATOR_OS_VIDEO_WORKER_URL to the GPU worker's https address."
        if urlparse(self.url).scheme != "https" and urlparse(self.url).hostname not in ("127.0.0.1", "localhost"):
            return False, "The GPU worker address must be https (or localhost)."
        if self.pod_id and not _runpod_key():
            return False, "Starting and stopping the pod needs a RunPod API key."
        return True, ""

    def _h(self) -> dict:
        tok = secrets_store.resolve("video_worker_token", get_settings().video_worker_token.get_secret_value())
        return {"authorization": f"Bearer {tok}"} if tok else {}

    def _pod_action(self, action: str, **extra) -> dict:
        r = self.client.post(f"https://api.runpod.io/v2/pods/{self.pod_id}/action", json={"action": action, **extra},
                             headers={"authorization": f"Bearer {_runpod_key()}", "content-type": "application/json"})
        if r.status_code == 409:  # already in the requested state
            return {}
        r.raise_for_status()
        return r.json() if r.content else {}

    def ensure_started(self) -> None:
        ok, why = self.configured()
        if not ok:
            raise ComputeUnavailable(why)
        if not self.pod_id:
            return
        try:
            self.client.get(f"{self.url}/health", headers=self._h(), timeout=10).raise_for_status()
            return
        except Exception:  # noqa: BLE001 - not up yet: start it
            pass
        st = get_settings()
        from datetime import timedelta

        stop_at = (utcnow() + timedelta(minutes=st.video_gen_max_minutes_per_video + st.video_gen_idle_stop_minutes)).isoformat().replace("+00:00", "Z")
        try:
            self._pod_action("start", stopAt=stop_at)  # RunPod stops it at stop_at even if this app dies
        except Exception as e:  # noqa: BLE001
            raise ComputeUnavailable(f"Could not start the GPU machine: {_http_error(e, 'start')}") from e
        log.info("gpu machine starting", extra={"data": {"pod": self.pod_id, "stop_at": stop_at}})

    def stop(self) -> None:
        if self.pod_id:
            self._pod_action("stop")
            log.info("gpu machine stopped", extra={"data": {"pod": self.pod_id}})

    def health(self) -> dict:
        ok, why = self.configured()
        if not ok:
            raise ComputeUnavailable(why)
        try:
            r = self.client.get(f"{self.url}/health", headers=self._h(), timeout=15)
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            raise ComputeUnavailable(f"GPU worker not reachable: {_http_error(e, 'health')}") from e
        return {"ok": True, "detail": json.dumps(r.json())[:300]}

    def submit(self, spec: dict) -> str:
        try:
            r = self.client.post(f"{self.url}/jobs", headers=self._h(), json={"input": spec})
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            raise _http_error(e, "submit") from e
        jid = r.json().get("id")
        if not jid:
            raise VideoGenError("Worker did not return a job id")
        return jid

    def status(self, job_id: str) -> JobStatus:
        try:
            r = self.client.get(f"{self.url}/jobs/{job_id}", headers=self._h())
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            raise _http_error(e, "status") from e
        j = r.json()
        state = j.get("status", "queued")
        if state not in TERMINAL | {"queued", "running"}:
            state = "queued"
        return JobStatus(state, gpu_seconds=float(j.get("gpu_seconds") or 0), error=str(j.get("error") or "")[:500], output=j.get("output") or {})

    def fetch(self, job_id: str, st: JobStatus, out: Path) -> Path:
        if st.output.get("video_b64") or st.output.get("video_url"):
            return _save_output(st.output, out, self.client)
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            r = self.client.get(f"{self.url}/jobs/{job_id}/video", headers=self._h(), timeout=300)
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            raise _http_error(e, "download") from e
        if len(r.content) > MAX_CLIP_BYTES:
            raise VideoGenError("Clip too large")
        out.write_bytes(r.content)
        _check_video(out)
        return out

    def cancel(self, job_id: str) -> None:
        try:
            self.client.post(f"{self.url}/jobs/{job_id}/cancel", headers=self._h())
        except Exception as e:  # noqa: BLE001
            log.warning("cancel failed", extra={"data": {"job": job_id, "error": str(e)}})


PROVIDERS = {"mock": MockProvider, "runpod_serverless": RunPodServerless, "http_worker": HTTPWorker}


def get_provider(name: str | None = None) -> Provider:
    name = (name or get_settings().video_gen_provider).strip()
    if not name:
        raise ComputeUnavailable("No GPU provider is set up (CREATOR_OS_VIDEO_GEN_PROVIDER is empty).")
    if name not in PROVIDERS:
        raise ComputeUnavailable(f"Unknown GPU provider '{name}'. Choose one of: {', '.join(PROVIDERS)}")
    return PROVIDERS[name]()


def describe() -> dict:
    """What the dashboard shows: provider, whether it is set up, profiles, limits. No secrets."""
    st = get_settings()
    info = {"provider": st.video_gen_provider or None, "configured": False, "detail": "", "hourly": False,
            "profiles": {k: {"label": v.get("label", k), "model": v.get("model"), "license": v.get("license", {}).get("license"),
                             "est_gpu_s_per_clip": v.get("est_gpu_s_per_clip")} for k, v in profiles().items()},
            "default_profile": st.video_gen_default_profile, "start_from": st.video_gen_start_from, "overlay": st.video_gen_overlay,
            "limits": {"usd_per_hour": st.video_gen_usd_per_hour, "max_usd_per_video": st.video_gen_max_usd_per_video,
                       "monthly_budget_usd": st.video_gen_monthly_budget_usd, "max_minutes_per_video": st.video_gen_max_minutes_per_video,
                       "clip_timeout_s": st.video_gen_clip_timeout_s, "clip_retries": st.video_gen_clip_retries,
                       "max_parallel_jobs": st.video_gen_max_parallel_jobs, "idle_stop_minutes": st.video_gen_idle_stop_minutes},
            "paid_calls_enabled": st.allow_paid_calls}
    try:
        p = get_provider()
        ok, why = p.configured()
        info.update(configured=ok, detail=why, hourly=p.hourly)
    except ComputeUnavailable as e:
        info["detail"] = str(e)
    return info


# --------------------------------------------------------------------------- idle stop (hourly machines)
_ACTIVE_KEY = "video_gen:last_active"


def touch_active() -> None:
    with session() as s:
        rec = s.get(Setting, _ACTIVE_KEY)
        val = {"at": utcnow().isoformat(), "stopped": False}
        if rec:
            rec.value = val
        else:
            s.add(Setting(key=_ACTIVE_KEY, value=val))


def stop_if_idle(busy: bool) -> bool:
    """Called by the worker's poller. Stops an hourly machine after the idle window.
    Returns True when it sent a stop."""
    from datetime import datetime, timedelta

    st = get_settings()
    if busy or not st.video_gen_provider:
        return False
    with session() as s:
        rec = s.get(Setting, _ACTIVE_KEY)
        val = dict(rec.value) if rec else None
    if not val or val.get("stopped"):
        return False
    if datetime.fromisoformat(val["at"]) > utcnow() - timedelta(minutes=st.video_gen_idle_stop_minutes):
        return False
    try:
        p = get_provider()
        if not p.hourly:
            return False
        p.stop()
    except Exception as e:  # noqa: BLE001
        log.warning("idle stop failed; will retry", extra={"data": {"error": str(e)}})
        return False
    with session() as s:
        s.get(Setting, _ACTIVE_KEY).value = {**val, "stopped": True}
    return True
