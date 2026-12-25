"""The series cut for the studio's channels (Hard Light, The Unseen Years, Fortune and Folly): a studio channel whose
profile asks for episode: {format: series} gets 12-20 minute six-part episodes and a three-part Shorts series in its
own voice, wedge and hashtags, exported to the studio as Shorts parts."""
import pytest
from fastapi.testclient import TestClient

from creator_os import episode, studio_export
from creator_os.agents import content
from creator_os.agents.common import run_dir
from creator_os.api.main import app
from creator_os.orchestrator import graph as orch

H = {"Authorization": "Bearer test-token"}
EPISODE = {
    "format": "series",
    "wedge": "the minutes that mattered: what one person knew at each moment and what they decided",
    "parts": {"moment": "Inside the worst minute, with the clock time", "mechanism": "The clock and the numbers that ran out"},
    "series": [{"name": "Out of Fuel, Out of Options", "hashtag": "#OutOfFuel", "words": ["fuel", "glider", "engines"]},
               {"name": "One Person, One Decision", "hashtag": "#OneDecision", "words": ["submarine", "missile", "alarm"]}],
}
HARD = {"slug": "hard-light", "name": "Hard Light", "handle": "@HardLightStories", "about": "turning points", "tone": "tense",
        "opening": "inside the worst minute", "structure": "a countdown", "ending": "on the decision",
        "words": {"min": 1800, "max": 3000}, "episode": EPISODE}


@pytest.fixture
def c():
    return TestClient(app)


def test_a_studio_channel_gets_the_series_cut_only_when_its_profile_asks():
    studio = {"stop_after": "script", "channel": HARD}
    assert episode.episode_format(studio) == "engineers_cut" and episode.is_engineers_cut(studio)
    assert episode.episode_format({**studio, "channel": {**HARD, "episode": {"format": "classic"}}}) == "classic"
    assert episode.episode_format({**studio, "channel": {k: v for k, v in HARD.items() if k != "episode"}}) == "classic"
    assert orch.shorts_count({"params": studio}) == 3 and orch.least_words({"params": studio}) == episode.WORDS[0]
    assert episode.research_brief(studio) == episode.STUDIO_RESEARCH_BRIEF and "engineering" not in episode.STUDIO_RESEARCH_BRIEF
    assert episode.research_brief({"episode_format": "engineers_cut"}) == episode.RESEARCH_BRIEF
    assert episode.research_brief({"channel": {"name": "X"}}) == ""


def test_the_channel_names_its_own_series_and_parts():
    choices = episode.channel_series(HARD)
    assert episode.series_for("The Gimli Glider ran out of fuel", choices) == ("Out of Fuel, Out of Options", "#OutOfFuel")
    assert episode.series_for("Stanislav Petrov and the false alarm", choices) == ("One Person, One Decision", "#OneDecision")
    assert episode.series_for("Shackleton leaves Elephant Island", choices) == ("Out of Fuel, Out of Options", "#OutOfFuel")  # the first
    parts = dict(episode.parts_for(HARD))
    assert parts["moment"] == "Inside the worst minute, with the clock time" and parts["warnings"] == dict(episode.PARTS)["warnings"]
    assert [k for k, _ in episode.parts_for(HARD)] == episode.PART_KEYS  # the keys, and so the quality checks, stay the same
    norm = episode.normalise_series({"story": "Gimli Glider", "name": "Made Up", "parts": [{"title": "Gimli Glider, Part 1/3: Why?"}]},
                                    set(), choices=choices)
    assert norm["hashtag"] == "#OutOfFuel"  # the writer can't invent a series the channel doesn't have


def test_the_prompt_is_written_in_the_channels_voice():
    prompt = content.channel_episode_prompt(HARD, title="T", angle="A", sections=[], facts="f1: x", feedback="")
    assert "Hard Light" in prompt and "inside the worst minute" in prompt and "the minutes that mattered" in prompt
    assert "- moment: Inside the worst minute, with the clock time" in prompt and "Out of Fuel, Out of Options" in prompt
    assert "Fatal Flaws" not in prompt and "a countdown" not in prompt  # the six parts take the place of the classic structure
    assert "Part 2 = the warnings, doubts or setbacks" in prompt


@pytest.mark.parametrize("bad", [{"format": "long"}, {"format": "series", "parts": {"intro": "x"}},
                                 {"format": "series", "series": [{"name": "A", "hashtag": "#has space"}]}, "series"])
def test_a_bad_episode_block_is_refused(c, bad):
    assert c.post("/api/runs", json={"topic_title": "T", "stop_after": "script", "channel": {**HARD, "episode": bad}}, headers=H).status_code == 400


def test_a_studio_series_run_exports_three_shorts_parts(c):
    """The Vajont pack, written for a studio channel with the series cut: a 12-minute script, its three parts, and a
    studio story whose short_only scenes are marked Part 1, 2 and 3, each part ending on its end line."""
    rid = c.post("/api/runs", json={"topic_slug": "vajont-dam", "stop_after": "script", "channel": HARD}, headers=H).json()["run_id"]
    out = orch.execute(rid, fresh=True)
    assert out["status"] == "completed", orch.run_state(rid)["values"].get("quality")
    from creator_os.agents.common import load_json

    script = load_json(run_dir(rid) / "script" / "script.json")
    assert script["format"] == "engineers_cut" and script["series"]["hashtag"] in ("#OutOfFuel", "#OneDecision")
    story = studio_export.build_story(run_dir(rid), "hard-light", channel_name="Hard Light")
    assert story["series"]["hashtag"] == script["series"]["hashtag"]
    assert [p["part"] for p in story["series"]["parts"]] == [1, 2, 3]
    assert story["series"]["parts"][0]["title"] == "Vajont Dam, Part 1/3: Did the Vajont Dam Break?"
    main = [s for s in story["scenes"] if not s.get("short_only")]
    parts = [s for s in story["scenes"] if s.get("short_only")]
    assert story["scenes"][-len(parts):] == parts  # the parts come after every scene of the episode
    assert not any(s.get("short") for s in main) and "short_title" not in story
    assert sorted({s["part"] for s in parts}) == [1, 2, 3]
    by = {n: [s for s in parts if s["part"] == n] for n in (1, 2, 3)}
    assert by[1][0]["kind"] != "title"  # Part 1 opens on its hook, with no label
    assert by[2][0]["kind"] == "title" and by[2][0]["title"] == "PART 2 OF 3" and by[2][0]["narration"] == "The dam held."
    assert by[1][-1]["narration"] == "Part 2 tomorrow." and by[3][-1]["narration"] == "The full story is linked below."
    for s in parts:
        if s.get("fact"):
            assert s["sources"]
    text = studio_export.to_yaml(story)
    assert "series:" in text and "part: 3" in text
