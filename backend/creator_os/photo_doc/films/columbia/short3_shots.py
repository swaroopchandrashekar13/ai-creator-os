"""The third Short: what the crew was told, and what a piece of foam does to a wing."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ... import vertical as _vertical
from ...vertical import *  # noqa: F403
from . import short_shots as _one
from . import shots as _film
from .short3_script import NEXT
from .short_shots import tall_orbit
from .shots import *  # noqa: F403

BASED_ON = (_one, _film, _parts, _scenes, _vertical)
CAPTIONED = True
TAIL = 0.15
w = word
TWO = Cut(SCENES / "rescue_tall.webp")
WORDS = {
    "mention": Passage(PHOTOS / "mention.jpg", [[(1, 11, 14)], [(1, 15, 17)]], 84),
    "concern": Passage(PHOTOS / "concern.jpg", [[(5, 11, 14)], [(5, 15, 15), (6, 0, 0)], [(6, 1, 2)]], 80),
}


def v_mail(T, a, b, i):
    f = tall_orbit(T, i, path(T, [(a, 648, 1000, 1290), (b, 648, 980, 1200)]), 14 * T)
    ink.clear(i)
    ink.text("What did NASA", 540, 230, 104, WHT, 1, "type", "m")
    ink.text("tell the crew?", 540, 350, 104, YEL, 1, "type", "m")
    captions(T)
    note(T, 0.2, "Reconstruction, with NASA’s 3D model")
    return ink.onto(f)


def v_told(T, a, b, i):
    """Her words are the report's words: they lie there as they were printed."""
    f = tall_orbit(T, i, path(T, [(a, 648, 980, 1200), (b, 648, 980, 1100)]), 14 * T, 0.40)
    m, c, q = w("s2", "even") - 0.45, w("s3", "absolutely") - 0.35, starts("s3")
    x, y = [(kit.W - WORDS[n].w) / 2 for n in ("mention", "concern")]
    al = 1 - ease(q - 0.5, q - 0.2, T)
    WORDS["mention"].lay(f, x, 640, ease(m - 0.6, m - 0.2, T) * al)
    WORDS["concern"].lay(f, y, 600, ease(q - 0.2, q + 0.2, T))
    ink.clear(i)
    typed("23 January 2003", 540, 230, 92, T, a + 0.1, WHT, "m")
    typed("the email to the crew", 540, 330, 68, T, a + 0.3, YEL, "m")
    WORDS["mention"].read(x, 640, clamp((T - m) / 1.3), al=al)
    WORDS["concern"].read(y, 600, clamp((T - c) / (ends("s3") - c)))
    captions(T)
    note(T, a, "From the real page, enlarged: Accident Board report, page 159")
    note(T, a, "Behind it: a reconstruction", 1550)
    return ink.onto(f)


def v_nobody(T, a, b, i):
    cam = path(T, [(a, 700, 990, 1100), (b, 860, 1010, 800)])
    f = tall_orbit(T, i, cam, 14 * T, 0.96)
    q, p = w("s4", "answer") - 0.2, w("s4", "picture") - 0.3
    ink.clear(i)
    viewfinder(M(cam, [PLACES["wing_tall"]])[0], (250, 190), ease(a + 0.3, a + 0.8, T), ease(q, q + 0.5, T))
    typed("a picture of the wing?", 540, 230, 80, T, p, WHT, "m")
    typed("No.", 540, 350, 124, T, q + 0.2, RED, "m")
    captions(T)
    note(T, a - 1, "Reconstruction, with NASA’s 3D model")
    return ink.onto(f)


def v_test(T, a, b, i):
    """First the piece of foam, then what it did. No words on the hole until it has been seen."""
    n = ends("s5") + 0.05
    if T < n:
        f = band(board(T, i, 0.34), rebuilt("size", path(T, [(a, 1500, 560, 1080), (n, 1480, 580, 980)]), i))
        ink.clear(i)
        note(T, a, "Reconstruction: the piece of foam, at its size")
    else:
        f = band(board(T, i, 0.34), pic("panel", path(T, [(n, 660, 420, 620), (b, 655, 418, 520)]), i))
        ink.clear(i)
        plate("41 × 43 cm", 540, 1240, 84, T, n + 1.0, YEL, "m")
        note(T, n - 0.4, "Real photograph, Rick Stiles for the Accident Investigation Board")
    typed("July 2003", 540, 230, 92, T, a + 0.1, WHT, "m")
    typed("foam against a real wing", 540, 330, 68, T, a + 0.3, YEL, "m")
    captions(T)
    return ink.onto(f)


def v_end(T, a, b, i):
    f = EARTH.at(760 + 12 * T, 690, 700)
    f = develop_colour(TWO.over(f, *path(T, [(a, 648, 1000, 1290), (b, 648, 1000, 1160)])), i, _colour.DAY, 0.92)
    ink.clear(i)
    captions(T)
    typed("Was there time?", 540, 300, 104, T, w("s6", "could") - 0.2, WHT, "m")
    finish(T, w("s6", "that") - 0.2, *NEXT)
    note(T, a - 1, "Reconstruction, after the drawing in the report, page 174")
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_mail),
    ("s2", 0.3, v_told),
    ("s4", 0.35, v_nobody),
    ("s5", 0.35, v_test),
    ("s6", 0.35, v_end),
]
