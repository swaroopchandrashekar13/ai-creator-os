"""Shared clip generator for the optional AI video worker (runs on the rented GPU, not in the app).

Input (the app's providers/video_gen.py clip_spec):
  model, prompt, negative_prompt, width, height, num_frames, fps, steps, guidance, seed, image_b64 (optional)
Output: {"video_b64": <mp4 bytes, base64>, "seconds": <generation time>, "model": <model id>}

UNTESTED ON A GPU. Written against the Hugging Face diffusers API (DiffusionPipeline,
export_to_video). Video pipelines change between diffusers releases; if a model will not
load, pin a diffusers version that supports it or point the profile at a model that does.
"""
from __future__ import annotations

import base64
import io
import os
import tempfile
import threading
import time

import torch
from diffusers import DiffusionPipeline
from diffusers.utils import export_to_video
from PIL import Image

ALLOWED_MODELS = {m.strip() for m in os.environ.get("ALLOWED_MODELS", "").split(",") if m.strip()}  # empty = any
MAX_FRAMES = int(os.environ.get("MAX_FRAMES", "241"))
MAX_PIXELS = int(os.environ.get("MAX_PIXELS", str(1280 * 720)))
_pipes: dict[tuple[str, bool], object] = {}
_lock = threading.Lock()  # one generation at a time per GPU


class BadInput(ValueError):
    """The request can never succeed as sent (the app does not retry these)."""


def _validate(spec: dict) -> dict:
    model = str(spec.get("model") or "")
    if not model or (ALLOWED_MODELS and model not in ALLOWED_MODELS):
        raise BadInput(f"model {model!r} is not allowed on this worker")
    w, h, n = int(spec.get("width", 0)), int(spec.get("height", 0)), int(spec.get("num_frames", 0))
    if w <= 0 or h <= 0 or w * h > MAX_PIXELS or w % 16 or h % 16:
        raise BadInput("width and height must be positive multiples of 16 within MAX_PIXELS")
    if not 1 <= n <= MAX_FRAMES:
        raise BadInput(f"num_frames must be 1..{MAX_FRAMES}")
    if not str(spec.get("prompt") or "").strip():
        raise BadInput("prompt is empty")
    return spec


def _load(model: str, i2v: bool):
    key = (model, i2v)
    if key in _pipes:
        return _pipes[key]
    kw = {"torch_dtype": torch.bfloat16}
    pipe = None
    if i2v:  # some families keep image-to-video in a separate pipeline class on the same checkpoint
        import diffusers

        for cls in ("WanImageToVideoPipeline", "LTXConditionPipeline", "LTXImageToVideoPipeline", "HunyuanVideoImageToVideoPipeline"):
            if hasattr(diffusers, cls):
                try:
                    pipe = getattr(diffusers, cls).from_pretrained(model, **kw)
                    break
                except Exception:  # noqa: BLE001 - wrong family; try the next
                    pipe = None
    if pipe is None:
        pipe = DiffusionPipeline.from_pretrained(model, **kw)
    if os.environ.get("CPU_OFFLOAD") == "1":
        pipe.enable_model_cpu_offload()  # fits bigger models on smaller cards, slower
    else:
        pipe.to("cuda")
    _pipes[key] = pipe
    return pipe


def generate(spec: dict) -> dict:
    spec = _validate(spec)
    image = None
    if spec.get("image_b64"):
        image = Image.open(io.BytesIO(base64.b64decode(spec["image_b64"]))).convert("RGB")
    t0 = time.time()
    with _lock:
        pipe = _load(spec["model"], image is not None)
        args = dict(prompt=spec["prompt"], negative_prompt=spec.get("negative_prompt") or None, width=int(spec["width"]),
                    height=int(spec["height"]), num_frames=int(spec["num_frames"]), num_inference_steps=int(spec.get("steps", 30)),
                    guidance_scale=float(spec.get("guidance", 5.0)),
                    generator=torch.Generator("cuda").manual_seed(int(spec.get("seed", 0))))
        if image is not None:
            args["image"] = image
        try:
            frames = pipe(**args).frames[0]
        except TypeError:
            args.pop("negative_prompt", None)  # a few pipelines take no negative prompt
            frames = pipe(**args).frames[0]
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "clip.mp4")
        export_to_video(frames, path, fps=int(spec.get("fps", 24)))
        with open(path, "rb") as f:
            data = f.read()
    return {"video_b64": base64.b64encode(data).decode(), "seconds": round(time.time() - t0, 1), "model": spec["model"]}
