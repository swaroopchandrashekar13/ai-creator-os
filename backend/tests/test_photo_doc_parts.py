"""The tools that the Columbia film brought: names that must sound right, printed words, cut-outs, screens, and several Shorts a film."""
import importlib
import inspect
import re
from pathlib import Path

import numpy as np
import pytest

for package in ("cv2", "cairocffi", "scipy", "soundfile"):
    pytest.importorskip(package, reason="pip install -e '.[photo-doc]'")

import cv2  # noqa: E402

from creator_os.photo_doc import kit, parts, produce, scenes  # noqa: E402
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
    assert nar.alike("chavla", "chavla")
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


def test_changing_how_a_name_should_sound_makes_that_take_again(tmp_path):
    n = nar.Narration(tmp_path, [Mumbler()], lambda a, sr: [])
    plain, named = nar.Line("a", "This is Chaavla."), nar.Line("a", "This is Chaavla.", names=(("chaavla", "chavla"),))
    assert n.path(plain, "mumbler") != n.path(named, "mumbler")


# ------------------------------------------------------------------------------------------------ several Shorts
def test_a_film_can_have_a_series_of_shorts():
    assert produce.shorts("columbia") == [1, 2, 3] and produce.shorts("vajont") == [1]
    assert [produce.Film("columbia", short=k).suffix for k in range(4)] == ["", "-short", "-short2", "-short3"]
    assert produce.Film("vajont", short=True).suffix == "-short", "what older notes say still works"


def _strings(shot) -> list[str]:
    """Everything a shot writes on the screen, its docstring left out."""
    return re.findall(r'"([^"\n]+)"', re.sub(r'"""(?s:.*?)"""', "", inspect.getsource(shot), count=1))


@pytest.mark.parametrize("name", [p.name for p in sorted(FILMS.iterdir()) if len(produce.shorts(p.name)) > 1])
def test_each_short_is_a_puzzle_and_leads_on(name):
    """A question at the start, the way to the film at the end, and a reason to come back for the next part."""
    series = produce.shorts(name)
    for k in series:
        film = produce.Film(name, short=k)
        first = _strings(film.module("shots").SHOTS[0][2])
        assert any(s.endswith("?") for s in first), f"Short {k} has no question on its first picture"
        assert "film" in " ".join(x.text for x in film.lines[-3:]), f"Short {k} doesn't say that there is a film"
        part, why, what = film.module("script").NEXT
        assert "finish(T, " in inspect.getsource(film.module("shots").SHOTS[-1][2]) and part == f"Part {k} of {len(series)}" and what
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


# ------------------------------------------------------------------------------------------------ cut-outs and screens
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


def test_a_picture_without_transparency_is_no_cut_out(tmp_path):
    cv2.imwrite(str(tmp_path / "j.png"), np.zeros((9, 9, 3), np.uint8))
    with pytest.raises(FileNotFoundError, match="transparency"):
        scenes.Cut(tmp_path / "j.png")


def test_a_screen_shows_what_is_put_on_it_exactly_inside_its_frame(tmp_path, small):
    cv2.imwrite(str(tmp_path / "r.png"), np.full((180, 320, 3), 30, np.uint8))
    m = scenes.Monitor(scenes.Still(tmp_path / "r.png"), [(100, 50), (220, 60), (215, 130), (105, 125)], (120, 80))
    f = m.at(np.full((80, 120, 3), 200, np.uint8), 160, 90, 320, glow=0.0)
    assert f[90, 160].min() > 150 and f[20, 160].max() < 60 and f[90, 60].max() < 60


# ------------------------------------------------------------------------------------------------ what goes with a film
def test_credits_name_every_page_once():
    page_ = lambda n, **k: {"page": f"https://a.gov/r.pdf#page={n}", "author": "Board", "licence": "public domain", "shows": f"page {n}", **k}
    lines = produce._credits([page_(3), page_(12), page_(12), page_(7, passage=False), {"page": "https://b.org", "author": "B", "licence": "CC0", "shows": "one"},
                              {"page": "https://b.org", "author": "B", "licence": "CC0", "shows": "two"}])
    assert lines == ["- page 7: Board, public domain, https://a.gov/r.pdf#page=7", "- one; two: B, CC0, https://b.org",
                     "- What is printed on pages 3 and 12, enlarged: Board, public domain, https://a.gov/r.pdf"]


def test_a_new_class_does_not_redraw_what_never_used_it():
    source = "SIZE = 3\nclass Room:\n    wide = SIZE\ndef lake(T): return SIZE\ndef town(T): return Room().wide\n"
    lake, town = produce.code_of("lake", source), produce.code_of("town", source)
    more = source + "class Flight:\n    n = SIZE\n"
    assert produce.code_of("lake", more) == lake and produce.code_of("town", more) == town
    assert produce.code_of("town", source.replace("wide = SIZE", "wide = 2 * SIZE")) != town, "but its own class does"


# ------------------------------------------------------------------------------------------------ what the film claims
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


def test_nobody_is_blamed_by_name():
    """The reports blame the way decisions were made. Only people who are credited with something are named on the screen or in the voice."""
    allowed = {"columbia": {"Rodney Rocha", "Kalpana Chawla", "Rick Stiles"}}
    for name, people in allowed.items():
        for k in (0, *produce.shorts(name)):
            film = produce.Film(name, short=k)
            shown = {s for _, _, f in film.module("shots").SHOTS for s in _strings(f)} | {x.caption or x.text for x in film.lines}
            found = {w for s in shown for w in re.findall(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", re.sub(r"(Columbia )?Accident (Investigation )?Board|Press Information Bureau|(The|This|And|But|In|On|If|So) ", "", s))}
            assert found <= people, f"{film.name}{film.suffix}: {found - people}"


def test_the_modules_of_a_series_can_be_loaded():
    for name in ("columbia",):
        for k in produce.shorts(name):
            assert importlib.import_module(f"creator_os.photo_doc.films.{name}.short{'' if k == 1 else k}_script").LINES
