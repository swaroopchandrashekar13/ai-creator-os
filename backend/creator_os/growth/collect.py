"""The daily pull of growth data for every channel with a read-only sign-in (signin.py).

For each channel, in one pass:
1. Uploads: the newest videos, with title, publish time, length (Short or long) and privacy.        YouTube Data API
2. Channel days: views, engaged views, watch time, subscribers gained and lost, per day.             Analytics API
3. Video totals since publication, read daily until a video is growth_daily_days old, then weekly.  Analytics API
   The reads nearest day 2, 7 and 28 are marked as checkpoints, so videos can be compared at the same age.
   Checkpoint and weekly reads also take traffic sources and the retention curve.
4. New top-level comments on young videos (text only, no author names).                             YouTube Data API
5. Impressions and thumbnail click-through rate from YouTube's daily reach report files.             Reporting API

Every section catches its own errors, so one failed call costs that section only. Nothing here writes to YouTube,
except asking the Reporting API, once per channel, to start producing its reach report."""
from __future__ import annotations

import csv
import io
import re
from datetime import date, datetime, timedelta, timezone

from ..config import get_settings
from ..db import (GrowthChannel, GrowthChannelDay, GrowthComment, GrowthReach, GrowthReportFile, GrowthSnapshot, GrowthVideo,
                  session, utcnow)
from ..logging_setup import get_logger
from . import recipes, signin

log = get_logger("growth.collect")

SHORT_MAX_S = 180  # YouTube allows Shorts up to 3 minutes; anything longer is a long video
CHECKPOINTS = (2, 7, 28)
CHECKPOINT_WINDOW = 3  # a read up to this many days after a checkpoint day still counts for it
VIDEO_METRICS = ["views", "engagedViews", "estimatedMinutesWatched", "averageViewDuration", "averageViewPercentage",
                 "subscribersGained", "subscribersLost", "likes", "comments", "shares"]
DAY_METRICS = ["views", "engagedViews", "estimatedMinutesWatched", "subscribersGained", "subscribersLost"]
OPTIONAL = {"engagedViews"}  # retried without these if YouTube refuses the combination
REACH_TYPES = ("channel_reach_basic_a1",)  # preferred report type; else the first channel_reach* type offered


# ----------------------------------------------------------------------------- small helpers
def iso_duration_s(text: str) -> float:
    """ISO 8601 duration from the Data API (PT1H2M3S) in seconds."""
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?)?", text or "")
    if not m:
        return 0.0
    d, h, mi, s = m.groups()
    return int(d or 0) * 86400 + int(h or 0) * 3600 + int(mi or 0) * 60 + float(s or 0)


def parse_time(text: str | None) -> datetime | None:
    if not text:
        return None
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _aware(t: datetime | None) -> datetime | None:
    return t.replace(tzinfo=timezone.utc) if t is not None and t.tzinfo is None else t


def checkpoint_for(age_days: int, done: set[str]) -> str:
    """The checkpoint this read stands for, if any: the latest checkpoint day reached within the window and not yet taken."""
    for c in sorted(CHECKPOINTS, reverse=True):
        if c <= age_days <= c + CHECKPOINT_WINDOW and f"day{c}" not in done:
            return f"day{c}"
    return ""


def is_due(age_days: int, today: date, read_today: bool) -> bool:
    st = get_settings()
    if read_today or age_days < 0:
        return False
    return age_days <= st.growth_daily_days or today.weekday() == st.growth_weekly_weekday


def _rows(resp: dict) -> list[dict]:
    headers = [h["name"] for h in resp.get("columnHeaders", [])]
    return [dict(zip(headers, r)) for r in resp.get("rows") or []]


def _query(ya, metrics: list[str], **kw) -> list[dict]:
    """An Analytics API report as a list of dicts. If YouTube refuses an optional metric in this combination,
    asks once more without it."""
    from googleapiclient.errors import HttpError

    try:
        return _rows(ya.reports().query(ids="channel==MINE", metrics=",".join(metrics), **kw).execute())
    except HttpError as e:
        fewer = [m for m in metrics if m not in OPTIONAL]
        if str(getattr(getattr(e, "resp", None), "status", "")) == "400" and fewer != metrics:
            return _rows(ya.reports().query(ids="channel==MINE", metrics=",".join(fewer), **kw).execute())
        raise


def _short_error(e: Exception) -> str:
    return f"{type(e).__name__}: {str(e)[:200]}"


# ----------------------------------------------------------------------------- 1. uploads
def uploads(yt, limit: int) -> list[dict]:
    items = yt.channels().list(part="contentDetails", mine=True).execute().get("items", [])
    if not items:
        return []
    playlist = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, token = [], None
    while len(ids) < limit:
        r = yt.playlistItems().list(part="contentDetails", playlistId=playlist, maxResults=50, pageToken=token).execute()
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        token = r.get("nextPageToken")
        if not token:
            break
    out = []
    for i in range(0, len(ids[:limit]), 50):
        r = yt.videos().list(part="snippet,contentDetails,status,player", id=",".join(ids[i:i + 50]), maxWidth=180).execute()
        for v in r.get("items", []):
            dur = iso_duration_s(v.get("contentDetails", {}).get("duration", ""))
            out.append({"youtube_video_id": v["id"], "title": v.get("snippet", {}).get("title", ""),
                        "published_at": parse_time(v.get("snippet", {}).get("publishedAt")), "duration_s": dur,
                        "kind": video_kind(dur, v.get("player", {})), "privacy": v.get("status", {}).get("privacyStatus", "")})
    return out


def video_kind(duration_s: float, player: dict) -> str:
    """Short or long. A Short is vertical and 3 minutes or less; the embed size (asked at a small width) tells vertical
    from wide, so a 2-minute wide video stays long. Without a size, the length decides."""
    if not 0 < duration_s <= SHORT_MAX_S:
        return "long"
    w, h = player.get("embedWidth"), player.get("embedHeight")
    try:
        return "short" if float(h) > float(w) else "long"
    except (TypeError, ValueError):
        return "short"


def save_videos(channel_id: str, videos: list[dict]) -> None:
    with session() as s:
        for v in videos:
            row = s.get(GrowthVideo, v["youtube_video_id"])
            if row is None:
                row = GrowthVideo(youtube_video_id=v["youtube_video_id"], channel_id=channel_id)
                s.add(row)
            row.channel_id, row.title, row.published_at = channel_id, v["title"], v["published_at"]
            row.duration_s, row.kind, row.privacy, row.last_seen_at = v["duration_s"], v["kind"], v["privacy"], utcnow()


# ----------------------------------------------------------------------------- 2. channel days
def channel_days(ya, channel_id: str, today: date, days: int = 30) -> int:
    rows = _query(ya, DAY_METRICS, startDate=(today - timedelta(days=days)).isoformat(), endDate=today.isoformat(),
                  dimensions="day", sort="day")
    with session() as s:
        for r in rows:
            day = r.pop("day")
            rec = s.query(GrowthChannelDay).filter_by(channel_id=channel_id, day=day).one_or_none()
            if rec:
                rec.metrics = r
            else:
                s.add(GrowthChannelDay(channel_id=channel_id, day=day, metrics=r))
    return len(rows)


# ----------------------------------------------------------------------------- 3. video snapshots
def traffic_sources(ya, video_id: str, start: str, end: str) -> dict:
    rows = _query(ya, ["views", "estimatedMinutesWatched"], startDate=start, endDate=end, dimensions="insightTrafficSourceType",
                  filters=f"video=={video_id}")
    return {r["insightTrafficSourceType"]: {"views": r.get("views", 0), "minutes": r.get("estimatedMinutesWatched", 0)} for r in rows}


def retention_curve(ya, video_id: str, start: str, end: str) -> list:
    rows = _query(ya, ["audienceWatchRatio", "relativeRetentionPerformance"], startDate=start, endDate=end,
                  dimensions="elapsedVideoTimeRatio", filters=f"video=={video_id}")
    return [[r["elapsedVideoTimeRatio"], r.get("audienceWatchRatio"), r.get("relativeRetentionPerformance")] for r in rows]


def snapshot_videos(ya, channel_id: str, today: date) -> dict:
    """Read every video that is due today. Returns counts and per-video errors."""
    st = get_settings()
    with session() as s:
        videos = [(v.youtube_video_id, _aware(v.published_at)) for v in s.query(GrowthVideo).filter_by(channel_id=channel_id)]
        read_today = {r.youtube_video_id for r in s.query(GrowthSnapshot).filter_by(channel_id=channel_id, captured_on=today.isoformat())}
        taken: dict[str, set] = {}
        for r in s.query(GrowthSnapshot).filter(GrowthSnapshot.channel_id == channel_id, GrowthSnapshot.checkpoint != ""):
            taken.setdefault(r.youtube_video_id, set()).add(r.checkpoint)
    n, checkpoints, errors = 0, 0, []
    for vid, published in videos:
        if published is None:
            continue
        age = (today - published.date()).days
        if not is_due(age, today, vid in read_today):
            continue
        start, end = published.date().isoformat(), today.isoformat()
        cp = checkpoint_for(age, taken.get(vid, set()))
        weekly = today.weekday() == st.growth_weekly_weekday
        try:
            rows = _query(ya, VIDEO_METRICS, startDate=start, endDate=end, filters=f"video=={vid}")
            metrics = rows[0] if rows else {m: 0 for m in VIDEO_METRICS}
        except Exception as e:  # noqa: BLE001 - one video's failure is noted and the rest go on
            errors.append(f"{vid} totals: {_short_error(e)}")
            continue
        traffic, retention = {}, []
        if cp or weekly:
            try:
                traffic = traffic_sources(ya, vid, start, end)
            except Exception as e:  # noqa: BLE001
                errors.append(f"{vid} traffic: {_short_error(e)}")
            try:
                retention = retention_curve(ya, vid, start, end)
            except Exception as e:  # noqa: BLE001 - often empty for videos with few views
                errors.append(f"{vid} retention: {_short_error(e)}")
        with session() as s:
            s.add(GrowthSnapshot(youtube_video_id=vid, channel_id=channel_id, captured_on=today.isoformat(), age_days=age,
                                 checkpoint=cp, metrics=metrics, traffic=traffic, retention=retention))
        n += 1
        checkpoints += bool(cp)
    return {"snapshots": n, "checkpoints": checkpoints, "errors": errors}


# ----------------------------------------------------------------------------- 4. comments
def comments(yt, channel_id: str, today: date) -> dict:
    from googleapiclient.errors import HttpError

    st = get_settings()
    cutoff = today - timedelta(days=st.growth_comment_days)
    with session() as s:
        vids = [v.youtube_video_id for v in s.query(GrowthVideo).filter_by(channel_id=channel_id)
                if v.published_at and _aware(v.published_at).date() >= cutoff and v.privacy != "private"]
    n, errors = 0, []
    for vid in vids:
        try:
            r = yt.commentThreads().list(part="snippet", videoId=vid, order="time", textFormat="plainText",
                                         maxResults=min(100, max(1, st.growth_comments_per_video))).execute()
        except HttpError as e:
            if "commentsDisabled" not in str(e):
                errors.append(f"{vid} comments: {_short_error(e)}")
            continue
        with session() as s:
            for th in r.get("items", []):
                top = th.get("snippet", {}).get("topLevelComment", {})
                sn = top.get("snippet", {})
                if not top.get("id") or s.get(GrowthComment, top["id"]):
                    continue
                s.add(GrowthComment(comment_id=top["id"], youtube_video_id=vid, channel_id=channel_id,
                                    text=(sn.get("textDisplay") or "")[:5000], like_count=int(sn.get("likeCount") or 0),
                                    reply_count=int(th.get("snippet", {}).get("totalReplyCount") or 0),
                                    published_at=parse_time(sn.get("publishedAt"))))
                n += 1
    return {"comments": n, "errors": errors}


# ----------------------------------------------------------------------------- 5. reach (Reporting API)
def ensure_reach_job(rep, channel_id: str) -> str | None:
    """The channel's reach report job: the one this app made before, one that already exists for the same report type,
    or a new one. Returns its id, or None when YouTube offers no reach report to this channel."""
    with session() as s:
        ch = s.get(GrowthChannel, channel_id)
        if ch and ch.reach_job_id:
            return ch.reach_job_id
    types = [t["id"] for t in rep.reportTypes().list().execute().get("reportTypes", [])]
    pick = next((t for t in REACH_TYPES if t in types), None) or next((t for t in types if t.startswith("channel_reach")), None)
    if not pick:
        return None
    jobs = rep.jobs().list().execute().get("jobs", [])
    job = next((j for j in jobs if j.get("reportTypeId") == pick), None)
    if job is None:
        job = rep.jobs().create(body={"reportTypeId": pick, "name": "Creator OS growth: reach"}).execute()
        log.info("reach report job created", extra={"data": {"channel": channel_id, "report_type": pick}})
    with session() as s:
        ch = s.get(GrowthChannel, channel_id)
        if ch:
            ch.reach_job_id, ch.reach_report_type = job["id"], pick
    return job["id"]


def _num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def parse_reach_csv(text: str) -> dict[tuple[str, str], tuple[int, float]]:
    """{(video id, YYYY-MM-DD): (impressions, ctr 0..1)} from one reach report file, summed over its other columns
    (traffic source, country, ...). The CTR is weighted by impressions."""
    acc: dict[tuple[str, str], list[float]] = {}
    for row in csv.DictReader(io.StringIO(text)):
        vid, day = row.get("video_id"), row.get("date", "")
        if not vid or len(day) != 8:
            continue
        imp = _num(row.get("video_thumbnail_impressions"))
        ctr = _num(row.get("video_thumbnail_impressions_ctr"))
        ctr = ctr / 100 if ctr > 1 else ctr
        key = (vid, f"{day[:4]}-{day[4:6]}-{day[6:]}")
        a = acc.setdefault(key, [0.0, 0.0])
        a[0] += imp
        a[1] += imp * ctr
    return {k: (int(imp), (clicks / imp) if imp else 0.0) for k, (imp, clicks) in acc.items()}


def reach(rep, http_get, channel_id: str) -> dict:
    job_id = ensure_reach_job(rep, channel_id)
    if not job_id:
        return {"reach_rows": 0, "reach_job": False}
    with session() as s:
        read = {r.report_id for r in s.query(GrowthReportFile).filter_by(channel_id=channel_id)}
    reports, token = [], None
    while True:
        r = rep.jobs().reports().list(jobId=job_id, pageToken=token).execute()
        reports += r.get("reports", [])
        token = r.get("nextPageToken")
        if not token:
            break
    rows = 0
    for rp in sorted(reports, key=lambda x: x.get("startTime", "")):
        if rp["id"] in read:
            continue
        values = parse_reach_csv(http_get(rp["downloadUrl"]))
        with session() as s:
            for (vid, day), (imp, ctr) in values.items():
                rec = s.query(GrowthReach).filter_by(youtube_video_id=vid, day=day).one_or_none()
                if rec:
                    rec.impressions, rec.ctr = imp, ctr
                else:
                    s.add(GrowthReach(channel_id=channel_id, youtube_video_id=vid, day=day, impressions=imp, ctr=ctr))
            s.add(GrowthReportFile(report_id=rp["id"], channel_id=channel_id))
        rows += len(values)
    return {"reach_rows": rows, "reach_job": True}


def _http_get_for(creds):
    from google.auth.transport.requests import AuthorizedSession

    sess = AuthorizedSession(creds)

    def get(url: str) -> str:
        r = sess.get(url, timeout=60)
        r.raise_for_status()
        return r.content.decode("utf-8-sig")

    return get


# ----------------------------------------------------------------------------- the pass
def collect_channel(channel_id: str, yt=None, ya=None, rep=None, http_get=None, today: date | None = None) -> dict:
    """One channel's daily pull. The services are built from its read-only sign-in unless given (tests)."""
    st = get_settings()
    today = today or datetime.now(timezone.utc).date()
    if yt is None or ya is None:
        creds = signin.credentials(channel_id)
        yt = yt or signin.youtube_for(creds)
        ya = ya or signin.analytics_for(creds)
        if st.growth_reach_reports and rep is None:
            rep, http_get = signin.reporting_for(creds), http_get or _http_get_for(creds)
    result: dict = {"channel_id": channel_id, "day": today.isoformat(), "errors": []}

    def step(name, fn):
        try:
            result.update(fn())
        except Exception as e:  # noqa: BLE001 - one section's failure doesn't stop the others
            result["errors"].append(f"{name}: {_short_error(e)}")
            log.warning("growth step failed", extra={"data": {"channel": channel_id, "step": name, "error": str(e)[:300]}})

    def do_uploads():
        vids = uploads(yt, st.growth_max_videos)
        save_videos(channel_id, vids)
        return {"videos": len(vids)}

    def do_snapshots():
        out = snapshot_videos(ya, channel_id, today)
        result["errors"] += out.pop("errors")
        return out

    def do_comments():
        out = comments(yt, channel_id, today)
        result["errors"] += out.pop("errors")
        return out

    step("uploads", do_uploads)
    step("channel days", lambda: {"channel_days": channel_days(ya, channel_id, today)})
    step("video totals", do_snapshots)
    step("comments", do_comments)
    if st.growth_reach_reports and rep is not None and http_get is not None:
        step("reach report", lambda: reach(rep, http_get, channel_id))
    signin.mark_collected(channel_id, result)
    return result


def collect_all(today: date | None = None) -> list[dict]:
    """Every connected channel, then this app's own recipes. A channel whose sign-in fails is reported, not raised."""
    out = []
    for ch in signin.channels():
        try:
            out.append(collect_channel(ch["channel_id"], today=today))
        except Exception as e:  # noqa: BLE001
            res = {"channel_id": ch["channel_id"], "errors": [f"sign-in: {_short_error(e)}"]}
            signin.mark_collected(ch["channel_id"], res)
            out.append(res)
    try:
        recipes.from_creator_os()
    except Exception as e:  # noqa: BLE001
        log.warning("recipes failed", extra={"data": {"error": str(e)[:300]}})
    return out


# ----------------------------------------------------------------------------- reading it back
def video_cards(channel_id: str | None = None, limit: int = 200) -> list[dict]:
    """Each video with its latest totals, its day-2/7/28 checkpoints, reach and recipe: the record the growth agent
    compares. Newest first."""
    from ..db import GrowthRecipe

    with session() as s:
        q = s.query(GrowthVideo)
        if channel_id:
            q = q.filter_by(channel_id=channel_id)
        vids = q.order_by(GrowthVideo.published_at.desc()).limit(limit).all()
        out = []
        for v in vids:
            snaps = s.query(GrowthSnapshot).filter_by(youtube_video_id=v.youtube_video_id).order_by(GrowthSnapshot.captured_on).all()
            reach_rows = s.query(GrowthReach).filter_by(youtube_video_id=v.youtube_video_id).all()
            imp = sum(r.impressions for r in reach_rows)
            clicks = sum(r.impressions * r.ctr for r in reach_rows)
            rec = s.get(GrowthRecipe, v.youtube_video_id)
            latest = snaps[-1] if snaps else None
            out.append({
                "youtube_video_id": v.youtube_video_id, "channel_id": v.channel_id, "title": v.title, "kind": v.kind,
                "privacy": v.privacy, "published_at": v.published_at, "duration_s": v.duration_s,
                "latest": {"day": latest.captured_on, "age_days": latest.age_days, **latest.metrics} if latest else None,
                "checkpoints": {sn.checkpoint: {"age_days": sn.age_days, **sn.metrics, "traffic": sn.traffic,
                                                "retention_points": len(sn.retention)} for sn in snaps if sn.checkpoint},
                "reach": {"impressions": imp, "ctr": round(clicks / imp, 4) if imp else None},
                "recipe": rec.data if rec else None,
            })
        return out
