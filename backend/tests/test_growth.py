"""Growth data (creator_os/growth): read-only sign-ins and the daily pull, against stand-in Google services (no network)."""
from datetime import date, datetime, timezone

import httplib2
import pytest
from fastapi.testclient import TestClient
from googleapiclient.errors import HttpError

from creator_os import secrets_store
from creator_os.db import (GrowthChannel, GrowthChannelDay, GrowthComment, GrowthReach, GrowthRecipe, GrowthReportFile,
                           GrowthSnapshot, GrowthVideo, Publication, Run, Topic, Video, session)
from creator_os.growth import collect, recipes, signin

H = {"Authorization": "Bearer test-token"}
TODAY = date(2026, 12, 20)  # a Sunday: no weekly reads unless a test asks for one
CH = "UCgrowth000000000000000a"


# ----------------------------------------------------------------------------- stand-in Google services
class Call:
    def __init__(self, fn):
        self.fn = fn

    def execute(self):
        return self.fn()


class Res:
    """resource().method(**kw).execute() -> handler(method, kw); jobs().reports() is a sub-resource."""
    SUB = {"reports"}

    def __init__(self, handler, prefix=""):
        self.handler, self.prefix = handler, prefix

    def __getattr__(self, name):
        if name in self.SUB and not self.prefix:
            return lambda: Res(self.handler, f"{name}.")
        return lambda **kw: Call(lambda: self.handler(f"{self.prefix}{name}", kw))


class FakeService:
    def __init__(self, handler):
        self.handler = handler
        self.calls = []

    def __getattr__(self, resource):
        def res(*a, **kw):
            def h(method, kw2):
                self.calls.append((f"{resource}.{method}", kw2))
                return self.handler(f"{resource}.{method}", kw2)

            return Res(h)

        return res


def http_error(status, reason="bad"):
    return HttpError(httplib2.Response({"status": status}), f'{{"error": {{"message": "{reason}"}}}}'.encode())


VIDEOS = {
    # id: (title, publishedAt, duration, privacy)
    "longvid0001": ("Vajont Dam: Warned for Years", "2026-12-18T15:00:00Z", "PT14M5S", "public"),     # age 2 -> day2
    "shortvid001": ("Did the Vajont Dam Break?", "2026-12-13T15:00:00Z", "PT26S", "public"),          # age 7 -> day7
    "oldvideo001": ("Malpasset", "2026-10-01T15:00:00Z", "PT5M", "public"),                            # age 80: not due on a Sunday
}


def yt_handler(name, kw):
    if name == "channels.list":
        return {"items": [{"id": CH, "contentDetails": {"relatedPlaylists": {"uploads": "UUgrowth"}},
                           "snippet": {"title": "Fatal Flaws", "customUrl": "@fatalflawsdocs"}}]}
    if name == "playlistItems.list":
        return {"items": [{"contentDetails": {"videoId": v}} for v in VIDEOS]}
    if name == "videos.list":
        assert "player" in kw["part"]
        return {"items": [{"id": v, "snippet": {"title": t, "publishedAt": p}, "contentDetails": {"duration": d},
                           "status": {"privacyStatus": pr},
                           "player": {"embedWidth": "101", "embedHeight": "180"} if d == "PT26S" else {"embedWidth": "180", "embedHeight": "101"}}
                          for v, (t, p, d, pr) in VIDEOS.items() if v in kw["id"].split(",")]}
    if name == "commentThreads.list":
        if kw["videoId"] == "shortvid001":
            raise http_error(403, "commentsDisabled")
        return {"items": [{"snippet": {"totalReplyCount": 1, "topLevelComment": {"id": f"c-{kw['videoId']}", "snippet": {
            "textDisplay": "Do Teton next?", "likeCount": 3, "publishedAt": "2026-12-19T10:00:00Z",
            "authorDisplayName": "Someone", "authorChannelId": {"value": "UCsomeone"}}}}}]}
    raise AssertionError(name)


def ya_handler(name, kw, refuse_engaged=False):
    assert name == "reports.query" and kw["ids"] == "channel==MINE"
    if refuse_engaged and "engagedViews" in kw["metrics"]:
        raise http_error(400, "engagedViews not supported with this query")
    metrics = kw["metrics"].split(",")
    dim = kw.get("dimensions")
    if dim == "day":
        return {"columnHeaders": [{"name": "day"}] + [{"name": m} for m in metrics],
                "rows": [["2026-12-18"] + [10] * len(metrics), ["2026-12-19"] + [12] * len(metrics)]}
    if dim == "insightTrafficSourceType":
        return {"columnHeaders": [{"name": "insightTrafficSourceType"}, {"name": "views"}, {"name": "estimatedMinutesWatched"}],
                "rows": [["SHORTS", 40, 12], ["RELATED_VIDEO", 9, 30]]}
    if dim == "elapsedVideoTimeRatio":
        return {"columnHeaders": [{"name": "elapsedVideoTimeRatio"}, {"name": "audienceWatchRatio"}, {"name": "relativeRetentionPerformance"}],
                "rows": [[0.01, 1.0, 0.5], [0.5, 0.4, 0.6]]}
    return {"columnHeaders": [{"name": m} for m in metrics], "rows": [[100 if m == "views" else 1 for m in metrics]]}


REACH_CSV = ("date,channel_id,video_id,traffic_source_type,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n"
             "20261219,UCx,longvid0001,1,300,0.05\n"
             "20261219,UCx,longvid0001,3,100,0.01\n"
             "20261219,UCx,shortvid001,1,0,0\n")


def rep_handler(name, kw, state):
    if name == "reportTypes.list":
        return {"reportTypes": [{"id": "channel_basic_a2"}, {"id": "channel_reach_basic_a1"}]}
    if name == "jobs.list":
        return {"jobs": state["jobs"]}
    if name == "jobs.create":
        job = {"id": "job-1", "reportTypeId": kw["body"]["reportTypeId"]}
        state["jobs"].append(job)
        return job
    if name == "jobs.reports.list":
        return {"reports": [{"id": "rep-1", "startTime": "2026-12-19T00:00:00Z", "downloadUrl": "https://example/rep-1"}]}
    raise AssertionError(name)


@pytest.fixture
def services():
    with session() as s:
        s.add(GrowthChannel(channel_id=CH, title="Fatal Flaws", handle="@fatalflawsdocs"))
    state = {"jobs": [], "downloads": []}
    yt, ya = FakeService(yt_handler), FakeService(ya_handler)
    rep = FakeService(lambda n, kw: rep_handler(n, kw, state))

    def get(url):
        state["downloads"].append(url)
        return REACH_CSV

    return yt, ya, rep, get, state


def run(services, today=TODAY):
    yt, ya, rep, get, _ = services
    return collect.collect_channel(CH, yt=yt, ya=ya, rep=rep, http_get=get, today=today)


# ----------------------------------------------------------------------------- pure helpers
def test_durations_and_checkpoints():
    assert collect.iso_duration_s("PT14M5S") == 845 and collect.iso_duration_s("PT26S") == 26
    assert collect.iso_duration_s("PT1H") == 3600 and collect.iso_duration_s("P1DT1S") == 86401 and collect.iso_duration_s("") == 0
    assert collect.checkpoint_for(2, set()) == "day2"
    assert collect.checkpoint_for(8, set()) == "day7"           # within the window after day 7
    assert collect.checkpoint_for(8, {"day7"}) == ""
    assert collect.checkpoint_for(12, set()) == ""               # past day 7's window, before day 28
    assert collect.checkpoint_for(30, set()) == "day28"
    assert collect.checkpoint_for(1, set()) == ""


def test_short_means_vertical_and_three_minutes_or_less():
    vertical, wide = {"embedWidth": "101", "embedHeight": "180"}, {"embedWidth": "180", "embedHeight": "101"}
    assert collect.video_kind(26, vertical) == "short"
    assert collect.video_kind(150, wide) == "long"        # an old 2.5-minute Fatal Flaws video stays long
    assert collect.video_kind(240, vertical) == "long"
    assert collect.video_kind(40, {}) == "short"            # no size: length decides


def test_reach_csv_sums_rows_and_weights_ctr_by_impressions():
    got = collect.parse_reach_csv(REACH_CSV)
    imp, ctr = got[("longvid0001", "2026-12-19")]
    assert imp == 400 and ctr == pytest.approx((300 * 0.05 + 100 * 0.01) / 400)
    assert got[("shortvid001", "2026-12-19")] == (0, 0.0)
    pct = collect.parse_reach_csv("date,video_id,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n20261219,v,100,4.5\n")
    assert pct[("v", "2026-12-19")] == (100, pytest.approx(0.045))  # a percentage is read as a share


# ----------------------------------------------------------------------------- the daily pull
def test_daily_pull_reads_uploads_totals_checkpoints_comments_and_reach(services):
    res = run(services)
    assert res["errors"] == []
    assert (res["videos"], res["snapshots"], res["checkpoints"], res["channel_days"]) == (3, 2, 2, 2)
    assert (res["comments"], res["reach_rows"], res["reach_job"]) == (1, 2, True)
    with session() as s:
        kinds = {v.youtube_video_id: v.kind for v in s.query(GrowthVideo)}
        assert kinds == {"longvid0001": "long", "shortvid001": "short", "oldvideo001": "long"}
        snaps = {sn.youtube_video_id: sn for sn in s.query(GrowthSnapshot)}
        assert set(snaps) == {"longvid0001", "shortvid001"}            # the 80-day-old video waits for Monday
        assert snaps["longvid0001"].checkpoint == "day2" and snaps["shortvid001"].checkpoint == "day7"
        assert snaps["longvid0001"].metrics["views"] == 100 and "engagedViews" in snaps["longvid0001"].metrics
        assert snaps["longvid0001"].traffic["RELATED_VIDEO"] == {"views": 9, "minutes": 30}
        assert snaps["shortvid001"].retention == [[0.01, 1.0, 0.5], [0.5, 0.4, 0.6]]
        c = s.query(GrowthComment).one()
        assert (c.text, c.like_count, c.reply_count) == ("Do Teton next?", 3, 1)
        assert not hasattr(c, "author") and "Someone" not in str(c.__dict__)   # no author names are kept
        assert s.query(GrowthChannelDay).count() == 2
        r = s.query(GrowthReach).filter_by(youtube_video_id="longvid0001").one()
        assert (r.day, r.impressions) == ("2026-12-19", 400)
        ch = s.get(GrowthChannel, CH)
        assert (ch.reach_job_id, ch.reach_report_type) == ("job-1", "channel_reach_basic_a1")
        assert ch.last_collected_at is not None and ch.last_result["snapshots"] == 2


def test_second_pull_the_same_day_adds_nothing_and_reuses_the_reach_job(services):
    run(services)
    yt, ya, rep, get, state = services
    res = run(services)
    assert res["snapshots"] == 0 and res["comments"] == 0 and res["reach_rows"] == 0
    assert len(state["jobs"]) == 1 and state["downloads"] == ["https://example/rep-1"]   # the file is read once
    assert not [c for c in rep.calls if c[0] == "jobs.create"][1:]
    with session() as s:
        assert s.query(GrowthSnapshot).count() == 2 and s.query(GrowthReportFile).count() == 1


def test_next_day_reads_young_videos_again_without_a_second_checkpoint(services):
    run(services)
    res = run(services, today=date(2026, 12, 21))   # Monday: the old video's weekly read too
    assert res["snapshots"] == 3
    with session() as s:
        cps = sorted((sn.youtube_video_id, sn.captured_on, sn.checkpoint) for sn in s.query(GrowthSnapshot) if sn.checkpoint)
        assert cps == [("longvid0001", "2026-12-20", "day2"), ("shortvid001", "2026-12-20", "day7")]
        old = s.query(GrowthSnapshot).filter_by(youtube_video_id="oldvideo001").one()
        assert old.checkpoint == "" and old.traffic and old.age_days == 81           # weekly reads take traffic too


def test_existing_reach_job_is_used_not_duplicated(services):
    yt, ya, rep, get, state = services
    state["jobs"].append({"id": "job-mine", "reportTypeId": "channel_reach_basic_a1"})
    run(services)
    assert [j["id"] for j in state["jobs"]] == ["job-mine"]
    with session() as s:
        assert s.get(GrowthChannel, CH).reach_job_id == "job-mine"


def test_reach_reports_can_be_turned_off(services, monkeypatch):
    monkeypatch.setenv("CREATOR_OS_GROWTH_REACH_REPORTS", "false")
    from creator_os.config import reset_settings

    reset_settings()
    yt, ya, rep, get, state = services
    res = run(services)
    assert "reach_rows" not in res and rep.calls == []


def test_metric_youtube_refuses_is_dropped_and_asked_again(services):
    yt, _, rep, get, _ = services
    ya = FakeService(lambda n, kw: ya_handler(n, kw, refuse_engaged=True))
    res = collect.collect_channel(CH, yt=yt, ya=ya, rep=rep, http_get=get, today=TODAY)
    assert res["errors"] == [] and res["snapshots"] == 2
    with session() as s:
        m = s.query(GrowthSnapshot).filter_by(youtube_video_id="longvid0001").one().metrics
        assert "engagedViews" not in m and m["views"] == 100


def test_one_failing_section_does_not_stop_the_others(services):
    yt, ya, rep, get, _ = services

    def broken_reach(name, kw):
        raise http_error(500, "backend error")

    res = collect.collect_channel(CH, yt=yt, ya=ya, rep=FakeService(broken_reach), http_get=get, today=TODAY)
    assert res["snapshots"] == 2 and res["comments"] == 1
    assert len(res["errors"]) == 1 and res["errors"][0].startswith("reach report: HttpError")


def test_nothing_in_the_pull_writes_to_youtube(services):
    """The only write call allowed is the Reporting API's job creation; the Data and Analytics APIs are only read."""
    run(services)
    yt, ya, rep, *_ = services
    assert {c[0] for c in yt.calls} <= {"channels.list", "playlistItems.list", "videos.list", "commentThreads.list"}
    assert {c[0] for c in ya.calls} == {"reports.query"}
    assert {c[0] for c in rep.calls} <= {"reportTypes.list", "jobs.list", "jobs.create", "jobs.reports.list"}


def test_collect_all_reports_a_channel_whose_sign_in_is_missing():
    with session() as s:
        s.add(GrowthChannel(channel_id=CH, title="Hard Light"))
    out = collect.collect_all(today=TODAY)
    assert len(out) == 1 and out[0]["errors"][0].startswith("sign-in: NotConnected")
    with session() as s:
        assert s.get(GrowthChannel, CH).last_result["errors"]


# ----------------------------------------------------------------------------- sign-in
def test_read_only_sign_in_refuses_any_write_permission():
    signin.check_scopes(signin.READ_SCOPES)
    signin.check_scopes(" ".join(signin.READ_SCOPES + ["openid"]))
    for extra in ("https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl",
                  "https://www.googleapis.com/auth/youtube"):
        with pytest.raises(signin.TooMuchAccess):
            signin.check_scopes(signin.READ_SCOPES + [extra])
    assert all("readonly" in s for s in signin.READ_SCOPES)


def test_callback_goes_to_the_growth_sign_in_only_when_its_state_matches(monkeypatch):
    from creator_os.api.main import app
    from creator_os.youtube import client as yt_client

    seen = []
    monkeypatch.setattr(signin, "finish_authorization", lambda url: seen.append(("growth", url)) or {"id": CH})
    monkeypatch.setattr(yt_client, "finish_authorization", lambda url: seen.append(("upload", url)) or {})
    c = TestClient(app)
    secrets_store.put(signin.STATE_NAME, {"state": "growth-state"})
    r = c.get("/api/youtube/oauth/callback?state=growth-state&code=x", follow_redirects=False)
    assert r.headers["location"] == "/#/settings?growth=connected" and seen[-1][0] == "growth"
    r = c.get("/api/youtube/oauth/callback?state=other&code=x", follow_redirects=False)
    assert r.headers["location"] == "/#/settings?youtube=connected" and seen[-1][0] == "upload"
    secrets_store.delete(signin.STATE_NAME)
    assert not signin.owns_callback("state=growth-state")


def test_disconnect_deletes_the_token_and_keeps_the_numbers(monkeypatch, services):
    run(services)
    secrets_store.put(signin.TOKEN_PREFIX + CH, {"token": "t"})
    import httpx

    monkeypatch.setattr(httpx, "post", lambda *a, **kw: None)
    signin.disconnect(CH)
    assert secrets_store.get(signin.TOKEN_PREFIX + CH) is None
    with session() as s:
        assert s.get(GrowthChannel, CH) is None and s.query(GrowthSnapshot).count() == 2


# ----------------------------------------------------------------------------- recipes and the API
def test_recipes_from_this_apps_runs_and_from_the_studio():
    with session() as s:
        s.add(Topic(id="tp1", slug="vajont", title="Vajont Dam", angle="Warned for years", format="engineers_cut"))
        s.add(Run(id="run1", params={"episode_format": "engineers_cut"}))
        s.add(Video(id="v1", run_id="run1", topic_id="tp1", kind="short", path="x.mp4", duration_s=26.0,
                    metadata_={"title": "Vajont Dam, Part 1/3: Did the Vajont Dam Break?", "series": "Warned for Years", "part": 1, "of": 3}))
        s.add(Publication(video_id="v1", idempotency_key="upload:v1", youtube_video_id="shortvid001", status="uploaded"))
    assert recipes.from_creator_os() == 1
    with session() as s:
        d = s.get(GrowthRecipe, "shortvid001").data
    assert (d["channel"], d["series"], d["part"], d["of"], d["topic"]) == ("fatal-flaws", "Warned for Years", 1, 3, "Vajont Dam")
    assert d["title_question"] and d["title_part_label"] and d["title_number"]

    c = TestClient(__import__("creator_os.api.main", fromlist=["app"]).app)
    r = c.post("/api/growth/recipes", json={"recipes": [{"youtube_video_id": "studiovid01", "channel": "hard-light", "hook": "clock",
                                                         "source": "creator_os", "password": "nope"}]}, headers=H)
    assert r.status_code == 200
    with session() as s:
        rec = s.get(GrowthRecipe, "studiovid01")
        assert rec.source == "studio" and rec.data == {"channel": "hard-light", "hook": "clock", "source": "creator_os"}
    assert c.post("/api/growth/recipes", json={"youtube_video_id": "not a video"}, headers=H).status_code == 400


def test_growth_api_status_videos_and_auth(services):
    from creator_os.api.main import app

    c = TestClient(app)
    assert c.get("/api/growth/status").status_code == 401
    assert c.get("/api/growth/status", headers=H).json()["channels"][0]["videos"] == 0
    run(services)
    st = c.get("/api/growth/status", headers=H).json()
    assert st["channels"][0]["videos"] == 3 and st["channels"][0]["snapshots"] == 2 and st["channels"][0]["reach_report"]
    cards = {v["youtube_video_id"]: v for v in c.get(f"/api/growth/videos?channel_id={CH}", headers=H).json()}
    assert cards["longvid0001"]["checkpoints"]["day2"]["views"] == 100
    assert cards["longvid0001"]["reach"] == {"impressions": 400, "ctr": 0.04}
    assert cards["oldvideo001"]["latest"] is None
    assert [d["day"] for d in c.get(f"/api/growth/channels/{CH}/days", headers=H).json()] == ["2026-12-18", "2026-12-19"]
    assert c.get("/api/growth/comments", headers=H).json()[0]["text"] == "Do Teton next?"
    assert c.post("/api/growth/connect", headers=H).status_code == 400   # no OAuth client file in tests


def test_daily_analytics_job_runs_the_growth_pull(monkeypatch):
    from creator_os.agents.distribution import AnalyticsAgent

    monkeypatch.setattr(collect, "collect_all", lambda today=None: [{"channel_id": CH, "snapshots": 2, "errors": []}])
    out = AnalyticsAgent().run({}, "test")
    assert out.channels == [{"channel_id": CH, "snapshots": 2, "errors": []}]
