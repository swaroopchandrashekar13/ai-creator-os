"""The tools that the space films brought: names that must sound right, printed words, cut-outs, flights, and several Shorts a film."""
import importlib
import inspect
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pytest

for package in ("cv2", "cairocffi", "scipy", "soundfile"):
    pytest.importorskip(package, reason="pip install -e '.[photo-doc]'")

import cv2  # noqa: E402
import soundfile as sf  # noqa: E402

from creator_os.photo_doc import kit, parts, produce, publish, scenes, thumbnail  # noqa: E402
from creator_os.photo_doc import narration as nar  # noqa: E402

FILMS = Path(produce.__file__).parent / "films"


# ------------------------------------------------------------------------------------------------ names
class Mumbler(nar.Voice):
    """Gets the name wrong until its fifth try. Everything else is always fine."""

    takes, warm_up = 4, "okay"

    def __init__(self):
        self.name, self.tries = "mumbler", 0

    def settings(self, line):
        return {}

    def speak(self, line, attempt):
        self.tries += 1
        n = int(len(nar.spoken(line.text)) * 0.33 * nar.RATE)
        return 0.3 * np.sin(2 * np.pi * 200 * np.arange(n) / nar.RATE).astype("float32"), nar.RATE


def test_a_name_that_sounds_wrong_is_not_accepted_as_nearly_right():
    assert nar.alike("chavla", "chavla") and nar.alike("chundrayan", "chandrayan")
    assert not nar.alike("chavla", "chabla") and not nar.alike("chavla", "javla") and not nar.alike("chavla", "")
    assert not nar.misheard(["table"], ["tables"]), "for any other word, nearly is good enough"


def test_a_sentence_with_a_name_is_tried_until_the_name_is_right(tmp_path):
    voice = Mumbler()

    def listen(a, sr):
        said = ["okay", "this", "is", "chavla" if voice.tries >= 5 else "table"]
        said = said if len(a) / sr > 1.4 else said[1:]  # with and without the word she warms up on
        return [(w, 0.33 * k) for k, w in enumerate(said)]

    n = nar.Narration(tmp_path, [voice], listen)
    heard = n.continued(voice, "mumbler", "", "This is Chaavla.", "This is Chaavla.", {"chaavla": "chavla"})
    assert voice.tries >= 5 and heard[3] > 0.9
    voice.tries = 0
    n.continued(voice, "mumbler", "", "This is Chaavla.", "This is Chaavla.")
    assert voice.tries <= 4, "a sentence without a name keeps its usual number of tries"


@pytest.mark.parametrize("hz", [78, 92, 118, 217, 260])
def test_the_pitch_of_a_deep_voice_is_its_own_and_not_the_octave_above(hz):
    """The search ended at 110 Hz, so a deep man had no pitch at all or twice his own, and his passages were moved up and down."""
    t = np.arange(2 * nar.RATE) / nar.RATE
    voice = sum(np.sin(2 * np.pi * hz * k * t) / k ** 1.2 for k in range(1, 12))
    assert abs(nar.pitch((0.2 * voice).astype("float32"), nar.RATE) - hz) < 0.03 * hz


def test_a_voice_that_does_not_stop_is_asked_again(tmp_path):
    """Seen in "A hundred and seventy what?": minutes of sound for four words, and the listener broke on it."""

    class Endless(Mumbler):
        def speak(self, line, attempt):
            a, sr = super().speak(line, attempt)
            return (np.tile(a, 60) if attempt < self.bad else a), sr

    def listen(a, sr):
        assert len(a) / sr < 20, "the listener must never get it"
        said = ["okay", "a", "hundred", "what"]
        return [(w, 0.33 * k) for k, w in enumerate(said if len(a) / sr > 1.2 else said[1:])]

    voice = Endless()
    n, voice.bad = nar.Narration(tmp_path, [voice], listen), 2
    assert n.continued(voice, "mumbler", "", "A hundred what?", "A hundred what?")[3] > 0.9 and voice.tries == 3
    voice.bad = 99
    with pytest.raises(nar.NarrationError, match="A hundred what"):
        n.continued(voice, "mumbler", "", "A hundred what?", "A hundred what?")


def test_changing_how_a_name_should_sound_makes_that_take_again(tmp_path):
    n = nar.Narration(tmp_path, [Mumbler()], lambda a, sr: [])
    plain, named = nar.Line("a", "This is Chaavla."), nar.Line("a", "This is Chaavla.", names=(("chaavla", "chavla"),))
    assert n.path(plain, "mumbler") != n.path(named, "mumbler")


# ------------------------------------------------------------------------------------------------ a narrator who tells
class Teller(nar.Voice):
    """One beep a word, and pauses of his own: a short one after "five.", a very long one after "eight."."""

    name, takes, tells, SR = "teller", 6, True, 24000

    def __init__(self):
        self.asked = []

    def speak(self, line, attempt):
        self.asked.append(line.text)
        beep = 0.3 * np.sin(2 * np.pi * 200 * np.arange(int(0.2 * self.SR)) / self.SR).astype("f4")
        rest = {"five.": 0.10, "eight.": 1.60}
        return np.concatenate([x for w in line.text.split() for x in (beep, np.zeros(int(rest.get(w, 0.06) * self.SR), "f4"))]), self.SR


def _starts(a, sr):
    loud = np.convolve(np.abs(a), np.ones(240) / 240, "same") > 0.05
    return np.flatnonzero(loud[1:] & ~loud[:-1]) / sr


def test_a_passage_is_told_in_one_go_and_keeps_its_own_pauses(tmp_path):
    """The narrator before this one began again at every full stop and was then evened out. That is what sounded like a machine."""
    lines = nar.passage(nar.Line("a1", "One two three four five. Six seven eight."), nar.Line("a2", "Nine ten."))
    said, voice = nar.spoken(lines[0].within), Teller()

    def listen(a, sr):
        at = _starts(a, sr)
        return list(zip(said if len(at) == 10 else said[:8] if len(at) == 8 else said[8:], at))

    n = nar.Narration(tmp_path, [voice], listen)
    takes = n.takes(lines, "teller")
    assert voice.asked == [lines[0].within], "said once, as a whole"
    assert [[w for w, _ in t.words] for t in takes] == [nar.spoken(x.text) for x in lines]
    a, sr = nar._mono(takes[0].audio)
    b, _ = nar._mono(takes[1].audio)
    gap = np.diff(_starts(a, sr)) - 0.2
    assert gap[:4] == pytest.approx(0.06, abs=0.02), "inside a sentence nothing is touched"
    assert gap[4] == pytest.approx(nar.WITHIN[0], abs=0.05), "too short to breathe: made longer"
    after = len(a) / sr - _starts(a, sr)[-1] - 0.2 + _starts(b, sr)[0]
    assert after == pytest.approx(nar.AFTER_LINE[1], abs=0.08), "far too long: shortened, because the script adds its own"
    assert n.takes(lines, "teller")[1].cached and len(voice.asked) == 1


def test_a_long_passage_is_told_in_goes_of_whole_sentences():
    said = [(k, f"Sentence number {k} is about as long as this one here.") for k in range(12)]
    goes = nar.in_goes(said)
    assert [x for g in goes for x in g] == said
    assert len(goes) > 1 and all(sum(len(s) + 1 for _, s in g) <= nar.AT_ONCE for g in goes)
    assert nar.in_goes([(0, "x" * 400)]) == [[(0, "x" * 400)]], "one sentence is never cut"


def test_the_narrator_is_a_blend_of_two_voices(tmp_path):
    shape = np.array([10, 2, 3, 10, 1, 2], np.int64)
    first = np.arange(10, dtype=np.float32).repeat(6)  # voice k is all k: F1 to F5, then M1 to M5
    (tmp_path / "voice.bin").write_bytes(shape.tobytes() + first.tobytes() + np.arange(10, dtype=np.float32).repeat(2).tobytes())
    raw = nar.SupertonicVoice(tmp_path, {"M2": 1, "M5": 3}).blended().read_bytes()
    assert np.frombuffer(raw[:48], np.int64).tolist() == [1, 2, 3, 1, 1, 2]
    assert np.frombuffer(raw[48:], np.float32) == pytest.approx([6 * 0.25 + 9 * 0.75] * 8)


def test_a_hundred_and_one_hundred_are_the_same_number():
    assert nar.misheard("came a hundred too low".split(), "came one hundred too low".split()) == []
    assert nar.misheard("a wing".split(), "one wing".split()) == ["a"]


# ------------------------------------------------------------------------------------------------ a narrator from outside
def _performance(text, sr=24000):
    """What comes back from the narrator: a beep for each word, and the list of words with their times, directions included."""
    a, words, t = [np.zeros(int(0.3 * sr), "f4")], [], 0.3
    for token in text.split():
        said = not token.startswith("[")
        d, rest = (0.2, 0.9 if token[-1] in ".?!" else 0.06) if said else (0.0, 0.0)
        words.append({"text": token, "type": "word", "start": t, "end": t + d})
        a += [0.3 * np.sin(2 * np.pi * 200 * np.arange(int(d * sr)) / sr).astype("f4"), np.zeros(int(rest * sr), "f4")]
        t += d + rest
    return np.concatenate(a), sr, words


def test_a_hired_narrator_reads_the_names_as_they_are_written_and_one_paragraph_a_passage():
    from creator_os.photo_doc import performance

    lines = [*nar.passage(nar.Line("a1", "This is Chundra-yaan two."), nar.Line("a2", "It flew.")), nar.Line("b1", "Did you see it?")]
    assert performance.acts(lines, {"a1": "calm", "b1": "curious"}) == ["[calm] This is Chandrayaan two. It flew.\n\n[curious] Did you see it?"]
    many = [nar.Line(f"n{k}", "word " * 100 + "end.") for k in range(9)]
    assert all(performance.letters(x) <= performance.ACT for x in performance.acts(many)) and len(performance.acts(many)) > 1


def test_what_the_narrator_read_is_cut_into_the_lines_of_the_film(tmp_path):
    from creator_os.photo_doc import performance

    lines = [*nar.passage(nar.Line("a1", "This is Chundra-yaan two."), nar.Line("a2", "It flew away.")), nar.Line("b1", "Did you see it?")]
    direction = {"a1": "calm", "b1": "curious"}
    a, sr, words = _performance(performance.acts(lines, direction)[0])
    sf.write(str(tmp_path / "act1.wav"), a, sr)
    (tmp_path / "act1.json").write_text(json.dumps({"words": words}))
    n = nar.Narration(tmp_path / "takes", nar.hired(), lambda a, sr: [])
    takes = performance.take_in(n, "david", lines, tmp_path, direction)
    assert [len(_starts(*nar._mono(t.audio))) for t in takes] == [4, 3, 4], "every word is in its own line, none in two"
    first, second = (nar._mono(t.audio)[0] for t in takes[:2])
    gap = (len(first) / sr - _starts(first, sr)[-1] - 0.2) + _starts(second, sr)[0]
    assert gap == pytest.approx(nar.AFTER_LINE[1], abs=0.06), "a long pause is shortened, because the script adds its own"
    assert takes[2].words[-1][1] == pytest.approx(_starts(*nar._mono(takes[2].audio))[-1], abs=0.03), "words keep their times"
    again = n.takes(lines, "david")
    assert all(t.cached for t in again), "from here on the film finds them like any other takes"


def test_a_long_recording_is_listened_to_in_pieces_that_end_in_a_pause():
    from creator_os.photo_doc import performance

    a, sr, words = _performance(" ".join(["One two three four five six seven."] * 14))
    asked = []

    def listen(piece, rate):
        asked.append(len(piece) / rate)
        return [("word", t) for t in _starts(piece, rate)]

    found = performance.listened(a, sr, listen)
    assert max(asked) <= 14.01 and len(asked) > 2
    assert [t for _, t, _ in found] == pytest.approx([w["start"] for w in words], abs=0.02), "no word is lost or heard twice at a cut"


def test_the_wrong_script_is_refused_and_a_hired_narrator_cannot_make_anything_up(tmp_path):
    from creator_os.photo_doc import performance

    lines = [nar.Line("a1", "This is the right script.")]
    a, sr, words = _performance("Something else entirely was read here.")
    n = nar.Narration(tmp_path, nar.hired(), lambda a, sr: [])
    with pytest.raises(nar.NarrationError, match="not the script"):
        performance.cut(n, "samayra", lines, a, sr, performance.heard(words))
    with pytest.raises(nar.NarrationError, match="has not read this line"):
        n.takes(lines, "samayra")


# ------------------------------------------------------------------------------------------------ several Shorts
def test_a_film_can_have_a_series_of_shorts():
    assert produce.shorts("columbia") == [1, 2, 3] and produce.shorts("vajont") == [1]
    assert [produce.Film("columbia", short=k).suffix for k in range(4)] == ["", "-short", "-short2", "-short3"]
    assert produce.Film("vajont", short=True).suffix == "-short", "what older notes say still works"


def _strings(shot) -> list[str]:
    """Everything a shot writes on the screen, its docstring left out."""
    return re.findall(r'"([^"\n]+)"', re.sub(r'"""(?s:.*?)"""', "", inspect.getsource(shot), count=1))


TELL = {("hudson", 2), ("titanic", 2), ("titanic", 3)}  # these tell what happened, on purpose: the words of the radio, the six warnings on one map, the last answer


@pytest.mark.parametrize("name", [p.name for p in sorted(FILMS.iterdir()) if len(produce.shorts(p.name)) > 1])
def test_each_short_is_a_puzzle_and_leads_on(name):
    """A question or a task at the start and the way to the film at the end. In a series of parts, a reason to come back as well."""
    series = produce.shorts(name)
    for k in series:
        film = produce.Film(name, short=k)
        script, shots = film.module("script"), film.module("shots").SHOTS
        first, last = _strings(shots[0][2]) + _strings(shots[1][2]), inspect.getsource(shots[-1][2])  # some open with what happened, and ask a few seconds later
        said, asks = " ".join(x.text for x in film.lines[-3:]), " ".join(x.text for x in film.lines[:3])
        if not hasattr(script, "NEXT"):  # a test of the viewer is complete in itself, and what comes next is the film
            assert any(s.endswith(("?", "…")) or s.lower().startswith(("remember ", "find ")) for s in first) or "?" in asks or (name, k) in TELL, f"Short {k} neither asks nor sets a task at its start"
            assert "full video" in said and re.search(r"tap the link|\b(link|film)\(f, T", last), f"Short {k} doesn't say where the film is"
            continue
        assert any(s.endswith("?") for s in first), f"Short {k} has no question on its first picture"
        assert "film" in said, f"Short {k} doesn't say that there is a film"
        part, why, what = script.NEXT
        assert "finish(T, " in last and part == f"Part {k} of {len(series)}" and what
        assert why.startswith(f"Subscribe for part {k + 1}:" if k < series[-1] else "Subscribe.")


# ------------------------------------------------------------------------------------------------ printed words
def page(words=(("Did", "you"), ("look", "at", "it"))) -> np.ndarray:
    f = np.full((60 * len(words) + 20, 520, 3), 255, np.uint8)
    for r, row in enumerate(words):
        x = 20
        for w in row:
            cv2.putText(f, w, (x, 45 + 60 * r), cv2.FONT_HERSHEY_DUPLEX, 1.1, (20, 20, 20), 2, cv2.LINE_AA)
            x += cv2.getTextSize(w, cv2.FONT_HERSHEY_DUPLEX, 1.1, 2)[0][0] + 24
    return f


def test_the_words_of_a_page_are_found_one_by_one():
    assert [len(row) for row in parts.printed_words(page())] == [2, 3]


def test_a_passage_shows_the_pages_own_pixels_in_the_pages_order(tmp_path):
    cv2.imwrite(str(tmp_path / "p.png"), page())
    p = parts.Passage(tmp_path / "p.png", [[(0, 0, 1), (1, 0, 0)], [(1, 1, 2)]], size=30)
    assert len(p.at) == 2 and p.at[1][1] == p.at[0][3], "two lines, one under the other"
    ink = lambda f: int((f.min(2) < 120).sum())
    whole, cut = ink(page()), ink(p.f) * (float(np.median([r[0][3] - r[0][1] for r in parts.printed_words(page())])) / 30) ** 2
    assert cut == pytest.approx(whole, rel=0.35), "all five words are there, and nothing else"


def test_a_clipping_that_does_not_fit_is_refused_and_not_cut_off(tmp_path):
    cv2.imwrite(str(tmp_path / "p.png"), page())
    p, f = parts.Clipping(tmp_path / "p.png", 400), np.full((400, 600, 3), 90, np.uint8)
    assert p.lay(f.copy(), 60, 60).max() > 200
    with pytest.raises(ValueError, match="does not fit"):
        p.lay(f, 350, 60)


# ------------------------------------------------------------------------------------------------ cut-outs, screens and flights
@pytest.fixture
def small(monkeypatch):
    monkeypatch.setattr(kit, "W", 320), monkeypatch.setattr(kit, "H", 180)


@pytest.fixture
def square(tmp_path, small):
    """A red square with a green corner at its top left, on nothing."""
    f = np.zeros((100, 100, 4), np.uint8)
    f[20:80, 20:80] = (0, 0, 255, 255)
    f[20:35, 20:35] = (0, 255, 0, 255)
    cv2.imwrite(str(tmp_path / "s.png"), f)
    return scenes.Cut(tmp_path / "s.png")


def test_a_cut_out_stands_in_front_of_what_is_behind_it(square):
    back = np.full((180, 320, 3), 50, np.uint8)
    f = square.over(back, 50, 50, 320)  # one pixel of it is one on the screen, and its middle is in the middle
    assert f[90, 170].tolist() == [0, 0, 255] and f[65, 135].tolist() == [0, 255, 0] and f[90, 30].tolist() == [50, 50, 50]


def test_put_says_where_every_point_of_the_picture_went(square):
    back = np.full((180, 320, 3), 50, np.uint8)
    for turn in (0, 35, -80):
        f, to = scenes.put(square, back, 160, 90, 100, turn)
        x, y = to(27, 27)
        assert f[round(y), round(x)].tolist() == [0, 255, 0], "the green corner, wherever it turned to: fire has to start at the engine"
        assert to(50, 50) == pytest.approx((160, 90)) and f[5, 5].tolist() == [50, 50, 50]


def test_a_picture_without_transparency_is_no_cut_out(tmp_path):
    cv2.imwrite(str(tmp_path / "j.png"), np.zeros((9, 9, 3), np.uint8))
    with pytest.raises(FileNotFoundError, match="transparency"):
        scenes.Cut(tmp_path / "j.png")


def test_a_screen_shows_what_is_put_on_it_exactly_inside_its_frame(tmp_path, small):
    cv2.imwrite(str(tmp_path / "r.png"), np.full((180, 320, 3), 30, np.uint8))
    m = scenes.Monitor(scenes.Still(tmp_path / "r.png"), [(100, 50), (220, 60), (215, 130), (105, 125)], (120, 80))
    f = m.at(np.full((80, 120, 3), 200, np.uint8), 160, 90, 320, glow=0.0)
    assert f[90, 160].min() > 150 and f[20, 160].max() < 60 and f[90, 60].max() < 60


def flight(file: Path, n: int, size=(320, 180)) -> scenes.Flight:
    """Picture k of it is as bright as k says. Encoded like the real ones, because it is jumping about in such a file that can go wrong."""
    raw = b"".join(np.full((size[1], size[0], 3), 20 + 2 * k, np.uint8).tobytes() for k in range(n))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", "30", "-i", "-",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", str(file)], input=raw, check=True)
    return scenes.Flight(file)


def test_a_flight_gives_the_same_picture_in_whatever_order_it_is_asked(tmp_path, small):
    x = flight(tmp_path / "f.mp4", 80)
    for k in (0, 1, 2, 60, 3, 79, 79, 40):
        assert x.at(k).mean() == pytest.approx(20 + 2 * k, abs=3), k
    assert x.at(500).mean() == pytest.approx(20 + 2 * 79, abs=3), "after the end it stays on the last one"


def test_a_flight_for_a_phone_is_not_stretched_over_a_film(tmp_path, small):
    with pytest.raises(ValueError, match="not flown for"):
        flight(tmp_path / "t.mp4", 5, (180, 320)).at(0)


def test_fire_only_adds_light_and_starts_at_the_engine(small):
    f = np.full((180, 320, 3), 40, np.uint8)
    scenes.jet(f, (100, 90), (200, 90), 120, 30, 1.0, 0.0)
    assert f.min() >= 40 and f[90, 110].max() > 150 and f[90, 90].max() == 40, "bright behind the nozzle, nothing on the other side"
    scenes.jet(f, (100, 90), (100, 90), 120, 30, 1.0, 0.0)  # no direction: no fire, and no crash
    scenes.jet(f, (-500, 90), (-600, 90), 50, 10, 1.0, 0.0)  # an engine outside the picture


def test_the_magnifying_glass_keeps_its_middle(small):
    far, near = np.full((180, 320, 3), 40, np.uint8), np.full((180, 320, 3), 40, np.uint8)
    cv2.circle(near, (160, 90), 6, (0, 0, 255), -1)
    f = parts.loupe(far.copy(), near, 220, 70, 40)
    assert f[70, 220].tolist() == [0, 0, 255] and f[150, 40].tolist() == [40, 40, 40]
    assert np.array_equal(parts.loupe(far.copy(), near, 220, 70, 40, 0.0), far)


# ------------------------------------------------------------------------------------------------ what goes with a film
def test_credits_name_every_page_once():
    page_ = lambda n, **k: {"page": f"https://a.gov/r.pdf#page={n}", "author": "Board", "licence": "public domain", "shows": f"page {n}", **k}
    lines = produce._credits([page_(3), page_(12), page_(12), page_(7, passage=False), {"page": "https://b.org", "author": "B", "licence": "CC0", "shows": "one"},
                              {"page": "https://b.org", "author": "B", "licence": "CC0", "shows": "two"}])
    assert lines == ["- page 7: Board, public domain, https://a.gov/r.pdf#page=7", "- one; two: B, CC0, https://b.org",
                     "- What is printed on pages 3 and 12, enlarged: Board, public domain, https://a.gov/r.pdf"]


def test_an_archive_with_many_pictures_is_named_once():
    photo = lambda n, who="Archive": {"page": f"https://a.org/{n}", "author": who, "licence": "public domain", "shows": f"picture {n}"}
    lines = produce._credits([photo(1), photo(2), photo(3), photo(4), photo(5), photo(9, "Someone")])
    assert lines == ["- picture 9: Someone, public domain, https://a.org/9", "Archive, public domain:", *(f"- picture {n}: https://a.org/{n}" for n in range(1, 6))]


CARDS = [(p.parent.name, part) for p in sorted(FILMS.glob("*/youtube.json")) for part in json.loads(p.read_text(encoding="utf-8"))]


def test_every_new_film_has_its_words_for_youtube():
    assert {f for f, _ in CARDS} >= {"challenger", "teton", "columbia", "chandrayaan", "mars"}
    for name in {f for f, _ in CARDS}:
        assert [p for f, p in CARDS if f == name] == ["film", *("short" if n == 1 else f"short{n}" for n in produce.shorts(name))]


@pytest.mark.parametrize("name, part", CARDS, ids=[f"{f}-{p}" for f, p in CARDS])
def test_the_words_fit_into_studio(name, part):
    """Studio cuts or refuses what is too long, and a viewer sees only the first three hashtags."""
    film = produce.Film(name, short=0 if part == "film" else int(part[5:] or 1))
    entry = publish.card(film)
    assert 10 < len(entry["title"]) <= publish.TITLE and 10 < len(entry["hi"]["title"]) <= publish.TITLE
    assert publish.tag_room(entry["tags"]) <= publish.TAGS and len(set(entry["tags"])) == len(entry["tags"]) and not any("," in t for t in entry["tags"])
    assert len(entry["hashtags"]) == 3 and all(re.fullmatch(r"\w+", h) for h in entry["hashtags"])
    assert re.search(r"comment|[Ww]rite|[Tt]ell|\?", entry["ask"]) and re.search(r"कमेंट|लिखिए|बताइए|\?", entry["hi"]["ask"]), "the question asks for an answer"
    assert re.search(r"[\u0900-\u097f]", entry["hi"]["title"]) and re.search(r"[\u0900-\u097f]", entry["hi"]["description"])
    assert bool(entry.get("playlists")) == (part == "film"), "a Short in a playlist interrupts the films"
    if part == "film":
        times = [f"{k}:00" for k in range(len(film.module("script").CHAPTERS))]
        text = "\n".join(["Summary", "", *(f"{t} English" for t in times), "", "Sources", "- a page"])
        hindi = publish.hindi(film, entry, text)["description"]
        assert re.findall(r"^\d+:00", hindi, re.M) == times and "English" not in hindi and hindi.endswith("Sources\n- a page")
        assert publish.CASES in hindi and publish.SUBSCRIBE in hindi
    else:
        assert "https" not in " ".join(publish.invitation(film, entry)), "a link under a Short cannot be tapped"


THUMBNAILS = sorted(p.parent.name for p in FILMS.glob("*/thumbnail.py"))


@pytest.mark.parametrize("name", THUMBNAILS)
def test_a_thumbnail_can_be_read_in_every_language_the_film_has(name, tmp_path):
    """A viewer who gets the Hindi title gets the Hindi picture, and no letter leaves it or lies under the film's length."""
    m = importlib.import_module(f"creator_os.photo_doc.films.{name}.thumbnail")
    texts = FILMS / name / "youtube.json"
    assert set(m.WORDS) == ({"en", "hi"} if texts.exists() and "hi" in json.loads(texts.read_text(encoding="utf-8"))["film"] else {"en"})
    if "hi" in m.WORDS and not thumbnail.features.check("raqm"):
        pytest.skip("the Hindi letters need FriBiDi, which is not installed here")
    for language, lines in m.WORDS.items():
        for words, at, size in lines:
            left, top, right, bottom = thumbnail.font(language, size).getbbox(words)
            assert at[0] + left >= 0 and at[1] + top >= 0 and at[0] + right <= thumbnail.W - 10 and at[1] + bottom <= thumbnail.H - 40, words
            assert bottom - top >= 90, f"{words}: too small for a phone"
    for path in thumbnail.make(name, tmp_path):
        assert cv2.imread(str(path)).shape == (720, 1280, 3) and path.stat().st_size < 2_000_000


def test_a_new_class_does_not_redraw_what_never_used_it():
    source = "SIZE = 3\nclass Room:\n    wide = SIZE\ndef lake(T): return SIZE\ndef town(T): return Room().wide\n"
    lake, town = produce.code_of("lake", source), produce.code_of("town", source)
    more = source + "class Flight:\n    n = SIZE\n"
    assert produce.code_of("lake", more) == lake and produce.code_of("town", more) == town
    assert produce.code_of("town", source.replace("wide = SIZE", "wide = 2 * SIZE")) != town, "but its own class does"


def test_the_check_finds_what_is_broken(tmp_path):
    """Six seconds: a moving picture, then one that stands still, then black. One of the two lines has lost a word, and the background is loud."""
    from types import SimpleNamespace

    import soundfile as sf

    from creator_os.photo_doc import check

    sr, n = 24000, 6 * 24000
    t = np.arange(n) / sr
    talk = np.where((t > 0.5) & (t < 1.5) | (t > 3.0) & (t < 4.0), 0.3 * np.sin(2 * np.pi * 220 * t), 0)
    sf.write(tmp_path / "s.wav", talk + 0.1 * np.sin(2 * np.pi * 90 * t), sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=2", "-f", "lavfi", "-i", "color=c=gray:s=320x180:r=30:d=2.5",
                    "-f", "lavfi", "-i", "color=c=black:s=320x180:r=30:d=1.5", "-i", str(tmp_path / "s.wav"), "-filter_complex", "[0][1][2]concat=n=3:v=1:a=0[v]",
                    "-map", "[v]", "-map", "3:a", "-pix_fmt", "yuv420p", str(tmp_path / "f.mp4")], check=True)
    lines = [{"id": "a1", "start": 0.5, "end": 1.5}, {"id": "a2", "start": 3.0, "end": 4.0}]
    (tmp_path / "timeline.json").write_text(json.dumps({"lines": lines}), encoding="utf-8")
    film = SimpleNamespace(lines=[nar.Line("a1", "The dam is gone."), nar.Line("a2", "This is Chaavla.", names=(("chaavla", "chavla"),))])
    answers = iter([["the", "dam", "is"], ["this", "is", "chavla"]])
    r = check.report(film, tmp_path / "f.mp4", lambda a, sr: [(w, 0.0) for w in next(answers)])
    assert r["seconds"] == pytest.approx(6, abs=0.1) and r["stands_still"][0][0] == pytest.approx(2, abs=0.2) and r["black"][0] == pytest.approx([4.5, 6], abs=0.2)
    assert list(r["words_to_listen_to"]) == ["a1"] and r["words_to_listen_to"]["a1"]["missing"] == ["gone"], "and a name counts as it sounds, not as it is spelled"
    assert r["background_below_voice"] < 12 and not r["background_is_quiet"]


# ------------------------------------------------------------------------------------------------ what the two films claim
def text(name: str, short: int = 0) -> str:
    return " ".join(x.caption or x.text for x in produce.Film(name, short=short).lines)


def test_columbia_counts_its_days_and_leaves_the_seven_their_silence():
    """The board's calendar, and the rule that nobody talks over the names."""
    film = produce.Film("columbia")
    m, said = film.module("shots"), text("columbia")
    launch = 16
    assert 22 - launch + 1 == 7 and "On the 7th day" in said and "The email was written on day 7" in said and "on day 2" in said
    assert (31 - 22) + 1 == 10 and "10 days later" in said and (9 * 60 + 16) - (9 * 60) == 16 and "16 minutes from home" in said
    assert len(m.SEVEN) == 7 and m.SEVEN.count("Kalpana Chawla") == 1
    quiet = next(x.pause for x in film.lines if x.id == "p5")
    assert quiet >= 1.0 + 0.95 * 7 + 1.5, "all seven can be read before anybody speaks again"
    summary = film.module("script").SUMMARY
    assert "only if the damage had been proved before the seventh day" in summary, "the film must not claim that the email would have saved them"


def test_columbia_reads_the_emails_as_the_report_prints_them():
    said = text("columbia")
    for words in ("In my humble technical opinion, this is the wrong (and bordering on irresponsible) answer", "If it's not safe, say so", "Yes, it's that serious",
                  "not even worth mentioning", "absolutely no concern for entry"):
        assert words in said


def test_chandrayaan_uses_the_numbers_that_parliament_was_given():
    film = produce.Film("chandrayaan")
    said, m = text("chandrayaan"), film.module("shots")
    assert round(1683 * 3.6, -3) == 6000 and "6,000 kilometres an hour" in said, "1,683 m/s at 30 km"
    assert round(146 * 3.6, -1) == 530 and "down to 530" in said, "146 m/s at 7.4 km"
    assert (4000 * 2500) / (500 * 500) == 40 and "40 times as big" in said and "4 kilometres by 2½" in said
    assert "The reduction in velocity was more than the designed value" in said
    assert "Somanath" in m.CHAIR and "10 July 2023" in m.CHAIR
    for shot in ("engines", "errors", "turn", "target", "rush"):
        assert "CHAIR" in inspect.getsource(getattr(m, shot)), f"{shot}: whose explanation this is has to stand on the screen"


def test_mars_leaves_out_the_unit_until_the_end():
    """The film makes the mistake it is about. If a unit slips into the first seconds, the end makes no sense."""
    film = produce.Film("mars")
    lines, m = {x.id: x.caption or x.text for x in film.lines}, film.module("shots")
    assert "170 too low" in lines["o2"] and "same mistake" in lines["o3"] and "170 what?" in lines["e2"] and "kilometres" in lines["e3"]
    opening = [lines[k] for k in ("o1", "o2", "o3", "o4", "q1", "q2", "q3", "q4")] + [s for f in (m.hook, m.low, m.rebuilt_low, m.caught, m.mistake, m.cards) for s in _strings(f)]
    assert not [s for s in opening if re.search(r"kilomet|\bkm\b|miles", s)]


def test_mars_uses_the_numbers_of_the_report():
    said, m = text("mars"), produce.Film("mars").module("shots")
    assert round(226 - 57, -1) == 170 and "226 kilometres" in said and "It was 57." in said and "Below 80" in said
    assert "signal stops here: 09:05:41" in " ".join(_strings(m.behind)), "09:04:52, and 49 seconds later"
    assert abs(4.45 - 4.4482) < 0.01 and "44.5" in " ".join(_strings(m.pushes)) and "almost 4½ newtons" in said
    assert "“noted but only informally reported”" in said and "The problem here was not the error." in said
    assert "Nobody knows." in said and "would have saved" not in said, "the board leaves the end open, and never says that the last correction would have helped"


def test_nobody_is_blamed_by_name():
    """The reports blame the way decisions were made. Only people who are credited with something are named on the screen or in the voice."""
    allowed = {"columbia": {"Rodney Rocha", "Kalpana Chawla", "Rick Stiles"}, "chandrayaan": {"Shanmuga Subramanian", "Kalpana Chawla"}, "mars": {"Edward Weiler"}}
    things = {"United States", "Soviet Union", "Arizona State", "Lunar Reconnaissance", "Mars Climate", "Kennedy Space"}
    for name, people in allowed.items():
        for k in (0, *produce.shorts(name)):
            film = produce.Film(name, short=k)
            shown = {s for _, _, f in film.module("shots").SHOTS for s in _strings(f)} | {x.caption or x.text for x in film.lines}
            found = {w for s in shown for w in re.findall(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", re.sub(r"(Columbia )?Accident (Investigation )?Board|Press Information Bureau|(The|This|And|But|In|On|If|So) ", "", s))}
            assert found <= people | things, f"{film.name}{film.suffix}: {found - people - things}"


def test_the_modules_of_a_series_can_be_loaded():
    for name in ("columbia", "chandrayaan"):
        for k in produce.shorts(name):
            assert importlib.import_module(f"creator_os.photo_doc.films.{name}.short{'' if k == 1 else k}_script").LINES


def test_oroville_takes_a_card_away_and_never_says_so():
    """The viewer gets four cards and votes on three. It is only fair if the gap can be seen, and it only works if nothing points at it before the end."""
    film = produce.Film("oroville")
    m, board = film.module("shots"), importlib.import_module("creator_os.photo_doc.films.oroville.board")
    assert m.ASKED == (1, 3, 4) and board.SLOTS[1][0] < board.SLOTS[2][0] < board.SLOTS[3][0] < board.SLOTS[4][0], "the place of the second card stays empty"
    onto = "".join(inspect.getsource(f) for f in (m.stopped, m.kind, m.plant, m.forecast))
    assert [int(n) for n in re.findall(r"onto\(f, T, .+?, (\d), i\)", onto)] == [1, 2, 3, 4], "all four are seen on the table before one goes"
    silent = (m.evening, m.vote, m.same, m.folks, m.over, m.three, m.dig, m.clock, m.feared, m.start, m.opened, m.held, m.home)
    for f in (m.evening, m.vote, m.same, m.again):
        code = inspect.getsource(f)
        assert "for n in ASKED" in code and "lay(f, cam, 2" not in code, f"{f.__name__} shows the table with its gap"
    ids = [x.id for x in film.lines]
    said = [x.text for x in film.lines[ids.index("f1") : ids.index("m2")]] + [s for f in silent for s in _strings(f)]
    assert not [s for s in said if re.search(r"number two|number 2|missing|gone|took it away|geologist", s, re.I)]
    sheet = json.loads((Path(produce.__file__).parent / "films/oroville/youtube.json").read_text(encoding="utf-8"))
    script = film.module("script")
    outside = json.dumps(sheet, ensure_ascii=False) + script.SUMMARY + " ".join(script.CHAPTERS.values())
    for k in produce.shorts("oroville"):
        short = produce.Film("oroville", short=k)
        outside += short.module("script").SUMMARY + " ".join(x.text for x in short.lines) + " ".join(s for _, _, f in short.module("shots").SHOTS for s in _strings(f))
    assert not re.search(r"missing|noticed?\b|number two|number 2|three cards|3 cards|ग़ायब|गायब", outside, re.I), "the title, the texts and the Shorts keep the secret"


def test_oroville_uses_the_numbers_of_the_report():
    said, m = text("oroville"), produce.Film("oroville").module("shots")
    shown = " ".join(s for _, _, f in m.SHOTS for s in _strings(f))
    assert round((901 - 899.5) * 30.48) == 46 and "46 cm below the top" in said and round((901 - 900.7) * 30.48) == 9 and "9 cm below" in said
    assert (250 - 248.7) * 30.48 < 60 and "less than 60" in said, "the river's highest point on the report's chart, page 58"
    assert 15 * 60 + 44 - (15 * 60 + 25) == 19 and "19 minutes later" in said and "2 to 4 hours" in said
    assert 1.8 < 100_000 / 55_000 < 2 and "Almost twice as much water" in said and "3 percent" in said, "12,500 of 350,000: 'about 3 percent'"
    assert "This is NOT A Drill." in shown and "Folks in the room do not disagree." in said
    assert "would probably never have come over that wall" in said and "“in hindsight”" in shown, "the report's own doubt stays on the screen"
    assert "It did not happen." in " ".join(_strings(m.feared)), "the hole under the wall is what they were afraid of"
    assert not re.search(r"\b(died|killed|injured|fault)\b", said), "nothing was found about victims, and nobody is blamed"
