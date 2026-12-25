"""The second Short: a real email, and the button under it."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ... import vertical as _vertical
from ...vertical import *  # noqa: F403
from . import short_shots as _one
from . import shots as _film
from .short2_script import NEXT
from .short_shots import strip_of_film, tall_orbit
from .shots import *  # noqa: F403

BASED_ON = (_one, _film, _parts, _scenes, _vertical)
CAPTIONED = True
TAIL = 0.15
w = word
STAND = Monitor(Still(SCENES / "desk_tall.jpg"), PLACES["desk_tall"], (1280, 1024))


def tall_desk(T, i, cam, shown, dark=1.0):
    return develop_colour(STAND.at(shown, *cam), i, _colour.DAY, dark)


def v_email(T, a, b, i):
    n = w("s1", "never") - 0.3
    f = tall_desk(T, i, path(T, [(a, 560, 975, 1088), (b, 560, 908, 900)]), on_screen("mail_far", (300 - 124 * ease(n, n + 0.8, T), 250 - 146 * ease(n, n + 0.8, T))))
    ink.clear(i)
    ink.text("Would you have", 540, 230, 104, WHT, 1, "type", "m")
    ink.text("sent it?", 540, 350, 124, YEL, 1, "type", "m")
    captions(T)
    note(T, 0.2, "Reconstruction. An office at NASA, 2003")
    return ink.onto(f)


def v_wing(T, a, b, i):
    q, p = w("s2", "answer") - 0.2, w("s2", "photograph") - 0.3
    if T < p - 0.2:
        n = rolling(T, a + 0.1, 0.16)
        f = strip_of_film(T, i, n, path(T, [(a, 262, 236, 440), (p, 240, 226, 300)]))
        ink.clear(i)
        typed("foam hits the wing", 540, 230, 84, T, a, WHT, "m")
        typed("7 people on board", 540, 330, 68, T, w("s2", "seven") - 0.2, YEL, "m")
        note(T, a - 1, "Real film frames, NASA. Slowed down")
    else:
        cam = path(T, [(p - 0.2, 700, 990, 1100), (b, 860, 1010, 800)])
        f = tall_orbit(T, i, cam, 14 * T, 0.96)
        ink.clear(i)
        viewfinder(M(cam, [PLACES["wing_tall"]])[0], (250, 190), ease(p, p + 0.4, T), ease(q, q + 0.5, T))
        typed("one photograph?", 540, 230, 104, T, p, WHT, "m")
        typed("No.", 540, 350, 124, T, q + 0.2, RED, "m")
        note(T, p - 1, "Reconstruction, with NASA’s 3D model")
    captions(T)
    return ink.onto(f)


def v_words(T, a, b, i):
    """The screen, close, and his words above it while she reads them."""
    f = tall_desk(T, i, path(T, [(a, 560, 908, 900), (b, 560, 905, 820)]), on_screen("mail"), 0.80)
    ink.clear(i)
    t, u = starts("s4"), starts("s5")
    al = 1 - ease(u - 0.3, u, T)
    typed("his real words:", 540, 290, 68, T, a + 0.1, WHT, "m", 1 - ease(w("s4", "this") - 0.5, w("s4", "this") - 0.2, T))
    for k, (s, m) in enumerate((("“…this is the wrong", w("s4", "wrong") - 0.7), ("(and bordering on", w("s4", "bordering") - 0.3), ("irresponsible) answer”", w("s4", "irresponsible") - 0.2))):
        typed(s, 540, 200 + 92 * k, 74, T, m, YEL, "m", al)
    typed("“If it’s not safe,", 540, 200, 78, T, u, YEL, "m")
    typed("say so”?", 540, 296, 78, T, w("s5", "say") - 0.2, YEL, "m")
    typed("“Yes, it’s that serious.”", 540, 392, 74, T, w("s5", "yes") - 0.1, WHT, "m")
    captions(T)
    note(T, a, "Real words. Report of the Accident Investigation Board, page 157")
    note(T, a, "Reconstruction of the screen", 1550)
    return ink.onto(f)


def v_kept(T, a, b, i):
    c = w("s6", "didn") - 0.2
    k = ease(c, c + 0.9, T)
    f = tall_desk(T, i, path(T, [(a, 560, 905, 820), (b, 560, 930, 980)]), on_screen("mail", (176 + 1070 * k, 104 - 84 * k)), 0.94)
    ink.clear(i)
    typed("printed.", 540, 230, 104, T, w("s6", "printed") - 0.2, WHT, "m")
    typed("Not sent.", 540, 350, 124, T, c, RED, "m")
    captions(T)
    note(T, a - 1, "Reconstruction. Report of the Accident Investigation Board, page 157")
    return ink.onto(f)


def v_lost(T, a, b, i):
    f = band(board(T, i, 0.34), pic("hangar", path(T, [(a, 960, 690, 900), (b, 960, 660, 790)]), i, dark=0.9))
    ink.clear(i)
    typed("1 February 2003", 540, 300, 92, T, a + 0.1, WHT, "m")
    captions(T)
    note(T, a, "Real photograph, NASA. What was found of Columbia")
    return ink.onto(f)


def v_end(T, a, b, i):
    f = tall_desk(T, i, path(T, [(a, 560, 908, 900), (b, 560, 905, 810)]), on_screen("mail", (176, 104), 0.5 + 0.5 * math.sin(T * 2.6)), 0.80)
    ink.clear(i)
    captions(T)
    typed("Send?", 540, 330, 150, T, a, WHT, "m")
    finish(T, w("s8", "already") - 0.2, *NEXT)
    note(T, a - 1, "Reconstruction")
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_email),
    ("s2", 0.3, v_wing),
    ("s3", 0.2, v_words),
    ("s6", 0.35, v_kept),
    ("s7", 0.25, v_lost),
    ("s8", 0.35, v_end),
]
