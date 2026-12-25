"""The second Short: how braking too well can crash a spacecraft, in four steps."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ... import vertical as _vertical
from ...vertical import *  # noqa: F403
from . import short_shots as _one
from . import shots as _film
from .short2_script import NEXT
from .short_shots import tall_cruise
from .shots import *  # noqa: F403

BASED_ON = (_one, _film, _parts, _scenes, _vertical)
CAPTIONED = True
FLOWN = {"turn_tall": "v_turn", "rush_tall": "v_rush"}
TAIL = 0.15
w = word


def step(T, n, s, t0, col=WHT):
    """Which of the four steps this is."""
    k = ease(t0, t0 + 0.35, T)
    ink.text(str(n), 118, 350, 150, RED, 1, "type", "m", k)
    typed(s, 200, 335, 84, T, t0, col)


def v_crashed(T, a, b, i):
    f = rebuilt_flight("braked_tall", T - a)
    f = tall_cruise(T, f, 640 - 6 * (T - a), 800, 1240, ease(a - 0.4, a + 0.2, T), 4)
    f = shade(develop_colour(f, i, _colour.DAY), 520, 0.7)
    ink.clear(i)
    ink.text("It crashed because", 540, 230, 84, WHT, 1, "type", "m")
    ink.text("it braked too well.", 540, 340, 100, YEL, 1, "type", "m")
    typed("How?", 540, 480, 130, T, w("s1", "how") - 0.2, WHT, "m")
    captions(T)
    note(T, a - 1, "Reconstruction, simplified")
    return ink.onto(f)


def v_engines(T, a, b, i):
    h = w("s2", "harder") - 0.3
    k = 0.60 * ease(a - 0.4, a + 0.4, T) + 0.75 * ease(h, h + 0.7, T)
    f = rebuilt_below(T, i, path(T, [(a, 960, 950, 1060), (b, 960, 835, 900)]), k)
    f = shade(f, 520, 0.7)
    ink.clear(i)
    n = w("s2", "five") - 0.4
    typed("No air: you brake", 540, 230, 80, T, a + 0.1, WHT, "m", 1 - ease(n - 0.3, n, T))
    typed("with your engines", 540, 330, 80, T, a + 0.3, WHT, "m", 1 - ease(n - 0.3, n, T))
    step(T, 1, "5 engines push", n)
    typed("harder than expected", 200, 430, 70, T, h, YEL)
    captions(T)
    note(T, a, "Reconstruction. ISRO’s chairman, 10 July 2023")
    return ink.onto(f)


def v_turn(T, a, b, i):
    s, n = w("s3", "turn") - 0.4, w("s3", "software") - 0.2
    top = n - s
    angle = 84 - 74 * clamp((min(T, n) - s) / (top * 1.2)) ** 1.5 - 4.0 * max(0.0, T - n)
    v = 0.12 + 0.58 * clamp((T - s) / top) ** 1.3 + 0.012 * math.sin(T * 9) * (T > n)
    f = rebuilt_flight("turn_tall", T - a)
    f = rebuilt_turn(T, f, angle, 560, 900, 1000, 1.0)
    f = shade(develop_colour(f, i, _colour.DAY), 520, 0.7)
    ink.clear(i)
    step(T, 2, "off its path", a + 0.1)
    typed("it had to turn fast", 200, 430, 70, T, s, WHT, "l", 1 - ease(n - 0.3, n, T))
    typed("the software: no", 200, 430, 76, T, n, RED)
    gauge(T, s - 0.2, 862, 650, v, T > n)
    captions(T)
    note(T, a, "Reconstruction. ISRO’s chairman, 10 July 2023")
    return ink.onto(f)


def v_rush(T, a, b, i):
    j = int(round((T - a) * 30))
    k = w("s4", "sped") - 0.3
    f = rebuilt_flight("rush_tall", T - a)
    ink.clear(i)
    outline(MARKS["rush_tall"]["small"], j, YEL, 1, 9, 0.12)
    f = ink.onto(develop_colour(f, i, _colour.DAY, 1.0, False))
    x, y, size = 540 + 8 * math.sin(T * 1.1), 980 + 5 * math.sin(T * 2.3), 860
    q = 1.2 * math.sin(T * 1.7)
    _, to = put(RUSH, f, x, y, size, q)
    burning(f, to, PLACES["rush"], 0.85 + 0.5 * ease(k, k + 0.5, T), T, 480, 96, 9)
    f, _ = put(RUSH, f, x, y, size, q)
    f = shade(develop_colour(f, i, _colour.DAY), 520, 0.7)
    ink.clear(i)
    step(T, 3, "one order", a + 0.1)
    typed("land in this square", 200, 430, 70, T, w("s4", "land") - 0.3, YEL, "l", 1 - ease(k - 0.3, k, T))
    typed("so it sped up", 200, 430, 84, T, k, RED)
    captions(T)
    note(T, a, "Reconstruction. ISRO’s chairman, 10 July 2023")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.22, b - 0.04, T))


def v_told(T, a, b, i):
    cam = path(T, [(a, 1096, 1096, 1060), (b, 1096, 1096, 820)])
    f = shade(moon("ratio", cam, i, 0.86), 520, 0.75)
    ink.clear(i)
    p = M(cam, [HIT])[0]
    ring(p, 230, ease(a + 0.1, a + 0.6, T))
    typed("It did what it", 540, 230, 88, T, a, WHT, "m")
    typed("had been told.", 540, 335, 88, T, a + 0.2, WHT, "m")
    typed("No plan for a bad day.", 540, 470, 76, T, w("s5", "plan") - 0.3, YEL, "m")
    captions(T)
    note(T, a, "Real picture, NASA. Where it hit the Moon")
    return ink.onto(f)


def v_next(T, a, b, i):
    f = shade(develop_colour(P["newlander"].at(*path(T, [(a, 940, 640, 700), (b, 930, 640, 640)])), i, _colour.DAY, 0.80), 460, 0.7)
    ink.clear(i)
    typed("What would you", 540, 240, 92, T, a, WHT, "m")
    typed("change?", 540, 370, 124, T, w("s6", "change") - 0.3, YEL, "m")
    captions(T)
    c = w("s6", "decide") - 0.3
    finish(T, c, *NEXT)
    note(T, a, "Real photograph, ISRO. The next lander, 2023", 1500, c + 0.4)
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_crashed),
    ("s2", 0.3, v_engines),
    ("s3", 0.3, v_turn),
    ("s4", 0.35, v_rush),
    ("s5", 0.3, v_told),
    ("s6", 0.35, v_next),
]
