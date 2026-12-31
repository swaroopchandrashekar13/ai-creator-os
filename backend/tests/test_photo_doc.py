"""Documentaries on archive photographs: swapping voices, redrawing only what changed, and the honesty rules."""
import inspect
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

for package in ("cv2", "cairocffi", "scipy", "soundfile"):
    pytest.importorskip(package, reason="pip install -e '.[photo-doc]'")

import soundfile as sf  # noqa: E402

from creator_os import costs  # noqa: E402
from creator_os.config import reset_settings  # noqa: E402
from creator_os.photo_doc import kit, performance, produce, publish  # noqa: E402
from creator_os.photo_doc import narration as nar  # noqa: E402
from creator_os.photo_doc.films.vajont import script, short_script  # noqa: E402

NAMES = ("vajont", "challenger", "teton", "columbia", "chandrayaan", "mars", "tricks", "balloon", "oroville", "titanic", "hudson", "dadri", "keybridge", "tacoma", "panshet")
FILMS = [produce.Film(n, short=k) for n in NAMES for k in (0, *produce.shorts(n))]  # Vajont, its Short, Challenger, its Short, ...
IDS = [f.name + f.suffix for f in FILMS]
LONG = [f for f in FILMS if not f.short]
LONG_IDS = [f.name for f in LONG]


class Hum(nar.Voice):
    """Says every line as a tone, a third of a second a word, and counts how often it was asked."""

    def __init__(self, name="hum", hz=200.0, pace=0.33):
        self.name, self.hz, self.pace, self.asked = name, hz, pace, []

    def settings(self, line):
        return {"hz": self.hz}

    def speak(self, line, attempt):
        self.asked.append(line.id)
        n = int(len(nar.spoken(line.text)) * self.pace * nar.RATE)
        return 0.3 * np.sin(2 * np.pi * self.hz * np.arange(n) / nar.RATE).astype("float32"), nar.RATE


LINES = [nar.Line("a1", "See this valley? It isn't real."), nar.Line("a2", "It's a model.", 0.8), nar.Line("a3", "That is gravel.")]


# ------------------------------------------------------------------------------------------------ voices
def test_moving_a_line_to_another_voice_makes_only_that_line_again(tmp_path):
    hum, own = Hum(), Hum("own", 300)
    n = nar.Narration(tmp_path, [hum, own])
    first = n.takes(LINES, "hum")
    assert hum.asked == ["a1", "a2", "a3"] and not any(t.cached for t in first)
    mixed = n.takes(LINES, "hum", {"a2": "own"})
    assert own.asked == ["a2"] and hum.asked == ["a1", "a2", "a3"] and [t.voice for t in mixed] == ["hum", "own", "hum"]
    back = n.takes(LINES, "hum")  # and moving it back costs nothing
    assert all(t.cached for t in back) and own.asked == ["a2"] and [t.audio for t in back] == [t.audio for t in first]


def test_a_changed_sentence_is_recorded_again_and_the_others_are_not(tmp_path):
    hum = Hum()
    n = nar.Narration(tmp_path, [hum])
    n.takes(LINES, "hum")
    n.takes([LINES[0], nar.Line("a2", "It's a small model."), LINES[2]], "hum")
    assert hum.asked == ["a1", "a2", "a3", "a2"]


RADIO = [nar.Line("k1", "Now reached one five zero.", 0.5, by="pilot", heard="radio"), nar.Line("n1", "Do you see that light over there on the left?", 0.4, over=0.6),
         nar.Line("d1", "What did he say?", 0.5), nar.Line("j1", "one five zero", 0.5, by="pilot", heard="radio", again="k1")]


def test_two_people_talk_at_once_and_the_film_waits_for_both(tmp_path):
    hum, pilot = Hum(), Hum("pilot", 120)
    n = nar.Narration(tmp_path, [hum, pilot])
    takes = n.takes(RADIO, "hum")
    assert pilot.asked == ["k1"] and hum.asked == ["n1", "d1"], "everybody says only what is theirs"
    k1, n1, d1, j1 = nar.timeline(takes)["lines"]
    assert n1["start"] == pytest.approx(k1["start"] + 0.6, abs=0.04) and n1["start"] < k1["end"], "she talks over him"
    assert d1["start"] >= max(k1["end"], n1["end"]) + 0.3, "and whoever stops last is waited for"
    assert [x.get("heard") for x in (k1, n1, d1, j1)] == ["radio", None, None, "radio"]
    begins = re.findall(r"(\S+) -->", nar.subtitles(nar.timeline(takes)))
    assert begins == sorted(begins) and len(begins) == 4, "and the subtitles stay in the order of time"
    assert [x.id for x in performance.part_of("pilot", RADIO, "hum")] == ["k1"] and [x.id for x in performance.part_of("hum", RADIO, "hum")] == ["n1", "d1"]


def test_listen_again_plays_the_same_recording_and_not_a_new_one(tmp_path):
    code = Code()

    class Pilot(nar.Voice):
        name = "pilot"
        said = 0

        def speak(self, line, attempt):
            self.said += 1
            return code.say(nar.spoken(line.text)), nar.RATE

    pilot = Pilot()
    n = nar.Narration(tmp_path, [Hum(), pilot], listen=None)
    first = n.take(RADIO[0], "pilot")
    first.words[:] = [list(x) for x in code(*sf.read(first.audio, dtype="float32"))]
    part = n.once_more(RADIO[3], "pilot", first)
    assert pilot.said == 1, "nobody was asked a second time"
    assert [w for w, _ in code(*sf.read(part.audio, dtype="float32"))] == ["one", "five", "zero"], "and it is the part that says so, whole"
    with pytest.raises(nar.NarrationError, match="does not say"):
        n.once_more(nar.Line("j2", "one four zero", again="k1"), "pilot", first)


def test_your_own_recording_drops_in_next_to_the_synthetic_voice(tmp_path):
    import soundfile as sf

    rec = tmp_path / "recordings"
    rec.mkdir()
    n = nar.Narration(tmp_path / "takes", [Hum(), nar.RecordedVoice(rec)])
    with pytest.raises(nar.NarrationError, match="Record line a2"):
        n.takes(LINES, "hum", {"a2": "recorded"})
    tone = 0.2 * np.sin(2 * np.pi * 220 * np.arange(48000) / 48000)
    sf.write(rec / "a2.wav", tone, 48000)
    take = n.takes(LINES, "hum", {"a2": "recorded"})[1]
    assert take.voice == "recorded" and 0.9 < take.seconds < 1.2 and [w for w, _ in take.words] == ["its", "a", "model"]
    sf.write(rec / "a2.wav", np.tile(tone, 2), 48000)  # recorded again: the new file is noticed by itself
    assert n.takes(LINES, "hum", {"a2": "recorded"})[1].seconds > 1.8


def test_a_stopped_recording_leaves_no_take_that_looks_finished(tmp_path, monkeypatch):
    n = nar.Narration(tmp_path, [Hum()])
    monkeypatch.setattr(nar.os, "replace", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt):
        n.take(LINES[0], "hum")
    monkeypatch.undo()
    assert not n.path(LINES[0], "hum").exists() and not n.take(LINES[0], "hum").cached


class Code:
    """A voice and a listener that understand each other: every word is a steady level, so what was said can be read back."""

    def __init__(self):
        self.words = []

    def say(self, words):
        self.words += [w for w in words if w not in self.words]
        beat, gap = np.ones(int(0.30 * nar.RATE), "f4"), np.zeros(int(0.05 * nar.RATE), "f4")
        return np.concatenate([x for w in words for x in (beat * (0.1 + 0.02 * self.words.index(w)), gap)][:-1])

    def __call__(self, a, sr):
        on = np.flatnonzero(np.diff(np.concatenate([[0], (np.abs(a) > 0.05).astype(int), [0]])))
        return [(self.words[round((float(np.median(a[i:j])) - 0.1) / 0.02)], i / sr) for i, j in zip(on[::2], on[1::2]) if j - i > 0.1 * sr]


class Swallower(nar.Voice):
    """Loses the first word after every full stop, as the real one sometimes loses a first sound."""

    name, takes, hurries = "swallower", 2, True

    def __init__(self, code):
        self.code = code

    def speak(self, line, attempt):
        first, *rest = nar.sentences(line.text)
        return self.code.say(nar.spoken(first) + [w for s in rest for w in nar.spoken(s)[1:]]), nar.RATE


def test_a_line_that_loses_words_is_said_sentence_by_sentence(tmp_path):
    code = Code()
    n = nar.Narration(tmp_path, [Swallower(code)], listen=code)
    line = nar.Line("d4", "People had warned them. They took her to court.")
    take = n.take(line, "swallower")
    import soundfile as sf

    assert [w for w, _ in code(*sf.read(take.audio))] == nar.spoken(line.text)


def test_pauses_are_added_and_nothing_is_cut_away():
    code = Code()
    words = ["people", "had", "warned", "them", "they", "took", "her", "to", "court"]
    a = code.say(words)
    b, pause = nar.breathe(a, nar.RATE, "People had warned them. They took her to court.", code(a, nar.RATE))
    assert [w for w, _ in code(b, nar.RATE)] == words and 0.38 < pause < 0.45
    assert len(b) - len(a) == pytest.approx(0.35 * nar.RATE, rel=0.1)
    assert np.abs(b).sum() == pytest.approx(np.abs(a).sum(), rel=0.01)  # every sound is still there


class Reader(nar.Voice):
    """Says one beep per word, and stops dead in the middle of the first sentence, as a synthetic narrator will."""

    name, takes, reads_passages, warm_up = "reader", 1, True, ""
    SR = 24000

    def speak(self, line, attempt):
        self.last = line.text
        beep = 0.3 * np.sin(2 * np.pi * 200 * np.arange(int(0.2 * self.SR)) / self.SR).astype("f4")
        out = [np.zeros(int(0.1 * self.SR), "f4")]
        for k, w in enumerate(line.text.split()):
            out += [beep, np.zeros(int((0.9 if k == 2 else 0.5 if w[-1] in ".?!" else 0.05) * self.SR), "f4")]
        return np.concatenate(out), self.SR


def beeps(text):
    """A listener that knows the words and hears where each beep begins."""
    def listen(a, sr):
        loud = np.convolve(np.abs(a), np.ones(240) / 240, "same") > 0.05
        at = np.flatnonzero(loud[1:] & ~loud[:-1])
        return [(w, k / sr) for w, k in zip(nar.spoken(text), at)]
    return listen


class Overheard:
    """A listener for the passage: it knows what was asked for last, and that the lead-in is gone once the sound is shorter."""

    def __init__(self, reader):
        self.reader = reader

    def __call__(self, a, sr):
        want = nar.spoken(self.reader.last)
        n = len(beeps(" ".join(["x"] * 99))(a, sr))
        return beeps(" ".join(want[-n:]))(a, sr)


def test_sentences_of_a_passage_continue_each_other_and_are_cut_between_words(tmp_path):
    lines = nar.passage(nar.Line("a1", "One two three four five."), nar.Line("a2", "Six seven eight."), nar.Line("a3", "Nine ten."))
    reader = Reader()
    takes = nar.Narration(tmp_path, [reader], Overheard(reader)).takes(lines, "reader")
    assert [[w for w, _ in t.words] for t in takes] == [nar.spoken(x.text) for x in lines]
    for t in takes:
        a, sr = sf.read(t.audio)
        inside = np.abs(a) > 0.05
        assert not inside[: int(0.01 * sr)].any() or t is takes[0], "a line begins in the middle of a word"
        assert abs(inside.sum() / sr - 0.2 * len(t.words) * 0.9) < 0.09 * len(t.words), "a word was lost or came along from the next line"
    assert nar.Narration(tmp_path, [Reader()], beeps("")).takes(lines, "reader")[1].cached


def test_a_missing_first_sound_counts_and_a_missing_plural_does_not():
    assert nar.misheard("cold rubber is slow".split(), "old rubber is slow".split()) == ["cold"]
    assert nar.misheard("the rockets lights".split(), "the rocket lights".split()) == []
    assert nar.misheard("the pattern was there".split(), "was there".split()) == ["the", "pattern"]
    assert nar.misheard("it held".split(), "um it held".split()) == ["+"]
    assert nar.misheard("chandrayan two".split(), "chandrayan too".split()) == [], "these sound the same, so trying again cannot help"


def test_a_pause_without_punctuation_is_closed_and_no_sound_is_lost():
    text = "One two three four five. Six seven."
    a, sr = Reader().speak(nar.Line("x", text), 0)
    b = nar.steady(a, sr, text, beeps(text)(a, sr))
    at = [t for _, t in beeps(text)(b, sr)]
    gaps = [y - x - 0.2 for x, y in zip(at, at[1:])]
    assert gaps[2] < 0.2, "the stop in the middle of the sentence is still there"
    assert gaps[4] > 0.33, "the pause at the full stop has to stay"
    assert (np.abs(b) > 0.05).sum() == pytest.approx((np.abs(a) > 0.05).sum(), rel=0.01)


def test_elevenlabs_asks_nobody_until_paid_calls_and_a_budget_are_set(tmp_path, monkeypatch):
    import httpx

    sent = []
    monkeypatch.setattr(httpx, "post", lambda *a, **k: sent.append(k) or httpx.Response(200, content=(np.zeros(nar.RATE, np.int16) + 3000).tobytes()))
    env = {"ELEVENLABS_API_KEY": "k", "ELEVENLABS_VOICE_ID": "voice", "ELEVENLABS_USD_PER_1000_CHARS": "0.2"}
    for k, v in env.items():
        monkeypatch.setenv(f"CREATOR_OS_{k}", v)
    reset_settings()
    n = nar.Narration(tmp_path, [nar.ElevenLabsVoice()])
    cost = n.estimate(LINES, "elevenlabs")
    chars = sum(len(x.text) for x in LINES)
    assert cost["characters"] == chars and cost["usd"] == round(chars * 0.0002, 4) and cost["inr"] == round(chars * 0.0002 * 93, 2)
    assert "Paid calls are off" in cost["blocked"][0]
    with pytest.raises(nar.NarrationError, match="Paid calls are off"):
        n.takes(LINES, "elevenlabs")
    monkeypatch.setenv("CREATOR_OS_ALLOW_PAID_CALLS", "true")
    reset_settings()
    with pytest.raises(costs.BudgetExceeded):
        n.takes(LINES, "elevenlabs")
    assert not sent
    monkeypatch.setenv("CREATOR_OS_DAILY_BUDGET_USD", "1")
    monkeypatch.setenv("CREATOR_OS_MONTHLY_BUDGET_USD", "1")
    reset_settings()
    n.takes(LINES, "elevenlabs")
    n.takes(LINES, "elevenlabs")
    assert len(sent) == 3 and costs.spent_today() == pytest.approx(chars * 0.0002, abs=1e-5)


def test_a_broken_paid_request_is_not_repeated_by_itself(tmp_path, monkeypatch):
    import httpx

    calls = []

    def cut_off(*a, **k):
        calls.append(1)
        raise httpx.ReadTimeout("gone")

    monkeypatch.setattr(httpx, "post", cut_off)
    for k, v in {"ELEVENLABS_API_KEY": "k", "ELEVENLABS_VOICE_ID": "voice", "ELEVENLABS_USD_PER_1000_CHARS": "0.2", "ALLOW_PAID_CALLS": "true",
                 "DAILY_BUDGET_USD": "1", "MONTHLY_BUDGET_USD": "1", "DATA_DIR": str(tmp_path / "data")}.items():
        monkeypatch.setenv(f"CREATOR_OS_{k}", v)
    reset_settings()
    n = nar.Narration(tmp_path, [nar.ElevenLabsVoice()])
    for expected in ("broke off on line a1", "last request for a1 broke off"):
        with pytest.raises(nar.NarrationError, match=expected):
            n.takes(LINES, "elevenlabs")
    assert len(calls) == 1


# ------------------------------------------------------------------------------------------------ time
def test_every_written_word_gets_a_time_even_if_the_listener_misheard_it():
    heard = [("the", 0.1), ("lake", 0.4), ("rose", 0.9), ("seven", 1.6), ("hundred", 1.9)]
    times = nar.word_times("The lake rose past seven hundred.", heard, 2.4)
    assert [w for w, _ in times] == ["the", "lake", "rose", "past", "seven", "hundred"]
    assert times[3][1] == pytest.approx(1.25) and [t for _, t in times] == sorted(t for _, t in times)


def test_an_apostrophe_is_not_a_misheard_word():
    """The recogniser writes "that's"; the script is compared as "thats". Good takes were thrown away over it."""
    class Stream:
        result = type("R", (), {"tokens": [" That", "'", "s", " ice"], "timestamps": [0.3, 0.4, 0.5, 0.7]})
        accept_waveform = lambda *a: None
    ear = nar.Listener.__new__(nar.Listener)
    ear.rec = type("Rec", (), {"create_stream": lambda s: Stream(), "decode_stream": lambda s, x: None})()
    heard = ear(np.zeros(1600, "f4"), 16000)
    line = nar.Line("a", "That's ice.")
    assert [w for w, _ in heard] == nar.spoken(line.text) and nar.Narration.score(line, heard, 0.8) == 1.0


def test_subtitles_keep_sentences_whole_and_rows_short(tmp_path):
    takes = nar.Narration(tmp_path, [Hum()]).takes(script.LINES, "hum")
    srt = nar.subtitles(nar.timeline(takes))
    rows = [r for block in srt.strip().split("\n\n") for r in block.split("\n")[2:]]
    assert max(map(len, rows)) <= 48 and "“absolute safety”" in srt.replace("\n", " ") and "Vah-yont" not in srt


# ------------------------------------------------------------------------------------------------ the film
@pytest.fixture(scope="module")
def drawer(tmp_path_factory):
    return tmp_path_factory.mktemp("takes")


def table(film, drawer, slow=()):
    """Word times for a whole film without recording it. Lines in `slow` are read more slowly."""
    n = nar.Narration(drawer, [Hum(), Hum("slow", 250, 0.6)])
    return nar.timeline(n.takes(film.lines, "hum", parts(film) | dict.fromkeys(slow, "slow")))


def parts(film) -> dict[str, str]:
    """People on a radio have voices of their own. Here one voice says everything."""
    return {x.id: "hum" for x in film.lines if x.by}


@pytest.mark.parametrize("film", FILMS, ids=IDS)
def test_every_cue_hangs_on_a_word_that_is_really_said(film):
    said = {x.id: nar.spoken(x.text) for x in film.lines}
    for part in ("shots", "score"):
        for line, w, n in re.findall(r'\b(?:word|w)\("(\w+)", "(\w+)"(?:, (\d))?\)', inspect.getsource(film.module(part))):
            assert line in said, f"{part}: no line {line}"
            assert sum(x.startswith(w) for x in said[line]) > int(n or 0), f"{part}: line {line} doesn't say {w}"


def test_a_slower_line_redraws_only_the_shots_that_use_it(drawer):
    film = FILMS[0]
    before, after = table(film, drawer), table(film, drawer, slow=("a6",))
    old = {s.name: produce.fingerprint(film, before, s) for s in film.plan(before)}
    new = {s.name: produce.fingerprint(film, after, s) for s in film.plan(after)}
    assert {k for k in old if old[k] != new[k]} == {"small"}


def test_only_the_code_a_shot_leans_on_can_redraw_it():
    source = """
P = {}
SHORE = [(1, 2)]
P["lake"] = 1
def wave(t): return t * len(SHORE)
def lake(T): return wave(T) + P["lake"]
def town(T): SHORE = 5; return SHORE
"""
    lake, town = produce.code_of("lake", source), produce.code_of("town", source)
    for change in (("t * len", "2 * t * len"), ("[(1, 2)]", "[(1, 3)]"), ('P["lake"] = 1', 'P["lake"] = 2')):
        assert produce.code_of("lake", source.replace(*change)) != lake, "it leans on this, so it has to be drawn again"
        assert produce.code_of("town", source.replace(*change)) == town, "it only has a name in common with this"
    assert produce.code_of("lake", source + "\ndef box(x): return x") == lake, "a new helper is nobody's business yet"


def test_a_shot_looks_the_same_wherever_it_sits_in_the_film(drawer):
    film = FILMS[0]
    frames = []
    for slow in ((), ("a6",)):
        tl = table(film, drawer, slow)
        shot = next(s for s in film.plan(tl) if s.name == "lowering")
        frames.append(produce.draw(film, tl, shot, 40).copy())
    assert np.array_equal(*frames)


@pytest.mark.parametrize("film", LONG, ids=LONG_IDS)
def test_every_shot_can_be_drawn(film, drawer):
    tl = table(film, drawer)
    for shot in film.plan(tl):
        for j in (0, shot.frames // 2, shot.frames - 1):
            f = produce.draw(film, tl, shot, j)
            assert f.shape == (1080, 1920, 3) and f.dtype == np.uint8, shot.name


@pytest.mark.parametrize("k", [k for k, f in enumerate(FILMS) if f.short], ids=[i for i in IDS if "-short" in i])
def test_the_short_is_drawn_for_a_phone(k, tmp_path):
    """In its own process, because one process draws one picture size."""
    code = f"""
import sys; sys.path.insert(0, {str(Path(__file__).parent)!r})
from pathlib import Path
from test_photo_doc import FILMS, produce, table
film = FILMS[{k}]; tl = table(film, Path({str(tmp_path)!r}))
for s in film.plan(tl):
    for j in (0, s.frames // 2, s.frames - 1): assert produce.draw(film, tl, s, j).shape == (1920, 1080, 3), s.name
print("drawn")"""
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=Path(__file__).parents[1])
    assert r.stdout.strip().endswith("drawn"), r.stderr[-2000:]


# ------------------------------------------------------------------------------------------------ honesty
def _drawn(f) -> str:
    """What a shot really does, without its docstring: a remark in there is not a label on the screen, and "a hole" in there is no photograph."""
    return re.sub(r'"""(?s:.*?)"""', "", inspect.getsource(f), count=1)


def _told(f) -> str:
    """The same, with what the shot takes from its own module: the words behind a name like OURS, and the helpers that write a label for it."""
    m = inspect.getmodule(f)
    code = _drawn(f)
    mine = {n for n in re.findall(r"\b([a-z]\w*)\(", code) if inspect.isfunction(getattr(m, n, None)) and getattr(m, n).__module__ == m.__name__ and getattr(m, n) is not f}
    code += "".join("\n" + _drawn(getattr(m, n)) for n in sorted(mine))
    for n, words in vars(m).items():
        if isinstance(words, str) and re.fullmatch(r"[A-Z][A-Z_]+", n):
            code = re.sub(rf"\b{n}\b", lambda _, w=words: json.dumps(w, ensure_ascii=False), code)
    return code


# What a film calls the pictures it has built, where that isn't one of the usual names
BUILT = {"titanic": r"\b(lay|night|table|room|mess)\(", "hudson": r"\b(seat|cockpit|lens)\(", "dadri": r"\b(cockpit|cabin|window|flown)\(", "keybridge": r"\b(car|night|side|_map|wires|wall|model|band)\(", "tacoma": r"\b(tunnel|clip|swing|fan)\(", "panshet": r"\b(dam|model|slice_|full|pair|room|day_and_night|tap|gate|two|rows|radio|night|waiting|still|sand)\("}


@pytest.mark.parametrize("film", LONG, ids=LONG_IDS)
def test_every_photograph_has_a_source_and_a_free_licence(film):
    here = Path(produce.__file__).parent / "films" / film.name
    info = json.loads((here / "photos.json").read_text(encoding="utf-8"))["photos"]
    on_disk = {p.stem for p in (here / "photos").glob("*.jpg")}
    used = set().union(*(produce.pictures(f) for f in FILMS if f.name == film.name)) & on_disk  # in the film or in one of its Shorts
    assert on_disk == set(info) == used, "a photograph is missing its source, or is no longer used"
    for name, p in info.items():
        free = ("public domain", "CC0", "CC BY 4.0", "CC BY 2.0", "GODL-India", "OGL v3.0", "as printed in a US government report", "no known copyright restrictions")  # GODL and OGL: the licences of India and Britain for government data, both ask for a credit. The last is what the University of Washington says of its own old photographs
        assert p["licence"] in free or (p["licence"] == "short quotation" and p.get("passage")), name
        assert p["page"].startswith("https://") and p["author"] and p["shows"], name


@pytest.mark.parametrize("film", FILMS, ids=IDS)
def test_a_shot_that_shows_a_photograph_says_what_it_is(film, drawer):
    m = film.module("shots")
    for _, _, f in m.SHOTS:
        code = _drawn(f)
        shows = re.sub(BUILT.get(film.name, "$^"), "", re.sub(r'"[^"\n]*"', '""', code))  # what is built is looked after by the next test
        if re.search(r"\b(pic|moon|hole|photo|pool|paper|lakeside|footage|strip_of_film|lay|SCAR|CAKE)\b(?!=)|\b(still|banded|quote|page)\(|P\[|(CLIP|WORDS|MOON|LANDING)\[", shows) and f.__name__ not in ("answer", "title", "v_safe"):  # these stay on the picture before
            said = _told(f) + (m.PAGE("1") if "PAGE(" in code else "")  # a label that every quoted page shares
            assert re.search(r"[Rr]eal (aerial photograph|photograph|frame|film|drawing|fax|page|map|chart|document|pictures?)|\bREAL \+|Made-up story|\bSTORY\b|\"Drawing\"|\bcredit\(f, ", said), f"{f.__name__} shows a photograph without a label"  # credit() always begins with "Real photograph"
        if re.search(r"\b(surge|SCAR|streams)\b", code):
            assert re.search(r"drawn in|drawing on top", code), f"{f.__name__} draws water or rock on a photograph without saying so"


@pytest.mark.parametrize("film", FILMS[2:], ids=IDS[2:])
def test_a_rebuilt_scene_never_passes_for_a_record(film):
    """Our 3D pictures look like photographs, so each one has to say what it is, on the screen."""
    shown = 0
    for _, _, f in film.module("shots").SHOTS:
        code = _drawn(f)
        if re.search(BUILT.get(film.name, r"\b(rebuilt\w*|fired|seep|tall(?!est)\w*|LOWER)\b|(JOINT|SEEP)\.frame|ROOM\[\"(?!pencil|folder\"\]\.at\(500)|\b(room|engines|stallroom|scene|field|cut)\("), code):
            shown += 1
            assert re.search(r'(tag|note|under|small|label)\([^\n]*("[^"\n]*([Rr]econstruction|Made-up story|[Ss]imulation by us|our simulation)|\b(SEEPS|STORY)\b)', _told(f)), f"{f.__name__} shows a reconstruction without saying so"
    if film.name + film.suffix not in ("balloon-short2", "oroville-short2", "hudson-short2"):  # a poster and a real chart; real photographs only; a map
        assert shown >= (1 if film.short else 3), "the pattern above no longer finds them"


@pytest.mark.parametrize("film", FILMS[2:], ids=IDS[2:])
def test_nothing_scratches_sweeps_or_hits(film):
    """The rule from the first review of this film: no sound that tells people what to feel."""
    code = inspect.getsource(film.module("score"))
    assert not re.search(r"\b(pen|whoosh|riser|boom|brass|pluck|key_click|crackle|bell|pop|drone)\(", code)


def test_the_description_credits_photographs_voice_and_what_was_added(drawer):
    film = FILMS[0]
    voice = Hum()
    voice.credit = "Voice: a tone generator."
    takes = nar.Narration(drawer, [voice]).takes(film.lines, "hum")
    tl = nar.timeline(takes)
    film.open(tl)
    text = produce.description(film, takes, {"hum": voice}, tl)
    assert "0:00 The test" in text and re.search(r"\d:\d\d Your turn", text)
    assert "US Army" in text and "commons.wikimedia.org" in text and "drawn on top by us" in text and "synthetic voice" in text and "tone generator" in text


@pytest.mark.parametrize("film", LONG, ids=LONG_IDS)
def test_the_description_fits_under_a_video(film, drawer):
    """YouTube takes 5,000 characters. The credits come last, so a longer text would lose exactly those. The Hindi text carries the same sources."""
    voice = Hum()
    voice.synthetic = True  # the real narrators are, and that is one more line
    voice.credit = max((nar.SupertonicVoice.credit, "Voice: Samayra, a voice from the ElevenLabs library."), key=len)
    takes = nar.Narration(drawer, [voice]).takes(film.lines, "hum", parts(film))
    tl = nar.timeline(takes)
    film.open(tl)
    text = produce.description(film, takes, {"hum": voice}, tl)
    assert len(text) <= publish.DESCRIPTION
    entry = publish.card(film)
    if entry:
        assert len(publish.hindi(film, entry, text)["description"]) <= publish.DESCRIPTION


def test_scripts_give_people_and_numbers_plainly():
    text = " ".join(x.caption or x.text for x in [*script.LINES, *short_script.LINES])
    assert "1,917 people died" in text and "Tina Merlin" in text and "Longarone" in text


def test_challenger_says_whose_memory_it_is_and_shows_no_breakup():
    """What was said in the closed room is known from testimony only, and the pictures of the breakup stay out."""
    film = FILMS[2]
    text = " ".join(x.caption or x.text for x in film.lines)
    assert "The way Boisjoly remembered it" in text and "as witnesses remembered it" in inspect.getsource(film.module("shots").pushback)
    here = Path(produce.__file__).parent / "films" / "challenger"
    assert not re.search(r"explosion|breakup", (here / "photos.json").read_text(encoding="utf-8"), re.I)
    m = film.module("shots")
    bad, good = m.BAD, m.GOOD
    assert (len([t for t in bad if t < 65]), len([t for t in good if t < 65])) == (4, 0), "below 65 °F: four flights, all damaged"
    assert (len([t for t in bad if t > 65]), len([t for t in bad + good if t > 65])) == (3, 20), "above it: three of twenty"


def test_teton_shows_the_numbers_of_the_audit():
    """Everything the viewer is asked to judge is a number from the audit, turned from feet into metres and never into something rounder."""
    film = FILMS[4]
    m, text = film.module("shots"), " ".join(x.text for x in film.lines)
    assert m.REAL.startswith("Real photograph") and "Reconstruction" in m.SEEPS
    assert [round(up * 10 / 0.3048) for _, up in m.RISE] == pytest.approx([70, 118, 151], abs=1), "three wells of page 53"
    assert round(60 * 0.3048) == 18 and "the lake rose by eighteen metres" in text and round(151 * 0.3048) == 46 and "the water rose by forty six" in text
    assert (11 * 60 + 57) - (10 * 60 + 43) == 74 and "seventy four minutes" in text and (11 * 60 + 57) - (9 * 60 + 30) == 147
    assert "one of them remembered him saying" in text and "It arrived the day after the failure" in text, "whose memory it is, and the audit's own sentence"
    assert "some sources say fourteen" in film.module("script").SUMMARY


def test_the_kit_refuses_a_cue_that_is_never_spoken(drawer):
    kit.use_timeline(table(FILMS[0], drawer))
    with pytest.raises(KeyError, match="doesn't say 'banana'"):
        kit.word("c1", "banana")


def test_a_run_that_was_stopped_carries_on_where_it_was(tmp_path, monkeypatch, drawer):
    film, whole = FILMS[0], produce.Film.plan
    tl = table(film, drawer)
    monkeypatch.setattr(produce.Film, "plan", lambda self, tl: whole(self, tl)[14:16])  # two shots are enough
    plan = film.plan(tl)
    files = [tmp_path / f"{s.name}-{produce.fingerprint(film, tl, s)}.mp4" for s in plan]
    files[0].write_bytes(b"finished earlier")
    monkeypatch.setattr(produce, "frames_in", lambda f: {files[0]: plan[0].frames, files[1]: 3}.get(f, 0))  # the second one broke off
    files[1].write_bytes(b"half a shot")
    drawn = []
    monkeypatch.setattr(produce.mp, "get_context", lambda _: type("Context", (), {"Pool": lambda self, n: FakePool(drawn)})())
    assert produce.shots(film, tl, tmp_path) == files
    assert drawn == [plan[1].name] and files[0].read_bytes() == b"finished earlier"


class FakePool:
    """Stands in for the worker processes: writes the file a worker would write."""

    def __init__(self, drawn):
        self.drawn = drawn

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def apply_async(self, f, args):
        film, tl, k, out = args[0]
        shot = film.plan(tl)[k]
        self.drawn.append(shot.name)
        Path(out).write_bytes(b"new")
        return type("R", (), {"get": lambda self: {"shot": shot.name, "frames": shot.frames, "seconds": 0.1}})()


def test_the_simulator_attempts_are_those_of_the_report():
    """NTSB/AAR-10/03, page 50: 5 of 7 on runway 13, 2 of 6 on runway 22, 1 of 2 at Teterboro."""
    from creator_os.photo_doc.films.hudson import board

    got = [(name, landed) for _, landed, name in board.tries()]
    assert {n: (sum(ok for m, ok in got if m == n), sum(m == n for m, _ in got)) for n in ("13", "22", "19")} == {"13": (5, 7), "22": (2, 6), "19": (1, 2)}


def test_the_viewer_of_the_hudson_film_gets_exactly_35_seconds():
    """The film says so, and it depends on how fast the narrator spoke. So this looks at the takes that the film was cut with, where they are on this machine."""
    from creator_os.photo_doc.films.hudson import script

    cut = Path(produce.__file__).parents[2] / "data" / "photo-doc" / "hudson" / "timeline.json"
    if not cut.exists():
        pytest.skip("the film has not been cut on this machine")
    lines = {x["id"]: x for x in json.loads(cut.read_text(encoding="utf-8"))["lines"]}
    passed = lines["r1"]["start"] - (lines["o3"]["end"] + script.THUD)
    assert abs(passed - script.DELAY) < 1.5 / produce.FPS, f"from the birds to \"time's up\" it is {passed:.2f} seconds"


def test_the_viewer_of_the_key_bridge_film_gets_exactly_76_seconds():
    """The narrator says "from now on, this is real time". So both ends are closed 28 seconds after the order, and 76 seconds after it the ship hits, as in the report."""
    from creator_os.photo_doc.films.keybridge import script, shots

    cut = Path(produce.__file__).parents[2] / "data" / "photo-doc" / "keybridge" / "timeline.json"
    if not cut.exists():
        pytest.skip("the film has not been cut on this machine")
    lines = {x["id"]: x for x in json.loads(cut.read_text(encoding="utf-8"))["lines"]}
    order = lines["k1"]["start"]
    assert abs(lines["n2"]["start"] - order - script.CLOSED) < 0.12, "she says \"28 seconds\" when 28 seconds are over"
    assert lines["n5"]["end"] < order + script.HIT - 6 < order + script.HIT < lines["z1"]["start"] - 2, "the last seconds belong to the ship, and after them it is quiet"
    assert shots.g.HIT == script.HIT


@pytest.mark.parametrize("name, n", [(f, n) for f in ("keybridge", "panshet") for n in produce.shorts(f)])
def test_a_short_opens_on_a_real_picture_and_does_not_wait_long(name, n):
    """The owner, 29 December 2026: the real image belongs at the very beginning of a Short, and the viewer gets a little less time for his answer. Since 31 December it is
    the accident that comes first. If no picture of it is free, a labelled reconstruction opens the Short, and something real follows within its first three shots."""
    film = produce.Film(name, short=n)
    code = inspect.getsource(film.module("shots").SHOTS[0][2])
    drawn = re.search(r"\b(first|photo|full|still|banded|reel|flood|model|wall|night|car|side|tunnel)\(", code)
    if drawn and drawn[1] == "flood":  # the moment of the accident, built by us
        opening = "".join(inspect.getsource(f) for _, _, f in film.module("shots").SHOTS[:3])
        assert re.search(r"\b(first|photo|slip|page)\(", opening), "a reconstruction needs a real record right behind it"
        assert "NIGHT" in inspect.getsource(film.module_of("tall").flood) or "Reconstruction" in code, "it has to say what it is"
    else:
        assert drawn and drawn[1] in ("first", "photo", "full", "still", "banded", "reel"), "the first thing drawn is made by us, not real"
    assert film.module("script").VOTE <= (5.0 if (name, n) == ("keybridge", 2) else 3.5), "a guess gets three and a half seconds at most, a search five"


OPENING = [f for f in LONG if hasattr(f.module("script"), "OPENING")]
TALK = re.compile(r"one piece at a time|here's the evidence|in this video|before we start|let me introduce", re.I)


@pytest.mark.parametrize("film", OPENING, ids=[f.name for f in OPENING])
def test_a_film_gives_what_it_promised_within_45_seconds(film, drawer):
    """Chandrayaan-2 kept 66 % of its viewers to 0:30 and 33 % to 1:40: they left while the film announced itself and went back to the beginning of the story."""
    q = film.module("script").OPENING
    at = {x["id"]: x["start"] for x in table(film, drawer)["lines"]}
    if "event" in q:  # the owner's order since 31 December 2026: what happened, what it did, then something to do
        assert at[q["event"]] <= 1, "the first sentence says what happened"
        assert at[q["impact"]] <= 8, "what it did to people comes too late"
        assert film.lines[0].id == q["event"]
    assert at[q["task"]] <= (17 if "event" in q else 15), "the viewer has nothing to do for too long"
    assert at[q["payoff"]] <= 45, "what the start promised comes too late"
    first = [x for x in film.lines if at[x.id] <= 45]
    assert sum(x.text.count("?") for x in first) <= 2, "one question at the start, not a list"
    assert not [x.id for x in first if TALK.search(x.text)], "the film talks about itself"


def test_the_phone_is_in_every_picture_from_the_car():
    """Nothing is hidden, only unnoticed: between the order and the blow, its name can be read in every view through the windscreen."""
    from creator_os.photo_doc.films.keybridge import board, shots

    code = "\n".join(inspect.getsource(f) for i, _, f in shots.SHOTS if i[0] in "kn")
    cams = re.findall(r"g\.car\([^\n]*mix\(\(([\d., ]+)\), \(([\d., ]+)\)", code)
    assert len(cams) >= 6
    for cam in (tuple(float(x) for x in c.split(",")) for pair in cams for c in pair):
        half = 0.5 / cam[2]
        q = board.corners() / (board.WIDE, board.WIDE * 9 / 16)
        x = q[:, 0].mean()
        name = q[0, 1] + (q[3, 1] - q[0, 1]) * 0.55  # where "BRIDGE" stands
        assert min(max(cam[0], half), 1 - half) + half > x + 0.04, f"{cam}: the phone is cut off on the right"
        assert min(max(cam[1], half), 1 - half) + half > name, f"{cam}: the phone is cut off below"


def test_no_effect_can_drown_a_word():
    from creator_os.photo_doc import sound

    t = np.arange(4 * sound.SR) / sound.SR
    voice = np.where((t > 1) & (t < 2), 0.2 * np.sin(2 * np.pi * 700 * t), 0)
    landslide = np.random.default_rng(1).normal(0, 0.4, len(t))
    gain = sound.make_room(landslide, voice)
    level = lambda x, a, b: 20 * np.log10(np.sqrt((sound.bp(x, 300, 3400)[int(a * sound.SR) : int(b * sound.SR)] ** 2).mean()))
    assert level(landslide, 1.2, 1.8) > level(voice, 1.2, 1.8), "without help the landslide is the louder one"
    assert level(landslide * gain, 1.2, 1.8) < level(voice, 1.2, 1.8) - 8
    assert gain[: int(0.5 * sound.SR)].min() > 0.99 and gain[int(3 * sound.SR) :].min() > 0.99, "and where nobody speaks it is left alone"


def test_a_radio_steps_back_for_the_narrator_and_can_still_be_heard(tmp_path):
    """What a viewer is asked later has to be audible the first time, or the question is a cheat."""
    from creator_os.photo_doc import sound

    def said(hz, long):
        t = np.arange(int(long * nar.RATE)) / nar.RATE
        return 0.2 * np.sin(2 * np.pi * hz * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t))

    for name, a in (("radio", said(900, 3)), ("her", said(400, 1))):
        sf.write(tmp_path / f"{name}.wav", a, nar.RATE)
    line = lambda name, start, **more: {"id": name, "start": start, "end": start + 3, "caption": "", "words": [], "audio": str(tmp_path / f"{name}.wav"), "voice": name, **more}
    v = sound.voice_track({"lines": [line("radio", 0.5, heard="radio"), line("her", 1.5)]}, 5)
    level = lambda hz, a, b: 20 * np.log10(np.sqrt((sound.bp(v, hz * 0.9, hz * 1.1)[int(a * sound.SR) : int(b * sound.SR)] ** 2).mean()))
    alone, under = level(900, 0.8, 1.2), level(900, 1.8, 2.2)
    assert 6 < alone - under < 14, "it steps back while she speaks"
    assert level(400, 1.8, 2.2) - under < 20, "but not out of hearing"
    assert abs(level(900, 2.9, 3.3) - alone) < 1.5, "and it comes back when she has finished"


def test_silence_after_a_loud_passage_stays_a_number():
    from creator_os.photo_doc import sound

    x = np.concatenate([np.random.default_rng(2).normal(0, 0.5, 200_000), np.zeros(200_000)])
    assert np.isfinite(sound.rms(x, 4800)).all(), "one NaN here used to reach every sample of the film"


def test_the_panshet_film_shows_what_was_measured_and_quotes_what_was_printed():
    """The bags' effect comes from the two runs, the hours from the handbook, and every slip of paper is cut from the page that its label names."""
    from creator_os.photo_doc.films.panshet import board, script, shots

    text = " ".join(x.caption or x.text for x in script.LINES)
    alone, bags = board.RUNS["alone"], board.RUNS["bags"]
    assert alone["over"] < bags["over"] and not alone["thrown"] and len(bags["thrown"]) > 100, "the bags are the only difference"
    assert f"{bags['over'] / alone['over']:.1f}" == "1.9"
    assert abs(140 / 150 - 0.93) < 0.01 and "1.40 metres, in two and a half hours" in text and "1 CM EVERY MINUTE" in inspect.getsource(shots.day_before), "1.40 m in two and a half hours"
    assert 60 / (140 / 150) == pytest.approx(64, abs=1) and "one hour" in text, "60 cm at that speed"
    assert "unknown" in text.lower() and "died" in text and not re.search(r"\b(1,000|1000|hundreds of) (people|dead|deaths)", text), "nobody counted, so the film gives no number"
    said = lambda n: " ".join(q[4] for r, a, z in sum(shots.SLIPS[n][1], []) for q in board.WORDS[shots.SLIPS[n][0]][r][a : z + 1])
    assert said("none").startswith("No information about any danger") and said("none").endswith("any source.")
    assert "no avail" in said("bags") and said("tragic").endswith("tragic error.") and "0.6" in said("tragic")
    assert "10.10" in said("call") and "thank the army" in said("thanks") and "100 yards" in said("jumped")


# ---------------------------------------------------------------- the same film in Hindi
IN_HINDI = [f for f in FILMS if (Path(produce.__file__).parent / "films" / f.name / "hindi.py").exists()]


def hindi_table(film, folder: Path) -> tuple:
    """The Hindi film with a pretend reader: thirteen letters a second, every word where its letters put it."""
    from creator_os.photo_doc import hindi

    film = produce.Film(film.name, short=film.short, lang="hi")
    said, takes = film.module_of("hindi").SAID[film.suffix[1:]], []
    for x in film.lines:
        text, asked, *caption = said[x.id]
        seconds = 0.4 + len(text) / 13
        takes.append(nar.Take(x, "teller-hi", folder / f"{x.id}.wav", seconds, hindi.cues(text, asked, hindi.times(text, [], seconds))))
    return film, nar.timeline(takes)


@pytest.mark.parametrize("film", IN_HINDI, ids=[f.name + f.suffix for f in IN_HINDI])
def test_the_hindi_film_can_be_drawn_and_no_english_words_are_left(film, tmp_path):
    """Every cue has its Hindi word, and every text on the pictures has a Hindi one. The pages of parliament stay as they were printed."""
    from creator_os.photo_doc import hindi

    film, tl = hindi_table(film, tmp_path)
    try:
        plan = film.plan(tl)
        words = hindi._spoken
        for s in plan:
            for j in (0, s.frames // 2, s.frames - 1):
                assert produce.draw(film, tl, s, j).shape[2] == 3, s.name
        assert not words.missing, "no Hindi for these"
        assert film.module("score").build({s.name: (s.start, s.end) for s in plan}, plan[-1].end).shape[1] == 2
    finally:
        hindi.write_in(None)


def test_the_hindi_words_get_their_times_from_what_was_heard():
    from creator_os.photo_doc import hindi

    text = "यह बाँध धँस रहा है। हर मिनट, एक सेंटीमीटर।"
    heard = [("यह", 0.1), ("बांध", 0.4), ("धस", 0.9), ("रहा", 1.2), ("है", 1.5), ("हर", 2.4), ("मिनट", 2.7), ("एक", 3.3), ("सेंटीमीटर", 3.6)]
    at = hindi.times(text, heard, 4.6)
    assert [w for w, _ in at] == hindi.tokens(text) and dict(at)["हर"] == pytest.approx(2.4, abs=0.1)
    assert hindi.cues(text, "one=हर and=एक", at) == [["one", pytest.approx(2.4, abs=0.1)], ["and", pytest.approx(3.3, abs=0.1)]]
    assert hindi.wrong(text, heard) < 0.06 < hindi.wrong(text, heard[:5])
    with pytest.raises(ValueError):
        hindi.cues(text, "one=हर#2", at)


def test_the_recordings_were_given_away_and_go_on_evenly():
    """Sounds that people know are recorded, not made of noise, and everybody may use them."""
    from creator_os.photo_doc import recorded

    listed = recorded.credits()
    assert {p.stem for p in recorded.FOLDER.glob("*.ogg")} == set(listed)
    assert all(x["license"] == "CC0 1.0" and x["page"].startswith("https://freesound.org/") and x["author"] for x in listed.values())
    a = recorded.real("rain", 9.0)
    second = [float(np.sqrt(np.mean(a[i : i + 48000] ** 2))) for i in range(48000, 8 * 48000, 48000)]
    assert a.shape == (9 * 48000, 2) and max(second) / min(second) < 1.6
