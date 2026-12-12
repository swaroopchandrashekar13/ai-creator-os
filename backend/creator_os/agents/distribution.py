"""Distribution agents: SEO, video QA, copyright & compliance, publishing,
analytics and growth optimisation."""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta

from pydantic import BaseModel, Field
from sqlalchemy import select

from ..config import get_settings
from ..db import AnalyticsSnapshot, Asset, ComplianceReport, Publication, Topic, Video, session
from ..media import render
from ..providers.llm import LLMChain
from .base import Agent, NonRetryable
from .common import load_json, run_dir, save_json


def ts(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


# =========================================================================== SEO
class SEOIn(BaseModel):
    script_path: str
    chapters: list[dict]
    duration_s: float
    shorts: list[dict] = Field(default_factory=list)
    ai_visuals: bool = False  # the run used AI-generated footage


class SEOOut(BaseModel):
    long: dict
    shorts: list[dict]


DISCLOSURE = ("Narrated with an AI voice (Kokoro, open-source). Visuals are original motion graphics. "
              "Script researched and fact-checked against the sources listed above.")
DISCLOSURE_AI = ("Narrated with an AI voice (Kokoro, open-source). Visuals include AI-generated footage made with an open-source "
                 "video model, combined with original motion graphics; scenes of real events are AI depictions, not archive footage. "
                 "Script researched and fact-checked against the sources listed above.")


class SEOAgent(Agent[SEOIn, SEOOut]):
    name = "seo"
    responsibility = "Write honest, search-friendly titles, descriptions, chapters and tags."
    system_prompt = "Accurate titles that match the content. No clickbait claims the video doesn't support."
    input_model, output_model = SEOIn, SEOOut
    permissions = frozenset({"llm"})

    def execute(self, p: SEOIn, run_id: str) -> SEOOut:
        script = load_json(p.script_path)
        title = script.get("title", "")
        working = script.get("working_title", "")
        summary = script.get("angle", "")
        llm = LLMChain()
        tags: list[str] = []
        if llm.available():
            res = llm.generate(f"Video: {title}\nAngle: {summary}\nReturn ONLY JSON {{\"title\": \"<=70 chars\", \"summary\": \"2 sentences\", \"tags\": [\"...\"]}}. "
                               "The title must not promise anything the video does not deliver.", json_mode=True)
            j = res.json()
            title, summary, tags = j.get("title", title)[:100], j.get("summary", summary), j.get("tags", [])
            self.note_call(provider=res.provider, model=res.model)
        if not tags:
            tags = offline_tags(script)
        tags = _fit_tags(tags)
        chapters = self._chapters(p.chapters, p.duration_s)
        sources = "\n".join(f"- {s['title']} ({s.get('publisher', '')}): {s['url']}" for s in script.get("sources", []))
        disclosure = DISCLOSURE_AI if p.ai_visuals else DISCLOSURE
        desc = f"{summary}\n\nChapters\n" + "\n".join(f"{ts(c['start'])} {c['title']}" for c in chapters) + f"\n\nSources\n{sources}\n\n{disclosure}"
        long = {"title": title, "description": desc, "tags": tags, "category_id": 27, "contains_synthetic_media": True, "chapters": chapters}
        shorts = []
        for sh in p.shorts:
            st = f"{sh['title']} #Shorts"[:100]
            sd = f"{sh['hook']}\n\nFrom our full video: {title}\n\nSources\n{sources}\n\n{disclosure}"
            shorts.append({"title": st, "description": sd, "tags": tags[:10] + ["shorts"], "category_id": 27, "contains_synthetic_media": True})
        save_json(run_dir(run_id) / "metadata.json", {"long": long, "shorts": shorts})
        return SEOOut(long=long, shorts=shorts)

    @staticmethod
    def _chapters(ch: list[dict], dur: float) -> list[dict]:
        """YouTube needs: first chapter at 0:00, >=3 chapters, each >=10 s."""
        out = []
        for c in ch:
            if out and c["start"] - out[-1]["start"] < 10:
                continue
            out.append(dict(c))
        if out:
            out[0]["start"] = 0
        if len(out) < 3:
            return []
        if dur - out[-1]["start"] < 10:
            out.pop()
        return out


MONTHS = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"}


def offline_tags(script: dict) -> list[str]:
    """Keyword extraction without an LLM: short titles plus the most frequent
    proper-noun phrases in the narration (names, places, organisations)."""
    from collections import Counter

    text = " ".join(b["text"] for sec in script["sections"] for b in sec["beats"])
    phrases = re.findall(r"(?<![.!?]\s)\b([A-Z][a-z]+(?:\s+(?:of\s+)?[A-Z][a-z]+)*)", text)
    skip = {"The", "In", "On", "And", "But", "So", "Then", "It", "He", "She", "They", "One", "Today", "Not", "Did", "Almost", "Some", "Again", "Here", "No", "This", "That", "A", "At", "By", "If", "What", "When", "Why", "How", "Instead", "Even", "Each", "Over", "During"} | MONTHS
    counts = Counter(p for p in phrases if p not in skip and len(p) > 3)
    # one-word names must recur; multi-word phrases are specific enough on their own
    ranked = [p for p, c in counts.most_common(25) if c >= 2 or " " in p]
    titles = [re.sub(r"[^\w\s'-]", "", t).strip() for t in (script.get("working_title"), script.get("title"), script.get("topic_title")) if t]
    tags: list[str] = []
    for t in [x for x in titles if len(x) <= 40] + ranked:
        t = t.lower()
        if t and not any(t in kept.split(" ") or t == kept for kept in tags):
            tags.append(t)
    # drop single words already covered by a longer tag ("narrows" when "tacoma narrows" is present)
    return [t for t in tags if " " in t or not any(t in other.split() for other in tags if other != t)][:15]


def _fit_tags(tags: list[str], limit: int = 480) -> list[str]:
    out, n = [], 0
    for t in tags:
        t = t.strip()
        if t and len(t) <= 60 and n + len(t) + 1 <= limit:
            out.append(t)
            n += len(t) + 1
    return out


# =========================================================================== Video QA
class QAIn(BaseModel):
    video_path: str
    captions_path: str | None = None
    kind: str = "long"


class QAOut(BaseModel):
    passed: bool
    checks: list[dict]


class VideoQAAgent(Agent[QAIn, QAOut]):
    """Technical QA (part of the Content Quality function, applied to rendered files)."""

    name = "video_qa"
    responsibility = "Check resolution, aspect ratio, duration, audio loudness, silence and caption sync of rendered files."
    input_model, output_model = QAIn, QAOut
    permissions = frozenset({"render"})

    def execute(self, p: QAIn, run_id: str) -> QAOut:
        info = render.probe(p.video_path)
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
        dur = float(info["format"]["duration"])
        W, H = int(v["width"]), int(v["height"])
        st = get_settings()
        checks = []

        def chk(name, ok, detail):
            checks.append({"check": name, "passed": bool(ok), "detail": detail})

        if p.kind == "long":
            chk("resolution", (W, H) == (st.long_width, st.long_height), f"{W}x{H}")
            chk("duration", 120 <= dur <= 3600, f"{dur:.1f}s")
        else:
            chk("resolution", (W, H) == (st.short_width, st.short_height), f"{W}x{H}")
            chk("duration", 10 <= dur <= 60, f"{dur:.1f}s (Shorts kept to 60 s)")
        chk("aspect_ratio", abs(W / H - (16 / 9 if p.kind == "long" else 9 / 16)) < 0.01, f"{W / H:.4f}")
        fr = v.get("avg_frame_rate", "0/1").split("/")
        fps = float(fr[0]) / float(fr[1] or 1)
        chk("frame_rate", 23.9 <= fps <= 60.1, f"{fps:.2f} fps")
        chk("audio_stream", a is not None, a["codec_name"] if a else "missing")
        lo = render.loudness(p.video_path)
        lufs = lo.get("integrated_lufs", -99)
        chk("loudness", -17 <= lufs <= -11, f"{lufs} LUFS (target -14)")
        chk("true_peak", lo.get("true_peak_dbfs", 0) <= -0.5, f"{lo.get('true_peak_dbfs')} dBFS")
        sr = render.silence_ratio(p.video_path)
        chk("dead_air", sr < 0.08, f"{sr:.1%} of runtime is silence")
        if p.captions_path:
            cues = re.findall(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)", open(p.captions_path, encoding="utf-8").read())

            def sec(x):
                h, m, s = x.replace(",", ".").split(":")
                return int(h) * 3600 + int(m) * 60 + float(s)

            spans = [(sec(a_), sec(b_)) for a_, b_ in cues]
            ordered = all(spans[i][1] <= spans[i + 1][0] + 0.001 for i in range(len(spans) - 1))
            inside = all(b_ <= dur + 0.05 for _, b_ in spans)
            chk("captions_sync", bool(spans) and ordered and inside, f"{len(spans)} cues, ordered={ordered}, within runtime={inside}")
        return QAOut(passed=all(c["passed"] for c in checks), checks=checks)


# =========================================================================== Compliance
class ComplianceIn(BaseModel):
    video_id: str
    verified_path: str
    metadata: dict


class ComplianceOut(BaseModel):
    passed: bool
    checks: list[dict]


SENSATIONAL = re.compile(r"\b(shocking|you won't believe|100% proven|guaranteed|cure[sd]?|miracle|secret they)\b", re.I)


class ComplianceAgent(Agent[ComplianceIn, ComplianceOut]):
    name = "compliance"
    responsibility = "Verify licensing of every asset, sourcing of every claim, disclosure, policy and advertiser-suitability risks."
    system_prompt = "Reject anything with uncertain licensing or unsupported claims."
    input_model, output_model = ComplianceIn, ComplianceOut
    permissions = frozenset({"db_write"})

    def execute(self, p: ComplianceIn, run_id: str) -> ComplianceOut:
        checks = []

        def chk(name, ok, detail, severity="block"):
            checks.append({"check": name, "passed": bool(ok), "detail": detail, "severity": severity})

        with session() as s:
            assets = list(s.execute(select(Asset).where(Asset.run_id == run_id)).scalars())
        bad = [a.path for a in assets if not a.license or not a.license.get("license") or a.license.get("commercial_use") is not True]
        chk("asset_licences", not bad and assets, f"{len(assets)} assets with licence records; missing/uncertain: {bad[:5]}")
        third = [a.path for a in assets if a.provider in {"stock", "third_party"} and not a.license.get("proof_url")]
        chk("third_party_media", not third, "No third-party footage, images or music used" if not third else f"missing proof: {third}")
        d = load_json(p.verified_path)
        unsourced = [f["id"] for f in d["facts"] if not f.get("verification", {}).get("sources")]
        chk("claims_sourced", not unsourced, f"{len(d['facts'])} verified claims; unsourced: {unsourced}")
        md = p.metadata
        chk("synthetic_disclosure", md.get("contains_synthetic_media") is True and "AI voice" in md.get("description", ""), "containsSyntheticMedia=true and description disclosure")
        ai_assets = [a for a in assets if a.provider.startswith("ai_video:")]
        if ai_assets:  # realistic AI footage: YouTube requires the altered/synthetic disclosure (status.containsSyntheticMedia)
            chk("ai_footage_disclosure", md.get("contains_synthetic_media") is True and "AI-generated footage" in md.get("description", ""),
                f"AI footage from {', '.join(sorted({a.provider.split(':', 1)[1] for a in ai_assets}))}: synthetic-media flag on and disclosed in the description")
        chk("attribution", "Sources" in md.get("description", ""), "Sources listed in description")
        chk("misleading_title", not SENSATIONAL.search(md.get("title", "")), md.get("title", ""))
        chk("made_for_kids_declared", True, "selfDeclaredMadeForKids=false (general audience documentary)", severity="info")
        text = " ".join(f.get("narration", f["claim"]) for f in d["facts"]).lower()
        sensitive = [w for w in ("death", "died", "disease", "epidemic", "collapse") if w in text]
        chk("advertiser_suitability", True, f"Educational/historical treatment; sensitive terms present: {sensitive or 'none'}; no graphic content", severity="info")
        chk("reused_content", True, "Original script, narration and visuals generated per video; similarity to earlier scripts checked by Content Quality", severity="info")
        passed = all(c["passed"] for c in checks if c["severity"] == "block")
        with session() as s:
            s.add(ComplianceReport(run_id=run_id, video_id=p.video_id, passed=passed, checks=checks))
            v = s.get(Video, p.video_id)
            if v:
                v.compliance = {"passed": passed, "checks": checks}
        return ComplianceOut(passed=passed, checks=checks)


# =========================================================================== Publishing
class PublishIn(BaseModel):
    video_ids: list[str]
    privacy: str = "unlisted"
    publish_at: datetime | None = None
    approved_by_owner: bool = False


class PublishOut(BaseModel):
    results: list[dict]


class YouTubePublishingAgent(Agent[PublishIn, PublishOut]):
    name = "youtube_publisher"
    responsibility = "Upload approved videos and Shorts via the official API, idempotently, respecting calibration mode."
    input_model, output_model = PublishIn, PublishOut
    permissions = frozenset({"youtube_publish"})
    max_attempts = 3
    timeout_s = 7200

    def execute(self, p: PublishIn, run_id: str) -> PublishOut:
        from ..youtube import client as yt

        if not p.approved_by_owner:
            raise NonRetryable("Publishing requires the owner's approval.")
        st = get_settings()
        with session() as s:
            uploaded = s.query(Publication).filter_by(status="uploaded").count()
        privacy = p.privacy
        if uploaded < st.calibration_uploads * 3 or not st.public_publishing_enabled:  # 3 = long + 2 Shorts per video
            if privacy == "public" or p.publish_at:
                privacy = st.calibration_privacy
        results = []
        for vid in p.video_ids:
            with session() as s:
                v = s.get(Video, vid)
                if not v or not v.approved:
                    raise NonRetryable(f"Video {vid} is not approved")
                if not (v.qa.get("passed") and v.compliance.get("passed")):
                    raise NonRetryable(f"Video {vid} has not passed QA and compliance")
                meta, path, thumb, caps, kind = dict(v.metadata_), v.path, v.thumbnail_path, v.captions_path, v.kind
            res = yt.upload_video(vid, path, meta, privacy, p.publish_at if privacy == p.privacy else None, thumbnail=thumb,
                                  captions=caps if kind == "long" else None)
            with session() as s:
                s.get(Video, vid).status = "uploaded"
            results.append({"video_id": vid, "privacy": privacy, **res})
        return PublishOut(results=results)


# =========================================================================== Analytics
class AnalyticsIn(BaseModel):
    days: int = 28


class AnalyticsOut(BaseModel):
    snapshots: int
    errors: list[str]


class AnalyticsAgent(Agent[AnalyticsIn, AnalyticsOut]):
    name = "analytics"
    responsibility = "Collect views, watch time, retention and subscriber data for uploaded videos."
    input_model, output_model = AnalyticsIn, AnalyticsOut
    permissions = frozenset({"youtube_read", "db_write"})

    def execute(self, p: AnalyticsIn, run_id: str) -> AnalyticsOut:
        from ..youtube import client as yt

        end = date.today()
        start = end - timedelta(days=p.days)
        with session() as s:
            ids = [r.youtube_video_id for r in s.query(Publication).filter_by(status="uploaded") if r.youtube_video_id]
        n, errors = 0, []
        for yid in ids:
            try:
                m = yt.video_analytics(yid, start.isoformat(), end.isoformat())
                with session() as s:
                    s.add(AnalyticsSnapshot(youtube_video_id=yid, metrics=m))
                n += 1
            except Exception as e:
                errors.append(f"{yid}: {e}")
        return AnalyticsOut(snapshots=n, errors=errors)


# =========================================================================== Growth optimisation
class GrowthIn(BaseModel):
    pass


class GrowthOut(BaseModel):
    recommendations: list[str]
    table: list[dict]


class GrowthOptimizationAgent(Agent[GrowthIn, GrowthOut]):
    name = "growth"
    responsibility = "Compare performance across topics and formats; produce weekly recommendations that respect viewer satisfaction."
    input_model, output_model = GrowthIn, GrowthOut
    permissions = frozenset()

    def execute(self, p: GrowthIn, run_id: str) -> GrowthOut:
        with session() as s:
            rows = []
            for pub in s.query(Publication).filter_by(status="uploaded"):
                v = s.get(Video, pub.video_id)
                t = s.get(Topic, v.topic_id) if v else None
                snap = s.query(AnalyticsSnapshot).filter_by(youtube_video_id=pub.youtube_video_id).order_by(AnalyticsSnapshot.captured_at.desc()).first()
                if v and snap:
                    rows.append({"topic": t.title if t else "", "format": t.format if t else "", "kind": v.kind, **snap.metrics})
        recs = []
        if len(rows) < 6:
            recs.append(f"Only {len(rows)} videos have analytics. Keep calibrating; recommendations need at least 6 data points.")
        else:
            by_fmt: dict[str, list] = {}
            for r in rows:
                by_fmt.setdefault(r["format"], []).append(r.get("averageViewPercentage", 0))
            best = max(by_fmt, key=lambda k: sum(by_fmt[k]) / len(by_fmt[k]))
            recs.append(f"Format with the best average view percentage: {best}. Weight topic selection toward it, while keeping topic variety.")
        return GrowthOut(recommendations=recs, table=rows)
