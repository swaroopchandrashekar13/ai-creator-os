"""Fatal Flaws Studio's rules inside the pipeline (creator_os/studio_kit.py): standalone Shorts that open with what
happened, the evidence ledger and rights list, the check-film warnings and the thumbnail-lab checks."""
import json
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from creator_os import episode, studio_kit
from creator_os.agents import content
from creator_os.agents.distribution import VideoQAAgent
from creator_os.config import reset_settings

ROOT = Path(__file__).resolve().parents[2]
VAJONT = json.loads((ROOT / "seed/knowledge/vajont-dam.json").read_text(encoding="utf-8"))


@pytest.fixture
def cliffhanger(monkeypatch):
    monkeypatch.setenv("CREATOR_OS_SHORTS_STYLE", "cliffhanger")
    reset_settings()


def _part(**kw):
    return {"part": 1, "of": 3, "title": "Vajont Dam: How Did the Valley Flood If the Dam Held?",
            "hook": "Vajont Dam held, but the valley below it flooded.",
            "lines": ["A landslide pushed water over the dam.", "The slide took less than a minute."],
            "payoff": "The dam held. The mountain behind it was the flaw.", "fact_ids": ["m1"], **kw}


# --------------------------------------------------------------------------- shorts-series
def test_standalone_is_the_default_style():
    assert studio_kit.shorts_style() == "standalone" and studio_kit.standalone()
    assert studio_kit.standalone("cliffhanger") is False  # a series keeps the style it was written in


@pytest.mark.parametrize("line,expected", [
    ("Vajont Dam held, but the valley below it flooded.", None),
    ("On 9 October 1963 a mountainside slid into the lake.", None),
    ("Did the Vajont Dam break?", "opens with a question"),
    ("Imagine a lake behind a dam.", "opens with a setup"),
    ("Picture a great bank of earth in Idaho.", "opens with a setup"),
    ("In part one, the dam held.", "pointing to another video"),
    ("", "has no first line"),
])
def test_a_short_opens_with_what_happened(line, expected):
    why = studio_kit.opening_problem(line)
    assert (why is None) if expected is None else (expected in why)


def test_a_short_must_stand_alone():
    assert studio_kit.standalone_problems(_part()) == []
    ends_open = " | ".join(studio_kit.standalone_problems(_part(payoff="How long had the mountain been moving?")))
    assert "ends on an open question" in ends_open
    borrowed = " | ".join(studio_kit.standalone_problems(_part(lines=["As we saw yesterday, the dam held.", "Water rose."])))
    assert "refers to another video" in borrowed
    promise = " | ".join(studio_kit.standalone_problems(_part(payoff="Part 2 tomorrow.")))
    assert "refers to another video" in promise
    assert "needs a closing line" in " | ".join(studio_kit.standalone_problems(_part(payoff="")))


def test_standalone_series_lines_titles_and_checks():
    part = {**_part(), "recap": "The dam held.", "style": "standalone"}
    assert episode.spoken_lines(part) == [part["hook"], *part["lines"], part["payoff"]]  # no recap, no tomorrow
    assert episode.end_line(1, 3) == "" and episode.end_line(1, 3, "cliffhanger") == "Part 2 tomorrow."
    assert episode.part_title("Vajont Dam", 2, 3, "who saw the mountain moving") == "Vajont Dam: Who saw the mountain moving?"
    assert episode.title_question("Vajont Dam: Who saw it?") == "Who saw it?"
    assert episode.title_question("Vajont Dam, Part 2/3: Who saw it?") == "Who saw it?"
    bad = episode.normalise_series({"story": "Vajont Dam", "parts": [
        {"title": "Vajont Dam, Part 1/3: Did It Break?", "hook": "Did the dam break?", "lines": ["The dam held."],
         "cliffhanger": "Who saw it coming?", "fact_ids": ["m1"]}]}, {"m1"})
    assert bad["style"] == "standalone" and bad["parts"][0]["title"] == "Vajont Dam: Did It Break?"
    problems = " | ".join(episode.series_problems(bad))
    assert "opens with a question" in problems and "ends on an open question" in problems
    assert "recap" not in problems and "must end on an open question" not in problems


def test_the_vajont_pack_series_passes_the_standalone_rule():
    ids = {f["id"] for f in VAJONT["facts"]}
    series = episode.normalise_series(VAJONT["series"], ids, story="Vajont Dam")
    assert episode.series_problems(series) == []
    for p in episode.as_shorts(series):
        assert p["style"] == "standalone" and not p["recap"] and not p["payoff"].endswith("?")
        assert studio_kit.opening_problem(p["hook"]) is None
    assert episode.pinned_comment(["A: B?"], "Episode", "Q?", "standalone").startswith("More from this story:")


def test_a_cliffhanger_series_keeps_its_style(cliffhanger):
    ids = {f["id"] for f in VAJONT["facts"]}
    series = episode.normalise_series(VAJONT["series"], ids, story="Vajont Dam")
    assert series["style"] == "cliffhanger" and series["parts"][0]["title"].startswith("Vajont Dam, Part 1/3:")
    assert episode.series_problems(series) == []
    lines = episode.spoken_lines(episode.as_shorts(series)[0])
    assert lines[-1] == "Part 2 tomorrow." and lines[-2].endswith("?")


def test_the_script_prompts_carry_the_standalone_rule(cliffhanger, monkeypatch):
    kw = {"title": "T", "angle": "A", "sections": "S", "facts": "F", "feedback": ""}
    old = content.engineers_cut_prompt(**kw)
    assert "Part n tomorrow" in old and content.CLIFFHANGER_PARTS in old
    monkeypatch.setenv("CREATOR_OS_SHORTS_STYLE", "standalone")
    reset_settings()
    new = content.engineers_cut_prompt(**kw)
    assert studio_kit.SERIES_RULE in new and content.STANDALONE_PARTS in new
    assert "Part n tomorrow" not in new and "cliffhanger" not in new
    with pytest.raises(RuntimeError):  # if the prompt is reworded, the swap must be updated, not silently skipped
        content.standalone_series_prompt("A prompt with no series paragraph.")


def test_the_chat_brief_carries_the_standalone_rule(tmp_path):
    path = tmp_path / "verified.json"
    path.write_text(json.dumps({"title": "Vajont", "facts": [{"id": "m1", "claim": "A claim."}], "sections": []}), encoding="utf-8")
    brief = content.chat_script_brief(str(path), episode_format="engineers_cut")
    assert any(studio_kit.SERIES_RULE in r for r in brief["rules"])
    assert not any("cliffhanger" in r for r in brief["rules"])
    assert brief["script_format"]["series"]["parts"][0]["payoff"]


# --------------------------------------------------------------------------- research-pack
def test_evidence_ledger_marks_numbers_on_one_source():
    verified = {"title": "Test", "fact_check": {"method": "citation_audit"},
                "sources": [{"id": "a", "url": "https://example.org/a", "reliability": "official"},
                            {"id": "b", "url": "https://example.org/b", "reliability": "secondary"}],
                "facts": [{"id": "f1", "claim": "The slope moved 20 cm a day.", "sources": ["a"]},
                          {"id": "f2", "claim": "The dam held.", "sources": ["a", "b"]},
                          {"id": "f3", "claim": "About 1,917 people died.", "sources": ["a", "b"]}]}
    rows = {r["id"]: r for r in studio_kit.ledger_rows(verified)}
    assert rows["f1"]["weight"] == "single source (primary)" and rows["f3"]["weight"] == "cross-checked"
    md = studio_kit.evidence_ledger(verified)
    assert "## Numbers on one source" in md and "**f1**" in md and "**f3**" not in md
    assert "1 numbers rest on one source" in md and "citation_audit" in md


def test_rights_list():
    class A:  # an Asset row's fields
        path, kind, provider, license = "/x/music.wav", "music", "procedural", {"license": "Original", "commercial_use": True}
    text = studio_kit.rights_csv([A()])
    assert text.splitlines()[0].startswith("path,kind,provider,licence") and "music.wav,music,procedural,Original,True" in text


# --------------------------------------------------------------------------- check-film
def test_caption_problems_and_srt(tmp_path):
    srt = tmp_path / "c.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:00,400\nHi\n\n2\n00:00:00,300 --> 00:00:01,000\n"
                   + "x" * 40 + "\n\n3\n00:00:01,000 --> 00:00:09,000\nThe end.\n", encoding="utf-8")
    spans = studio_kit.read_srt(srt)
    assert spans[0] == (0.0, 0.4, "Hi") and len(spans) == 3
    notes = " | ".join(studio_kit.caption_problems(spans, 5))
    for word in ("under 0.7", "overlaps", "characters a second", "past the end"):
        assert word in notes


def _short_with_black_opening(path: Path) -> None:
    """A 12 s vertical clip at the test size whose first second is black, with steady sound at about -14 LUFS."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=270x480:r=24:d=1", "-f", "lavfi",
                    "-i", "testsrc2=s=270x480:r=24:d=11", "-f", "lavfi", "-i", "anoisesrc=d=12:c=pink:a=0.2",
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v];[2:a]loudnorm=I=-14:TP=-2[a]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", str(path)], check=True)


def test_check_film_warns_without_blocking(tmp_path):
    video = tmp_path / "short.mp4"
    _short_with_black_opening(video)
    checks = {c["check"]: c for c in studio_kit.film_checks(video, None, 12, "short")}
    assert checks["black_frames"]["passed"] is False and checks["black_frames"]["severity"] == "warn"
    assert "black from 0.0s" in checks["black_frames"]["detail"]
    assert checks["frozen_picture"]["passed"] is True
    qa = VideoQAAgent().run({"video_path": str(video), "kind": "short"}, "kit-run")
    by_name = {c["check"]: c for c in qa.checks}
    assert by_name["black_frames"]["passed"] is False
    blocking = [c for c in qa.checks if not c["passed"] and c.get("severity") != "warn"]
    assert qa.passed == (not blocking)  # a warning alone never fails QA


# --------------------------------------------------------------------------- thumbnail-lab
def test_headline_rules():
    assert studio_kit.headline_problems("DAM STILL STANDING") == []
    assert "1-5 words" in " ".join(studio_kit.headline_problems("Why the dam that held still let the whole valley flood"))
    assert "absolute claim" in " ".join(studio_kit.headline_problems("NEVER SAFE"))


def test_phone_previews(tmp_path):
    thumb = tmp_path / "thumb_a.jpg"
    Image.new("RGB", (1280, 720), "#a74711").save(thumb)
    out = studio_kit.phone_previews([str(thumb)])
    assert [Path(p).name for p in out] == ["thumb_a-320.jpg", "thumb_a-160.jpg"]
    assert Image.open(out[0]).size == (320, 180) and Image.open(out[1]).size == (160, 90)
    assert sorted(p.name for p in tmp_path.glob("*.jpg")) == ["thumb_a.jpg"]  # previews never show up as choices
