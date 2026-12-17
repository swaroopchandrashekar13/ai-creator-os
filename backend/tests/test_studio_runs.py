"""Script-only runs for the studio (yt-automation): per-channel briefs, the early stop and Private-only uploads."""
import json
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from creator_os import studio_export
from creator_os.agents import content
from creator_os.agents.common import run_dir
from creator_os.api.main import app
from creator_os.config import reset_settings
from creator_os.db import AgentRun, Publication, Run, Topic, session
from creator_os.orchestrator import graph as orch
from creator_os.youtube import client

H = {"Authorization": "Bearer test-token"}
HARD = {"slug": "hard-light", "name": "Hard Light", "handle": "@HardLightStories", "about": "turning points", "tone": "tense",
        "opening": "inside the worst minute", "structure": "a countdown", "ending": "on the decision", "words": {"min": 500, "max": 900}}


@pytest.fixture
def c():
    return TestClient(app)


def test_a_script_only_run_stops_before_any_video_work(c, tmp_path):
    rid = c.post("/api/runs", json={"topic_slug": "mars-climate-orbiter-units", "stop_after": "script", "channel": HARD}, headers=H).json()["run_id"]
    assert orch.execute(rid, fresh=True)["status"] == "completed"
    with session() as s:
        agents = {a.agent for a in s.query(AgentRun).filter_by(run_id=rid)}
        assert {"research", "fact_check", "scriptwriter", "storyboard", "content_quality"} <= agents
        assert not agents & {"voice", "voice_generation", "video_generation", "youtube_publishing"}
        assert s.query(Topic).filter_by(run_id=rid).one().status == "produced"  # no channel gets the same story twice
    assert not (run_dir(rid) / "audio").exists()
    out = studio_export.export(str(run_dir(rid)), "hard-light", tmp_path, channel_name="Hard Light")
    assert "fact: true" in out.read_text(encoding="utf-8")


def test_an_ordinary_run_still_goes_on_to_the_voice_step():
    passed = {"quality": {"passed": True}, "params": {}}
    assert orch.route_quality(passed) == "voice"
    assert orch.route_quality({**passed, "params": {"stop_after": "script"}}) == "script_ready"


def test_asking_twice_for_the_same_story_returns_the_same_run(c):
    body = {"topic_title": "The night the mill closed", "stop_after": "script", "client_ref": "studio-7", "channel": HARD}
    first = c.post("/api/runs", json=body, headers=H).json()
    again = c.post("/api/runs", json=body, headers=H).json()
    assert again["run_id"] == first["run_id"] and again["existing"]
    c.post(f"/api/runs/{first['run_id']}/cancel", headers=H)
    assert c.post("/api/runs", json=body, headers=H).json()["run_id"] != first["run_id"]


@pytest.mark.parametrize("extra", [{"stop_after": "voice"}, {"channel": "hard-light"}, {"channel": {"name": ""}},
                                   {"channel": {**HARD, "words": {"min": 10, "max": 20}}}, {"channel": {**HARD, "words": {"min": "x"}}}])
def test_bad_studio_parameters_are_refused(c, extra):
    assert c.post("/api/runs", json={"topic_title": "T", **extra}, headers=H).status_code == 400


def test_never_writes_for_fatal_flaws(c):
    r = c.post("/api/runs", json={"topic_title": "T", "channel": {"name": "Fatal Flaws", "handle": "@FatalFlawsDocs"}}, headers=H)
    assert r.status_code == 400 and "must never touch" in r.json()["detail"]
    with session() as s:
        assert s.query(Run).count() == 0


def test_each_channel_gets_its_own_script_instructions(monkeypatch, tmp_path):
    prompts = []

    class FakeLLM:
        def available(self, grounded=False):
            return True

        def generate(self, prompt, **kw):
            prompts.append(prompt)
            raise RuntimeError("stop here")

    monkeypatch.setattr(content, "LLMChain", FakeLLM)
    monkeypatch.setattr(content.ScriptwritingAgent, "max_retries", 0, raising=False)
    path = tmp_path / "verified.json"
    path.write_text(json.dumps({"title": "T", "angle": "A", "sections": [], "facts": [{"id": "f1", "claim": "It rained."}]}), encoding="utf-8")
    agent = content.ScriptwritingAgent()
    for channel in (HARD, {**HARD, "name": "Fortune and Folly", "tone": "dry", "opening": "on the price"}, {}):
        with pytest.raises(RuntimeError):
            agent.execute(content.ScriptIn(topic_id="t", verified_path=str(path), channel=channel), "run_x")
    hard, folly, own = prompts
    assert "inside the worst minute" in hard and "500 to 900 words" in hard and "It rained." in hard
    assert "on the price" in folly and "inside the worst minute" not in folly
    assert "name the specific flaw" in own and "name the specific flaw" not in hard  # this app's own prompt is unchanged


def test_private_only_beats_every_other_privacy(monkeypatch, tmp_path):
    meta = {"title": "T", "description": "D"}
    when = datetime(2027, 1, 5, tzinfo=timezone.utc)
    monkeypatch.setenv("CREATOR_OS_PRIVATE_ONLY", "true")
    reset_settings()
    for privacy in ("public", "unlisted", "private"):
        status = client.build_body(meta, privacy, when)["status"]
        assert status["privacyStatus"] == "private" and "publishAt" not in status
    sent = {}

    class Fake:
        def videos(self):
            return self

        def insert(self, **kw):
            sent.update(kw["body"]["status"])
            return object()

    monkeypatch.setattr(client, "channel_info", lambda yt=None: {"id": "UC1", "title": "Hard Light", "handle": "@hardlightstories"})
    monkeypatch.setattr(client, "resumable_upload", lambda request: {"id": "yt1"})
    mp4 = tmp_path / "v.mp4"
    mp4.write_bytes(b"0" * 64)
    client.upload_video("v1", str(mp4), meta, "public", when, yt=Fake())
    assert sent["privacyStatus"] == "private" and "publishAt" not in sent
    with session() as s:
        pub = s.query(Publication).one()
        assert pub.privacy == "private" and pub.publish_at is None


def test_words_on_screen_end_at_a_natural_break():
    h = studio_export._headline
    assert h("The bridge fell.") == "The bridge fell."
    assert h("On the twenty third of September 1999, a NASA spacecraft fired its main engine and went quiet.") == "On the twenty third of September 1999"
    no_break = h("The navigators saw that the numbers were slightly off during the whole long cruise to the planet")
    assert no_break.endswith("…") and len(no_break) <= 70
