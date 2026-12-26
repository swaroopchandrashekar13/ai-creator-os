"""Six Tricks, shot by shot.

Nothing may be hidden from the viewer: every trick stands in the open picture, and the film only says afterwards where to look. The colour of
the frame around the picture is the sixth. It starts blue and ends red at the same brightness and never jumps, and five times it fills
the whole screen behind a number. The sixth of the small lamps in the frame is on from the first second, because that trick is running."""
from __future__ import annotations

import math

import cv2
import numpy as np

from ... import kit
from ...kit import clamp, ends, starts, word
from . import panel
from .panel import (BLACK, DIAL, GREEN, GREY, IVORY, LABEL, RED, WHITE, YELLOW, Panel, arrow, box, cap, dark, desk, dim, disc, ease, film, foot,
                    label, line, on, paper, photo, quote, ring, seen, sheet, sky, smoke, sway, tag, view, width, write)

BASED_ON = (panel,)
W, H = 1920, 1080
TAIL = 9.0  # room for the end screen
EDGE = 52  # how wide the frame is
CLOSE = 0.34  # how long it takes to shut before a number, and to open after it


# ---------------------------------------------------------------- the frame
def hue(k: float) -> np.ndarray:
    """The frame's colour: blue at 0, through violet, red at 1. Always as bright and as strong, so that nothing but the hue gives it away."""
    a, light, chroma = math.radians(255 + 130 * clamp(k)), 0.470, 0.140
    x, y = chroma * math.cos(a), chroma * math.sin(a)
    lms = np.array([light + 0.3963377774 * x + 0.2158037573 * y, light - 0.1055613458 * x - 0.0638541728 * y, light - 0.0894841775 * x - 1.2914855480 * y]) ** 3
    rgb = np.array([[4.0767416621, -3.3077115913, 0.2309699292], [-1.2684380046, 2.6097574011, -0.3413193965], [-0.0041960863, -0.7034186147, 1.7076147010]]) @ lms
    rgb = np.clip(rgb, 0, 1)
    return np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)[::-1]


def lamps(f: np.ndarray, col: np.ndarray, n: int, y: float = H - EDGE / 2) -> None:
    """Six small lamps in the lower edge: one for each test that has begun, and the sixth."""
    for j in range(6):
        on = j < n or j == 5
        disc(f, W / 2 + (j - 2.5) * 34, y, 7.5, tuple(0.35 * col + 0.65) if on else tuple(col * 0.52))


def surround(f: np.ndarray, k: float, n: int, thick: float = EDGE) -> np.ndarray:
    """The picture inside its frame."""
    col, tx = hue(k), thick if thick <= EDGE else EDGE + (thick - EDGE) * (W / 2 - EDGE) / (H / 2 - EDGE)
    o = np.empty_like(f)
    o[:] = np.round(col * 255)
    x0, y0, r = round(tx), round(thick), 26
    if W - 2 * x0 > 2 * r and H - 2 * y0 > 2 * r:
        o[y0 : H - y0, x0 : W - x0] = f[y0 : H - y0, x0 : W - x0]
        yy, xx = np.mgrid[0:r, 0:r] + 0.5
        a = np.clip(np.hypot(r - xx, r - yy) - r + 0.5, 0, 1)[..., None]
        for q, fy, fx in ((a, y0, x0), (a[:, ::-1], y0, W - x0 - r), (a[::-1], H - y0 - r, x0), (a[::-1, ::-1], H - y0 - r, W - x0 - r)):
            p = o[fy : fy + r, fx : fx + r]
            p[:] = (p * (1 - q) + q * 255 * col).astype(np.uint8)
    lamps(o, col, n)
    return o


def edge(f: np.ndarray, T: float, first: str, last: str, n: int, shut: float = -1.0, opens: bool = False) -> np.ndarray:
    """What every shot ends with. The colour runs from line `first` to line `last`; `shut` is the moment at which a number has covered everything."""
    k = (T - starts(first)) / (starts(last) - starts(first))
    more = max(ease(shut - CLOSE, shut - 0.02, T) if shut > 0 else 0.0, 1 - ease(0, CLOSE, T) if opens else 0.0)
    return surround(f, k, n, EDGE + (H / 2 - EDGE) * more)


def number(T: float, k: float, n: int, title: str) -> np.ndarray:
    """A number as large as the screen, on the colour of that moment."""
    f = surround(np.zeros((H, W, 3), np.uint8), k, n, H / 2)
    a, b = ease(0.02, 0.24, T), ease(0.14, 0.38, T)
    one, two = width(str(n), 560), width(title, 210)
    x = (W - one - 70 - two) / 2
    write(f, str(n), x, 735 + 40 * (1 - a), 560, WHITE, a, "l", shadow=0)
    write(f, title, x + one + 70 + 40 * (1 - b), 735, 210, WHITE, b, "l", shadow=0)
    return f


# ---------------------------------------------------------------- small things that many shots use
_ROOMS: dict[str, Panel] = {}


def room(name: str) -> Panel:
    """A panel is loaded when a shot first needs it: the light of a lamp takes thirty megabytes."""
    if name not in _ROOMS:
        if len(_ROOMS) > 4:
            _ROOMS.pop(next(iter(_ROOMS)))
        _ROOMS[name] = Panel(name)
    return _ROOMS[name]


def choose(f, T, t0, left, right, answer=None, at=1e9, sec=3.0, y=600, title="") -> np.ndarray:
    """Two answers, and a line that gets shorter while the viewer decides. From `at` on, the right one is green."""
    k = ease(t0, t0 + 0.25, T)
    f = dim(f, 0.62 * k)
    if title:
        write(f, title, W / 2, y - 190, 104, WHITE, k)
    for j, s in enumerate((left, right)):
        good, done = answer == j, T >= at
        col = GREEN if done and good else (0.42, 0.42, 0.42) if done else WHITE
        x = W / 2 + (-1, 1)[j] * 285
        box(f, x - 245, y - 118, x + 245, y + 118, (0.07, 0.065, 0.06), 0.86 * k, 26, tuple(q * k for q in col), 6)
        write(f, s, x, y + 46, 138, col, k, shadow=0)
    left_ = clamp(1 - (T - t0 - 0.3) / sec)
    if T < at and k > 0.5:
        box(f, W / 2 - 530, y + 168, W / 2 + 530, y + 180, (0.30, 0.30, 0.30), 0.8 * k, 6)
        if left_ > 0.012:
            box(f, W / 2 - 530, y + 168, W / 2 - 530 + 1060 * left_, y + 180, YELLOW, k, 6)
    return f


BODY = [(-0.50, -0.006), (-0.47, -0.028), (-0.30, -0.044), (0.30, -0.044), (0.41, -0.036), (0.485, -0.012), (0.50, 0.002), (0.46, 0.022), (0.34, 0.036), (-0.20, 0.036), (-0.40, 0.012)]
FIN, STAB = [(-0.33, -0.042), (-0.465, -0.178), (-0.525, -0.178), (-0.485, -0.018)], [(-0.35, -0.012), (-0.49, -0.040), (-0.54, -0.040), (-0.46, -0.004)]
WING, POD = [(0.11, 0.012), (-0.10, 0.066), (-0.19, 0.066), (-0.05, 0.006)], [(0.115, 0.040), (0.120, 0.058), (0.105, 0.074), (0.020, 0.072), (0.005, 0.056), (0.020, 0.040)]


def aeroplane(f, x, y, size, deg=0.0, col=IVORY, left=False, al=1.0) -> None:
    """An airliner from the side. `deg`: nose up."""
    a = math.radians(deg)
    for shape_, shade in ((FIN, 0.80), (BODY, 1.0), (STAB, 0.70), (POD, 0.50), (WING, 0.66)):
        p = np.float32(shape_) * size
        p = np.stack([p[:, 0] * math.cos(a) + p[:, 1] * math.sin(a), -p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)], 1)
        if left:
            p[:, 0] *= -1
        o = f.copy() if al < 0.99 else f
        cv2.fillPoly(o, [np.round((p + (x, y)) * 16).astype(np.int32)], tuple(255 * q * shade for q in col), cv2.LINE_AA, 4)
        if al < 0.99:
            cv2.addWeighted(o, al, f, 1 - al, 0, f)


# ---------------------------------------------------------------- the first seconds
def opening(T, a, b, i):
    t = [word("o1", "is") - 0.05, word("o1", "trick") - 0.05, word("o1", "six") - 0.05]
    cuts = [0.0, 0.42, 0.84, 1.26, 1.68, word("o1", "times") - 0.05]
    j = sum(T >= c for c in cuts) - 1
    z = 1 + 0.10 * (T - cuts[j])
    if j == 0:
        p = room("gear"); f = p.lit(nose=0.0); p.altimeter(f, 1990); f, _ = view(f, *p.middle("nose"), 1.9 * z)
    elif j == 1:
        p = room("radio"); f = p.lit(call=1.0); p.display(f, "freq", "DELHI", (0.10, 0.62, 1.0)); f, _ = view(f, *p.middle("freq"), 1.9 * z)
    elif j == 2:
        p = room("valve"); f, _ = view(p.lit(valve=1.0), *p.middle("valve"), 1.7 * z)
    elif j == 3:
        f = photo("display", 700, 700, 1060 / z)
    elif j == 4:
        p = room("stall"); f = p.lit(stallglow=1.0); horizon(p, f, 12, 0); p.display(f, "stall", "STALL", (0.30, 0.34, 1.0), 0.80, 1.0, (0.01, 0.01, 0.12)); f, _ = view(f, *p.middle("stall"), 1.8 * z)
    else:
        f = np.zeros((H, W, 3), np.uint8)
    f = dim(film(f, i), 0.26 if j < 5 else 0)
    if j == 3:
        label(f, "Real photograph: AAIB report 4/90", y=1000, size=26)
    for s, p, q in (("THIS VIDEO", -1, t[0]), ("IS GOING TO", t[0], t[1]), ("TRICK YOU", t[1], t[2]), ("6 TIMES.", t[2], 99)):
        if p <= T < q:
            k = ease(p, p + 0.12, T) if p >= 0 else 1.0
            write(f, s, W / 2, 630, 270, YELLOW if s[0] == "6" else WHITE, 1.0, "m", 0.90 + 0.10 * k)
    if j not in (3, 5):
        tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 0)


def score(T: float, i: int, levels: list[float], zoom: float = 1.0, cy: float = 0.5) -> tuple[np.ndarray, np.ndarray]:
    """The panel with the six lamps."""
    p = room("score")
    dx, dy = sway(T, 0.7)
    f, m = view(p.lit(**{f"s{j + 1}": 0.62 * k for j, k in enumerate(levels)}), p.w / 2 + dx, p.h * cy + dy, zoom)
    return film(f, i), m


def sixth(T, a, b, i):
    five, off = word("o2", "five"), word("o2", "sixth") - 0.10
    f, m = score(T, i, [ease(five + 0.34 * j, five + 0.34 * j + 0.10, T) * (1 - ease(off, off + 0.22, T)) for j in range(5)] + [1.0], 1.0 + 0.05 * T / b)
    cap(f, T, word("o2", "ill"), off - 0.05, "5 times, I’ll tell you.", 930)
    cap(f, T, off, 99, "The 6th, you find yourself.", 930, col=YELLOW)
    return edge(f, T, "o1", "f5", 0)


def reports(T, a, b, i):
    s = word("o3", "worked") - 0.25
    if T < s:
        f, z = desk(), 1 + 0.035 * T / s
        for j, (n, x, y, turn) in enumerate((("coverntsb", 430, 550, -4.5), ("covertmi", 955, 510, 1.8), ("coveraaib", 1480, 560, 3.6))):
            t0 = 0.10 + 0.50 * j
            k = ease(t0, t0 + 0.38, T)
            paper(f, sheet(n, 520), W / 2 + (x - W / 2) * z, H / 2 + (y - H / 2) * z + 260 * (1 - k), turn=turn + 5 * (1 - k), al=k, scale=z)
        f = film(f, i, 0.4)
        label(f, "Real pages: three official accident reports", y=1000, al=ease(word("o3", "accident"), word("o3", "accident") + 0.3, T))
    else:
        k = ease(s, b + 1.2, T)
        f = foot(film(photo("cockpit", 598, 640 + 40 * k, 1150 - 150 * k, 0.92), i))
        label(f, "Real photograph: a cockpit of the same type as in number 4. AAIB report 4/90", al=ease(s + 0.2, s + 0.5, T))
    return edge(f, T, "o1", "f5", 0)


def count(T, a, b, i):
    f, m = score(T, i, [0, 0, 0, 0, 0, 1.0], 1.04 + 0.03 * T / b)
    cap(f, T, starts("o4") - 0.05, word("o4", "lets") - 0.05, "Keep count.", 930, 120, YELLOW)
    cap(f, T, word("o4", "lets") - 0.05, 99, "How many will get you?", 930, 110)
    return edge(f, T, "o1", "f5", 0, shut=b)


# ---------------------------------------------------------------- 1: watch
def card1(T, a, b, i):
    return number(T, (T - starts("o1")) / (starts("f5") - starts("o1")), 1, "WATCH")


CRASH_BEFORE = 0.42  # the altimeter says nought this long before he says so


def _curve(x: tuple, y: tuple) -> tuple[np.ndarray, np.ndarray]:
    """A line through the points that never turns back (Fritsch and Carlson): an altimeter that hesitated would give itself away."""
    x, y = np.array(x, float), np.array(y, float)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.r_[d[0], [0 if p * q <= 0 else 2 * p * q / (p + q) for p, q in zip(d, d[1:])], d[-1]]
    X = np.linspace(x[0], x[-1], 900)
    i = np.clip(np.searchsorted(x, X, "right") - 1, 0, len(h) - 1)
    t = (X - x[i]) / h[i]
    return X, y[i] * (2 * t**3 - 3 * t**2 + 1) + h[i] * m[i] * (t**3 - 2 * t**2 + t) + y[i + 1] * (3 * t**2 - 2 * t**3) + h[i] * m[i + 1] * (t**3 - t**2)


DESCENT = _curve((0, 0.10, 0.26, 0.385, 0.53, 0.68, 0.81, 0.92, 1), (2000, 1996, 1900, 1750, 1420, 985, 505, 195, 0))  # share of the test: feet


def feet(share: float) -> float:
    """2,000 feet at the first word, 1,750 when the alarm sounds, nought at the end of the test. The real descent took far longer."""
    return float(np.interp(share, *DESCENT))


def test_times() -> tuple[float, float, float, float]:
    """The test of number 1: when it starts, when the alarm sounds, when the lamp turns green and when the ground comes."""
    t0, t1 = starts("a1"), starts("a7") - CRASH_BEFORE
    return t0, t0 + 0.385 * (t1 - t0), starts("a6") - 0.55, t1


def nose_lamp(T: float) -> float:
    """It flickers with the alarm, so that whoever hears something thinks of the lamp, and once more before `Almost`."""
    _, chord, green, _ = test_times()
    k = 0.0
    for t, top, long in ((chord - 0.10, 0.30, 0.10), (starts("a5") - 0.62, 0.42, 0.08), (starts("a5") - 0.38, 0.62, 0.13)):
        if t <= T < t + long + 0.12:
            k = max(k, top * (1 if T < t + long else 1 - (T - t - long) / 0.12) * min(1.0, (T - t + 0.034) / 0.034))
    return min(1.0, 0.55 + (T - green) / 0.10 * 0.45) if T >= green else k


def watch(T, a, b, i):
    """One shot, nothing hidden."""
    ids = ("a1", "a5", "a6", "a7")
    t0, _, _, t1 = test_times()
    p, u = room("gear"), clamp((T - t0) / (t1 - t0))
    f = p.lit(nose=nose_lamp(T))
    p.altimeter(f, feet(u))
    p.needle(f, "clock", 90 - (41.70 * 60 % 60 + T) * 6, 420, 7, (0.20, 0.45, 0.95), 110)
    dx, dy = sway(T)
    c, n = np.array([p.w / 2, p.h / 2]), p.middle("nose")
    at = c + (n - c) * (0.06 + 0.16 * u)
    f, m = view(f, at[0] + dx, at[1] + dy, 1.0 + 0.05 * u**0.8)
    f = film(f, i)
    x, y = seen(m, n)
    k = 1 - ease(starts("a3") - 0.3, starts("a3") + 0.2, T)
    ring(f, x, y, 78, YELLOW, 9, ease(starts("a1"), starts("a1") + 0.4, T), k)
    say = lambda t, e, s, size=112, col=WHITE: cap(f, T, t, e, s, 330, size, col, 1085, "r")
    say(starts("a1") - 0.05, starts("a2") - 0.05, "Watch this light.", 124, YELLOW)
    say(starts("a2") - 0.05, word("a2", "say") - 0.05, "The moment it turns green,", 90)
    say(word("a2", "say") - 0.05, starts("a3") - 0.05, "say “green”.", 124, GREEN)
    say(starts("a3") - 0.05, starts("a4") - 0.45, "Ready?", 124)
    say(starts("a4") - 0.05, word("a4", "keep") - 0.05, "No, that wasn’t it.")
    say(word("a4", "keep") - 0.05, ends("a4") + 0.5, "Keep watching.")
    say(starts("a5") - 0.05, ends("a5") + 0.5, "Almost…")
    say(starts("a6") - 0.05, 99, "Good! That was quick.")
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 1, opens=True)


def crashed(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    cap(f, T, starts("a7") - 0.03, 99, "And you’ve just crashed.", 580, 140)
    return edge(f, T, "o1", "f5", 1)


def replay(T, a, b, i):
    """The same seconds once more, and this time the viewer sees the altimeter."""
    p = room("altitude")
    v = feet(clamp((T - 0.35) / (b - 0.9)))
    f = p.lit()
    p.altimeter(f, v)
    c, (dx, dy) = p.middle("alt"), sway(T)
    f, m = view(f, c[0] + 0.14 * p.w + dx, c[1] + dy, 1.0 + 0.05 * T / b)
    f = film(f, i)
    write(f, f"{round(v / 10) * 10:,}", 1500, 470, 230, WHITE if v > 600 else RED)
    write(f, "feet", 1500, 580, 96, WHITE if v > 600 else RED)
    cap(f, T, starts("a8") - 0.05, word("a8", "and") - 0.05, "when I started talking", 820, 80, x=1500)
    cap(f, T, word("a8", "and") - 0.05, 99, "down, the whole time", 820, 80, x=1500)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 1)


def chord(T, a, b, i):
    ids = ("a9", "a10")
    p = room("altitude")
    f = p.lit()
    p.altimeter(f, 1750)
    c, (dx, dy) = p.middle("alt"), sway(T)
    f, m = view(f, c[0] + 0.14 * p.w + dx, c[1] + dy, 1.05 + 0.02 * T / b)
    f = film(f, i)
    x, y = seen(m, c)
    e = T - (ends("a9") + 0.28)
    for j in range(3):
        if 0 <= e - 0.14 * j < 1.3:
            ring(f, x, y, p.radius("alt") * m[0, 0] * 1.05 + (e - 0.14 * j) * 420, YELLOW, 8, 1.0, 0.9 * (1 - (e - 0.14 * j) / 1.3), 3 + j)
    write(f, "1,750", 1530, 300, 170, WHITE)
    write(f, "feet", 1530, 385, 76, WHITE)
    k = ease(ends("a10") - 0.1, ends("a10") + 0.25, T)
    f = dim(f, 0.62 * k)
    cap(f, T, starts("a9") - 0.05, starts("a10") - 0.05, "And that sound?", 590, 92, x=1530)
    cap(f, T, starts("a10") - 0.05, ends("a10") + 0.1, "The ALARM.", 590, 124, YELLOW, x=1530)
    if k > 0:
        write(f, "The investigators wrote:", W / 2, 420, 50, GREY, k, face=LABEL)
        label(f, "Real page: NTSB-AAR-73-14, page 23", y=800, al=k)
        quote(f, "finding13", (150, 364, 836, 466), [(196, 376, 818, 404)], 1480, W / 2, 590 + 30 * (1 - k), T, ends("a10") + 0.35, 0.6, k)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 1)


TRACK = np.float32([(511, 513), (666, 588), (791, 600), (876, 573), (916, 523), (891, 473), (836, 450), (751, 403), (666, 358), (531, 273), (516, 273), (361, 208), (261, 178), (181, 178)])


def flightpath(T, a, b, i):
    """The investigators' own drawing of the last minutes, and the way that the aeroplane went."""
    f = film(desk(), i, 0.4)
    k, z = ease(word("a11", "this") - 0.2, b - 0.6, T), 1.0 + 0.04 * T / b
    im = sheet("flightpath", 1120, (0.06, 0.12, 1.0, 0.92))
    if k > 0:
        im = im.copy()
        q = 1120 / (962 * 0.94)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(TRACK, axis=0).T))]
        s = np.linspace(0, d[-1] * k, max(3, int(240 * k)))
        p = np.stack([np.interp(s, d, TRACK[:, j]) for j in (0, 1)], 1)
        p = (p - (962 * 0.06, 767 * 0.12)) * q
        cv2.polylines(im, [np.round(p * 16).astype(np.int32)], False, RED, 9, cv2.LINE_AA, 4)
        cv2.circle(im, tuple(int(v) for v in p[-1]), 15, RED, -1, cv2.LINE_AA)
    paper(f, im, 1215, 530, turn=1.2, scale=z)
    cap(f, T, starts("a11"), 99, "29 December", 420, 92, x=335)
    cap(f, T, word("a11", "seventy") - 0.3, 99, "1972", 530, 118, x=335)
    write(f, "near Miami", 335, 620, 60, WHITE, ease(word("a11", "miami") - 0.5, word("a11", "miami") - 0.2, T))
    label(f, "Real drawing by the investigators, the red line is ours. Eastern Air Lines 401, NTSB-AAR-73-14", 960, 984)
    return edge(f, T, "o1", "f5", 1)


def busy(T, a, b, i):
    t = word("a12", "nobody") - 0.30
    if T < t:
        p, (dx, dy) = room("bulb"), sway(T)
        f, _ = view(p.lit(), p.w / 2 + dx, p.h / 2 + dy, 1.0 + 0.08 * T / t)
        f = film(f, i)
        for x, dark, crew in ((410, "One light", "4 people"), (1510, "didn’t turn green.", "were busy with it.")):
            cap(f, T, starts("a12") - 0.05, word("a12", "four") - 0.05, dark, 470, 96, x=x)
            cap(f, T, word("a12", "four") - 0.05, 99, crew, 470, 96, x=x)
    else:
        p, (dx, dy) = room("altitude"), sway(T)
        f = p.lit()
        p.altimeter(f, 900 * (1 - (T - t) / (b - t)) + 40)
        c = p.middle("alt")
        f, _ = view(f, c[0] + 0.14 * p.w + dx, c[1] + dy, 1.12 + 0.05 * (T - t) / (b - t))
        f = film(f, i)
        cap(f, T, t + 0.2, 99, "Nobody was", 520, 120, x=1500)
        cap(f, T, word("a12", "watching") - 0.05, 99, "watching.", 650, 120, x=1500)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 1)


def bulbs(T, a, b, i):
    t = word("a13", "all") - 0.35
    if T < t:
        f = foot(film(photo("wreck", 560, 232 - 6 * T / t, 760 - 30 * T / t, 0.80), i, 0.7), 330)
        cap(f, T, starts("a13"), 99, "101 people died.", 890, 124)
        label(f, "Real photograph: NTSB", y=984)
    else:
        f = film(desk(), i, 0.4)
        write(f, "Finding 3 of the report:", W / 2, 330, 56, GREY, ease(t, t + 0.2, T), face=LABEL)
        quote(f, "finding3", (206, 574, 976, 702), [(456, 638, 966, 664), (258, 667, 868, 693)], 1360, W / 2, 520, T, t + 0.35, 0.65, ease(t, t + 0.2, T), -0.6)
        cap(f, T, word("a13", "two") - 0.05, 99, "2 light bulbs", 850, 124, YELLOW)
        label(f, "Real page: Eastern Air Lines 401, report NTSB-AAR-73-14, page 22", y=984)
    return edge(f, T, "o1", "f5", 1)


def lesson1(T, a, b, i):
    p, (dx, dy) = room("gear"), sway(T)
    f = p.lit()
    p.altimeter(f, 2000)
    p.needle(f, "clock", 90 - T * 6, 420, 7, (0.20, 0.45, 0.95), 110)
    n, alt = p.middle("nose"), p.middle("alt")
    k = ease(word("a14", "trap"), word("a14", "somebody") + 0.4, T)
    at = n + (alt - n) * k
    f, m = view(f, at[0] + dx, at[1] + dy, 1.22)
    f = film(f, i)
    x, y = seen(m, alt)
    ring(f, x, y, p.radius("alt") * m[0, 0] * 1.13, GREEN, 11, ease(word("a14", "flying") - 0.4, word("a14", "flying") + 0.1, T))
    cap(f, T, starts("a14") - 0.05, word("a14", "everybody") - 0.05, "When something breaks,", 930, 112)
    cap(f, T, word("a14", "everybody") - 0.05, word("a14", "thats") - 0.05, "everybody looks at it.", 930, 112)
    cap(f, T, word("a14", "thats") - 0.05, word("a14", "somebody") - 0.05, "That’s the trap.", 930, 124, YELLOW)
    cap(f, T, word("a14", "somebody") - 0.05, 99, "Somebody has to keep flying.", 930, 112)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 1, shut=b)


# ---------------------------------------------------------------- 2: listen
def card2(T, a, b, i):
    return number(T, (T - starts("o1")) / (starts("f5") - starts("o1")), 2, "LISTEN")


CALLS = ((0.55, 0.14, 9.04), (10.15, 9.46, 11.96))  # when a call starts after b1, and which part of the recording it is
CHUNKS = (("1907, maintain 150.", 0.16, 2.80), ("Identified traffic, 12 o’clock,", 2.88, 4.68), ("reciprocal,", 4.72, 5.48), ("Saudia Boeing 747,", 5.52, 7.16),
          ("14 miles.", 7.20, 8.02), ("Report in sight.", 8.08, 9.04), ("Traffic in 13 miles,", 9.47, 10.60), ("level 140.", 10.64, 11.96))  # words of the recording


def on_air(T: float, after: str = "b1") -> float:
    """The second of the recording that is heard at T, or -1. The calls come after line `after`."""
    t = T - ends(after)
    return next((t - at + p for at, p, q in CALLS if at <= t < at + q - p), -1.0)


def listen(T, a, b, i):
    ids = ("b1",)
    p, (dx, dy) = room("radio"), sway(T)
    s = on_air(T)
    n = next((c for c in CHUNKS if c[1] <= s < c[2]), None)
    f = p.lit(call=1.0 if s >= 0 else 0.0)
    p.display(f, "freq", "DELHI", (0.10, 0.62, 1.0))
    p.display(f, "sel", "? ? ?", (0.60, 0.95, 0.60), 0.70, 0.55 + 0.25 * math.sin(T * 3))
    k = ease(ends("b1") - 0.6, ends("b1") + 0.4, T)
    c = np.array([p.w / 2, p.h / 2])
    at = c + (p.middle("freq") + (0, -0.16 * p.h) - c) * 0.55 * k
    f, m = view(f, at[0] + dx, at[1] + dy, 1.0 + 0.16 * k)
    f = dim(film(f, i), 0.18 * k)
    cap(f, T, starts("b1") - 0.05, word("b1", "youre") - 0.05, "This time, just listen.", 200, 124, YELLOW, 960)
    cap(f, T, word("b1", "youre") - 0.05, word("b1", "its") - 0.05, "You’re flying to Delhi.", 200, 112, WHITE, 960)
    cap(f, T, word("b1", "its") - 0.05, word("b1", "and") - 0.05, "It’s dark.", 200, 112, WHITE, 960)
    cap(f, T, word("b1", "and") - 0.05, ends("b1") + 0.2, "The controller calls you.", 200, 112, WHITE, 960)
    if n:
        k = ease(n[1], n[1] + 0.10, s)
        write(f, n[0], 960, 200, 118, IVORY, k)
        for j in range(3):  # sound that comes out of the lamp
            r = 40 + ((T * 1.6 + j / 3) % 1) * 130
            x, y = seen(m, p.middle("call"))
            ring(f, x, y, r, (0.10, 0.62, 1.0), 5, 1.0, 0.5 * (1 - (r - 40) / 130), 3 + j)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 2, opens=True)


def howhigh(T, a, b, i):
    p, (dx, dy) = room("radio"), sway(T)
    f = p.lit()
    p.display(f, "freq", "DELHI", (0.10, 0.62, 1.0))
    p.display(f, "sel", "? ? ?", (0.60, 0.95, 0.60), 0.70)
    f, m = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.05)
    f = film(f, i)
    t = word("b2", "one") - 0.05
    if T < t:
        f = dim(f, 0.35)
        cap(f, T, starts("b2") - 0.05, word("b2", "how") - 0.05, "Quick!", 580, 200, YELLOW)
        cap(f, T, word("b2", "how") - 0.05, t, "How high should you fly?", 580, 150)
    else:
        f = choose(f, T, t, "150", "140", title="How high should you fly?", sec=b - t - 0.6)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 2)


def meeting(T, a, b, i):
    ids = ("b3",)
    t, u, v = word("b3", "one", 1) - 0.15, word("b3", "and") + 0.1, word("b3", "into") + 0.12
    if T < t:
        p = room("radio")
        f = p.lit()
        p.display(f, "sel", "15 000", (0.45, 0.95, 0.50), 0.66)
        f, _ = view(f, p.w / 2, p.h / 2, 1.05)
        f = choose(film(f, i), T, -1, "150", "140", 0, starts("b3") + 0.1, title="How high should you fly?")
        tag(f, "Reconstruction")
    elif T >= v:
        f = np.zeros((H, W, 3), np.uint8)
    else:
        f = film(sky(), i, 0.4)
        hi, lo = 400, 700
        for y, s, n in ((hi, "150", "15,000 feet"), (lo, "140", "14,000 feet")):
            line(f, [(130, y + 34), (W - 130, y + 34)], (0.36, 0.32, 0.28), 3)
            write(f, s, 150, y - 20, 84, WHITE, an="l")
            write(f, n, 290, y - 22, 34, GREY, an="l", face=LABEL)
        q = clamp((T - t) / (v - t))
        k = ease(u, v, T)
        x0, x1 = 620 + 175 * q, W - 250 - 545 * q
        aeroplane(f, x1, lo, 330, 0, (0.55, 0.62, 0.98), left=True)
        write(f, "the other plane", x1 + 30, lo + 110, 46, (0.60, 0.68, 1.0))
        y = hi + (lo - hi) * k**1.3
        aeroplane(f, x0, y, 330, -9 * math.sin(math.pi * clamp(k * 1.05)), WHITE)
        write(f, "you", x0 - 20, y - 66, 60, YELLOW)
    return edge(f, T, "o1", "f5", 2)


SAID = (("DELHI", "Maintain 150. Identified traffic 12 o’clock,"), ("", "reciprocal, Saudia Boeing 747, 14 miles."), ("", "Report in sight."), ("DELHI", "Traffic in 13 miles, level 140."))


def transcript(f, x, y, al=1.0, fade=0.0, keep=0.0, size=58) -> dict[str, tuple[float, float]]:
    """The two calls in the words of the tape. `fade` lets everything but the numbers go, `keep` everything but the last one."""
    at = {}
    for j, (who, s) in enumerate(SAID):
        yy, xx = y + j * size * 1.42 + (size * 0.5 if j == 3 else 0), x
        if who:
            write(f, who, x - 30, yy - 4, 28, (0.25, 0.70, 1.0), al * (1 - fade), "r", face=LABEL)
        for w in s.split(" "):
            n = w.strip(".,")
            num = n in ("150", "140")
            v = al * (1.0 if n == "140" else (1 - keep) if num else (1 - 0.86 * fade))
            write(f, w, xx, yy, size, YELLOW if num and fade > 0.3 else IVORY, v, "l")
            if num:
                at[n] = (xx + width(n, size) / 2, yy - size * 0.34)
            xx += width(w + " ", size)
    return at


def tape(T, a, b, i):
    """What was said, and what the aeroplane did."""
    f = film(dark(), i, 0.4)
    k = ease(0, 0.25, T)
    write(f, "Delhi, 12 November 1996", 150, 215, 84, WHITE, ease(word("b4", "twelfth") - 0.4, word("b4", "twelfth") - 0.1, T), "l")
    at = transcript(f, 270, 400, k, size=62)
    t0, t1, t2 = word("b4", "crew"), word("b4", "and"), word("b4", "down")
    ring(f, *at["150"], 66, GREEN, 7, ease(t0 + 0.7, t0 + 1.2, T))
    ring(f, *at["140"], 66, RED, 7, ease(word("b4", "one", 1) - 0.1, word("b4", "one", 1) + 0.4, T))
    x0, x1, y0, y1 = 1380, 1790, 420, 660  # the height of the aeroplane, beside it
    g = ease(t0 - 0.5, t0, T)
    for y, s in ((y0, "150"), (y1, "140")):
        line(f, [(x0, y), (x1, y)], (0.40, 0.40, 0.40), 2, g)
        write(f, s, x0 - 16, y + 18, 50, WHITE, g, "r")
    q = max(0.0, 0.50 * ease(t0, t0 + 1.7, T) + 0.18 * ease(t0 + 1.7, t1 + 0.2, T) + 0.32 * ease(t2 - 0.2, t2 + 1.2, T))
    p = np.float32([(x0 + 10, y0 - 170), (x0 + 130, y0 - 24), (x0 + 175, y0), (x0 + 270, y0), (x0 + 310, y0 + 24), (x0 + 395, y1)])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] / np.sum(np.hypot(*np.diff(p, axis=0).T))
    if q > 0.01:
        s = np.linspace(0, q, 60)
        c = np.stack([np.interp(s, d, p[:, j]) for j in (0, 1)], 1)
        line(f, c, YELLOW, 7)
        aeroplane(f, *c[-1], 110, -14 if q < 0.45 or q > 0.72 else 0, WHITE)
    label(f, "The words as India’s authorities released them the next day (UPI). The height is a sketch", y=984)
    return edge(f, T, "o1", "f5", 2)


def dadri(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    write(f, "349", W / 2, 560, 300, WHITE, ease(starts("b5"), starts("b5") + 0.5, T))
    write(f, "people died near Charkhi Dadri, west of Delhi.", W / 2, 690, 64, WHITE, ease(word("b5", "people"), word("b5", "people") + 0.4, T))
    label(f, "The worst collision in the air that there has ever been", y=800, al=ease(word("b5", "there"), word("b5", "there") + 0.4, T), size=36)
    return edge(f, T, "o1", "f5", 2)


def heard(T, a, b, i):
    """First as somebody hears it who knows little English, then as everybody does."""
    f = film(dark(), i, 0.4)
    weak, back, last = word("b6", "too") - 0.4, starts("b7") + 0.1, word("b7", "because") + 0.2
    fade = max(ease(weak, weak + 0.7, T) * (1 - ease(back, back + 0.5, T)), ease(last, last + 0.8, T))
    keep = ease(last + 0.2, last + 1.0, T)
    at = transcript(f, 420, 430, ease(0, 0.2, T), fade, keep, 74)
    cap(f, T, starts("b6"), back, "The inquiry: their English was too weak.", 230, 84)
    cap(f, T, back, word("b7", "so") - 0.05, "But you understood every word.", 230, 96, YELLOW)
    cap(f, T, word("b7", "so") - 0.05, last, "So why did 140 feel right?", 230, 96)
    cap(f, T, last, 99, "It was the last number you heard.", 230, 96, YELLOW)
    ring(f, *at["140"], 86, YELLOW, 9, ease(last + 0.5, last + 1.0, T))
    label(f, "Court of Inquiry, 1997", al=1 - ease(back, back + 0.3, T))
    return edge(f, T, "o1", "f5", 2)


def lesson2(T, a, b, i):
    p, (dx, dy) = room("radio"), sway(T)
    t = word("b8", "say") - 0.05
    f = p.lit(call=1.0 if T > t else 0.0)
    p.display(f, "freq", "DELHI", (0.10, 0.62, 1.0))
    p.display(f, "sel", "15 000", (0.45, 0.95, 0.50), 0.66, ease(t, t + 0.3, T))
    f, _ = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.04)
    f = dim(film(f, i), 0.45)
    cap(f, T, starts("b8") - 0.05, t, "Before you act on a number,", 580, 130)
    cap(f, T, t, 99, "say it back.", 600, 210, YELLOW)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 2, shut=b)


# ---------------------------------------------------------------- 3: trust
def card3(T, a, b, i):
    return number(T, (T - starts("o1")) / (starts("f5") - starts("o1")), 3, "TRUST")


def pressing() -> float:
    return word("c1", "close") + 0.05


def trust(T, a, b, i):
    ids = ("c1", "c2")
    t, q = pressing(), word("c2", "is") - 0.05
    p = room("pressed" if t <= T < t + 0.42 else "valve")
    on_ = clamp(1 - (T - t - 0.10) / 0.16)
    f = room("valve").lit(valve=on_) if p.name == "valve" else p.lit()
    if p.name == "pressed" and on_ > 0:  # the lamp's light was rendered once, for the panel with the button up
        f = cv2.addWeighted(f, 1 - on_, cv2.resize(room("valve").lit(valve=1.0), (f.shape[1], f.shape[0])), on_, 0)
    k = 0.10 * T / b
    f, m = view(f, p.w / 2, p.h * (0.5 + 0.02 * k), 1.02 + k)
    f = film(f, i)
    cap(f, T, starts("c1") - 0.05, word("c1", "the") - 0.05, "This one is easy.", 975, 104, YELLOW)
    cap(f, T, word("c1", "the") - 0.05, word("c1", "press") - 0.40, "Light on: the valve is open.", 975, 104)
    cap(f, T, word("c1", "press") - 0.40, starts("c2") - 0.05, "I press CLOSE.", 975, 104)
    cap(f, T, starts("c2") - 0.05, q, "The light goes off.", 975, 104)
    x, y = seen(m, p.middle("close"))
    ring(f, x, y, 118, YELLOW, 9, ease(word("c1", "press") - 0.4, word("c1", "press") + 0.1, T), 1 - ease(t + 0.5, t + 0.8, T))
    if T >= q:
        f = choose(f, T, q, "OPEN", "CLOSED", title="So, is the valve…", sec=b - q - 0.6)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 3, opens=True)


def controlroom(T, a, b, i):
    t = word("c3", "thats") - 0.2
    k = ease(0, b + 0.3, T)
    cx, cy, wide = 1660 - 330 * k, 1010 - 150 * k, 900 + 1500 * k
    f = foot(film(photo("controlroom", cx, cy, wide, 0.93), i), 330)
    cap(f, T, starts("c3") - 0.05, word("c3", "youre") - 0.05, "You said “closed”?", 930, 112)
    cap(f, T, word("c3", "youre") - 0.05, t, "You’re in good company.", 930, 112)
    label(f, "Real photograph: the control room of Three Mile Island 2, with an inspector. U.S. National Archives", al=ease(t, t + 0.3, T))
    return edge(f, T, "o1", "f5", 3)


BLUE, HOT, STEEL = (0.90, 0.62, 0.22), (0.16, 0.50, 1.0), (0.74, 0.76, 0.76)


PLANT = {"vessel": (1320, 420, 1700, 880), "pipe": [(1510, 420), (1510, 250), (700, 250), (700, 420)], "valve": (1060, 250), "board": (170, 300, 500, 860), "fall": 330, "note": (0, 120)}


def plant(f, T, level: float = 0.0, melt: float = 0.0, flow: float = 0.0, missing: float = 0.0, al: float = 1.0, at: dict = PLANT) -> None:
    """The lamp, the button, the valve and the reactor, in as few lines as possible. `level`: how much of the water is gone."""
    x0, y0, x1, y1 = at["vessel"]
    top = y0 + 50 + (y1 - y0 - 170) * level
    box(f, x0, y0, x1, y1, (0.10, 0.09, 0.08), al, 60)
    wave = [(x, top + 5 * math.sin(x * 0.05 + T * 3)) for x in np.linspace(x0 + 8, x1 - 8, 30)]
    pool = f.copy()
    cv2.fillPoly(pool, [np.round(np.float32([*wave, (x1 - 8, y1 - 50), (x1 - 50, y1 - 8), (x0 + 50, y1 - 8), (x0 + 8, y1 - 50)]) * 16).astype(np.int32)], tuple(255 * c for c in BLUE), cv2.LINE_AA, 4)
    cv2.addWeighted(pool, 0.55 * al, f, 1 - 0.55 * al, 0, f)
    head, half, hot = y0 + 140, y0 + 260, clamp((top - y0 - 140) / 120) * melt
    for j in range(9):  # the fuel: its upper half stands in steam as soon as the water is low enough
        x = x0 + 70 + j * (x1 - x0 - 140) / 8
        sag = 70 * melt * (0.5 + 0.5 * math.sin(j * 2.3))
        line(f, [(x, head + sag), (x + 8 * melt * math.sin(j * 1.7), half)], tuple(np.array(STEEL) * (1 - hot) + np.array(HOT) * hot), 13, al)
        line(f, [(x, half), (x, y1 - 50)], STEEL, 13, al)
    box(f, x0, y0, x1, y1, BLACK, 0.0, 60, tuple(q * al for q in IVORY), 7)
    pipe, (vx, vy) = at["pipe"], at["valve"]
    line(f, pipe, tuple(q * al for q in IVORY), 30)
    line(f, pipe, (0.09, 0.09, 0.09), 18)
    if flow > 0:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.float32(pipe), axis=0).T))]
        line(f, pipe, tuple(np.array(BLUE) * 0.75), 16, flow)
        for j in range(26):
            s = ((j / 26 + T * 0.35) % 1) * d[-1]
            disc(f, float(np.interp(s, d, [p[0] for p in pipe])), float(np.interp(s, d, [p[1] for p in pipe])), 6, (1.0, 0.86, 0.62), flow)
        for j in range(16):
            q = (j / 16 + T * 0.9) % 1
            disc(f, pipe[-1][0] + 26 * math.sin(j * 2.6) * (0.3 + q), pipe[-1][1] + 4 + at["fall"] * q * q, 9 * (1 - 0.5 * q), BLUE, flow * (1 - q))
    for s in (-1, 1):
        cv2.fillPoly(f, [np.int32([(vx, vy), (vx + s * 62, vy - 42), (vx + s * 62, vy + 42)])], tuple(255 * q * al for q in IVORY), cv2.LINE_AA)
    write(f, "VALVE", vx, vy - 72, 54, WHITE, al)
    bx0, by0, bx1, by1 = at["board"]
    cx, lamp_, key = (bx0 + bx1) / 2, by0 + 130, by1 - 135
    box(f, bx0, by0, bx1, by1, (0.075, 0.075, 0.075), al, 18, (0.45 * al,) * 3, 3)
    disc(f, cx, lamp_, 58, (0.10, 0.07, 0.30), al)
    ring(f, cx, lamp_, 60, (0.55, 0.55, 0.55), 5, 1, al)
    box(f, cx - 100, key - 65, cx + 100, key + 65, (0.10, 0.34, 0.12), al, 16)
    write(f, "CLOSE", cx, key + 25, 66, WHITE, al)
    line(f, [(cx, key - 75), (cx, lamp_ + 70)], (0.45, 0.80, 0.98), 5, 0.8 * al)
    if missing > 0:  # what everybody took for granted
        p, q = np.float32((cx + 85, lamp_ - 15)), np.float32((vx - 85, vy + 26))
        n = max(4, int(np.linalg.norm(q - p) / 41))
        for j in range(int(n * missing)):
            line(f, [p + (q - p) * j / n, p + (q - p) * (j + 0.55) / n], RED, 6)
        mid = p + (q - p) * 0.5
        write(f, "no wire", mid[0] + at["note"][0], mid[1] + at["note"][1], 60, RED, ease(0.75, 1.0, missing))


def nowire(T, a, b, i):
    t = word("c4", "it") - 0.15
    if T < t:
        f = film(dark(), i, 0.4)
        plant(f, T, missing=ease(word("c4", "knew"), word("c4", "valve") + 0.2, T), al=ease(0, 0.25, T))
        cap(f, T, starts("c4"), 99, "The light never knew.", 975, 100, YELLOW, 960)
    else:
        f = film(desk(), i, 0.4)
        k = ease(t, t + 0.2, T)
        quote(f, "page28", (14, 206, 1130, 300), [(262, 208, 1104, 238), (22, 240, 692, 270)], 1560, W / 2, 470 + 20 * (1 - k), T, t + 0.4, 0.75, k, -0.5)
        cap(f, T, word("c4", "order") - 0.1, 99, "It showed the order. Not the valve.", 800, 104, YELLOW)
        label(f, "Real page: President’s Commission on the Accident at Three Mile Island, 1979, page 28", y=984)
    return edge(f, T, "o1", "f5", 3)


def core(T, a, b, i):
    f = film(dark(), i, 0.4)
    w = ease(word("c5", "for"), word("c5", "melted") - 0.2, T)
    plant(f, T, level=0.78 * w, melt=ease(word("c5", "half"), word("c5", "melted") + 0.5, T), flow=ease(word("c5", "stuck") - 0.2, word("c5", "stuck") + 0.3, T))
    write(f, "STUCK OPEN", 1060, 352, 60, RED, ease(word("c5", "stuck") - 0.1, word("c5", "stuck") + 0.2, T))
    cap(f, T, word("c5", "more"), word("c5", "half") - 0.1, "more than 2 hours", 975, 96, x=900)
    cap(f, T, word("c5", "half") - 0.1, 99, "Half of the core melted.", 975, 96, HOT, x=900)
    label(f, "Simplified drawing", 1800, 984, 0.8, "r", 26)
    return edge(f, T, "o1", "f5", 3)


def island(T, a, b, i):
    f = film(desk(), i, 0.4)
    k = ease(0, b, T)
    im = sheet("covertmi", 1060)
    paper(f, im, 610, 560 - 210 * k + 60, turn=-1.5, scale=0.98 + 0.05 * k)
    label(f, "Real page: the cover of the Commission’s report", 1515, 984, size=26)
    cap(f, T, starts("c6"), 99, "28 March 1979", 380, 110, x=1515)
    cap(f, T, word("c6", "nobody") - 0.05, 99, "Nobody was killed.", 530, 84, x=1515)
    cap(f, T, word("c6", "nuclear") - 0.05, 99, "The worst accident in", 690, 62, x=1515)
    cap(f, T, word("c6", "nuclear") - 0.05, 99, "a U.S. nuclear plant", 765, 62, x=1515)
    return edge(f, T, "o1", "f5", 3)


def phone(T, a, b, i):
    f = film(dark(), i, 0.4)
    k, s, d = ease(starts("c7"), starts("c7") + 0.25, T), word("c7", "sent") - 0.1, word("c7", "and") - 0.1
    if T < d:
        box(f, 560, 330, 1360, 560, (0.45, 0.30, 0.14), k, 46)
        write(f, "Please close the valve.", 960, 465, 82, WHITE, k, shadow=0)
        write(f, "Sent", 1330, 640, 60, GREEN, ease(s, s + 0.2, T), "r")
        x = ease(word("c7", "read") - 0.15, word("c7", "read") + 0.15, T)
        write(f, "Read", 1130, 640, 60, (0.42, 0.42, 0.42), ease(word("c7", "doesnt"), word("c7", "doesnt") + 0.2, T), "r")
        if x > 0:
            line(f, [(1010, 620), (1010 + 130 * x, 620)], RED, 9)
        cap(f, T, s, 99, "Sent isn’t read.", 850, 124, YELLOW)
    else:
        q = ease(d, d + 0.2, T)
        box(f, 610, 380, 740, 510, (0.09, 0.09, 0.09), q, 22, GREEN, 8)
        write(f, "Close the valve", 800, 480, 110, WHITE, q, "l")
        c = ease(word("c7", "pressed") - 0.2, word("c7", "pressed") + 0.1, T)
        if c > 0:
            line(f, [(638, 446), (668, 478), (668 + 48 * c, 478 - 72 * c)], GREEN, 15)
        cap(f, T, d, 99, "Somebody pressed “done”.", 850, 124, YELLOW)
    return edge(f, T, "o1", "f5", 3, shut=b)


# ---------------------------------------------------------------- 4: fix it
def card4(T, a, b, i):
    return number(T, (T - starts("o1")) / (starts("f5") - starts("o1")), 4, "FIX IT")


def engines(T: float, right: float = 1.0, rough: float = 1.0, name: str = "engines") -> tuple[Panel, np.ndarray]:
    """The engine panel. `right`: how much the right engine still gives. The left one's small needle stands at its end the whole time."""
    p = room(name)
    f = p.lit()
    j = lambda q, k: k * (0.6 * math.sin(T * 23 + q) + 0.4 * math.sin(T * 37 + 2 * q))
    at = lambda share: 210 - 240 * share  # a dial of this panel: nought at 210 degrees, its end at -30
    for n, left, r in (("n1", 0.93, 0.95), ("egt", 0.82, 0.74), ("n2", 0.94, 0.96)):
        p.needle(f, n + "l", at(left + j(1, 0.022 * rough) - (0.03 if n == "n1" else 0)), 400, 17)
        p.needle(f, n + "r", at(0.02 + (r - 0.02) * right + j(5, 0.006 * rough * right)), 400, 17)
    p.needle(f, "vibl", at(1.0), 400, 26, tail=60)
    p.needle(f, "vibr", at(0.14 * right + 0.02 + j(3, 0.02 * rough)), 400, 26, tail=60)
    return p, f


def beside(f, T, a, b, *lines, col=WHITE, size=86) -> None:
    """Words of the engine test, to the right of the gauges: nothing may stand in front of the small ones at the foot of the panel."""
    if a <= T < b:
        k = ease(a, a + 0.13, T)
        for j, s in enumerate(lines):
            write(f, s, 1492, 560 + (j - (len(lines) - 1) / 2) * size * 1.12, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


def rattle(T: float, k: float) -> tuple[float, float, float]:
    """A whole aeroplane shaking: fast, uneven, and more up and down than sideways."""
    s = lambda a, b, c: 0.5 * math.sin(T * a) + 0.3 * math.sin(T * b + 1) + 0.2 * math.sin(T * c + 2)
    return 7 * k * s(71, 47, 113), 12 * k * s(63, 89, 131), 0.28 * k * s(53, 77, 101)


def shaking(T, a, b, i):
    ids = ("d1", "d2")
    p, f = engines(T)
    q = word("d2", "so") - 0.1
    dx, dy, turn = rattle(T, 1.0 if T < q else 0.6)
    f, _ = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.05, turn)
    f = film(smoke(f, T, 0.30 + 0.35 * ease(word("d1", "smoke") - 0.6, word("d1", "smoke") + 0.6, T)), i)
    beside(f, T, starts("d1") - 0.05, word("d1", "one") - 0.05, "You’re flying", "again.")
    beside(f, T, word("d1", "one") - 0.05, word("d1", "the") - 0.05, "One engine", "is coming", "apart.", col=YELLOW)
    beside(f, T, word("d1", "the") - 0.05, word("d1", "smoke") - 0.25, "Everything", "shakes.")
    beside(f, T, word("d1", "smoke") - 0.25, starts("d2") - 0.05, "Smoke.", size=120)
    beside(f, T, starts("d2") - 0.05, word("d2", "mostly") - 0.1, "The air in", "the cabin", "comes …")
    beside(f, T, word("d2", "mostly") - 0.1, q, "… mostly", "from the", "RIGHT engine.", col=YELLOW)
    if T >= q:
        f = choose(f, T, q, "LEFT", "RIGHT", title="Which engine do you shut down?", sec=b - q - 0.6)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 4, opens=True)


def rightoff(T, a, b, i):
    t = word("d3", "took")
    r = 1 - ease(t, t + 1.8, T)
    p, f = engines(T, r, 0.15 + 0.85 * r)
    dx, dy, turn = rattle(T, 1 - ease(t + 0.4, word("d3", "stops") + 0.1, T))
    sx, sy = sway(T, 0.7)
    f, m = view(f, p.w / 2 + dx + sx, p.h / 2 + dy + sy, 1.05, turn)
    f = film(smoke(f, T, 0.65 - 0.50 * ease(word("d3", "smoke") - 0.5, b, T)), i)
    beside(f, T, starts("d3") - 0.05, word("d3", "shaking") - 0.15, "You shut", "down the", "RIGHT one.")
    beside(f, T, word("d3", "shaking") - 0.15, word("d3", "smoke") - 0.35, "The shaking", "stops!", col=GREEN)
    beside(f, T, word("d3", "smoke") - 0.35, word("d3", "so") - 0.05, "The smoke", "gets thinner.", col=GREEN)
    beside(f, T, word("d3", "so") - 0.05, 99, "So, were", "you right?", size=110)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 4)


def goodone(T, a, b, i):
    p, f = engines(T, 0.0, 0.15)
    dx, dy = sway(T, 0.7)
    f, m = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.05)
    f = dim(film(smoke(f, T, 0.12), i), 0.55)
    cap(f, T, starts("d4") - 0.05, word("d4", "youve") - 0.05, "No.", 600, 260, RED)
    cap(f, T, word("d4", "youve") - 0.05, 99, "You shut down the good one.", 590, 140)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 4)


DIAL_L, DIAL_R = (878, 800), (1080, 800)  # the two small gauges in the photograph of the display


def smallneedle(T, a, b, i):
    """The investigators' own photographs: the whole cockpit, then the display, then the gauge."""
    ids = ("d5",)
    t1, t2, t3 = word("d5", "and") - 0.25, word("d5", "whole") - 0.15, word("d5", "at") - 0.10
    if T < t1:
        p, f = engines(T, 0.0, 0.2)
        dx, dy = sway(T, 0.7)
        f, m = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.05)
        f = film(f, i)
        (x0, y0), (x1, y1) = seen(m, p.middle("n1l")), seen(m, p.middle("n2l"))
        if ease(word("d5", "left") - 0.2, word("d5", "left"), T) > 0.5:
            box(f, min(x0, x1) - 128, y0 - 160, max(x0, x1) + 128, y1 + 122, BLACK, 0.0, 40, RED, 9)
        beside(f, T, starts("d5") - 0.05, 99, "It was", "the LEFT", "engine.", size=110)
        tag(f, "Reconstruction")
    elif T < t2:
        k = ease(t1, t2 + 0.3, T)
        cx, cy, wide = 598 + 62 * k, 640 - 55 * k, 1130 * (330 / 1130) ** k
        f = foot(film(photo("cockpit", cx, cy, wide, 0.95), i), 330)
        cap(f, T, t1 + 0.1, 99, "It was on the panel", 900, 112)
        label(f, "Real photograph: a cockpit of the same type. AAIB report 4/90, appendix 2")
    elif T < t3:
        t, k = word("d5", "down") - 0.12, ease(t2, t3 + 0.2, T)
        cx, cy, wide = 616 + 240 * k, 650 + 140 * k, 1230 - 420 * k
        f = foot(film(photo("display", cx, cy, wide), i), 330)
        x, y = on(cx, cy, wide, *DIAL_L)
        ring(f, x, y, 82 * W / wide, YELLOW, 10, ease(t, t + 0.45, T))
        cap(f, T, t2, t, "the whole time.", 900, 112)
        cap(f, T, t, word("d5", "needle") - 0.35, "Down here.", 900, 124, YELLOW)
        cap(f, T, word("d5", "needle") - 0.35, 99, "The needle of the left engine …", 900, 100)
        label(f, "Real photograph of the display. AAIB report 4/90, appendix 2, figure 3")
    else:
        p, (dx, dy) = room("small"), sway(T, 0.6)
        f = p.lit()
        up = ease(t3 + 0.05, t3 + 0.75, T)
        p.needle(f, "vibl", 210 - 240 * (0.2 + 0.8 * up) + 0.8 * math.sin(T * 41), 400, 22, tail=70)
        p.needle(f, "vibr", 210 - 240 * 0.12, 400, 22, tail=70)
        f, m = view(f, p.w * 0.5 + dx, p.h * 0.57 + dy, 1.08 + 0.05 * (T - t3) / (b - t3))
        f = film(f, i)
        x, y = seen(m, p.middle("vibl"))
        ring(f, x, y, p.radius("vibl") * m[0, 0] * 1.22, YELLOW, 11, ease(t3 + 0.9, t3 + 1.4, T))
        cap(f, T, t3 + 0.02, word("d5", "about") - 0.4, "… at its maximum …", 950, 112)
        cap(f, T, word("d5", "about") - 0.4, word("d5", "and", 1) - 0.05, "… for about 3 minutes.", 950, 112)
        cap(f, T, word("d5", "and", 1) - 0.05, 99, "Neither pilot noticed it.", 950, 112, YELLOW)
        tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 4)


def kegworth(T, a, b, i):
    ids = ("d6",)
    t = word("d6", "and") - 0.2
    if T < t:
        f = film(desk(), i, 0.4)
        z = 1 + 0.03 * T / t
        paper(f, sheet("coveraaib", 540), 385, 500, turn=-2.5, scale=z)
        k = ease(word("d6", "england") + 0.3, word("d6", "england") + 0.7, T)
        paper(f, sheet("blade", 1060, (0.0, 0.235, 1.0, 0.455)), 1270, 620 + 30 * (1 - k), turn=1.0, al=k, scale=z)
        write(f, "8 January 1989", 1270, 260, 110, WHITE, ease(word("d6", "eighth") - 0.4, word("d6", "eighth"), T))
        write(f, "England", 1270, 350, 66, WHITE, ease(word("d6", "england") - 0.2, word("d6", "england") + 0.1, T))
        label(f, "Real photograph: the broken fan blade of the left engine. AAIB report 4/90, appendix 1", 1270, 984, k, size=28)
    else:
        f = film(sky(), i, 0.4)
        g, x1 = 800, 1420
        line(f, [(60, g), (W - 60, g)], (0.34, 0.34, 0.32), 5)
        box(f, x1, g - 5, W - 60, g + 9, (0.80, 0.80, 0.78), 1.0, 3)
        write(f, "runway", x1 + 210, g + 72, 54, GREY)
        q = ease(t, word("d6", "gave") + 0.4, T)
        fall = ease(word("d6", "gave") - 0.3, b + 0.3, T)
        for j in range(24):
            s = j / 23
            if s < q:
                disc(f, 200 + 1010 * s, 330 + 350 * s, 4, GREY, 0.7)
        aeroplane(f, 200 + 1010 * q + 40 * fall, 330 + 350 * q + 60 * fall, 270, -4 + 9 * fall, WHITE)
        cap(f, T, word("d6", "left") - 0.05, 99, "The left engine gave up.", 960, 104)
        label(f, "Sketch, not to scale", 1800, 984, 0.8, "r", 26)
    return edge(f, T, "o1", "f5", 4)


def dead47(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    write(f, "47 people died.", W / 2, 590, 150, WHITE, ease(starts("d7"), starts("d7") + 0.4, T))
    return edge(f, T, "o1", "f5", 4)


def lesson4(T, a, b, i):
    p, f = engines(T, 0.0, 0.15)
    dx, dy = sway(T, 0.7)
    f, _ = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.10)
    f = dim(film(f, i), 0.66)
    t = word("d8", "doesnt") - 0.05
    write(f, "“It stopped”", W / 2, 470, 170, WHITE, ease(starts("d8") - 0.05, starts("d8") + 0.1, T))
    write(f, "is not", W / 2, 600, 92, GREY, ease(t, t + 0.15, T))
    write(f, "“I fixed it”.", W / 2, 780, 170, YELLOW, ease(word("d8", "fixed") - 0.25, word("d8", "fixed") - 0.1, T))
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 4, shut=b)


# ---------------------------------------------------------------- 5: the alarm
def card5(T, a, b, i):
    return number(T, (T - starts("o1")) / (starts("f5") - starts("o1")), 5, "ALARM")


def horizon(p: Panel, f: np.ndarray, pitch: float, roll: float) -> None:
    """The artificial horizon of the stall panel: sky, ground, lines every ten degrees, and the small aeroplane that stands still."""
    n = 700
    y = np.arange(n, dtype=np.float32)[:, None] - n / 2 - pitch * 11
    im = np.where(np.repeat(y, n, 1)[..., None] < 0, np.float32([120, 62, 20]), np.float32([22, 38, 66])).astype(np.uint8)
    for d in range(-60, 61, 10):
        q, half = n / 2 + pitch * 11 - d * 11, 150 if d == 0 else 95
        if -50 < q < n + 50:
            line(im, [(n / 2 - (n if d == 0 else half), q), (n / 2 + (n if d == 0 else half), q)], (0.90, 0.92, 0.92), 7 if d == 0 else 5)
            if d:
                write(im, str(abs(d)), n / 2 + half + 42, q + 13, 38, (0.90, 0.92, 0.92), face=DIAL, shadow=0)
    im = cv2.warpAffine(im, cv2.getRotationMatrix2D((n / 2, n / 2), roll, 1), (n, n), borderMode=cv2.BORDER_REPLICATE)
    for s in (-1, 1):
        line(im, [(n / 2 + s * 60, n / 2), (n / 2 + s * 200, n / 2)], (0.10, 0.70, 1.0), 14)
        line(im, [(n / 2 + s * 60, n / 2), (n / 2 + s * 60, n / 2 + 26)], (0.10, 0.70, 1.0), 14)
    disc(im, n / 2, n / 2, 11, (0.10, 0.70, 1.0))
    mask = np.zeros((n, n), np.uint8)
    cv2.circle(mask, (n // 2, n // 2), int(n * 0.455), 255, -1, cv2.LINE_AA)
    shade = np.clip(1.12 - 0.55 * (np.hypot(*(np.mgrid[0:n, 0:n] - n / 2)) / (n * 0.5)) ** 2.4, 0, 1)[..., None]
    p.lay(f, (im * shade).astype(np.uint8), mask, p.marks["ball"])


def stallroom(T: float, loud: float, pitch: float, roll: float, high: float, speed: float, name: str = "stall") -> tuple[Panel, np.ndarray]:
    """`loud`: whether the alarm shouts. Height in feet, speed in knots."""
    p = room(name)
    blink = loud * (1.0 if (T * 2.6) % 1 < 0.62 else 0.25)
    f = p.lit(stallglow=blink)
    horizon(p, f, pitch, roll)
    p.display(f, "stall", "STALL", (0.30, 0.34, 1.0), 0.80, 0.10 + 0.90 * blink, (0.01, 0.01, 0.02 + 0.10 * blink))
    p.needle(f, "alt", 225 - high / 40000 * 270)
    p.needle(f, "air", 90 - (speed - 60) / 400 * 330)
    return p, f


def stick(f, x, y, k, size=1.0, al=1.0) -> None:
    """A side stick from the side: k = 1 pushed forward, -1 pulled back."""
    a = math.radians(24 * k)
    box(f, x - 120 * size, y + 96 * size, x + 120 * size, y + 150 * size, (0.13, 0.13, 0.13), al, 14, (0.5, 0.5, 0.5), 3)
    tip = (x + 190 * size * math.sin(a), y + 100 * size - 190 * size * math.cos(a))
    line(f, [(x, y + 100 * size), tip], (0.60, 0.60, 0.60), 26 * size, al)
    line(f, [(x + 95 * size * math.sin(a), y + 100 * size - 95 * size * math.cos(a)), tip], (0.86, 0.86, 0.86), 44 * size, al)
    if abs(k) > 0.05:
        s = 1 if k > 0 else -1
        arrow(f, (x + s * 70 * size, y - 150 * size), (x + s * 220 * size, y - 150 * size), YELLOW, 11 * size, al * abs(k), 0.0, 40 * size)


def pushing(T: float) -> float:
    """Where the stick is while he explains it: forward, back, and in the middle."""
    p, q = word("e2", "push"), word("e2", "pull")
    return ease(p, p + 0.4, T) - 2 * ease(q, q + 0.4, T) + ease(ends("e2") + 0.6, ends("e2") + 1.0, T)


def shouting(T, a, b, i):
    ids = ("e1", "e2", "e3")
    k, q = pushing(T), starts("e3") + 0.5
    quiet = ease(word("e2", "back"), word("e2", "back") + 0.12, T) * (1 - ease(ends("e2") + 0.55, ends("e2") + 0.7, T))
    p, f = stallroom(T, 1 - quiet, 14 - 9 * k, 3 * math.sin(T * 0.9), 37500 - 260 * T, 78 + 22 * k)
    dx, dy, turn = rattle(T, 0.22 * (1 - quiet))
    sx, sy = sway(T)
    f, _ = view(f, p.w / 2 + dx + sx, p.h / 2 + dy + sy, 1.04, turn)
    f = film(f, i)
    show = ease(starts("e2") - 0.3, starts("e2"), T)
    if T < q:
        if show > 0:
            box(f, 1330, 92, 1760, 420, (0.05, 0.05, 0.05), 0.80 * show, 24)
            stick(f, 1545, 270, k, 0.74, show)
        cap(f, T, starts("e1") - 0.05, ends("e1") + 1.8, "An alarm shouts at you.", 960, 112, YELLOW)
        cap(f, T, starts("e2") - 0.05, word("e2", "you", 1) - 0.05, "Push: it goes on.", 960, 112)
        cap(f, T, word("e2", "you", 1) - 0.05, starts("e3") - 0.1, "Pull: it stops.", 960, 112, GREEN)
        cap(f, T, starts("e3") - 0.1, q, "So, what do you do?", 960, 112)
    else:
        f = choose(f, T, q, "PUSH", "PULL", title="So, what do you do?", sec=b - q - 0.6)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 5, opens=True)


def falling(T, a, b, i):
    ids = ("e4", "e5")
    k = ease(starts("e5") - 0.6, b, T)
    high = 36000 - 33500 * k
    p, f = stallroom(T, 0.0, 15 + 2 * math.sin(T), 9 * math.sin(T * 0.8), high, 48)
    c, n = np.array([p.w / 2, p.h / 2]), p.middle("alt")
    z = ease(starts("e5") - 0.3, starts("e5") + 0.6, T)
    at, (dx, dy) = c + (n - c) * 0.72 * z, sway(T)
    f, m = view(f, at[0] + dx, at[1] + dy, 1.04 + 0.62 * z)
    f = film(f, i)
    x, y = seen(m, n)
    ring(f, x, y, p.radius("alt") * m[0, 0] * 1.14, YELLOW, 11, ease(starts("e5") + 0.1, starts("e5") + 0.6, T))
    cap(f, T, starts("e4") - 0.05, word("e4", "everybody") - 0.05, "You pull, of course.", 960, 112)
    cap(f, T, word("e4", "everybody") - 0.05, starts("e5") - 0.05, "Everybody wants it to stop.", 960, 112)
    if T >= starts("e5") - 0.05:
        side = np.clip(np.linspace(0.06, 1.35, W // 2, dtype=np.float32), 0, 1)[None, :, None]
        f[:, : W // 2] = (f[:, : W // 2] * (1 - z * (1 - side))).astype(np.uint8)
        write(f, f"{round(high / 100) * 100:,}", 520, 520, 210, WHITE if high > 9000 else RED)
        write(f, "feet, and falling", 520, 620, 76, WHITE if high > 9000 else RED)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 5)


def air_over(f, T, k, x, y, size) -> None:
    """An aeroplane and the air around it. At k = 0 it falls with its nose up and the air no longer follows the wings; at 1 it flies again."""
    deg, y = 26 - 34 * k, y + 12 * math.sin(T * 9) * (1 - k)
    left, right, s_ = x - size * 0.95, x + size * 0.97, size / 760
    for j in range(9):
        base, p = y + (-260 + 78 * j) * s_, []
        for s in np.linspace(0, 1, 26):
            xx = right - (right - left) * s
            yy = base + 250 * s_ * (1 - k) * (1 - s)
            yy -= 46 * s_ * k * math.exp(-(((xx - x) / (260 * s_)) ** 2) - ((base - y) / (150 * s_)) ** 2)
            behind = clamp((x - 60 * s_ - xx) / (240 * s_))
            yy += 34 * s_ * (1 - k) * behind * math.sin(s * 30 + T * 11 + j * 1.9) * math.exp(-(((base - y + 40 * s_) / (190 * s_)) ** 2))
            p.append((xx, yy))
        line(f, p, (0.62, 0.50, 0.36), 4, 0.75)
        disc(f, *p[int((T * 0.55 + j * 0.37) % 1 * 25)], 6, (0.95, 0.82, 0.62))
    aeroplane(f, x, y, size, deg, WHITE)


def wings(T, a, b, i):
    """Why the way out is down."""
    f = film(sky(), i, 0.4)
    t = word("e6", "pushing") - 0.15
    air_over(f, T, ease(t, t + 1.3, T), 960, 470, 760)
    cap(f, T, starts("e6"), t, "The wings don’t carry it any more.", 960, 104)
    cap(f, T, t, 99, "Pushing is the only way out.", 960, 104, GREEN)
    label(f, "Simplified drawing", 1800, 130, 0.8, "r", 26)
    return edge(f, T, "o1", "f5", 5)


def quietroom(T, a, b, i):
    """The machine's own logic, in the same room: below a certain speed it is silent, and every push wakes it up."""
    ids = ("e7",)
    slow, q1, q2 = word("e7", "slowly") - 0.4, word("e7", "goes") - 0.1, word("e7", "each") - 0.1
    again = word("e7", "starts") - 0.1
    push = ease(q2, q2 + 0.5, T)
    speed = 92 - 50 * ease(slow, slow + 1.2, T) + 38 * ease(q2 + 0.3, again, T)
    loud = 1.0 - ease(q1, q1 + 0.12, T) + ease(again, again + 0.12, T)
    p, f = stallroom(T, loud, 15 - 9 * push, 4 * math.sin(T * 0.8), 30000 - 900 * T, speed)
    n = p.middle("air")
    dx, dy = sway(T)
    f, m = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.04)
    f = film(f, i)
    x, y = seen(m, n)
    ring(f, x, y, p.radius("air") * m[0, 0] * 1.13, YELLOW, 10, ease(slow, slow + 0.5, T), 1 - ease(q1 + 0.5, q1 + 0.9, T))
    box(f, 1330, 92, 1760, 420, (0.05, 0.05, 0.05), 0.80, 24)
    stick(f, 1545, 270, push, 0.74)
    cap(f, T, starts("e7"), word("e7", "now") + 0.2, "You’re so slow now", 960, 104)
    cap(f, T, word("e7", "now") + 0.2, q1, "that it doubts its sensors.", 960, 104)
    cap(f, T, q1, q2, "So it goes quiet.", 960, 112, YELLOW)
    cap(f, T, q2, again, "Do the right thing:", 960, 104)
    cap(f, T, again, 99, "it shouts again.", 960, 112, RED)
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 5)


def af447(T, a, b, i):
    """The report says it itself, in two sentences: when the alarm stopped, and what woke it up."""
    ids = ("e8",)
    t = word("e8", "alarm") - 0.3
    u = word("e8", "and", 1) - 0.1
    if T < t:
        f = film(sky(), i, 0.4)
        k = T / t
        for j in range(5):  # a few stars, so that the eye sees it sink
            disc(f, (260, 610, 1180, 1500, 1760)[j], (260, 170, 210, 330, 150)[j] - 26 * k, 2.4, GREY, 0.8)
        aeroplane(f, 960 + 60 * k, 300 + 60 * k, 420, 15 + math.sin(T * 1.3), WHITE)
        write(f, "Air France 447", W / 2, 690, 170, WHITE, ease(word("e8", "air") - 0.1, word("e8", "air") + 0.2, T))
        write(f, "1 June 2009", W / 2, 820, 96, WHITE, ease(word("e8", "first") - 0.2, word("e8", "first") + 0.1, T))
    else:
        f = film(desk(), i, 0.4)
        q = ease(t, t + 0.25, T)
        quote(f, "page23", (10, 34, 1110, 110), [(803, 40, 1100, 69), (18, 78, 703, 107)], 1640, W / 2, 330, T, word("e8", "shouted") - 0.2, 0.9, q, -0.4)
        v = ease(u, u + 0.3, T)
        quote(f, "page23", (10, 394, 1110, 510), [(768, 399, 1100, 428), (18, 437, 110, 466), (218, 475, 653, 504)], 1640, W / 2, 700 + 20 * (1 - v), T, u + 0.2, 0.42, v, 0.4)
        label(f, "Real page: BEA, final report on flight AF 447, July 2012, page 23. The yellow marks are ours", y=960)
    return edge(f, T, "o1", "f5", 5)


def dead228(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    write(f, "228 people died.", W / 2, 590, 150, WHITE, ease(starts("e9"), starts("e9") + 0.4, T))
    return edge(f, T, "o1", "f5", 5)


def lesson5(T, a, b, i):
    p, f = stallroom(T, 0.0, 4, 0, 30000, 160)
    dx, dy = sway(T)
    f, _ = view(f, p.w / 2 + dx, p.h / 2 + dy, 1.08)
    f = dim(film(f, i), 0.62)
    t = word("e10", "isnt") - 0.05
    write(f, "Silence", W / 2, 470, 190, WHITE, ease(starts("e10") - 0.05, starts("e10") + 0.1, T))
    write(f, "isn’t", W / 2, 600, 92, GREY, ease(t, t + 0.15, T))
    write(f, "safety.", W / 2, 790, 190, YELLOW, ease(word("e10", "safety") - 0.05, word("e10", "safety") + 0.1, T))
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 5)


# ---------------------------------------------------------------- 6: the one that ran all the time
def howmany(T, a, b, i):
    ids = ("f1", "f2")
    t = starts("f2") - 0.15
    f, m = score(T, i, [ease(0.1 * j, 0.1 * j + 0.1, T) for j in range(5)] + [1.0], 1.0 + 0.03 * ease(t, b, T))
    cap(f, T, word("f1", "how") - 0.05, t, "How many got you?", 930, 132, YELLOW)
    cap(f, T, t, 99, "And did you find the 6th?", 930, 124)
    x, y = seen(m, room("score").middle("s6"))
    ring(f, x, y, 104, YELLOW, 10, ease(t + 0.5, t + 1.0, T))
    tag(f, "Reconstruction")
    return edge(f, T, "o1", "f5", 5)


def neverhidden(T, a, b, i):
    """Nothing in the picture any more, so that the eye goes to what is around it."""
    f, _ = score(T, i, [1.0] * 6, 1.10)
    f = dim(f, 0.35 + 0.65 * ease(0.1, 1.0, T))
    cap(f, T, starts("f3"), word("f3", "its") - 0.05, "It was never hidden.", 580, 140)
    cap(f, T, word("f3", "its") - 0.05, 99, "It’s been all around you.", 580, 140, YELLOW)
    k = (T - starts("o1")) / (starts("f5") - starts("o1"))
    return surround(f, k, 5, EDGE + 86 * ease(word("f3", "its"), word("f3", "around") + 0.6, T))


def first_picture(k: float = 0.0) -> np.ndarray:
    """The first picture of this film, as everybody saw it."""
    p = room("gear")
    f = p.lit()
    p.altimeter(f, 1990)
    f, _ = view(f, *p.middle("nose"), 1.9)
    f = dim(film(f, 0), 0.26)
    write(f, "THIS VIDEO", W / 2, 630, 270, WHITE)
    return surround(f, k, 0)


def colours(T, a, b, i):
    """Back to the first second, and then both at once."""
    ids = ("f4", "f5")
    t = starts("f5") - 0.05
    f = first_picture()
    k = ease(t, t + 0.55, T)
    wide = 200 * ease(0.3, 1.6, T)
    if k <= 0:
        f = surround(f, 0.0, 0, EDGE + wide * 0.6)
        write(f, "0:00", W / 2, 122, 100, WHITE, ease(0.9, 1.3, T), shadow=0)
        write(f, "This is where it started.", W / 2, 1002, 88, WHITE, ease(1.1, 1.5, T), shadow=0)
        return f
    left, right = surround(first_picture(), 0.0, 0, EDGE + 120), surround(dark(), 1.0, 5, EDGE + 120)
    x = W - (W - W // 2) * k
    f = left
    f[:, round(x) :] = right[:, round(x) :]
    now = starts("f5") - starts("o1") + 0.1
    write(f, "0:00", 480, 160, 100, WHITE)
    write(f, f"{int(now) // 60}:{int(now) % 60:02d}", 480 + x, 160, 100, WHITE)
    line(f, [(x, 0), (x, H)], WHITE, 6)
    write(f, "then", 480, 1000, 100, WHITE, shadow=0)
    write(f, "now", 480 + x, 1000, 100, WHITE, shadow=0)
    return f


def slowly(T, a, b, i):
    """The whole film as one strip, and the five times when the colour was as large as the screen."""
    ids = ("f6", "o1", "f5", "a0", "b0", "c0", "d0", "e0")
    f = film(dark(), i, 0.4)
    s, e = starts("o1"), starts("f5")
    x0, x1, y0, y1 = 190, 1730, 640, 790
    k = ease(word("f6", "but") - 0.3, word("f6", "slowly") + 0.6, T)
    if n := round((x1 - x0) * k):
        f[y0:y1, x0 : x0 + n] = np.round(np.stack([hue(j / (x1 - x0)) for j in range(n)]) * 255)[None]
        write(f, "0:00", x0, y1 + 58, 44, GREY, 1, "l")
        write(f, f"{int(e - s) // 60}:{int(e - s) % 60:02d}", x1, y1 + 58, 44, GREY, ease(0.9, 1.0, k), "r")
    for j, c in enumerate(("a0", "b0", "c0", "d0", "e0")):
        q = (starts(c) - s) / (e - s)
        t0 = 0.25 + 0.24 * j
        v = ease(t0, t0 + 0.2, T)
        if v > 0:
            x = 250 + j * 300
            y = 250 + 20 * (1 - v)
            box(f, x, y, x + 240, y + 150, tuple(hue(q)), v, 12)
            write(f, str(j + 1), x + 120, y + 112, 120, WHITE, v, shadow=0)
            if k > q and n:
                line(f, [(x + 120, y + 162), (x0 + (x1 - x0) * q, y0 - 6)], (0.55, 0.55, 0.55), 3)
    cap(f, T, starts("f6"), word("f6", "but") - 0.3, "You saw it 5 times, as large as the screen.", 520, 76)
    cap(f, T, word("f6", "never") - 0.1, 99, "There was never a moment when it changed.", 950, 76, YELLOW)
    return edge(f, T, "o1", "f5", 5)


CRACK = np.float32([(1156, 875), (1080, 866), (980, 854), (880, 842), (780, 836), (700, 832), (640, 834)])  # the grey zone in the report's drawing


HOLE = (1040, 765)


def breaking(T, a, b, i):
    ids = ("f7",)
    t1, t2, t3 = word("f7", "crack") - 0.35, word("f7", "leak") - 0.35, word("f7", "everybody") - 0.45
    if T < t1:
        f = film(dark(), i, 0.4)
        cap(f, T, starts("f7"), 99, "That’s how a lot of things break.", 590, 130)
    elif T < t2:
        f = film(desk(), i, 0.4)
        k = (T - t1) / (t2 - t1)
        im = sheet("blade", 1560, (0.0, 0.50, 1.0, 0.89))
        q = 1560 / 1400
        im = im.copy()
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(CRACK, axis=0).T))]
        s = np.linspace(0, d[-1] * ease(t1 + 0.3, t2 - 0.4, T), 40)
        c = (np.stack([np.interp(s, d, CRACK[:, j]) for j in (0, 1)], 1) - (0, 1290 * 0.50)) * q
        cv2.polylines(im, [np.round(c * 16).astype(np.int32)], False, RED, 13, cv2.LINE_AA, 4)
        paper(f, im, W / 2, 440, turn=-0.8, scale=1 + 0.03 * k)
        cap(f, T, t1 + 0.1, 99, "A crack gets a little longer.", 890, 104)
        label(f, "Real drawing: the crack in the blade of number 4. AAIB report 4/90. The red line is ours", y=984)
    elif T < t3:
        n = min(2, int((T - t2) / ((t3 - t2) / 3)))
        f = foot(film(photo(("hole1", "hole2", "hole4")[n], *HOLE, 1688 / (1.0 + 0.03 * (T - t2))), i, 0.5), 330)
        cap(f, T, t2 + 0.1, 99, "A leak gets a little worse.", 890, 104)
        label(f, "Real photographs of one morning: Teton Dam, Idaho, 5 June 1976. U.S. Bureau of Reclamation", y=984)
    else:
        f = chips(T, t3, "yesterday", "today", 0.970, i)
        cap(f, T, t3, 99, "Everybody compares it with yesterday.", 930, 96)
    return edge(f, T, "o1", "f5", 5)


def chips(T, t0, left, right, k0, i) -> np.ndarray:
    """Two pieces of the strip side by side."""
    f = film(dark(), i, 0.4)
    v = ease(t0, t0 + 0.2, T)
    for j, (s, k) in enumerate(((left, k0), (right, 1.0))):
        x = (330, 1000)[j]
        box(f, x, 250, x + 590, 640, tuple(hue(k)), v, 26)
        write(f, s, x + 295, 730, 72, WHITE, v)
    return f


def firstday(T, a, b, i):
    f = chips(T, -1, "first day", "today", 0.0, i)
    cap(f, T, starts("f8") - 0.05, 99, "Compare it with the first day.", 930, 112, YELLOW)
    return edge(f, T, "o1", "f5", 5)


def you(T, a, b, i):
    """The empty seats."""
    k = ease(0, b + 0.6, T)
    f = foot(film(photo("cockpit", 598, 700 - 90 * k, 1130 - 330 * k, 0.86), i, 0.7), 330, 0.7)
    t = word("f9", "they") - 0.05
    label(f, "Real photograph: AAIB report 4/90", y=1000, size=26)
    cap(f, T, starts("f9"), t, "None of them were stupid.", 930, 112)
    cap(f, T, t, 99, "They were you, for 10 seconds.", 930, 112, YELLOW)
    return edge(f, T, "o1", "f5", 5)


def again(T, a, b, i):
    """The first picture stands in the last one, with its blue edge inside the red: here the two meet. The rest is room for the end screen."""
    ids = ("f10",)
    f = film(dark(), i, 0.4)
    k = ease(0, 0.35, T)
    small = cv2.resize(first_picture(), (864, 486), interpolation=cv2.INTER_AREA)
    x, y = 130, 300
    box(f, x - 6, y - 6, x + 870, y + 492, (0.0, 0.0, 0.0), 0.6 * k, 10)
    f[y : y + 486, x : x + 864] = cv2.addWeighted(f[y : y + 486, x : x + 864], 1 - k, small, k, 0)
    write(f, "Look at the edge.", x + 432, 880, 84, WHITE, ease(word("f10", "look") - 0.05, word("f10", "look") + 0.2, T))
    write(f, "0:00", x + 432, 262, 72, GREY, k)
    t = word("f10", "how") - 0.1
    v = ease(t, t + 0.3, T)
    write(f, "How many got you?", 1430, 880, 84, YELLOW, v)
    if v > 0:
        for j in range(7):
            write(f, str(j), 1430 + (j - 3) * 74, 975, 70, WHITE, ease(t + 0.3 + 0.07 * j, t + 0.45 + 0.07 * j, T))
    return edge(f, T, "o1", "f5", 5)


SHOTS = [
    ("o1", 0.10, opening), ("o2", 0.12, sixth), ("o3", 0.20, reports), ("o4", 0.18, count),
    ("a0", 0.42, card1), ("a1", 0.20, watch), ("a7", CRASH_BEFORE, crashed), ("a8", 0.20, replay), ("a9", 0.22, chord), ("a11", 0.25, flightpath),
    ("a12", 0.15, busy), ("a13", 0.22, bulbs), ("a14", 0.30, lesson1),
    ("b0", 0.42, card2), ("b1", 0.20, listen), ("b2", 0.10, howhigh), ("b3", 0.15, meeting), ("b4", 0.20, tape), ("b5", 0.15, dadri), ("b6", 0.25, heard),
    ("b8", 0.20, lesson2),
    ("c0", 0.42, card3), ("c1", 0.20, trust), ("c3", 0.15, controlroom), ("c4", 0.20, nowire), ("c5", 0.30, core), ("c6", 0.15, island), ("c7", 0.25, phone),
    ("d0", 0.42, card4), ("d1", 0.20, shaking), ("d3", 0.15, rightoff), ("d4", 0.12, goodone), ("d5", 0.25, smallneedle), ("d6", 0.20, kegworth),
    ("d7", 0.20, dead47), ("d8", 0.30, lesson4),
    ("e0", 0.42, card5), ("e1", 0.20, shouting), ("e4", 0.15, falling), ("e6", 0.25, wings), ("e7", 0.15, quietroom), ("e8", 0.25, af447), ("e9", 0.20, dead228),
    ("e10", 0.30, lesson5),
    ("f1", 0.40, howmany), ("f3", 0.30, neverhidden), ("f4", 0.25, colours), ("f6", 0.20, slowly), ("f7", 0.20, breaking), ("f8", 0.15, firstday),
    ("f9", 0.35, you), ("f10", 0.35, again),
]
