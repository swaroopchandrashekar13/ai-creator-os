"""The third Short: A or B, and then the real landing."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ... import vertical as _vertical
from ...vertical import *  # noqa: F403
from . import shots as _film
from .short3_script import NEXT
from .shots import *  # noqa: F403

BASED_ON = (_film, _parts, _scenes, _vertical)
CAPTIONED = True
FLOWN = {"areas_tall": "v_choose"}
TAIL = 0.15
w = word


def tall_areas(j, ka, kb, z=1.0, strong=None, fade=1.0):
    """A and B on the same ground, to scale; B stands upright here, because a phone does."""
    m = MARKS["areas_tall"]
    j = min(j, len(m["small"]) - 1)
    at = lambda p: (np.asarray(p, float) - (kit.W / 2, kit.H / 2)) * z + (kit.W / 2, kit.H / 2)
    s, g = at(m["small"][j]), at(m["large"][j])
    if kb > 0:
        ink.fill(g, CYAN, (0.22 if strong == "B" else 0.11) * kb)
        ink.line(g, kb, CYAN, 9, 1, 0)
        letter(0, "B", g[90:180].mean(0) + (0, 110), ease(0.7, 1.0, kb), CYAN, 76)
    if ka > 0:
        ink.fill(s, YEL, 0.15 * ka * fade)
        ink.line(s, ka, YEL, 9, fade, 0)
        letter(0, "A", s[:-1].mean(0), ease(0.7, 1.0, ka) * fade, YEL, 60)


def v_choose(T, a, b, i):
    j = int(round((T - a) * 30))
    o = starts("s3") - 0.3
    f = shade(develop_colour(rebuilt_flight("areas_tall", T - a), i, _colour.DAY), 480, 0.75)
    ink.clear(i)
    tall_areas(j, ease(a - 0.6, a + 0.1, T), ease(o + 1.2, o + 2.4, T))
    e = 1 - ease(o - 0.2, o + 0.2, T)
    ink.text("A or B?", 540, 230, 140, WHT, 1, "type", "m")
    typed("A: 500 metres", 540, 340, 72, T, starts("s2") - 0.1, YEL, "m", e)
    typed("easy to check, hard to hit", 540, 430, 58, T, w("s2", "check") - 0.3, WHT, "m", e)
    typed("B: 40 times as big", 540, 340, 72, T, w("s3", "forty") - 0.3, CYAN, "m")
    typed("easy to reach, but unknown", 540, 430, 58, T, w("s3", "easy") - 0.3, WHT, "m")
    t = ends("s3") + 0.1
    k, left = ease(t, t + 0.25, T), clamp((t + 3 - T) / 3)
    if k > 0:
        q = np.linspace(-math.pi / 2, 1.5 * math.pi, 90)
        circle = np.stack([540 + 110 * np.cos(q), 1430 + 110 * np.sin(q)], 1)
        ink.fill(circle, (12, 13, 17), 0.66 * k)
        ink.line(circle, 1, DIM, 10, 0.35 * k, 0)
        ink.line(circle, left, YEL, 13, k, 0)
        ink.text(str(max(1, math.ceil(3 * left))), 540, 1470, 116, WHT, 1, "type", "m", k)
    else:
        captions(T)
    note(T, a - 1, "Reconstruction: our own ground, to scale", 1600)
    return ink.onto(f)


def v_chose(T, a, b, i):
    n = w("s4", "chose") - 0.3
    f = FLY["areas_tall"].at(10**6)
    z = 1 + 0.012 * (T - a)
    f = cv2.warpAffine(f, np.float32([[z, 0, kit.W / 2 * (1 - z)], [0, z, kit.H / 2 * (1 - z)]]), (kit.W, kit.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = shade(develop_colour(f, i, _colour.DAY), 480, 0.75)
    ink.clear(i)
    k = ease(n, n + 0.5, T)
    tall_areas(10**6, 1, 1, z, "B" if k > 0.5 else None, 1 - 0.8 * k)
    typed("2019: A", 540, 230, 110, T, w("s4", "a") - 0.2, YEL, "m", 1 - ease(n - 0.3, n, T))
    typed("crashed", 540, 350, 100, T, w("s4", "crashed") - 0.2, RED, "m", 1 - ease(n - 0.3, n, T))
    typed("Then: B", 540, 260, 140, T, n, CYAN, "m")
    captions(T)
    note(T, a, "Reconstruction, to scale. ISRO’s chairman, 10 July 2023", 1600)
    return ink.onto(f)


def v_real(T, a, b, i):
    """The real film, as single pictures."""
    k, q, u = rolling(T, a - 0.6, b - 0.5)
    z = lambda j: LANDING[j].at(640 + 6 * (u - j), 450, 500 - 24 * clamp((u - j + 0.3) / 1.6))
    f = z(k) if q <= 0 else cv2.addWeighted(z(k), 1 - q, z(k + 1), q, 0)
    f = shade(develop_colour(f, i, _colour.DAY), 460, 0.6)
    ink.clear(i)
    typed("This is real.", 540, 250, 112, T, a, YEL, "m")
    typed("23 August 2023", 540, 360, 76, T, a + 0.3, WHT, "m")
    captions(T)
    note(T, a, "Real pictures from the lander’s own camera, ISRO")
    note(T, a, "Film: semeion.photo, CC BY 2.0", 1550)
    return ink.onto(f)


def v_landed(T, a, b, i):
    c = w("s6", "wrong") - 0.6
    f = shade(moon("rover", path(T, [(a, 700, 660, 760), (b, 690, 640, 660)]), i, 1.0), 460, 0.6)
    ink.clear(i)
    typed("It landed.", 540, 285, 130, T, a + 0.1, WHT, "m")
    typed("What went wrong before?", 540, 395, 74, T, c, YEL, "m")
    captions(T)
    e = w("s6", "that") - 0.3
    finish(T, e, *NEXT)
    note(T, a, "Real photograph, ISRO. Taken by its rover", 1500, e + 0.4)
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_choose),
    ("s4", 0.35, v_chose),
    ("s5", 0.35, v_real),
    ("s6", 0.35, v_landed),
]
