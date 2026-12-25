"""The first Short: real film, and one puzzle. The frames run twice without any mark, because looking for it is the whole point."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from ... import vertical as _vertical
from ...vertical import *  # noqa: F403
from . import shots as _film
from .short_script import NEXT
from .shots import *  # noqa: F403

BASED_ON = (_film, _parts, _scenes, _vertical)  # these drawings change when the film's do
CAPTIONED = True
TAIL = 0.15
w = word
LONG_ORBIT = Cut(SCENES / "orbit_tall.webp")


def tall_orbit(T, i, cam, drift=0.0, dark=1.0):
    cx, cy, z = cam
    e = 720 + 0.25 * (z - 1296)
    f = EARTH.at(700 + drift, min(690 + 0.1 * drift, EARTH.h - e * kit.H / kit.W / 2), e)
    return develop_colour(LONG_ORBIT.over(f, cx, cy, z), i, _colour.DAY, dark)


def strip_of_film(T, i, n, cam, dark=1.0):
    """The launch film in a band; the camera is a full-height one, of which the band shows the middle."""
    return band(board(T, i, 0.34), footage(n, cam, i, dark))


START = (262, 238, 466)


def v_spot(T, a, b, i):
    """The question is there in the first frame. Then the film runs, twice, as if nobody knew."""
    go = w("s1", "can") + 0.2
    n = rolling(T, go, 0.11) if T < go + 2.1 else rolling(T, go + 2.1, 0.11)
    f = strip_of_film(T, i, n, path(T, [(a, *START), (b, 256, 236, 440)]))
    ink.clear(i)
    ink.text("Can you see", 540, 230, 116, WHT, 1, "type", "m")
    ink.text("what hits it?", 540, 350, 116, YEL, 1, "type", "m")
    captions(T)
    note(T, 0.2, "Real film frames, NASA. Slowed down")
    return ink.onto(f)


def v_again(T, a, b, i):
    go, each = w("s2", "here") - 0.1, 0.27
    n = rolling(T, go, each)
    cam = path(T, [(a, 256, 236, 440), (go + 0.3, 232, 226, 250), (b, 228, 230, 232)])
    f = strip_of_film(T, i, n, cam)
    ink.clear(i)
    m = FRAMES[n]
    if T > go and m in SEEN:
        x, y, r = SEEN[m]
        x, y = in_band(M(cam, [(x, y)])[0])
        r *= kit.W / cam[2]
        ink.line(np.array([(x + r * math.cos(q), y + r * math.sin(q)) for q in np.linspace(-1.2, 5.2, 60)]), 1, YEL, 9, 1, 0)
    s = "foam" if T > go and m <= 4921 and m >= 4917 else "behind the wing" if T > go and m in (4922, 4923) else "it hits the wing" if T > go and m in (4924, 4925, 4926) else ""
    if s:
        ink.text(s, 540, 300, 104, YEL, 1, "type", "m")
    captions(T)
    note(T, a - 1, "Real film frames, NASA. Slowed down; the ring is ours")
    return ink.onto(f)


def v_foam(T, a, b, i):
    """The same thing seen from close by, at true size."""
    v, _, _ = rebuilt_strike(T, i, a + 0.25, w("s3", "about") + 0.1, spin=12, wide=1500, near=700, high=BAND)
    f = band(board(T, i, 0.34), v)
    ink.clear(i)
    typed("foam, from the orange tank", 540, 230, 68, T, a, WHT, "m")
    typed("about 50 × 40 × 15 cm", 540, 330, 76, T, w("s3", "size") - 0.2, YEL, "m")
    captions(T)
    note(T, a, "Reconstruction, with NASA’s 3D models")
    return ink.onto(f)


def v_real(T, a, b, i):
    n = w("s4", "seven") - 0.6
    if T < n:
        f = strip_of_film(T, i, 12, path(T, [(a, 228, 238, 260), (n, 236, 226, 380)]))
        ink.clear(i)
        typed("real NASA film", 540, 230, 92, T, a, WHT, "m")
        typed("16 January 2003", 540, 330, 68, T, a + 0.3, YEL, "m")
        note(T, a - 1, "Real film frame, NASA")
    else:
        f = tall_orbit(T, i, path(T, [(n, 640, 1000, 1290), (b, 648, 980, 1180)]), 14 * T)
        ink.clear(i)
        typed("7 people", 540, 230, 116, T, n, WHT, "m")
        typed("already in space", 540, 330, 68, T, n + 0.2, YEL, "m")
        note(T, n - 1, "Reconstruction, with NASA’s 3D model")
    captions(T)
    return ink.onto(f)


def v_asked(T, a, b, i):
    """The wing that nobody photographed."""
    q = w("s5", "answer") - 0.2
    cam = path(T, [(a, 648, 980, 1180), (b, 860, 1010, 800)])
    f = tall_orbit(T, i, cam, 14 * T, 0.96)
    ink.clear(i)
    p = M(cam, [PLACES["wing_tall"]])[0]
    viewfinder(p, (250, 190), ease(w("s5", "photograph") - 0.3, w("s5", "photograph") + 0.1, T), ease(q, q + 0.5, T))
    typed("one photograph?", 540, 230, 104, T, w("s5", "photograph") - 0.2, WHT, "m")
    typed("No.", 540, 350, 124, T, q + 0.2, RED, "m")
    captions(T)
    note(T, a - 1, "Reconstruction, with NASA’s 3D model")
    return ink.onto(f)


def v_end(T, a, b, i):
    f = tall_orbit(T, i, path(T, [(a, 860, 1010, 800), (b, 900, 1010, 700)]), 14 * T, 0.72)
    ink.clear(i)
    captions(T)
    typed("How bad was it?", 540, 330, 116, T, a, WHT, "m")
    finish(T, w("s6", "judge") - 0.1, *NEXT)
    note(T, a - 1, "Reconstruction, with NASA’s 3D model")
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_spot),
    ("s2", 0.25, v_again),
    ("s3", 0.3, v_foam),
    ("s4", 0.3, v_real),
    ("s5", 0.3, v_asked),
    ("s6", 0.25, v_end),
]
