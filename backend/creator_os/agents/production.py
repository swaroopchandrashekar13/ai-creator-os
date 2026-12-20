"""Production agents: voice, image (key frames), video generation (scene
clips), video editing (assembly + mix + captions), Shorts and thumbnails."""
from __future__ import annotations

import re
from pathlib import Path

from pydantic import BaseModel, Field

from .. import episode
from ..config import get_settings
from ..db import Asset, Channel, session
from ..media import graphics, render, sfx
from ..providers import music as music_provider
from ..providers.tts import LICENSES as TTS_LICENSES
from ..providers.tts import TTSChain, probe_duration
from .base import Agent, NonRetryable
from .common import load_json, run_dir, save_json, sentences

SENTENCE_GAP = 0.22
SCENE_TAIL = 0.55


def _theme_dict(brand: dict | None = None) -> dict:
    th = graphics.Theme.from_brand(brand)
    return {k: getattr(th, k) for k in ("bg_top", "bg_bottom", "text", "muted", "accent", "accent2", "danger", "panel", "brand_name")}


def _brand() -> dict:
    with session() as s:
        ch = s.query(Channel).first()
        return dict(ch.brand) if ch and ch.brand else {"name": "Creator OS"}


def _asset(run_id, kind, path, provider, license, **meta):
    with session() as s:
        s.add(Asset(run_id=run_id, kind=kind, path=str(path), provider=provider, license=license, meta=meta))


def synthesize_lines(texts: list[str], out_dir: Path, prefix: str, run_id: str) -> dict:
    """Synthesize each sentence separately -> exact sentence timings.
    Returns {"wav": path, "duration": s, "sentences": [{text,start,end}], "provider": name}."""
    tts = TTSChain()
    out_dir.mkdir(parents=True, exist_ok=True)
    parts, t, provider = [], 0.0, None
    sent_list = [s for txt in texts for s in sentences(txt)]
    segs = []
    for i, snt in enumerate(sent_list):
        wav = out_dir / f"{prefix}_{i:03d}.wav"
        dur, provider = tts.synthesize(snt, wav)
        segs.append({"path": str(wav), "start": t})
        parts.append({"text": snt, "start": round(t, 3), "end": round(t + dur, 3)})
        t += dur + SENTENCE_GAP
    total = max(0.0, t - SENTENCE_GAP)
    out = out_dir / f"{prefix}.wav"
    render.build_narration_track(segs, total, out)
    return {"wav": str(out), "duration": total, "sentences": parts, "provider": provider}


# =========================================================================== Voice
class VoiceIn(BaseModel):
    storyboard_path: str


class VoiceOut(BaseModel):
    manifest_path: str
    total_s: float
    provider: str


class VoiceGenerationAgent(Agent[VoiceIn, VoiceOut]):
    name = "voice"
    responsibility = "Generate narration audio per scene with sentence-level timing."
    system_prompt = "Natural pacing, consistent voice across a channel."
    input_model, output_model = VoiceIn, VoiceOut
    permissions = frozenset({"tts"})
    timeout_s = 1800

    def execute(self, p: VoiceIn, run_id: str) -> VoiceOut:
        sb = load_json(p.storyboard_path)
        vdir = run_dir(run_id) / "voice"
        scenes, provider = [], None
        for sc in sb["scenes"]:
            if sc["kind"] == "narration" and sc["text"].strip():
                r = synthesize_lines([sc["text"]], vdir, sc["id"], run_id)
                provider = r["provider"]
                dur = max(sc["min_duration"], r["duration"] + SCENE_TAIL)
                scenes.append({"id": sc["id"], "wav": r["wav"], "speech_s": r["duration"], "duration": round(dur, 3), "sentences": r["sentences"]})
            else:
                scenes.append({"id": sc["id"], "wav": None, "speech_s": 0.0, "duration": sc["min_duration"], "sentences": []})
        total = sum(s["duration"] for s in scenes)
        path = save_json(vdir / "manifest.json", {"scenes": scenes, "total_s": total, "provider": provider})
        _asset(run_id, "audio", vdir, provider or "none", TTS_LICENSES.get(provider or "", {}), scenes=len(scenes))
        return VoiceOut(manifest_path=path, total_s=round(total, 2), provider=provider or "none")


# =========================================================================== Image (key frames)
class ImageIn(BaseModel):
    storyboard_path: str


class ImageOut(BaseModel):
    keyframes: list[str]
    provider: str


class ImageGenerationAgent(Agent[ImageIn, ImageOut]):
    name = "image"
    responsibility = "Produce still key frames for every scene (review sheet, thumbnail source)."
    input_model, output_model = ImageIn, ImageOut
    permissions = frozenset({"image_gen"})

    def execute(self, p: ImageIn, run_id: str) -> ImageOut:
        sb = load_json(p.storyboard_path)
        st = get_settings()
        theme = graphics.Theme(**_theme_dict(_brand()))
        out_dir = run_dir(run_id) / "keyframes"
        out_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for i, sc in enumerate(sb["scenes"]):
            ctx = graphics.Ctx(W=960, H=540, theme=theme, section=sc.get("section", ""), seed=i + 1)
            img = graphics.background_frame(ctx, 0)
            graphics.draw_scene(img, sc["visual"], 30.0, 60.0, ctx)
            path = out_dir / f"{i:03d}_{sc['id']}.jpg"
            img.convert("RGB").save(path, quality=85)
            paths.append(str(path))
        _asset(run_id, "image", out_dir, "motion_graphics", graphics.LICENSE, frames=len(paths))
        _ = st
        return ImageOut(keyframes=paths, provider="motion_graphics")


# =========================================================================== Video generation (scene clips)
class VideoGenIn(BaseModel):
    storyboard_path: str
    voice_manifest_path: str
    ai_clips: dict[str, list[str]] = Field(default_factory=dict)  # scene id -> AI clips (optional)
    overlay: str = "auto"
    opening: dict[str, str] = Field(default_factory=dict)  # scene id -> HyperFrames clip (agents/opening.py)


class VideoGenOut(BaseModel):
    clips: list[str]
    total_s: float
    provider: str


class VideoGenerationAgent(Agent[VideoGenIn, VideoGenOut]):
    name = "video_generation"
    responsibility = "Render animated 16:9 scene clips for every storyboard scene."
    input_model, output_model = VideoGenIn, VideoGenOut
    permissions = frozenset({"render", "image_gen"})
    timeout_s = 3600
    max_attempts = 2

    def execute(self, p: VideoGenIn, run_id: str) -> VideoGenOut:
        st = get_settings()
        sb = load_json(p.storyboard_path)
        vm = {s["id"]: s for s in load_json(p.voice_manifest_path)["scenes"]}
        total = sum(vm[s["id"]]["duration"] for s in sb["scenes"])
        cdir = run_dir(run_id) / "clips"
        cdir.mkdir(parents=True, exist_ok=True)
        jobs, t = [], 0.0
        theme = _theme_dict(_brand())
        used_ai, used_open = 0, False
        for i, sc in enumerate(sb["scenes"]):
            dur = vm[sc["id"]]["duration"]
            job = {"W": st.long_width, "H": st.long_height, "fps": st.fps, "duration": dur, "theme": theme, "section": sc.get("section", ""),
                   "progress": (t / total, (t + dur) / total), "seed": 1, "spec": sc["visual"], "t_offset": t,
                   "out": str(cdir / f"{i:03d}_{sc['id']}.mp4")}
            if sc["id"] in p.opening and _attach_ai(job, [p.opening[sc["id"]]], "never", cdir / f"open_{i:03d}_{sc['id']}.mp4", self):
                used_open = True  # the animation replaces the scene's graphics; only the progress bar is drawn on it
            else:
                used_ai += _attach_ai(job, p.ai_clips.get(sc["id"]), p.overlay, cdir / f"ai_{i:03d}_{sc['id']}.mp4", self)
            jobs.append(job)
            t += dur
        clips = render.render_scenes(jobs, workers=st.render_workers)
        return VideoGenOut(clips=clips, total_s=round(total, 2), provider="+".join(["hyperframes"] * used_open + ["ai_video"] * bool(used_ai) + ["motion_graphics"]))


def _attach_ai(job: dict, paths: list[str] | None, overlay_mode: str, out: Path, agent) -> int:
    """Use AI footage as this scene's background when it exists. A clip that can't be
    conformed is dropped and the scene renders as motion graphics (never fails the run)."""
    paths = [x for x in (paths or []) if Path(x).exists()]
    if not paths:
        return 0
    try:
        render.conform_clip(paths, out, job["W"], job["H"], job["fps"], job["duration"])
    except Exception as e:  # noqa: BLE001
        agent.log.warning("AI clip unusable; scene uses motion graphics", extra={"data": {"out": str(out), "error": str(e)[:300]}})
        return 0
    vtype = job["spec"].get("type", "")
    job["bg_video"] = str(out)
    job["overlay"] = overlay_mode == "always" or (overlay_mode == "auto" and vtype in DATA_SCENES)
    return 1


DATA_SCENES = {"title", "chapter", "big_stat", "timeline", "compare", "flow", "bars", "quote", "text_reveal"}


# =========================================================================== Video editing (assembly)
class EditIn(BaseModel):
    storyboard_path: str
    voice_manifest_path: str
    clips: list[str]
    mood: str = "mystery"
    opened: list[str] = Field(default_factory=list)  # scenes replaced by a HyperFrames opening (their motion isn't in the spec)


class EditOut(BaseModel):
    video_path: str
    captions_path: str
    duration_s: float
    chapters: list[dict]


class VideoEditingAgent(Agent[EditIn, EditOut]):
    name = "video_editing"
    responsibility = "Assemble clips, narration and music; mix and normalise audio; write captions and chapters."
    input_model, output_model = EditIn, EditOut
    permissions = frozenset({"render"})
    timeout_s = 1800

    def execute(self, p: EditIn, run_id: str) -> EditOut:
        rd = run_dir(run_id)
        sb = load_json(p.storyboard_path)
        vm = load_json(p.voice_manifest_path)
        silent = render.concat_videos(p.clips, rd / "long_silent.mp4")
        segs, cues, chapters, t = [], [], [], 0.0
        sec_seen = None
        for sc, v in zip(sb["scenes"], vm["scenes"]):
            sec = sc.get("section") or "Introduction"
            if sec != sec_seen:
                chapters.append({"start": round(t, 2), "title": sec})
                sec_seen = sec
            if v["wav"]:
                segs.append({"path": v["wav"], "start": t})
                for snt in v["sentences"]:
                    cues += render.split_cue(snt["text"], t + snt["start"], t + snt["end"])
            t += v["duration"]
        narr = render.build_narration_track(segs, t, rd / "narration.wav")
        score = music_provider.generate(rd / "music.wav", t + 1, mood=p.mood)
        _asset(run_id, "music", score, "procedural_score", music_provider.LICENSE)
        events, at = [], 0.0
        for sc, v in zip(sb["scenes"], vm["scenes"]):
            events += sfx.scene_events(sc["visual"], at, v["duration"], opened=sc["id"] in p.opened)
            at += v["duration"]
        hits = sfx.build_track(events, t + 1, rd / "sfx.wav")
        _asset(run_id, "audio", hits, "procedural_sfx", sfx.LICENSE, events=len(events))
        out = render.mix_and_mux(silent, narr, score, rd / "long_form.mp4", sfx=hits)
        srt = render.write_srt(cues, rd / "long_form.en.srt")
        _asset(run_id, "subtitle", srt, "creator_os", {"license": "Original work generated by this system", "commercial_use": True})
        _asset(run_id, "video", out, "ffmpeg", graphics.LICENSE, duration=t)
        for tmp in (silent, narr, score, hits):  # large intermediates; the muxed file is the deliverable
            Path(tmp).unlink(missing_ok=True)
        return EditOut(video_path=str(out), captions_path=str(srt), duration_s=round(t, 2), chapters=chapters)


# =========================================================================== Shorts
class ShortsIn(BaseModel):
    script_path: str
    verified_path: str
    count: int = 2
    max_seconds: float = 58.0
    ai_clips: dict[str, list[str]] = Field(default_factory=dict)  # "short<k>:hook|fact:<id>|payoff" -> AI clips
    overlay: str = "auto"
    storyboard_path: str | None = None  # its drawings are reused, cropped for the tall frame


class ShortsOut(BaseModel):
    shorts: list[dict]
    rejected: list[dict] = Field(default_factory=list)


class ShortsGenerationAgent(Agent[ShortsIn, ShortsOut]):
    name = "shorts"
    responsibility = "Create 2-4 standalone vertical Shorts with hooks, narration and burned-in captions."
    system_prompt = "A Short must make sense with no context: hook in the first second, one idea, a payoff."
    input_model, output_model = ShortsIn, ShortsOut
    permissions = frozenset({"render", "tts", "llm"})
    timeout_s = 3600
    max_attempts = 2

    def execute(self, p: ShortsIn, run_id: str) -> ShortsOut:
        st = get_settings()
        script = load_json(p.script_path)
        facts = {f["id"]: f for f in load_json(p.verified_path)["facts"]}
        beats = {fid: b["text"] for s in script["sections"] for b in s["beats"] for fid in b.get("fact_ids", [])}
        theme = _theme_dict(_brand())
        board = [sc for sc in load_json(p.storyboard_path)["scenes"] if sc["kind"] == "narration"] if p.storyboard_path else []
        made, rejected = [], []
        plans = script.get("shorts", [])
        series = bool(plans) and all(pl.get("part") for pl in plans)  # the engineer's cut: Part 1, 2, 3 of one story
        max_s = min(p.max_seconds, episode.SHORT_MAX_SECONDS) if series else p.max_seconds
        for k, plan in enumerate(plans):
            if len(made) >= (len(plans) if series else p.count):
                break
            spoken = [str(x).strip() for x in plan.get("lines") or [] if str(x).strip()]  # written for the Short: short and in order
            ids, said = [], set()
            for f in plan["fact_ids"]:  # two facts told in one beat would speak that beat twice
                if f in facts and (beats.get(f) or f) not in said:
                    ids.append(f)
                    said.add(beats.get(f) or f)
            if not plan.get("hook") or not plan.get("payoff") or not ids:
                rejected.append({"title": plan.get("title"), "reason": "missing hook, payoff or verified facts (not standalone)"})
                continue
            sdir = run_dir(run_id) / "shorts" / f"short_{k + 1}"
            # fit to length: drop trailing lines (or facts) until the Short fits
            recap = [plan["recap"]] if series and plan.get("recap") else []
            tail = [episode.end_line(plan["part"], plan["of"])] if series else []
            while True:
                body = spoken or [beats.get(f) or facts[f].get("narration") or facts[f]["claim"] for f in ids]
                lines = [*recap, plan["hook"], *body, plan["payoff"], *tail]
                vo = synthesize_lines(lines, sdir / "voice", "vo", run_id)
                if vo["duration"] + 0.8 <= max_s or len(body) == 1:
                    break
                spoken, ids = (spoken[:-1], ids) if spoken else ([], ids[:-1])
            body_ids = [ids[min(i, len(ids) - 1)] for i in range(len(body))]  # which fact each spoken line shows
            if vo["duration"] + 0.8 > max_s:
                rejected.append({"title": plan["title"], "reason": f"too long ({vo['duration']:.0f}s) even with one fact"})
                if series:
                    break  # a missing part breaks the chain: stop here, the check below says why
                continue
            # one visual per narration line, timed to its sentences
            line_specs = short_visuals(plan, body_ids, facts, beats, board)
            if series:  # the recap card carries "PART n OF 3"; the end line gets its own card
                line_specs = [*([_card(plan["recap"])] if recap else []), *line_specs, _card(tail[0])]
            sent_counts = [len(sentences(x)) for x in lines]
            idx, jobs, t0 = 0, [], 0.0
            total = vo["duration"] + 0.8
            for li, (spec, n) in enumerate(zip(line_specs, sent_counts)):
                sents = vo["sentences"][idx : idx + n]
                idx += n
                start = 0.0 if li == 0 else t0
                end = (sents[-1]["end"] + SENTENCE_GAP) if li < len(lines) - 1 else total
                words = [(w, ws - start, we - start) for s in sents for (w, ws, we) in render.word_timings(s["text"], s["start"], s["end"])]
                label = episode.part_label(plan["part"], plan["of"]) if series and plan["part"] > 1 and li == 0 else ""
                job = {"W": st.short_width, "H": st.short_height, "fps": st.fps, "duration": round(end - start, 3), "theme": theme, "section": label,
                       "progress": (start / total, end / total), "seed": 2, "spec": spec, "t_offset": start, "words": words,
                       "out": str(sdir / f"clip_{li:02d}.mp4")}
                first = len(recap)  # the hook's line
                name = ("recap" if li < first else "hook" if li == first else "payoff" if li == len(lines) - 1 - len(tail)
                        else "end" if li >= len(lines) - len(tail) else f"fact:{body_ids[li - 1 - first]}")
                _attach_ai(job, p.ai_clips.get(f"short{k + 1}:{name}"), p.overlay, sdir / f"ai_{li:02d}.mp4", self)
                jobs.append(job)
                t0 = end
            clips = render.render_scenes(jobs, workers=st.render_workers)
            silent = render.concat_videos(clips, sdir / "silent.mp4")
            payoff_at = jobs[-1 - len(tail)]["progress"][0] * total  # where the payoff (or the cliffhanger) starts
            score = music_provider.generate(sdir / "music.wav", total + 1, mood="drive", seed=11 + k, hit_at=payoff_at)
            narr_pad = sdir / "narration.wav"
            render.build_narration_track([{"path": vo["wav"], "start": 0.0}], total, narr_pad)
            events = [(0.0, "impact", 0.8)]  # the first frame lands with a hit
            for job in jobs:
                events += sfx.scene_events(job["spec"], job["progress"][0] * total, job["duration"])
            hits = sfx.build_track(events, total + 1, sdir / "sfx.wav", seed=5 + k)
            out = render.mix_and_mux(silent, narr_pad, score, sdir / f"short_{k + 1}.mp4", music_db=-19, sfx=hits, sfx_db=-8)
            for tmp in (silent, narr_pad, score, hits):
                Path(tmp).unlink(missing_ok=True)
            cues = [c for s in vo["sentences"] for c in render.split_cue(s["text"], s["start"], s["end"], 42)]
            srt = render.write_srt(cues, sdir / f"short_{k + 1}.en.srt")
            _asset(run_id, "video", out, "ffmpeg", graphics.LICENSE, video_kind="short")
            made.append({"path": str(out), "captions_path": str(srt), "title": plan["title"], "hook": plan["hook"], "payoff": plan["payoff"],
                         "fact_ids": ids, "duration_s": round(total, 2), "standalone_check": {"hook": True, "payoff": True, "facts": len(ids)},
                         **({key: plan.get(key) for key in ("part", "of", "recap", "cliffhanger", "series", "hashtag", "story")} | {"end_line": tail[0]}
                            if series else {})})
        if series and len(made) < len(plans):
            raise NonRetryable(f"The Shorts series is missing part {len(made) + 1} of {len(plans)}, so it can't chain: {rejected}")
        if len(made) < min(2, p.count):
            raise NonRetryable(f"Only {len(made)} Shorts met the standalone-value bar: {rejected}")
        return ShortsOut(shorts=made, rejected=rejected)


def _card(text: str) -> dict:
    """A line on its own card: whole sentences, never cut."""
    first = (sentences(text) or [text])[0].strip()
    return {"type": "title", "title": text.strip() if len(text) <= 110 else first, "subtitle": ""}


def short_visuals(plan: dict, ids: list[str], facts: dict, beats: dict, board: list[dict]) -> list[dict]:
    """One visual per spoken line: hook, each fact, payoff. The storyboard's picture of the same beat comes
    first; the hook and the payoff take drawings the Short doesn't use otherwise."""
    def card(text: str) -> dict:
        first = (sentences(text) or [text])[0].strip()
        return {"type": "title", "title": text.strip() if len(text) <= 110 else first, "subtitle": ""}  # whole sentences, never cut

    by_text = {sc["text"]: sc["visual"] for sc in board}
    body = []
    for f in ids:
        spec = facts[f].get("visual") or by_text.get(beats.get(f, ""))
        body.append({k: v for k, v in spec.items() if k not in ("join_prev", "join_next", "title" if spec["type"] == "diagram" else "")} if spec else card(beats.get(f) or facts[f]["claim"]))
    drawings = [sc["visual"] for sc in board if sc["visual"]["type"] == "diagram"]
    used = [by_text.get(beats.get(f, "")) for f in ids]
    free = [d for d in drawings if d not in used]
    strip = lambda d: {k: v for k, v in d.items() if k not in ("join_prev", "join_next", "title")}  # noqa: E731
    stems = lambda s: {w[:6] for w in re.findall(r"[a-z]{4,}", s.lower())}  # noqa: E731  ("bulldozers" meets "bulldozer")
    texts = {id(sc["visual"]): stems(sc["text"]) for sc in board}
    near = lambda s, ds: max(ds, key=lambda d: len(stems(s) & texts[id(d)]), default=None)  # noqa: E731  (the drawing whose beat is closest)
    hook = near(f"{plan['title']} {plan['hook']}", free)
    end = near(plan["payoff"], [d for d in free if d is not hook])
    title = re.sub(r"\s*#\w+", "", plan["title"]).strip()
    # the first frame decides the swipe: open in the middle of the action, already drawn, not fading in from black
    opening = {**strip(hook), "title": title, "join_prev": True, "t_shift": 0.45} if hook else card(title)
    return [opening, *body, strip(end) if end else card(plan["payoff"])]


# =========================================================================== Thumbnails
class ThumbIn(BaseModel):
    script_path: str
    storyboard_path: str
    shorts: list[dict] = Field(default_factory=list)


class ThumbOut(BaseModel):
    long_variants: list[str]
    headline: str


class ThumbnailGenerationAgent(Agent[ThumbIn, ThumbOut]):
    name = "thumbnail"
    responsibility = "Create high-contrast 1280x720 thumbnails (two variants for testing) that match the video honestly."
    system_prompt = "Short, legible, curiosity without misleading. The thumbnail must reflect what the video actually shows."
    input_model, output_model = ThumbIn, ThumbOut
    permissions = frozenset({"image_gen"})

    def execute(self, p: ThumbIn, run_id: str) -> ThumbOut:
        script = load_json(p.script_path)
        headline = script.get("thumbnail_text") or script.get("title") or "Untitled"
        out = render_thumbnail_variants(run_id, headline, p.storyboard_path)  # the SEO step re-draws them with its short text
        return ThumbOut(long_variants=out, headline=headline)


def render_thumbnail_variants(run_id: str, headline: str, storyboard_path: str, record_assets: bool = True) -> list[str]:
    """Two 1280x720 variants (thumb_a, thumb_b) with the same headline and different hero visuals."""
    sb = load_json(storyboard_path)
    theme = graphics.Theme(**_theme_dict(_brand()))
    pref = graphics.THUMBNAIL_HEROES
    by_type: dict[str, dict] = {}
    for sc in sb["scenes"]:
        by_type.setdefault(sc["visual"]["type"], sc["visual"])
    drawings: dict = {}
    for i, sc in enumerate(sb["scenes"]):
        if sc["visual"]["type"] == "diagram":
            drawings.setdefault(sc["visual"].get("set", i), sc["visual"])
    visual_scenes = list(drawings.values()) + [by_type[t] for t in pref if t in by_type and t != "diagram"]  # one per set, first scene of each
    if not visual_scenes:
        raise NonRetryable("No suitable hero visual for a thumbnail")
    out = []
    tdir = run_dir(run_id) / "thumbnails"
    tdir.mkdir(parents=True, exist_ok=True)
    picks = [visual_scenes[0], visual_scenes[min(len(visual_scenes) - 1, 1)]]
    for i, spec in enumerate(picks):
        path = tdir / f"thumb_{'ab'[i]}.jpg"
        graphics.render_thumbnail(path, headline, spec, theme)
        if path.stat().st_size > 2_000_000:
            raise NonRetryable("Thumbnail exceeds YouTube's 2 MB limit")
        out.append(str(path))
        if record_assets:
            _asset(run_id, "thumbnail", path, "motion_graphics", graphics.LICENSE)
    return out


_ = probe_duration
