"""What went into each video, kept beside its numbers so the growth agent can tie results to choices.

This app's own uploads (Fatal Flaws) get their recipe from its runs. Any other video, such as a studio story, gets
one through POST /api/growth/recipes. Only the known fields below are kept, so a recipe stays small and readable."""
from __future__ import annotations

import re

from ..db import GrowthRecipe, Publication, Run, Topic, Video, session, utcnow

FIELDS = {
    "channel": str, "title": str, "kind": str, "topic": str, "angle": str, "topic_format": str, "episode_format": str,
    "series": str, "part": int, "of": int, "hook": str, "thumbnail_style": str, "duration_s": float, "source": str, "story": str,
}


def title_features(title: str) -> dict:
    """Plain facts about a title that experiments compare: length, question or not, a number in it, part label."""
    t = (title or "").strip()
    return {"title_chars": len(t), "title_question": t.endswith("?"), "title_number": bool(re.search(r"\d", t)),
            "title_part_label": bool(re.search(r"\bpart\s*\d", t, re.I))}


def clean(data: dict) -> dict:
    out = {}
    for k, typ in FIELDS.items():
        v = data.get(k)
        if v is None or v == "":
            continue
        try:
            out[k] = typ(v)
        except (TypeError, ValueError):
            continue
    if out.get("title"):
        out.update(title_features(out["title"]))
    return out


def save(youtube_video_id: str, data: dict, source: str) -> dict:
    data = clean(data)
    with session() as s:
        r = s.get(GrowthRecipe, youtube_video_id)
        if r:
            if r.source == "creator_os" and source != "creator_os":
                data = {**r.data, **data}
            r.data, r.source, r.updated_at = data, source, utcnow()
        else:
            s.add(GrowthRecipe(youtube_video_id=youtube_video_id, source=source, data=data))
    return data


def from_creator_os() -> int:
    """Recipes for this app's uploaded videos, from their runs, topics and metadata. Returns how many were written."""
    rows = []
    with session() as s:
        for p in s.query(Publication).filter(Publication.status == "uploaded", Publication.youtube_video_id.isnot(None)):
            v = s.get(Video, p.video_id)
            if not v:
                continue
            t = s.get(Topic, v.topic_id) if v.topic_id else None
            run = s.get(Run, v.run_id) if v.run_id else None
            meta, params = v.metadata_ or {}, (run.params if run else {}) or {}
            series = meta.get("series")
            rows.append((p.youtube_video_id, {
                "channel": params.get("channel") or "fatal-flaws", "title": meta.get("title", ""), "kind": v.kind,
                "topic": t.title if t else "", "angle": t.angle if t else "", "topic_format": t.format if t else "",
                "episode_format": params.get("episode_format", ""),
                "series": series.get("name") if isinstance(series, dict) else series,
                "part": meta.get("part"), "of": meta.get("of"), "duration_s": v.duration_s,
            }))
    for yid, data in rows:
        with session() as s:
            existing = s.get(GrowthRecipe, yid)
            if existing and existing.source != "creator_os":
                continue  # a recipe someone sent wins over the one worked out here
        save(yid, data, "creator_os")
    return len(rows)
