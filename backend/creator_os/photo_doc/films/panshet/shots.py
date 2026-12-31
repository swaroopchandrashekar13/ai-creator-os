"""The Panshet film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

One number carries it: the sixty centimetres between the top of the dam and the lake. What sinks is always measured against the lake's broken blue line."""
from __future__ import annotations

import math

import cv2
import numpy as np

from ... import album, kit
from ...kit import ends, starts, word
from ..tricks import panel as p
from ..tricks.panel import GREY, LABEL, RED, WHITE, YELLOW, arrow, box, dim, disc, film, foot, label, line, ring, tag, write
from . import board as g
from . import script
from .board import drift, photo

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, g, album)
LAKE, DARK = (1.0, 0.80, 0.42), (0.07, 0.06, 0.05)  # blue, green, red, as everywhere in panel.py
REBUILT = "Reconstruction: the dam on 11 July 1961"
FLOODED = "Reconstruction: computer picture by us. We found no free photograph of that day"
GRAINS = "Simulation by us: a slice of the dam, about 20,000 grains. Simplified, not to scale"
GATES = "Simulation by us: water under a gate on a chain. Simplified, two-dimensional"
MODEL = "Reconstruction, simplified: the dam cut open"
SKY = "Real picture from a satellite, 2016: EOxCloudless by EOX, contains modified Copernicus Sentinel data, CC BY 4.0. River drawn in"
BOOK = "Real page: R. B. Jansen, Dams and Public Safety, US Department of the Interior, 1980"
HOUSE = "Real page: Lok Sabha Debates, "


def up(T, t, long=0.16) -> float:
    return p.ease(t, t + long, T)


def smooth(a: float, b: float, T: float) -> float:
    x = min(1.0, max(0.0, (T - a) / max(1e-6, b - a)))
    return x * x * (3 - 2 * x)


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.96 + 0.04 * min(1.0, k))


def head(f: np.ndarray, high: int = 330, k: float = 0.72) -> np.ndarray:
    f[:high] = (f[:high] * (1 - k * np.linspace(1, 0, high, dtype=np.float32)[:, None, None] ** 1.2)).astype(np.uint8)
    return f


def shoot(f, i, k=0.45):
    return film(f, i, k)


def small(f, s) -> None:
    """Where a real picture comes from, or what a built one is: always at the lower right."""
    label(f, s, x=W - 60, an="r", y=1052, size=26)


def between(T: float, points) -> float:
    """A course through (time, value) points, straight between them."""
    t, v = zip(*points)
    return float(np.interp(T, t, v))


# ---------------------------------------------------------------- the top of the dam
def dam(T, a, b, i, one, two, state=14, view="wide", wet=1.0, k=0.40):
    """The top of the dam before dawn, seen by a camera that moves from one to two (in parts of the picture: x, y, width)."""
    f = g.night(state, T, view)
    h, w = f.shape[:2]
    q = drift(T, a, b, one, two)
    cam = (q[0] * w, q[1] * h, q[2] * w)
    return shoot(g.rain(g.look(f, *cam), T, wet), i, k), (f, cam, f"{view}{state:02d}")


def at(seen, name: str, n: int) -> tuple[float, float]:
    """Where a noted point of the dam's picture is on the screen."""
    f, cam, key = seen
    x, y = g.PLACES[key][name][n]
    return g.spot(f, *cam, x * f.shape[1], y * f.shape[0])


# ---------------------------------------------------------------- what happened, and what it did
def water(T, a, b, i, name: str, one, two, t0: float = 2.0, wet: float = 0.7, k: float = 0.35) -> np.ndarray:
    """A picture of the flood with its water moving. The camera trembles a little: the ground does, next to that much water."""
    f = g.torrent(T - a + t0, name)
    h, w = f.shape[:2]
    q = drift(T, a, b, one, two)
    x, y = 1.6 * math.sin(41 * T) + 1.1 * math.sin(67 * T + 1), 1.4 * math.sin(53 * T + 2)
    return shoot(g.rain(g.look(f, q[0] * w + x, q[1] * h + y, q[2] * w), T, wet), i, k)


def breaks(T, a, b, i):
    ids = ("o1",)
    f = foot(water(T, a, b, i, "breach_wide", (0.50, 0.50, 0.985), (0.49, 0.49, 0.86)), 460, 0.82)
    left(f, "12 July 1961", 850, 110, WHITE)                    # both lines stand there from the first picture: many watch without sound
    left(f, "THE DAM BREAKS", 1010, 160, YELLOW)
    small(f, FLOODED)
    return f


def impact(T, a, b, i):
    """The city after it, and then the record: what it says about the houses can be shown, what it says about the people is one word."""
    ids = ("o2",)
    n = word("o2", "dead") - 0.35
    if T < n:
        f = foot(water(T, a, n, i, "street_wide", (0.50, 0.50, 0.985), (0.50, 0.52, 0.88), 4.0, 0.9), 420, 0.82)
        left(f, "In the city below", 846, 100, WHITE, up(T, a))
        left(f, "5,000 HOMES", 1010, 170, YELLOW, up(T, a + 0.35))
        small(f, FLOODED)
        return f
    f = shoot(p.desk(), i, 0.3)
    e = word("o2", "unknown") - 0.1
    dead(f, T, n, n + 0.25, e)
    write(f, "UNKNOWN", W / 2, 940, 210, YELLOW, up(T, e))
    small(f, BOOK)
    return f


def day_before(T, a, b, i):
    ids = ("o3",)
    f, _ = dam(T, a, b, i, (0.50, 0.50, 1.0), (0.46, 0.55, 0.76))
    f = foot(f, 460, 0.80)
    m = word("o3", "sinking") - 0.3
    left(f, "The day before, 5 a.m.", 866, 100, WHITE, up(T, a))
    left(f, "1 CM EVERY MINUTE", 1010, 140, YELLOW, up(T, m))
    small(f, REBUILT)
    return f


CHOICE = (("A", "Fight for the dam", "fight"), ("B", "Wake the city", "wake"))


def boxes(f, k=(1.0, 1.0), lit=(False, False), y=700.0) -> None:
    """The two ways out."""
    for j, (c, s, _) in enumerate(CHOICE):
        if k[j] > 0:
            x = 130 + 850 * j
            box(f, x, y, x + 810, y + 170, DARK, 0.88 * k[j], 20, YELLOW if lit[j] else None, 6)
            write(f, c, x + 85, y + 128, 150, YELLOW, k[j])
            write(f, s, x + 165, y + 116, 86, WHITE, k[j], "l")


def gauge(f, seen, k: float, words: str = "60 CM") -> None:
    """How much is left between the sunken road and the lake: at the water's edge, where both can be seen."""
    (x, y1), (_, y2) = at(seen, "edge", 0), at(seen, "edge", 2)
    x -= 20
    line(f, [(x - 90, y1), (x + 30, y1)], YELLOW, 9, k)
    line(f, [(x - 90, y2), (x + 30, y2)], LAKE, 9, k)
    line(f, [(x - 30, y1), (x - 30, y2)], WHITE, 9, k)
    write(f, words, x - 116, (y1 + y2) / 2 + 46, 140, YELLOW, k, "r")


def choice(T, a, b, i):
    ids = ("c1",)
    f, seen = dam(T, a, b, i, (0.43, 0.56, 0.62), (0.40, 0.52, 0.48))
    n = word("c1", "sixty") - 0.15
    f = foot(f, 560, 0.70)
    if T > n:
        gauge(f, seen, up(T, n))
    boxes(f, [up(T, word("c1", w) - 0.45) for _, _, w in CHOICE])
    t = ends("c1") + 0.1
    if T > t:
        q = min(1.0, (T - t) / (script.VOTE - 0.2))
        box(f, 130, 905, 1790, 931, DARK, 0.8, 13)
        box(f, 130, 905, 1790 - 1659 * q, 931, YELLOW, 0.95, 13)
    small(f, REBUILT)
    return f


# ---------------------------------------------------------------- what the record says about A
def record(T, a, b, i):
    ids = ("v1",)
    e = word("v1", "handbook") - 0.3
    n = min(word("v1", "bags") - 0.45, e + 0.6)
    if T < e:
        f, _ = dam(T, a, b, i, (0.40, 0.52, 0.48), (0.39, 0.51, 0.46))
        f = dim(f, 0.55)
        boxes(f)
        write(f, "Keep your answer.", W / 2, 520, 150, WHITE, up(T, a))
        small(f, REBUILT)
        return f
    f = shoot(p.desk(), i, 0.3)
    left(f, "The handbook of dam failures", 150, 110, WHITE, up(T, e))
    t, m = word("v1", "bags") - 0.1, word("v1", "avail") - 0.35
    slip("bags").on(f, W / 2, 586 - 34 * (T - e) / (b - e), [(0, p.ease(t, t + 0.7, T)), (2, p.ease(m, m + 0.5, T), 0.27, 1.0)], up(T, n))
    small(f, BOOK)
    return f


# ---------------------------------------------------------------- the dam of grains
def model(name: str, T, a, b, i, one, two, k=0.40):
    """The dam cut open, with a camera from one to two (in parts of the picture)."""
    f = g.still(f"cut_{name}")
    h, w = f.shape[:2]
    q = drift(T, a, b, one, two)
    cam = (q[0] * w, q[1] * h, q[2] * w)
    return shoot(g.look(f, *cam), i, k), (f, cam, f"cut_{name}")


def on(seen, name: str) -> tuple[float, float]:
    f, cam, key = seen
    x, y = g.PLACES[key][name]
    return g.spot(f, *cam, x * f.shape[1], y * f.shape[0])


def slice_(run: str, t: float, cam, i, k=0.30) -> np.ndarray:
    return shoot(g.look(g.sand(run, t), *cam), i, k)


def inside(T, a, b, i):
    ids = ("e1",)
    n = word("e1", "out") - 0.25
    if T < n:
        f, seen = model("whole", T, a, n, i, (0.50, 0.50, 1.0), (0.52, 0.60, 0.62))
        f = foot(f, 330, 0.75)
        m = word("e1", "inside") - 0.2
        left(f, "Is that true?" if T < m else "Let’s look inside.", 985, 120, WHITE if T < m else YELLOW, up(T, a) if T < m else up(T, m))
        small(f, MODEL)
        return f
    q = drift(T, n, b, (960, 380, 560), (960, 540, 1920))
    f = foot(slice_("alone", 0.0, q, i), 260, 0.75)
    m = word("e1", "tunnel") - 0.2
    if T < m:
        left(f, "20,000 GRAINS", 1000, 150, YELLOW, up(T, n))
    else:
        x, y = g.spot(np.empty((1080, 1920, 1)), *q, 960, 905)
        ring(f, x, y - 45 * 1920 / q[2], 118 * 1920 / q[2], YELLOW, 9, up(T, m, 0.35))
        write(f, "THE TUNNEL", x, y - 190 * 1920 / q[2], 96, YELLOW, up(T, m))
    small(f, GRAINS)
    return f


def _alone(T: float) -> float:
    """The time in the simulation: the stone falls when she says so, then everything runs faster and faster."""
    t = word("e2", "falls")
    return between(T, ((t - 6, 0), (t, 6.2), (t + 1.8, 17), (t + 4.0, 50), (t + 7.2, 104), (ends("g1") + 0.8, 163)))


def crest(f, run: str, t: float, k: float = 1.0) -> None:
    """Where the top of the sand was, and how far it is down now."""
    y0 = g.FLOOR - g.RUNS[run]["crest"] * g.UNIT
    low = float(np.interp(t, g.RUNS[run]["t"], g.RUNS[run]["low"]))
    y1 = g.FLOOR - low * g.UNIT
    line(f, [(470, y0), (1450, y0)], YELLOW, 4, 0.9 * k)
    if y1 - y0 > 7:
        arrow(f, (960, y0), (960, y1), YELLOW, 9, k, 0.0, min(26.0, 0.9 * (y1 - y0)))


def falls(T, a, b, i):
    ids = ("e2", "g1")
    t, n = word("e2", "falls"), starts("g1") - 0.1
    s = _alone(T)
    q = between(T, ((a, 0), (t + 1.7, 0.10), (t + 3.6, 1.0), (b, 1.0)))
    q = q * q * (3 - 2 * q)
    cam = (960, 800 - 260 * q, 800 + 1120 * q)
    f = head(foot(slice_("alone", s, cam, i), 220, 0.72), 230, 0.55)
    if T < t + 2.0:
        left(f, "One stone falls.", 130, 110, WHITE, up(T, t - 0.2))
    elif T < n:
        if q > 0.98:
            crest(f, "alone", s, up(T, t + 3.6, 0.3))
        left(f, "Watch the top.", 130, 110, YELLOW, up(T, t + 3.0))
    else:
        crest(f, "alone", s)
        m = word("g1", "lake") - 0.35
        left(f, "AN HOURGLASS" if T < m else "THE LAKE IS WAITING", 130, 110, YELLOW if T < m else WHITE, up(T, n) if T < m else up(T, m))
        g.lake_line(f, up(T, m - 0.3, 0.5), name="")
    small(f, GRAINS)
    return f


# ---------------------------------------------------------------- three gates
def chains(T, a, b, i):
    ids = ("h1",)
    n = word("h1", "chains") - 0.2
    f, seen = model("gate", T, a, b, i, (0.50, 0.50, 1.0), (0.52, 0.42, 0.66))
    f = foot(f, 330, 0.78)
    if T < word("h1", "mouth") - 0.3:
        left(f, "Who breaks a new tunnel?", 985, 120, WHITE, up(T, a))
    elif T < n:
        left(f, "The steel gates", 985, 130, WHITE, up(T, word("h1", "mouth") - 0.3))
    else:
        x, y = on(seen, "gate_top")
        ring(f, x, y - 190, 170, YELLOW, 10, up(T, n, 0.35))
        left(f, "ON CHAINS", 985, 150, YELLOW, up(T, n))
    small(f, MODEL)
    return f


HOW = (("1", "Closed", "shut", 0.0), ("2", "Half open", "half", 52.0), ("3", "Wide open", "open", 150.0))


def three(T, a, b, i):
    ids = ("h2",)
    f = p.dark()
    e = ends("h2") + 0.1
    for j, (n, s, _, gap) in enumerate(HOW):
        k = up(T, word("h2", ("closed", "half", "wide")[j]) - 0.15)
        x = 60 + 610 * j
        im = g.look(g.waiting(gap, T), 640, 375, 700, 580, 600)
        f[190:790, x : x + 580] = cv2.addWeighted(im, 0.35 + 0.65 * k, im, 0, 0)
        write(f, n, x + 60, 160, 130, YELLOW, k)
        write(f, s, x + 116, 152, 92, WHITE, k, "l")
    if T < e:
        write(f, "Which one destroys the dam?", W / 2, 920, 120, WHITE, up(T, word("h2", "which") - 0.15))
    else:
        write(f, "Which one destroys the dam?", W / 2, 920, 120, WHITE)
        q = min(1.0, (T - e) / 2.9)
        box(f, 360, 965, 1560, 991, DARK, 0.8, 13)
        box(f, 360, 965, 1560 - 1199 * q, 991, YELLOW, 0.95, 13)
    small(f, "Reconstruction, simplified: the gate from the side, the lake on the left, the tunnel on the right")
    return shoot(f, i, 0.25)


def full(name: str, t: float, i, cam=(660, 363, 1290), **kw) -> np.ndarray:
    return shoot(g.look(g.water(name, t, **kw), *cam), i, 0.30)


def hammer(f, name: str, t: float, k: float, x0=1130, y0=70, x1=1850, y1=290) -> None:
    """The pressure on the roof in the last three seconds, as it was worked out."""
    box(f, x0 - 24, y0 - 20, x1 + 24, y1 + 62, DARK, 0.72 * k, 16)
    q = g.beats(name, t)
    x = np.linspace(x0, x1, len(q))[-g.known(name, t, len(q)) :]
    y = (y0 + y1) / 2 - np.clip(q[-len(x) :], -1.1, 1.1) * (y1 - y0) / 2.2
    line(f, list(zip(x, y)), RED if name == "half" else LAKE, 6, k)
    write(f, "pressure on the roof", x0, y1 + 44, 44, GREY, k, "l")


def half(T, a, b, i):
    ids = ("h3",)
    q = drift(T, a, b, (610, 390, 1040), (590, 420, 860))
    f = foot(full("half", 0.4 + T - a, i, q, worn=0.5 * smooth(a, b, T)), 330, 0.72)
    left(f, "HALF OPEN", 985, 170, YELLOW, up(T, a))
    small(f, GATES)
    return f


def why(T, a, b, i):
    ids = ("h4",)
    n, m = word("h4", "wide") - 0.15, word("h4", "half") - 0.15
    go = word("h4", "stones") + 0.05
    if T < n:
        name, t, s = "shut", T, "Closed: it stands still."
    elif T < m:
        name, t, s = "open", T - n, "Wide open: it just runs."
    else:
        name, t, s = "half", 0.2 + T - m, "Half open: it hammers."
    kw = {"worn": smooth(m, go, T), "broken": T - go if T > go else -1.0} if name == "half" else {}
    f = foot(full(name, t, i, **kw), 330, 0.72)
    hammer(f, name, t, 1.0)
    left(f, s, 985, 130, YELLOW if name == "half" else WHITE, up(T, a if T < n else n if T < m else m))
    small(f, GATES)
    return f


def howl(T, a, b, i):
    ids = ("h5",)
    n, m = word("h5", "half") - 0.12, word("h5", "open", 1) - 0.12
    how = "closed" if T < n else "half" if T < m else "open"
    f = g.tap(how, T)
    h, w = f.shape[:2]
    q = drift(T, a, b, (0.50, 0.50, 1.0), (0.51, 0.47, 0.94))
    f = foot(shoot(g.look(f, q[0] * w, q[1] * h, q[2] * w), i, 0.4), 330, 0.70)
    left(f, {"closed": "You know this.", "half": "HALF OPEN: IT HOWLS", "open": "All the way: quiet"}[how], 985, 130, YELLOW if how == "half" else WHITE, up(T, {"closed": a, "half": n, "open": m}[how]))
    small(f, "Reconstruction, simplified: an old tap")
    return f


# ---------------------------------------------------------------- not finished
def tragic(T, a, b, i):
    ids = ("w1",)
    n = word("w1", "tragic") - 1.5
    if T < n:
        f, seen = model("gate", T, a, n, i, (0.50, 0.66, 0.52), (0.50, 0.70, 0.42))
        f = foot(f, 330, 0.78)
        left(f, "Left open: 60 cm", 985, 130, YELLOW, up(T, word("w1", "sixty") - 0.25))
        small(f, MODEL)
        return f
    f = shoot(p.desk(), i, 0.3)
    m = word("w1", "tragic") - 0.1
    slip("tragic").on(f, W / 2, 540, [(1, p.ease(n + 0.3, n + 0.8, T)), (2, p.ease(m, m + 0.6, T), 0.49, 1.0)], up(T, n))
    small(f, BOOK)
    return f


def unfinished(T, a, b, i):
    ids = ("u1",)
    m = word("u1", "whole") - 0.25
    if T < m:
        f, seen = model("bridge", T, a, m, i, (0.50, 0.50, 1.0), (0.46, 0.50, 0.80))
        f = foot(f, 330, 0.78)
        x, y = on(seen, "bridge_end")
        u, v = on(seen, "tower_door")
        ring(f, (x + u) / 2, (y + v) / 2, 0.62 * math.hypot(x - u, y - v), YELLOW, 9, up(T, word("u1", "half") - 0.2, 0.35))
        left(f, "THE BRIDGE ENDS HERE", 985, 130, YELLOW, up(T, word("u1", "half") - 0.2))
        small(f, MODEL)
    else:
        f = foot(shoot(photo("monsoon", *drift(T, m, b, (760, 420, 1380), (720, 380, 1160))), i), 330, 0.75)
        left(f, "THE MONSOON CAME EARLY" if T > word("u1", "monsoon") - 0.2 else "Nearly finished", 985, 130, WHITE, up(T, m) if T < word("u1", "monsoon") - 0.2 else up(T, word("u1", "monsoon") - 0.2))
        small(f, "Real photograph: the lake above Pune in the monsoon, 22 August 2025. DesiBoy101, CC BY 4.0")
    return f


def man(f, x: float, y: float, tall: float, col, k: float) -> None:
    """A plain figure, as on a sign."""
    u = tall / 178
    disc(f, x, y - 163 * u, 14.5 * u, col, k)
    pts = [(-23, 142), (23, 142), (27, 134), (27, 76), (17, 76), (15, 78), (15, 0), (2, 0), (2, 70), (-2, 70), (-2, 0), (-15, 0), (-15, 78), (-17, 76), (-27, 76), (-27, 134)]
    o = f.copy()
    cv2.fillPoly(o, [np.int32([(round((x + c * u) * 16), round((y - d * u) * 16)) for c, d in pts])], tuple(255 * c for c in col), cv2.LINE_AA, 4)
    f[:] = cv2.addWeighted(o, k, f, 1 - k, 0)


def rained(T, a, b, i):
    """The rain of three and a half weeks in a glass, beside somebody as tall."""
    ids = ("u2",)
    f = p.dark()
    f = g.rain(f, T, 0.9)
    n, m = word("u2", "one") - 0.3, word("u2", "tall") - 0.35
    q = smooth(a + 0.1, n + 1.5, T)
    y0, tall = 930.0, 700.0
    x0, x1 = 760.0, 1000.0
    y = y0 - tall * q
    box(f, x0, y, x1, y0, (0.80, 0.52, 0.20), 0.82, 6)
    for j in range(6):
        w = 5 * math.sin(T * 5 + j)
        line(f, [(x0 + 40 * j, y + w), (x0 + 40 * j + 40, y - w)], (1.0, 0.86, 0.60), 6, 0.9)
    for x in (x0, x1):
        line(f, [(x, y0 - tall - 60), (x, y0)], WHITE, 6, 0.9)
    line(f, [(x0, y0), (x1, y0)], WHITE, 6, 0.9)
    write(f, f"{1.78 * q:.2f} m", 700, y + 40, 150, YELLOW, 1.0, "r")
    write(f, "of rain", 700, y + 120, 80, WHITE, 1.0, "r")
    man(f, 1230, y0, tall, (0.86, 0.88, 0.90), up(T, m, 0.3))
    write(f, "18 June to 12 July 1961", W / 2, 1010, 60, WHITE, up(T, a))
    small(f, "Drawing. The numbers: Jansen, 1980")
    return shoot(f, i, 0.25)


def cracks(T, a, b, i):
    ids = ("k1",)
    n = word("k1", "almost") - 0.25
    if T < n:
        f = g.still("day02")
        h, w = f.shape[:2]
        q = drift(T, a, n, (0.50, 0.50, 1.0), (0.48, 0.52, 0.86))
        seen = (f, (q[0] * w, q[1] * h, q[2] * w), "day02")
        f = foot(shoot(g.look(f, *seen[1]), i, 0.4), 330, 0.75)
        m = word("k1", "thirty") - 0.2
        for j, c in enumerate(("crack1", "crack2")):
            k = smooth(word("k1", "two") - 0.1 + 0.35 * j, word("k1", "two") + 0.5 + 0.35 * j, T)
            pts = [at(seen, c, z) for z in range(len(g.PLACES["day02"][c]))]
            if k > 0:
                line(f, pts[: max(2, round(k * len(pts)))], YELLOW, 7, 0.95)
        if T > m:
            u, v = at(seen, "crack1", -3), at(seen, "crack2", -3)
            arrow(f, u, v, WHITE, 8, up(T, m), 0.0, 24)
            arrow(f, v, u, WHITE, 8, up(T, m), 0.0, 24)
        left(f, "6 July: two cracks" if T < m else "30 METRES APART", 985, 130, WHITE if T < m else YELLOW, up(T, a) if T < m else up(T, m))
        small(f, "Reconstruction: the top of the dam on 6 July 1961")
        return f
    f = head(foot(slice_("alone", 58.0, (960, 540, 1920), i), 260, 0.72), 230, 0.55)
    k = up(T, n, 0.5)
    for x in (960 - 92, 960 + 92):
        for y in range(330, 850, 40):
            line(f, [(x, y), (x, min(850, y + 22))], YELLOW, 6, k)
    left(f, "RIGHT ABOVE THE TUNNEL", 130, 120, YELLOW, up(T, n))
    small(f, GRAINS)
    return f


# ---------------------------------------------------------------- one hour
def fast(T, a, b, i):
    ids = ("m1",)
    n, e = word("m1", "two") - 0.1, word("m1", "five") - 0.5
    how = smooth(word("m1", "metre") - 0.4, e, T)
    s = 14 * how
    lo = min(12, 2 * int(s / 2))                                       # there is a picture for every two decimetres
    hi = lo + 2 if s > lo else lo
    f = g.night(lo, 12 * T if T < e else T)
    if hi != lo:
        q = g.night(hi, 12 * T if T < e else T)
        k = (s - lo) / 2
        f = cv2.addWeighted(f, 1 - k, q if q.shape == f.shape else cv2.resize(q, f.shape[1::-1], interpolation=cv2.INTER_AREA), k, 0)
    h, w = f.shape[:2]
    c = drift(T, a, b, (0.50, 0.50, 1.0), (0.45, 0.56, 0.74))
    cam = (c[0] * w, c[1] * h, c[2] * w)
    f = foot(shoot(g.rain(g.look(f, *cam), T), i, 0.40), 330, 0.75)
    if T < e:
        write(f, f"{1.4 * how:.2f} m", 104, 985, 170, YELLOW, up(T, word("m1", "metre") - 0.4), "l")
        z = int(150 * how)
        write(f, f"in {z // 60} h {z % 60:02d} min", 560, 985, 110, WHITE, up(T, n), "l")
    else:
        gauge(f, (f_ := g.still("wide14"), cam, "wide14"), up(T, word("m1", "sixty") - 0.2))
        left(f, "11 July, 5 a.m.", 985, 130, WHITE, up(T, e))
        del f_
    small(f, REBUILT)
    return f


def hour(T, a, b, i):
    ids = ("m2",)
    f, _ = dam(T, a, b, i, (0.45, 0.56, 0.72), (0.44, 0.57, 0.66))
    f = dim(f, 0.45)
    write(f, "1 HOUR", W / 2, 640, 330, YELLOW, up(T, word("m2", "one") - 0.15))
    small(f, REBUILT)
    return f


def day_and_night(T, a, b, view, i, one, two, n0: float, n1: float, k=0.40):
    """The same place while the hours run: from dawn through a grey day into the next night. n0, n1: the hours since five in the morning."""
    t = 5 + n0 + (n1 - n0) * (T - a) / (b - a)
    light = float(np.interp(t, (5.0, 7.0, 18.0, 20.0, 29.5, 31.0), (0, 1, 1, 0, 0, 1)))
    x, y = g.night(14, T, view), g.still({"wide": "day14", "thumb": "thumbday14"}[view])
    f = cv2.addWeighted(x, 1 - light, cv2.resize(y, (x.shape[1], x.shape[0])) if y.shape != x.shape else y, light, 0)
    h, w = f.shape[:2]
    c = drift(T, a, b, one, two)
    return shoot(g.rain(g.look(f, c[0] * w, c[1] * h, c[2] * w), T), i, k), t


def held(T, a, b, i):
    ids = ("n1",)
    m, n = word("n1", "twenty") - 0.1, word("n1", "because") - 0.1
    e = n + 0.4
    f, _ = day_and_night(T, a, b, "wide", i, (0.46, 0.55, 0.80), (0.44, 0.57, 0.62), 0, 25)
    f = foot(f, 420, 0.75)
    z = min(25, 1 + int(25 * smooth(a, m + 0.6, T)))
    write(f, f"{z} HOURS", W / 2 if T < e else 104, 640 if T < e else 985, 330 if T < e else 150, YELLOW, 1.0, "m" if T < e else "l")
    if T > e:
        write(f, "because people chose A", 660, 985, 100, WHITE, up(T, e), "l")
    small(f, REBUILT)
    return f


def bags(T, a, b, i):
    ids = ("n2",)
    f, t = day_and_night(T, a, b, "thumb", i, (0.52, 0.52, 1.0), (0.50, 0.56, 0.78), 5, 25)
    f = foot(f, 330, 0.75)
    n = word("n2", "soldiers") - 0.35
    left(f, "Villagers." if T < n else "Villagers. Then soldiers.", 985, 130, WHITE, up(T, a) if T < n else 1.0)
    write(f, f"{int(t) % 24}:00", W - 104, 160, 120, YELLOW, 0.95, "r")
    small(f, REBUILT)
    return f


# ---------------------------------------------------------------- the same dam, twice
def _race(T: float) -> float:
    """Both dams at the same time of the simulation: the second one loses when most of the pause is over."""
    e, last = ends("b1"), g.RUNS["bags"]["over"]
    first = g.RUNS["alone"]["over"]
    return between(T, ((starts("b1"), 6), (e, first - 52), (e + 2.6, first), (e + 7.0, last), (e + 9.0, last + 20), (e + 40, last + 32)))


def pair(T, i, top: float, k=0.30) -> np.ndarray:
    f = np.zeros((H, W, 3), np.uint8)
    for j, run in enumerate(("alone", "bags")):
        f[:, 960 * j : 960 * j + 960] = g.sand(run, top)[:, 480:1440]
    f[:, 955:965] = 10
    return shoot(f, i, k)


def race(T, a, b, i):
    ids = ("b1",)
    s = _race(T)
    f = head(foot(pair(T, i, s), 280, 0.80), 260, 0.70)
    g.lake_line(f, 0.9, name="")
    n, m = word("b1", "nobody") - 0.15, word("b1", "second") - 0.35
    write(f, "NOBODY HELPS", 480, 130, 110, WHITE, up(T, n))
    write(f, "WITH BAGS", 1440, 130, 110, YELLOW, up(T, m))
    for j, run in enumerate(("alone", "bags")):
        over = g.RUNS[run]["over"]
        if s > over:
            write(f, "OVER", 480 + 960 * j, 640, 240, RED, up(s, over, 6.0))
        z = min(s, over)
        x0 = 60 + 960 * j
        box(f, x0, 985, x0 + 840, 1009, DARK, 0.85, 12)
        box(f, x0, 985, x0 + 24 + 816 * z / g.RUNS["bags"]["over"], 1009, WHITE if j == 0 else YELLOW, 0.95, 12)
    small(f, GRAINS)
    return f


def later(T, a, b, i):
    ids = ("b2",)
    f = dim(pair(T, i, _race(T)), 0.62)
    n = word("b2", "look") - 0.2
    one, two = g.RUNS["alone"]["over"], g.RUNS["bags"]["over"]
    for j, (s, v, col) in enumerate((("Nobody helps", one, WHITE), ("With bags", two, YELLOW))):
        y, k = 440 + 230 * j, up(T, a + 0.05) if j == 0 else up(T, a + 0.3)
        write(f, s, 160, y - 28, 84, col, k, "l")
        box(f, 160, y, 160 + 1560 * v / two * smooth(a, a + 0.9, T), y + 74, col, 0.95 * k, 10)
    write(f, f"{two / one:.1f} times as long" if T > n else "", W / 2, 930, 150, YELLOW, up(T, n))
    small(f, GRAINS)
    return f


def over(T, a, b, i):
    ids = ("d1",)
    n = word("d1", "water") - 0.15
    if T > n + 1.5:                                             # out of the experiment, into the morning it happened
        f = foot(water(T, n + 1.5, b, i, "breach_wide", (0.50, 0.50, 0.92), (0.49, 0.47, 0.74), 12.0), 330, 0.75)
        left(f, "12 July 1961, 6:30 a.m.", 985, 130, WHITE)
        small(f, FLOODED)
        return f
    s = g.RUNS["alone"]["over"] - 3 + between(T, ((a, 0), (n, 2.0), (b, 32)))
    f = foot(slice_("alone", s, drift(T, a, b, (960, 560, 1500), (960, 600, 1200)), i), 330, 0.75)
    left(f, "12 July 1961, 6:30 a.m.", 985, 130, WHITE, up(T, a))
    small(f, GRAINS)
    return f


SLIPS = {
    "bags": ("report", [[(3, 0, 3)], [(3, 4, 6)], [(3, 7, 10)]], 120, 1500),
    "tragic": ("tragic", [[(1, 6, 12)], [(2, 0, 6)], [(2, 7, 11)]], 96, 1600),
    "thanks": ("speech", [[(10, 2, 6)], [(11, 0, 5)], [(12, 0, 5)], [(13, 0, 7)], [(14, 0, 7)]], 78, 1500),
    "night": ("speech", [[(15, 0, 6)], [(16, 0, 7)], [(17, 0, 6)], [(18, 0, 4)]], 88, 1500),
    "none": ("answer", [[(2, 6, 6), (3, 0, 3)], [(3, 4, 5), (4, 0, 5)], [(5, 0, 6)], [(6, 0, 5)], [(6, 6, 6), (7, 0, 1)]], 92, 1600),
    "call": ("answer", [[(9, 1, 4)], [(9, 5, 6), (10, 0, 0)], [(10, 1, 4)]], 62, 900),
    "shouts": ("medal", [[(17, 4, 7)], [(17, 8, 10), (18, 0, 1)], [(18, 2, 3)]], 96, 1500),
    "jumped": ("medal", [[(18, 4, 8), (19, 0, 0)], [(19, 1, 7)], [(19, 8, 9), (20, 0, 1)]], 88, 1600),
    "saved": ("medal", [[(21, 0, 2)], [(21, 3, 7)], [(21, 8, 10)]], 96, 1500),
}


@g.lru_cache(maxsize=8)
def slip(name: str) -> g.Excerpt:
    """The passages of the records, in short lines."""
    page, lines, size, most = SLIPS[name]
    return g.Excerpt(page, lines, size, most=most)


def thanked(T, a, b, i):
    ids = ("d2",)
    n = word("d2", "had") - 0.2
    f = shoot(p.desk(), i, 0.3)
    if T < n:
        left(f, "But it was morning.", 150, 110, WHITE, up(T, a))
        t = word("d2", "thanked") - 0.1
        slip("thanks").on(f, W / 2, 604 - 28 * (T - a) / (n - a), [(0, p.ease(t, t + 0.6, T)), (1, p.ease(t + 0.5, t + 0.9, T), 0.0, 0.33), (4, p.ease(t + 1.3, t + 2.1, T))], up(T, word("d2", "city") - 0.4))
    else:
        left(f, "And if it had been at night?", 150, 110, WHITE, up(T, n))
        t = word("d2", "nobody") - 0.1
        slip("night").on(f, W / 2, 604 - 28 * (T - n) / (b - n), [(1, p.ease(t, t + 0.7, T), 0.17, 1.0), (2, p.ease(t + 0.6, t + 1.2, T)), (3, p.ease(t + 1.1, t + 1.6, T))], up(T, n))
    small(f, HOUSE + "28 August 1961. Mr Goray, member for Poona")
    return f


def right(T, a, b, i):
    ids = ("d3",)
    f, _ = day_and_night(T, a, b, "wide", i, (0.45, 0.55, 0.70), (0.44, 0.56, 0.64), 25, 26)
    f = dim(f, 0.45)
    n = word("d3", "wasn") - 0.1
    boxes(f, (1.0, 0.35 + 0.65 * up(T, n)), (T > word("d3", "right") - 0.2, False), 420)
    if T > n:
        write(f, "?", W / 2, 900, 300, YELLOW, up(T, n))
    small(f, REBUILT)
    return f


# ---------------------------------------------------------------- the radio
RADIO = "Reconstruction: a radio of about 1960"


def room(T, a, b, i, h: float, one, two, k=0.40):
    f = g.radio(h)
    hh, w = f.shape[:2]
    c = drift(T, a, b, one, two)
    return shoot(g.look(f, c[0] * w, c[1] * hh, c[2] * w), i, k)


def asked(T, a, b, i):
    ids = ("r1",)
    n = word("r1", "government") - 0.3
    if T < n:
        f = foot(room(T, a, n, i, 6.5, (0.50, 0.50, 1.0), (0.48, 0.52, 0.90)), 330, 0.75)
        left(f, "The radio in the city", 985, 120, WHITE, up(T, a))
        small(f, RADIO)
        return f
    f = shoot(p.desk(), i, 0.3)
    q = drift(T, n, b, (0, 0, 1.0), (0, -26, 1.05))
    im = p_sheet("question", 820)
    p.paper(f, im, 700, 560 + q[1], (), -0.8, up(T, n), q[2])
    for s, y, w in (("WHEN DID", 380, "say"), ("THE RADIO", 540, "radio"), ("KNOW?", 700, "heard")):
        write(f, s, 1230, y, 160, YELLOW if w == "heard" else WHITE, up(T, word("r1", w) - 0.2), "l")
    small(f, HOUSE + "19 June 1962, question 3476")
    return f


@g.lru_cache(maxsize=4)
def p_sheet(name: str, wide: int) -> np.ndarray:
    im = cv2.imread(str(g.HERE / "photos" / f"{name}.jpg"))
    k = wide / im.shape[1]
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA).astype(np.float32) / 255
    return np.float32(np.clip(im * np.float32([0.84, 0.92, 0.96]), 0, 1))


def none(T, a, b, i):
    ids = ("r2",)
    f = shoot(p.desk(), i, 0.3)
    t, m = word("r2", "no") - 0.05, word("r2", "any") - 0.05
    slip("none").on(f, W / 2, 540, [(0, p.ease(t, t + 0.6, T)), (4, p.ease(m, m + 0.5, T))], 1.0, 0.0)
    small(f, HOUSE + "19 June 1962, answer to question 3476")
    return f


def rang(T, a, b, i):
    ids = ("r3",)
    n = word("r3", "ten", 1) - 0.1
    h = 6.5 + (10 + 10 / 60 - 6.5) * smooth(a - 0.1, n + 0.3, T)
    f = foot(room(T, a, b, i, h, (0.50, 0.50, 1.0), (0.62, 0.33, 0.66)), 420, 0.80)
    left(f, "10:10 A.M.", 985, 170, YELLOW, up(T, n + 0.2))
    m = word("r3", "somebody") - 0.1
    if T > m:
        slip("call").on(f, 600, 560, [(0, p.ease(m, m + 0.5, T)), (2, p.ease(m + 0.5, m + 0.9, T))], up(T, m))
    small(f, RADIO + ". The words: Lok Sabha Debates, 19 June 1962")
    return f


def warning(T, a, b, i):
    ids = ("r4",)
    n, m = word("r4", "half") - 0.1, word("r4", "gone") - 0.5
    h = 10 + 10 / 60 + (12.5 - 10 - 10 / 60) * smooth(a - 0.1, n + 0.3, T)
    f = foot(room(T, a, b, i, h, (0.62, 0.33, 0.66), (0.66, 0.30, 0.60)), 460, 0.82)
    if T < m:
        left(f, "12:30 P.M.", 890, 170, YELLOW, up(T, n))
        left(f, "the first warning", 1000, 96, WHITE, up(T, n + 0.2))
    else:
        x0, x1 = 160, 1760
        k = up(T, m)
        box(f, x0, 930, x0 + (x1 - x0) * smooth(m, m + 0.9, T), 966, RED, 0.95, 16)
        write(f, "6:30 the dam goes", x0, 905, 72, WHITE, k, "l")
        write(f, "12:30 the warning", x1, 905, 72, YELLOW, k, "r")
        write(f, "6 HOURS", W / 2, 800, 190, RED, up(T, word("r4", "six") - 0.15))
    small(f, RADIO)
    return f


# ---------------------------------------------------------------- the old wall, and the people
WALL = "Real photograph: Khadakwasla dam above Pune, 22 August 2025. DesiBoy101, CC BY 4.0"


def wall(T, a, b, i):
    ids = ("s1",)
    n, m = word("s1", "old") - 0.35, word("s1", "flood") - 0.3
    if T < n:
        cam = drift(T, a, n, (1000, 1000, 1700), (1500, 760, 2300))
        f = foot(shoot(photo("satellite", *cam), i), 330, 0.75)
        g.flood(f, cam, 0.06 + 0.50 * smooth(a, n - 0.2, T), 13)
        g.place(f, cam, g.CITY, "PUNE", 1.0)
        g.place(f, cam, g.WALL, "THE SECOND DAM", up(T, word("s1", "second") - 0.2), 60, 40, an="l")
        small(f, SKY)
        return f
    f = foot(shoot(photo("khadakwasla", *drift(T, n, b, (730, 420, 1400), (560, 330, 900))), i), 420, 0.80)
    left(f, "Khadakwasla: old, of stone" if T < m else "2.70 M OVER THE TOP", 985, 130, WHITE if T < m else YELLOW, up(T, n) if T < m else up(T, m))
    small(f, WALL)
    return f


def broke(T, a, b, i):
    ids = ("s2",)
    n = word("s2", "two") - 0.15
    f = foot(shoot(photo("khadakwasla", *drift(T, a, b, (560, 330, 900), (560, 300, 740))), i), 420, 0.80)
    left(f, "Almost 4 hours." if T < n else "2 P.M. IT BROKE.", 985, 130, WHITE if T < n else YELLOW, up(T, a) if T < n else up(T, n))
    small(f, WALL)
    return f


def unknown(T, a, b, i):
    ids = ("t1",)
    n = word("t1", "handbook") - 0.3
    if T < n:
        f = foot(shoot(photo("templewater", *drift(T, a, n, (1200, 760, 2380), (1300, 740, 1900))), i), 420, 0.80)
        left(f, "About 5,000 homes", 985, 140, WHITE, up(T, a))
        small(f, "Real photograph: the river in Pune, 25 August 2024. No free picture of 1961. DesiBoy101, CC BY 4.0")
        return f
    m, e = word("t1", "column") - 0.3, word("t1", "unknown") - 0.1
    f = shoot(p.desk(), i, 0.3)
    dead(f, T, n, m, e)
    small(f, BOOK)
    return f


def dead(f, T, n, m, e) -> None:
    """The heading of the table and the line of this dam, cut out of the page."""
    top, row = table()
    p.paper(f, top, W / 2, 360, (), 0.0, up(T, n))
    k = p.ease(e, e + 0.5, T)
    p.paper(f, row, W / 2, 640, [(row.shape[1] * 0.80, 18, row.shape[1] - 16, row.shape[0] - 18, k)] if k > 0 else (), 0.0, up(T, m + 0.4))


@g.lru_cache(maxsize=1)
def table() -> tuple[np.ndarray, np.ndarray]:
    im = cv2.imread(str(g.HERE / "photos" / "table.jpg"))
    row = g.WORDS["table"][15]                                  # this dam's line; the page lay a little askew
    (x0, y0), (x1, y1) = (((q[0] + q[2]) / 2, (q[1] + q[3]) / 2) for q in (row[0], row[-1]))
    turn = cv2.getRotationMatrix2D((x0, y0), math.degrees(math.atan2(y1 - y0, x1 - x0)), 1)
    im = cv2.warpAffine(im, turn, im.shape[1::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    y = round(y0)
    cut = lambda a, b: cv2.resize(im[a:b, 112:1036], None, fx=1600 / 924, fy=1600 / 924, interpolation=cv2.INTER_CUBIC)
    warm = lambda f: np.float32(np.clip(f.astype(np.float32) / 255 * np.float32([0.84, 0.92, 0.96]), 0, 1))
    return warm(cut(y - 216, y - 144)), warm(cut(y - 16, y + 17))


def saved(T, a, b, i):
    ids = ("p1",)
    n, m, e = word("p1", "somebody") - 0.3, word("p1", "sub") - 0.2, word("p1", "came") - 0.3
    f = dim(shoot(photo("samadhiwater", *drift(T, a, b, (1200, 720, 2380), (1400, 760, 1800))), i), 0.55)
    if T < n:
        left(f, "One of the saved", 985, 130, WHITE, up(T, a))
    elif T < m:
        t = word("p1", "screamed") - 0.1
        slip("shouts").on(f, W / 2, 500, [(0, p.ease(t, t + 0.6, T)), (2, p.ease(t + 0.9, t + 1.4, T))], up(T, n))
    elif T < e:
        write(f, "Ramchandra Gharal, Sub-Inspector of Police", W / 2, 210, 92, YELLOW, up(T, m))
        t = word("p1", "jumped") - 0.1
        slip("jumped").on(f, W / 2, 560, [(0, p.ease(t, t + 0.6, T)), (2, p.ease(t + 1.0, t + 1.5, T))], up(T, m + 0.2))
    else:
        write(f, "Ramchandra Gharal, Sub-Inspector of Police", W / 2, 210, 92, YELLOW)
        slip("saved").on(f, W / 2, 560, [(0, p.ease(e + 0.2, e + 0.8, T))], up(T, e))
    small(f, "Real page: Gazette of India, 16 January 1965. Behind it a real photograph: the river in Pune, 25 July 2024, DesiBoy101, CC BY 4.0")
    return f


# ---------------------------------------------------------------- both
def both(T, a, b, i):
    ids = ("l1",)
    n, m = word("l1", "won") - 0.5, word("l1", "radio") - 0.3
    if T < m:
        f, _ = day_and_night(T, a, m, "wide", i, (0.45, 0.55, 0.72), (0.44, 0.56, 0.62), 1, 25)
        f = dim(f, 0.40)
        e = word("l1", "both") - 0.15
        if T < n:
            boxes(f, (1.0, 1.0), (T > e, T > e), 430)
        else:
            write(f, "They had won", W / 2, 440, 130, WHITE, up(T, n))
            write(f, "A WHOLE DAY", W / 2, 680, 260, YELLOW, up(T, word("l1", "whole") - 0.15))
        small(f, REBUILT)
        return f
    f = head(room(T, m, b, i, 6.5, (0.42, 0.50, 0.90), (0.42, 0.52, 0.78)), 300, 0.5)
    left(f, "THE RADIO NEVER KNEW", 210, 150, YELLOW, up(T, m))
    small(f, RADIO)
    return f


def lesson(T, a, b, i):
    ids = ("l2",)
    f, _ = dam(T, a, b, i, (0.46, 0.52, 0.86), (0.44, 0.55, 0.70))
    f = dim(f, 0.60)
    rows = (("fighting", "Fighting to save something?", WHITE, 330), ("tell", "Tell the people", YELLOW, 500), ("pay", "who’ll pay if you lose.", YELLOW, 640), ("while", "While you’re still fighting.", WHITE, 830))
    for w, s, col, y in rows:
        write(f, s, W / 2, y, 128, col, up(T, word("l2", w) - 0.2))
    small(f, REBUILT)
    return f


def family(T, a, b, i):
    ids = ("y1",)
    n = word("y1", "and") - 0.2
    f = shoot(photo("shaniwarwada", *drift(T, a, b, (700, 470, 1330), (700, 500, 1080))), i, 0.4)
    f = head(foot(f, 330, 0.70), 420, 0.78)
    left(f, "A or B?" if T < n else "Is your family from Pune?", 150, 130, WHITE, up(T, a) if T < n else up(T, n))
    left(f, "Ask them about 12 July 1961.", 290, 110, YELLOW, up(T, word("y1", "ask") - 0.2))
    small(f, "Real photograph: Shaniwar Wada, Poona, an old postcard, undated. Raphael Tuck and Sons, as given on Wikimedia Commons, CC BY 4.0")
    return f


SHOTS = [
    ("o1", 0.08, breaks), ("o2", 0.10, impact), ("o3", 0.15, day_before), ("c1", 0.15, choice), ("v1", 0.20, record), ("e1", 0.20, inside), ("e2", 0.12, falls), ("h1", 0.25, chains), ("h2", 0.15, three), ("h3", 0.12, half), ("h4", 0.12, why),
    ("h5", 0.25, howl), ("w1", 0.25, tragic), ("u1", 0.20, unfinished), ("u2", 0.20, rained), ("k1", 0.20, cracks), ("m1", 0.25, fast), ("m2", 0.12, hour), ("n1", 0.12, held), ("n2", 0.20, bags),
    ("b1", 0.25, race), ("b2", 0.15, later), ("d1", 0.15, over), ("d2", 0.25, thanked), ("d3", 0.15, right), ("r1", 0.30, asked), ("r2", 0.15, none), ("r3", 0.15, rang),
    ("r4", 0.15, warning), ("s1", 0.25, wall), ("s2", 0.12, broke), ("t1", 0.30, unknown), ("p1", 0.40, saved), ("l1", 0.30, both), ("l2", 0.25, lesson), ("y1", 0.30, family),
]
