"""The Key Bridge film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

From the order on the radio to the blow, everything hangs on one clock: `now`. The phone stands in every picture from the car, sharp and in plain sight, and
nothing points at it until the narrator does. No picture shows the bridge falling with people on it: at the blow the screen is black."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ... import album, kit
from ...kit import ends, starts, word
from ..tricks import panel as p
from ..tricks.panel import GREY, LABEL, RED, WHITE, YELLOW, arrow, box, cap, dim, ease, film, foot, label, line, ring, tag, write
from . import board as g
from . import script
from . import side as s_
from .board import drift, photo

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, g, s_, album)
BLUE = (1.0, 0.55, 0.20)
NIGHT = "Reconstruction, simplified: computer picture by us"
SEAT = "Reconstruction: the car and the phone are ours. The real police car stood on the approach"
RADIO = "Real words: bridge police radio, 26 March 2024 (NPR, NBC News), read by a synthetic voice. Picture: reconstruction"
MAP = "Reconstruction, simplified. Times and places: accident report NTSB/MIR-25-40"
MODEL = "Reconstruction: computer model by us, simplified. Nobody drew how it falls, it is worked out from the weights"
WRECK = "Real photograph: NTSB, 2024"


def up(T, t, long=0.16) -> float:
    return ease(t, t + long, T)


def smooth(a: float, b: float, T: float) -> float:
    k = min(max((T - a) / max(1e-6, b - a), 0.0), 1.0)
    return k * k * k * (k * (6 * k - 15) + 10)


def mix(one, two, k: float) -> tuple[float, ...]:
    return tuple(x + (y - x) * k for x, y in zip(one, two))


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.94 + 0.06 * min(1.0, k))


def now(T: float) -> float:
    """Seconds since the order on the radio, in the film's own time."""
    return T - starts("k1")


@lru_cache(4)
def _corner(k: float) -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.clip((y - 640) / 260, 0, 1) * np.clip((1330 - x) / 420, 0, 1)
    return (1 - k * a)[..., None]


def corner(f: np.ndarray, k: float = 0.80) -> np.ndarray:
    """The lower left, darker, so that words can stand there. The phone is on the other side."""
    return (f * _corner(k)).astype(np.uint8)


def head(f: np.ndarray, high: int = 420, k: float = 0.70) -> np.ndarray:
    f[:high] = (f[:high] * (1 - k * np.linspace(1, 0, high, dtype=np.float32)[:, None, None] ** 1.2)).astype(np.uint8)
    return f


def clock(f, T, al: float = 1.0) -> None:
    """What is left, and how fast it goes."""
    t = g.HIT - now(T)
    n = max(0, math.ceil(t - 1e-3))
    beat = 1 - min(1.0, (n - t) * 4)  # each new second comes up with a small push
    col = RED if n <= 10 else YELLOW
    write(f, str(n), 104, 236, 210, col, al, "l", 1.0 + 0.05 * beat)
    x = 104 + p.width(str(n), 210) + 26
    write(f, "SECONDS UNTIL", x, 160, 58, WHITE, al, "l")
    write(f, "THE SHIP HITS", x, 222, 58, WHITE, al, "l")
    box(f, 104, 268, 104 + 620, 280, (0.30, 0.30, 0.30), 0.55 * al, 5)
    box(f, 104, 268, 104 + max(12.0, 620 * t / g.HIT), 280, col, al, 5)


def speaks(f, T, i, who: str, words, y: int = 985) -> None:
    """The radio: who it is, bars that move while he talks, and his words as they come."""
    if T < starts(i) - 0.1 or T > ends(i) + 0.25:
        return
    left(f, who, y - 128, 48, YELLOW)
    x = 104 + p.width(who, 48) + 34
    for j in range(16):
        h = 6 + 34 * abs(math.sin(T * (7.1 + j * 1.3) + j * 2.1) * math.sin(T * 3.3 + j)) * (T < ends(i))
        box(f, x + 15 * j, y - 144 - h / 2, x + 15 * j + 8, y - 144 + h / 2, YELLOW, 0.95, 3)
    at = [word(i, w, n) - 0.10 for w, n, _ in words]
    now_ = [s for t, (_, _, s) in zip(at, words) if T >= t] or [words[0][2]]
    t = max([t for t in at if t <= T] or [at[0]])
    left(f, now_[-1], y, 112, WHITE, 0.3 + up(T, t, 0.12))


# ---------------------------------------------------------------- what this is
def fall(T, a, b, i):
    ids = ("o1",)
    y = word("o1", "and") - 0.10
    if T < y:
        f, m = g.night("bow", mix((0.52, 0.52, 1.0), (0.56, 0.50, 1.16), (T - a) / (y - a)))
        f = foot(film(f, i, 0.45), 460, 0.80)
        left(f, "IN 4 MINUTES,", 850, 190, YELLOW)
        left(f, "THIS BRIDGE WILL FALL", 1000, 140, WHITE)
        tag(f, NIGHT, y=1056)
        return f
    k = smooth(y, b, T)
    f, m = g.car(-8 + T, i, mix((0.54, 0.52, 1.28), (0.52, 0.52, 1.0), k), blink=1.0, lit=0.0, card=0.0, T=T)
    f = corner(film(f, i, 0.45))
    left(f, "You’re the", 860, 104, WHITE, up(T, y))
    left(f, "POLICE OFFICER", 1000, 160, YELLOW, up(T, y + 0.05))
    tag(f, SEAT, y=1056)
    return f


def real(T, a, b, i):
    ids = ("o2",)
    r, c = word("o2", "youll") - 0.10, word("o2", "and") - 0.10
    if T < r:
        f = foot(film(photo("ntsb", *drift(T, a, r, (900, 560, 1500), (980, 540, 1240))), i, 0.45), 380, 0.85)
        left(f, "THIS REALLY HAPPENED", 960, 140, WHITE)
        label(f, "Baltimore, 26 March 2024. " + WRECK, x=104, an="l", y=1030, size=30)
        return f
    f, m = g.car(T - r + 2, i, mix((0.52, 0.42, 1.02), (0.52, 0.42, 1.12), (T - r) / (b - r)), blink=1.0, lit=0.0, card=0.0, T=T)
    f = dim(film(f, i, 0.45), 0.35)
    if T < c:
        for j in range(44):
            h = 14 + 190 * abs(math.sin(T * (5.3 + 0.7 * (j % 7)) + j * 1.7) * math.sin(T * 2.2 + j * 0.45))
            box(f, 330 + 29 * j, 370 - h / 2, 330 + 29 * j + 15, 370 + h / 2, YELLOW, 0.95, 6)
        write(f, "THE REAL WORDS FROM THE RADIO", W / 2, 600, 116, WHITE, up(T, r))
    else:
        k = up(T, c, 0.2)
        write(f, "76", W / 2, 470, 440, YELLOW, k, scale=1.25 - 0.25 * k)
        write(f, "SECONDS. LIKE THE REAL OFFICER", W / 2, 605, 104, WHITE, up(T, c + 0.35))
    tag(f, SEAT, y=1056)
    return f


def teaser(T, a, b, i):
    """The experiment, far too short: the pillar goes, and the picture is gone before everything is down."""
    ids = ("o3",)
    f = film(g.model("big", 1.75 + (T - a)), i, 0.3)
    left(f, "LATER: OUR MODEL FALLS", 190, 130, WHITE, up(T, a + 0.05))
    tag(f, MODEL, y=1048)
    return f


# ---------------------------------------------------------------- what you have
def _map(cam, T, t, k_ship: float = 0.0, gone: float = 0.0, dark: float = 0.0):
    f, m = g.side(*cam, gone=gone, dark=dark)
    if k_ship > 0:
        g.ship_side(f, m, t, k_ship)
    s_.traffic(f, m, t, 1 - dark)
    return f, m


def north(T, a, b, i):
    ids = ("h1",)
    c = word("h1", "your") - 0.1
    f, m = _map(mix((250, 70, 1.0), (905, 52, 2.1), smooth(a + 0.8, c + 1.4, T)), T, T - 100)
    k = up(T, c, 0.3)
    x, y = s_.police(f, m, T, s_.NORTH, 0.35 + 0.65 * k)
    f = foot(film(f, i, 0.45), 380, 0.80)
    if k > 0:
        arrow(f, (x - 30, y - 330), (x, y - 40), YELLOW, 11, k, 0.10, 40, smooth(c, c + 0.5, T))
        write(f, "YOU", x - 40, y - 356, 150, YELLOW, k)
    left(f, "1:25 AT NIGHT", 900, 150, WHITE, up(T, a))
    left(f, "Baltimore, 26 March 2024", 1000, 84, GREY, up(T, a + 0.25))
    tag(f, NIGHT, y=1056)
    return f


def eight(T, a, b, i):
    ids = ("h2",)
    s, e = word("h2", "seven") - 0.1, word("h2", "eighth") - 0.1
    k = smooth(a, s + 0.4, T)
    cam = mix((905, 52, 2.1), (340, 66, 2.3), k)
    cam = mix(cam, (400, 62, 2.6), smooth(s + 0.4, b, T))
    f, m = _map(cam, T, T - 94)
    q = s_.crew(f, m, T, k, s_.WALKS - 1.3 * (T - a))
    f = foot(film(f, i, 0.45), 400, 0.82)
    left(f, "8 MEN", 940, 220, YELLOW, up(T, word("h2", "eight") - 0.1))
    if T > s:
        for one in (q[1], q[4]):
            arrow(f, (one[0] - 6, one[1] - 210), (one[0] + 8, one[1] - 34), WHITE, 7, up(T, s), 0.05, 28, up(T, s, 0.35))
        write(f, "7 repair the road", (q[1][0] + q[4][0]) / 2, min(q[1][1], q[4][1]) - 236, 96, WHITE, up(T, s))
    if T > e:
        x, y = q[-1]
        arrow(f, (x + 30, y + 190), (x + 4, y + 34), WHITE, 7, up(T, e), 0.05, 28, up(T, e, 0.35))
        write(f, "1 INSPECTOR", x + 40, y + 280, 104, WHITE, up(T, e))
    tag(f, MAP, y=1056)
    return f


def number(T, a, b, i):
    """His number. The picture says it once, now, and the film will not come back to it before it is too late."""
    ids = ("h3",)
    n, h = word("h3", "gave") - 0.1, word("h3", "then") - 0.1
    k = smooth(a, n + 0.9, T) - smooth(h, b + 0.6, T) * 0.75
    f, m = g.car(-165 + T, i, mix((0.52, 0.52, 1.0), (0.74, 0.76, 2.0), k), lit=min(1.0, 0.35 + smooth(n - 0.2, n + 0.4, T)), T=T)
    f = corner(film(f, i, 0.45), 0.7)
    if T < h:
        left(f, "HE GAVE YOU", 860, 110, WHITE, up(T, n))
        left(f, "HIS NUMBER", 1000, 150, YELLOW, up(T, n + 0.1))
    else:
        left(f, "Then he walked", 880, 110, WHITE, up(T, h))
        left(f, "out onto the bridge.", 1000, 110, WHITE, up(T, h + 0.1))
    tag(f, SEAT, y=1056)
    return f


def rest(T, a, b, i):
    ids = ("h4",)
    s = word("h4", "theyre") - 0.1
    if T < s:
        f = foot(film(photo("drive", *drift(T, a, s, (900, 560, 1798), (900, 740, 1300))), i, 0.45), 400, 0.85)
        left(f, "The workers have a break.", 985, 112, WHITE, up(T, a))
        label(f, "Real photograph: the same bridge by day. Photo: Brent Moore, CC BY 2.0", x=104, an="l", y=1045, size=28)
        return f
    f, m = _map(mix((160, 62, 2.7), (330, 50, 2.2), smooth(s, b, T)), T, T - 78)
    s_.crew(f, m, T)
    f = foot(film(f, i, 0.45), 360, 0.82)
    left(f, "In their cars,", 900, 112, WHITE, up(T, s))
    left(f, "55 metres above the water", 1008, 112, YELLOW, up(T, word("h4", "high") - 0.1))
    tag(f, MAP, y=1056)
    return f


# ---------------------------------------------------------------- the ship
def dali(T, a, b, i):
    ids = ("s1",)
    n, u = word("s1", "shes") - 0.1, word("s1", "and", 1) - 0.1
    f, m = g.night("behind", mix((0.62, 0.62, 1.62), (0.56, 0.52, 1.04), smooth(a, b, T)))
    f = foot(film(f, i, 0.45), 380, 0.80)
    left(f, "THE DALI", 900, 190, YELLOW, up(T, word("s1", "dali") - 0.12))
    if T > n:
        left(f, "300 metres long", 1008, 100, WHITE, up(T, n))
    if T > u:
        write(f, "YOUR BRIDGE", *p.seen(m, (0.42 * 2304, 0.36 * 1296)), 84, WHITE, up(T, u))
    tag(f, NIGHT, y=1056)
    return f


def out(T, a, b, i):
    """All of its lights go out at once. The bridge, far away, keeps its own."""
    ids = ("s2",)
    o, e = word("s2", "all") - 0.05, word("s2", "engine") - 0.1
    f, m = g.night("behind", mix((0.58, 0.60, 1.30), (0.56, 0.60, 1.48), (T - a) / (b - a)), g.lights_out(T, o))
    f = foot(film(f, i, 0.45), 400, 0.80)
    left(f, "1:25", 880, 170, WHITE, up(T, a))
    if T > e:
        left(f, "NO POWER. NO ENGINE.", 1005, 124, RED, up(T, e))
    elif T > o + 0.3:
        left(f, "ALL LIGHTS OUT", 1005, 124, YELLOW, up(T, o + 0.3))
    tag(f, NIGHT, y=1056)
    return f


def again(T, a, b, i):
    ids = ("s3",)
    r, n, e, d = word("s3", "back") - 0.1, word("s3", "after") - 0.1, word("s3", "engine") - 0.1, word("s3", "dark") - 0.08
    on = g.lights_back(T, r) if T < d else g.lights_out(T, d)
    f, m = g.night("bow", mix((0.62, 0.60, 1.42), (0.60, 0.58, 1.20), (T - a) / (b - a)), on)
    f = foot(film(f, i, 0.45), 400, 0.80)
    if T < e:
        left(f, "Lights back:", 880, 100, WHITE, up(T, r))
        left(f, "58 SECONDS", 1005, 150, YELLOW, up(T, n))
    elif T < d:
        left(f, "The engine stays off.", 1000, 120, WHITE, up(T, e))
    else:
        left(f, "DARK AGAIN", 1000, 170, RED, up(T, d))
    tag(f, NIGHT, y=1056)
    return f


def drifting(T, a, b, i):
    ids = ("s4",)
    d, q = word("s4", "and") - 0.1, word("s4", "pillar") - 0.15
    f, m = g.night("close", mix((0.62, 0.56, 1.12), (0.50, 0.56, 1.40), smooth(a, b, T)))
    f = foot(film(f, i, 0.45), 400, 0.80)
    if T < d:
        left(f, "MORE THAN", 860, 90, WHITE, up(T, a))
        left(f, "100,000 TONNES", 1000, 170, YELLOW, up(T, a + 0.1))
    else:
        left(f, "No engine. No brakes.", 1000, 120, WHITE, up(T, d))
    x, y = p.seen(m, (0.512 * 2304, 0.585 * 1296))
    ring(f, x, y, 120, YELLOW, 10, up(T, q, 0.5))
    tag(f, NIGHT, y=1056)
    return f


# ---------------------------------------------------------------- 114 seconds
STOPS = ((250, "PILOT", "on the ship"), (725, "HIS OFFICE", "on land"), (1200, "BRIDGE POLICE", "duty officer"), (1675, "YOU", "in your car"))


def calls(T, a, b, i):
    """The warning runs from one phone to the next, and the clock runs with it."""
    ids = ("w1", "w2", "w3", "w4")
    t0, t1, t2, t3 = word("w1", "phones"), word("w2", "phones"), word("w3", "call"), ends("w3")
    end = word("w4", "gone") - 0.9
    f, m = g.side(-60 + 3 * T, 66, 1.7, dark=0.62)
    f = film(f, i, 0.45)
    n = 114 * smooth_line(((t0, 0.0), (t1, 45 / 114), (t2, 98 / 114), (t3, 106 / 114), (end, 1.0)), T)
    y = 610
    line(f, [(STOPS[0][0], y), (STOPS[3][0], y)], (0.42, 0.42, 0.42), 7, 0.8)
    go = [(t0, t0 + 1.1), (t1, t1 + 1.0), (t2, t2 + 1.0)]
    for j, (s, e) in enumerate(go):
        k = smooth(s, e, T)
        if k > 0:
            x0, x1 = STOPS[j][0], STOPS[j + 1][0]
            line(f, [(x0, y), (x0 + (x1 - x0) * k, y)], YELLOW, 12)
            if k < 1:
                g.glow(f, x0 + (x1 - x0) * k, y, 26, YELLOW, 1.0)
    for j, (x, who, what) in enumerate(STOPS):
        lit = T >= ([t0] + [e for _, e in go])[j] - 0.02
        r = 62 + 10 * (1 - min(1.0, max(0.0, T - ([t0] + [e for _, e in go])[j]) * 3)) * lit
        p.disc(f, x, y, r, YELLOW if lit else (0.30, 0.30, 0.30))
        write(f, str(j + 1), x, y + 34, 100, (0.08, 0.07, 0.06), 1, shadow=0)
        write(f, who, x, y + 158, 84, WHITE if lit else GREY, 1.0 if lit else 0.6)
        write(f, what, x, y + 216, 52, GREY, 1.0 if lit else 0.5)
    k = up(T, t0, 0.2)
    if T > t0:
        size = 250 + 90 * smooth(end - 0.4, end + 0.1, T)
        write(f, f"{int(n)}", W / 2 - 20, 330, size, RED if n >= 113.5 else WHITE, k, "r")
        write(f, "SECONDS", W / 2 + 20, 330, 120, WHITE, k, "l")
    tag(f, "Reconstruction, drawn by us. Times and calls: accident report NTSB/MIR-25-40, pp. 35 to 49", y=1056)
    return f


def smooth_line(points, T: float) -> float:
    """Straight from point to point."""
    return float(np.interp(T, [q[0] for q in points], [q[1] for q in points]))


def begin(T, a, b, i):
    ids = ("w5",)
    n = word("w5", "you") - 0.1
    f, m = g.car(0, i, mix((0.54, 0.50, 1.24), (0.52, 0.52, 1.0), smooth(a, b, T)), lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    if T < n:
        left(f, "FROM NOW ON:", 860, 100, WHITE, up(T, a))
        left(f, "REAL TIME", 1000, 170, YELLOW, up(T, word("w5", "real") - 0.1))
    else:
        k = up(T, n, 0.2)
        left(f, "76 SECONDS", 1000, 230, YELLOW, k)
    tag(f, SEAT, y=1056)
    return f


# ---------------------------------------------------------------- 76 seconds
def order(T, a, b, i):
    ids = ("k1",)
    f, m = g.car(now(T), i, mix((0.52, 0.52, 1.0), (0.56, 0.54, 1.10), (T - a) / (b - a)), blink=0.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    clock(f, T)
    speaks(f, T, "k1", "POLICE RADIO", (("i", 0, "“I need one of you guys"), ("south", 0, "on the south side,"), ("one", 1, "one of you guys"), ("north", 0, "on the north side,"), ("hold", 0, "hold all traffic"), ("key", 0, "on the Key Bridge."),
                                        ("theres", 0, "There’s a ship approaching"), ("that", 0, "that just lost their steering."), ("so", 1, "So until they get that under control,"), ("weve", 0, "we’ve got to stop all traffic.”")))
    tag(f, RADIO, y=1056)
    return f


def across(T, a, b, i):
    """Your car goes across the road: first on the map, then through the windscreen."""
    ids = ("n1", "k1")
    t, c = now(T), word("n1", "nobody") + 0.9
    if T < c:
        f, m = _map(mix((900, 50, 2.3), (930, 48, 2.7), smooth(a, c, T)), T, t, 1.0)
        k = smooth(word("n1", "you", 1) - 0.1, word("n1", "across") + 0.6, T)
        x, y = s_.police(f, m, T, s_.NORTH, 0.4 + 0.6 * k)
        f = foot(film(f, i, 0.45), 380, 0.82)
        line(f, [(x, y + 30 - 66 * k), (x, y + 30)], RED, 13, k)
        if T > word("n1", "nobody") - 0.1:
            write(f, "CLOSED", x, y - 86, 120, RED, up(T, word("n1", "nobody") - 0.1))
        left(f, "You block the road.", 985, 120, WHITE, up(T, word("n1", "you", 1) - 0.1))
        tag(f, MAP, y=1056)
    else:
        f, m = g.car(t, i, mix((0.58, 0.52, 1.28), (0.54, 0.52, 1.08), smooth(c, b, T)), blink=up(T, c, 0.5), lit=0.42, T=T)
        f = corner(film(f, i, 0.45))
        tag(f, SEAT, y=1056)
    clock(f, T)
    return f


def holding(T, a, b, i):
    ids = ("k2", "k1")
    t = now(T)
    f, m = _map(mix((-480, 52, 2.8), (-420, 54, 2.4), smooth(a, b, T)), T, t, 1.0)
    x, y = s_.police(f, m, T, s_.SOUTH)
    f = foot(film(f, i, 0.45), 380, 0.82)
    k = smooth(word("k2", "holding"), word("k2", "holding") + 0.5, T)
    line(f, [(x, y + 30 - 66 * k), (x, y + 30)], RED, 13, k)
    if T > ends("k2"):
        write(f, "CLOSED", max(x, 330), y - 86, 120, RED, up(T, ends("k2")))
    clock(f, T)
    speaks(f, T, "k2", "THE OTHER OFFICER, SOUTH END", (("im", 0, "“I’m holding traffic now.”"),))
    tag(f, RADIO, y=1056)
    return f


def closed(T, a, b, i):
    ids = ("n2", "k1")
    t = now(T)
    f, m = _map(mix((230, 66, 1.04), (290, 60, 1.5), smooth(ends("n2") - 0.6, b, T)), T, t, 1.0)
    s_.crew(f, m, T, 1.0)
    for w in (s_.NORTH, s_.SOUTH):
        x, y = s_.police(f, m, T, w)
        line(f, [(x, y - 30), (x, y + 24)], RED, 11)
        write(f, "CLOSED", min(max(x, 230), W - 190), y - 62, 84, RED)
    f = foot(film(f, i, 0.45), 330, 0.80)
    left(f, "28 seconds: no more cars", 985, 116, WHITE, up(T, a))
    clock(f, T)
    tag(f, MAP, y=1056)
    return f


def foreman(T, a, b, i):
    ids = ("k3", "k1")
    f, m = g.car(now(T), i, mix((0.56, 0.52, 1.24), (0.52, 0.51, 1.06), smooth(a, b, T)), blink=1.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    clock(f, T)
    speaks(f, T, "k3", "POLICE RADIO", (("is", 0, "“Is there a crew working"), ("bridge", 0, "on the bridge right now?"), ("you", 0, "You might want to notify"), ("whoever", 0, "whoever the foreman is,"), ("see", 0, "see if we can get them"), ("off", 0, "off the bridge temporarily.”")))
    tag(f, RADIO, y=1056)
    return f


def options(f, T, t_go, t_wait, k_go=1.0, k_wait=1.0, y=560) -> None:
    for j, (n, what, t, k) in enumerate((("GO", "to the crew", t_go, k_go), ("WAIT", "for the next car", t_wait, k_wait))):
        q = up(T, t) * k
        if q <= 0.01:
            continue
        x = 104 + 560 * j
        box(f, x, y - 118, x + 520, y + 112, (0.10, 0.08, 0.06), 0.84 * q, 24, YELLOW, 6)
        write(f, "AB"[j], x + 74, y + 50, 160, YELLOW, q)
        write(f, n, x + 142, y + 18, 124, WHITE, q, "l")
        write(f, what, x + 144, y + 80, 58, GREY, q, "l")


def choice(T, a, b, i):
    """The question. The bar shows how long the viewer has; the ship does not wait for him."""
    ids = ("n3", "k1")
    d, w = word("n3", "if") - 0.1, word("n3", "so") - 0.1
    f, m = g.car(now(T), i, mix((0.50, 0.50, 1.20), (0.55, 0.53, 1.06), smooth(a, b, T)), blink=1.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    clock(f, T)
    if T < d:
        left(f, "You’re alone here.", 985, 120, WHITE, up(T, a))
    elif T < w:
        left(f, "Drive out, and the road is open.", 985, 108, WHITE, up(T, d))
    else:
        left(f, "WHAT DO YOU DO?", 940, 170, YELLOW, up(T, w))
    options(f, T, word("n3", "go") - 0.1, word("n3", "wait") - 0.1)
    e = ends("n3") + 0.1
    if T > e:
        k = max(0.0, 1 - (T - e) / (b - e))
        box(f, 104, 985, 104 + 1080, 1003, (0.3, 0.3, 0.3), 0.6, 8)
        box(f, 104, 985, 104 + max(16, 1080 * k), 1003, YELLOW, 1.0, 8)
    tag(f, SEAT, y=1056)
    return f


def officer(T, a, b, i):
    ids = ("k4", "k1")
    f, m = g.car(now(T), i, mix((0.55, 0.53, 1.06), (0.60, 0.52, 1.22), smooth(a, b, T)), blink=1.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    clock(f, T)
    speaks(f, T, "k4", "THE REAL OFFICER", (("ten", 0, "“10-4. Once the other unit"), ("gets", 0, "gets here,"), ("ill", 0, "I’ll ride up on the bridge.”")))
    tag(f, RADIO, y=1056)
    return f


def waited(T, a, b, i):
    ids = ("n4", "k1")
    h, w = word("n4", "he") - 0.1, word("n4", "but") - 0.1
    f, m = g.car(now(T), i, mix((0.60, 0.52, 1.22), (0.63, 0.51, 1.46), smooth(a, b, T)), blink=1.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    clock(f, T)
    if T < h:
        left(f, "That was the real officer.", 985, 112, WHITE, up(T, a))
    elif T < w:
        left(f, "He wanted to go.", 985, 130, WHITE, up(T, h))
    else:
        left(f, "He waited.", 985, 170, WHITE, up(T, w))
    tag(f, SEAT, y=1056)
    return f


def nobody(T, a, b, i):
    """The last seconds: the men on the bridge, then the ship through the windscreen, then nothing."""
    ids = ("n5", "k1")
    t = now(T)
    if t >= g.HIT:
        return np.zeros((H, W, 3), np.uint8)
    c = ends("n5") + 1.6
    if T < c:
        f, m = _map(mix((300, 60, 1.9), (240, 62, 2.3), smooth(a, c, T)), T, t, 1.0)
        s_.crew(f, m, T)
        f = foot(film(f, i, 0.45), 380, 0.82)
        left(f, "Nobody has told them.", 985, 130, YELLOW, up(T, a))
        tag(f, MAP, y=1056)
    else:
        f, m = g.car(t, i, mix((0.60, 0.53, 1.25), (0.61, 0.55, 1.62), smooth(c, T - t + g.HIT, T)), blink=1.0, lit=0.42, T=T)
        f = corner(film(f, i, 0.45), 0.5)
        tag(f, SEAT, y=1056)
    clock(f, T)
    return f


# ---------------------------------------------------------------- afterwards
def wreck(T, a, b, i):
    ids = ("z1",)
    k = up(T, a, 0.9)
    f = dim(foot(film(photo("ntsb", *drift(T, a, b, (1060, 520, 1500), (900, 560, 1850))), i, 0.45), 330, 0.85), 1 - k)
    left(f, "13 seconds after the blow", 985, 104, WHITE, up(T, a + 0.4))
    label(f, WRECK, x=104, an="l", y=1045, size=28, al=k)
    return f


def reached(T, a, b, i):
    ids = ("z2",)
    o = word("z2", "one") - 0.1
    if T < o:
        f, m = g.side(*mix((420, 60, 1.5), (520, 56, 1.8), smooth(a, o, T)), gone=smooth(a + 0.2, a + 1.6, T))
        x, y = s_._xy(m, s_.WALKS + 75 * smooth(a, o - 0.3, T), 2)
        g.glow(f, x, y, 3.4 * m[0, 0], (1, 1, 1), 1.0)
        f = foot(film(f, i, 0.45), 360, 0.82)
        write(f, "The inspector", x + 20, y - 60, 84, WHITE, up(T, a))
        tag(f, "Reconstruction, simplified: what disappears here fell. Accident report NTSB/MIR-25-40", y=1056)
        return f
    f = foot(film(photo("steel", *drift(T, o, b, (1100, 520, 1500), (1100, 480, 1250))), i, 0.45), 330, 0.85)
    left(f, "One worker survived, badly hurt.", 985, 104, WHITE, up(T, o))
    label(f, "Real photograph: Baltimore County, 10 April 2024", x=104, an="l", y=1045, size=28)
    return f


def six(T, a, b, i):
    ids = ("z3",)
    f = dim(film(photo("oak", *drift(T, a, b, (950, 400, 1700), (950, 400, 1600))), i, 0.45), 0.80)
    write(f, "Six of them died.", W / 2, 570, 130, WHITE, up(T, a, 0.5))
    label(f, "Real photograph: US Navy, 2014", x=104, an="l", y=1045, size=28, al=0.7)
    return f


# ---------------------------------------------------------------- the third choice
def three(T, a, b, i):
    ids = ("t1",)
    y, h = word("t1", "two") - 0.1, word("t1", "three") - 0.1
    f, m = g.car(40, i, mix((0.50, 0.50, 1.0), (0.52, 0.52, 1.10), smooth(a, b, T)), blink=0.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    options(f, T, word("t1", "go") - 0.1, word("t1", "wait") - 0.1, y=430)
    if T > h:
        k = up(T, h, 0.2)
        box(f, 104, 604, 624, 834, (0.10, 0.08, 0.06), 0.84 * k, 24, YELLOW, 6)
        write(f, "C", 178, 772, 160, YELLOW, k)
        write(f, "?", 400, 772, 170, WHITE, k)
        left(f, "YOU HAD THREE.", 985, 150, YELLOW, k)
    elif T > y:
        left(f, "I gave you two.", 985, 130, WHITE, up(T, y))
    tag(f, SEAT, y=1056)
    return f


def dashboard(T, a, b, i):
    """The viewer gets two seconds to find it himself, and nothing points at it yet."""
    ids = ("t2",)
    f, m = g.car(40, i, mix((0.52, 0.55, 1.10), (0.56, 0.62, 1.22), smooth(a, b, T)), blink=0.0, lit=0.42, T=T)
    f = corner(film(f, i, 0.45))
    left(f, "LOOK AT YOUR DASHBOARD.", 985, 130, YELLOW, up(T, a))
    tag(f, SEAT, y=1056)
    return f


def phone(T, a, b, i):
    ids = ("t3",)
    f, m = g.car(40, i, mix((0.56, 0.62, 1.22), (0.70, 0.77, 2.4), smooth(a - 0.1, a + 1.1, T)), blink=0.0, lit=0.42 + 0.58 * up(T, a, 0.8), T=T)
    f = corner(film(f, i, 0.45), 0.7)
    x, y = g.middle_of_phone(m)
    ring(f, x, y, 176 * m[0, 0], YELLOW, 13, up(T, a + 0.7, 0.6))
    left(f, "C: YOU CALL HIM", 860, 150, YELLOW, up(T, a + 0.2))
    left(f, "It was there the whole time.", 985, 84, WHITE, up(T, word("t3", "it") - 0.1))
    tag(f, SEAT, y=1056)
    return f


def true(T, a, b, i):
    ids = ("t4",)
    r, n = word("t4", "the") - 0.1, word("t4", "and", 1) - 0.1
    f, m = g.car(40, i, mix((0.70, 0.77, 2.4), (0.68, 0.70, 1.9), smooth(a, b, T)), blink=0.0, lit=1.0, T=T)
    f = corner(film(f, i, 0.45), 0.85)
    if T < r:
        left(f, "I didn’t make that up.", 985, 116, WHITE, up(T, a))
    elif T < n:
        left(f, "Accident report, pages 42 and 47:", 780, 60, GREY, up(T, r))
        left(f, "they had exchanged", 885, 112, WHITE, up(T, r))
        left(f, "their numbers.", 1000, 112, YELLOW, up(T, word("t4", "numbers") - 0.3))
    else:
        left(f, "Nobody called him.", 985, 150, YELLOW, up(T, n))
    tag(f, SEAT, y=1056)
    return f


def blame(T, a, b, i):
    ids = ("t5",)
    n = word("t5", "there") - 0.1
    f = foot(film(photo("wheel", *drift(T, a, b, (1150, 760, 1300), (1250, 720, 1050))), i, 0.45), 420, 0.88)
    if T < n:
        left(f, "The report doesn’t blame him.", 985, 112, WHITE, up(T, a))
    else:
        left(f, "There was no plan", 890, 112, WHITE, up(T, n))
        left(f, "for warning the crew.", 1000, 112, YELLOW, up(T, n + 0.1))
    label(f, "Real photograph: investigators on the Dali. NTSB, 2024", x=W - 100, an="r", y=1048, size=28)
    return f


SAFE = -412.0  # the nearest part that stayed up, 1,694 feet from the vehicles in the middle and 2,928 from the others (p. 178)


def drive(T, a, b, i):
    """The report's own sum: warned together with the police, they have 1:16, and this is how far they have to go."""
    ids = ("t6",)
    go = word("t6", "they", 1) - 0.4
    k = min(max((T - go) / (0.62 * (b - go)), 0.0), 1.0)
    falls = go + 0.70 * (b - go)  # they have arrived, and only then the bridge is gone
    f, m = g.side(*mix((230, 66, 1.12), (20, 62, 1.45), smooth(go, falls, T)), gone=smooth(falls, falls + 0.9, T))
    at = tuple(x + (SAFE - 14 * j - x) * _drives(k, (x - SAFE) / 900) for j, x in enumerate(s_.CREW))
    q = s_.crew(f, m, T, 1.0, s_.WALKS + 80 * k, at)
    f = foot(film(f, i, 0.45), 380, 0.82)
    x, y = s_._xy(m, SAFE, 0)
    arrow(f, (x, y - 200), (x, y - 36), (0.40, 0.90, 0.45), 9, up(T, go), 0.0, 34, up(T, go, 0.35))
    write(f, "THIS PART STAYED UP", max(x, 380), y - 226, 82, (0.45, 0.95, 0.50), up(T, go))
    left(f, "“...may have had sufficient time", 900, 96, WHITE, up(T, word("t6", "they", 1) - 0.1))
    left(f, "to drive” there. NTSB, page 178", 1000, 96, WHITE, up(T, word("t6", "they", 1)))
    tag(f, "Reconstruction, simplified: what disappears here fell. Words and distances: accident report NTSB/MIR-25-40, pp. 177 to 179", y=1056)
    return f


def _drives(k: float, far: float) -> float:
    return smooth(0.0, 0.35 + 0.65 * far, k)


def lives(T, a, b, i):
    ids = ("t7",)
    c = word("t7", "closing") - 0.1
    f, m = _map(mix((700, 52, 1.8), (780, 48, 2.3), smooth(a, b, T)), T, 70 + (T - a), 0.0, gone=1.0)
    x, y = s_.police(f, m, T, s_.NORTH)
    f = foot(film(f, i, 0.45), 380, 0.82)
    left(f, "Closing the bridge", 885, 116, WHITE, up(T, c))
    left(f, "SAVED LIVES", 1008, 150, (0.45, 0.95, 0.50), up(T, word("t7", "saved") - 0.1))
    tag(f, "Reconstruction, simplified. Finding 15 of the accident report NTSB/MIR-25-40", y=1056)
    return f


MEN = ("Alejandro Hernandez Fuentes", "Dorlian Ronial Castillo Cabrera", "Maynor Yasir Suazo-Sandoval", "Carlos Daniel Hernandez Estrella", "Miguel Angel Luna Gonzalez", "José Mynor López")


def names(T, a, b, i):
    ids = ("a1",)
    f = dim(film(photo("oak", *drift(T, a, b, (950, 400, 1600), (950, 380, 1450))), i, 0.45), 0.78 * up(T, a, 0.6) + 0.1)
    t = ends("a1")
    for j, n in enumerate(MEN):
        write(f, n, W / 2, 285 + 112 * j, 92, WHITE, up(T, t - 0.6 + 0.35 * j, 0.6))
    label(f, "Baltimore, 26 March 2024. Real photograph: US Navy, 2014", x=W / 2, y=1045, size=28, al=0.8)
    return f


# ---------------------------------------------------------------- the wire
WIRE = "Reconstruction by us after the photographs in the accident report, NTSB/MIR-25-40, pp. 126 to 140"


def search(T, a, b, i):
    ids = ("b1",)
    w = word("b1", "the", 1) - 0.1
    if T < w:
        k = smooth(a, w, T)
        f, m = g.night("behind", mix((0.60, 0.60, 1.55), (0.60, 0.62, 1.95), k), g.lights_out(T, word("b1", "dark") - 0.1))
        f = foot(film(f, i, 0.45), 380, 0.80)
        left(f, "WHY DID THE LIGHTS GO OUT?", 985, 126, YELLOW, up(T, a))
        tag(f, NIGHT, y=1056)
        return f
    k = (T - w) / (b - w)
    f = g.close_up(g.wires("row"), 0.16 + 0.62 * k, 0.50, 1.75)
    f = foot(film(f, i, 0.4), 330, 0.80)
    left(f, "Do you see it?", 985, 126, WHITE, up(T, w + 0.5))
    tag(f, WIRE, y=1056)
    return f


def loose(T, a, b, i):
    ids = ("b2",)
    l, n = word("b2", "theres") - 0.1, word("b2", "and") - 0.1
    if T < l:
        k = smooth(a, a + 1.4, T)
        w = g.wires("row")
        f, m = p.view(w, (0.5 + (SIXTH[0] - 0.5) * k) * w.shape[1], (0.5 + (SIXTH[1] - 0.5) * k) * w.shape[0], 1.05 + 1.15 * k)
        f = foot(film(f, i, 0.4), 330, 0.80)
        x, y = p.seen(m, (SIXTH[0] * w.shape[1], SIXTH[1] * w.shape[0]))
        ring(f, x, y, 175, YELLOW, 12, up(T, word("b2", "one") - 0.1, 0.6))
        left(f, "ONE LOOSE WIRE", 985, 150, YELLOW, up(T, word("b2", "one") - 0.1))
    else:
        w = g.wires("cut")
        f, m = p.view(w, 0.5 * w.shape[1], 0.5 * w.shape[0], 1.0 + 0.12 * smooth(l, b, T))
        f = foot(film(f, i, 0.4), 330, 0.80)
        if T < n:
            left(f, "The label sat too far down.", 985, 120, WHITE, up(T, l + 1.6))
        else:
            left(f, "So the wire never went all the way in.", 985, 108, YELLOW, up(T, n))
        write(f, "RIGHT", *p.seen(m, (RIGHT * w.shape[1], 0.13 * w.shape[0])), 92, (0.45, 0.95, 0.50), up(T, l + 0.3))
        write(f, "WRONG", *p.seen(m, (WRONG * w.shape[1], 0.13 * w.shape[0])), 92, RED, up(T, l + 0.6))
    tag(f, WIRE, y=1056)
    return f


SIXTH, RIGHT, WRONG = (0.662, 0.62), 0.17, 0.80


def breaker(T, a, b, i):
    ids = ("b3",)
    o, n = word("b3", "breaker") - 0.1, word("b3", "there") - 0.1
    if T < n:
        f, m = g.night("bow", mix((0.62, 0.60, 1.55), (0.62, 0.60, 1.70), smooth(a, n, T)), g.lights_out(T, word("b3", "gone") - 0.25))
        f = foot(film(f, i, 0.45), 380, 0.80)
        left(f, "One contact fails, one breaker opens:", 900, 84, WHITE, up(T, a))
        left(f, "300 METRES OF SHIP, DARK", 1008, 124, YELLOW, up(T, word("b3", "gone") - 0.2))
        tag(f, NIGHT, y=1056)
        return f
    k = (T - n) / (b - n)
    f = foot(film(g.close_up(g.wires("row"), 0.5, 0.5, 1.6 - 0.6 * smooth(0, 1, k)), i, 0.4), 330, 0.80)
    left(f, "THOUSANDS OF THESE ON BOARD", 985, 120, WHITE, up(T, n))
    tag(f, WIRE, y=1056)
    return f


# ---------------------------------------------------------------- the experiment
def meets(T: float, t: float, slow: float = 1.0) -> float:
    """The model's own time, so that the ship meets the pillar at t."""
    return 2.4 + (T - t) * slow


def ready(T, a, b, i):
    ids = ("c1", "c2")
    f = foot(film(g.close_up(g.model("small", meets(T, word("c2", "hit"))), 0.5, 0.5, 1.18 - 0.18 * smooth(a, b, T)), i, 0.3), 200, 0.60)
    left(f, "THE EXPERIMENT", 150, 90, GREY, up(T, a))
    left(f, "WHY DID ALL OF IT FALL?", 280, 140, YELLOW, up(T, a + 0.1))
    tag(f, MODEL, y=1056)
    return f


def small(T, a, b, i):
    ids = ("c2",)
    h, n = word("c2", "hit"), word("c2", "hardly") - 0.1
    f = foot(film(g.model("small", meets(T, h)), i, 0.3), 200, 0.60)
    left(f, "1980: A SMALL SHIP", 170, 110, WHITE, up(T, a))
    if T > n:
        left(f, "HARDLY ANY DAMAGE", 300, 130, (0.45, 0.95, 0.50), up(T, n))
    tag(f, MODEL, y=1056)
    return f


def big(T, a, b, i):
    """Ten times as much, and then nobody says a word while it falls."""
    ids = ("c3",)
    h = ends("c3") + 0.75
    f = foot(film(g.model("big", max(0.0, meets(T, h))), i, 0.3), 200, 0.60)
    if T < h + 0.3:
        al = 1 - up(T, h, 0.3)
        left(f, "2024: TEN TIMES AS BIG", 170, 110, WHITE, al * up(T, a))
        for j, (what, t) in enumerate((("WEIGHT", word("c3", "weight") - 0.1), ("ENERGY", word("c3", "energy") - 0.1))):
            y = 262 + 92 * j
            left(f, what, y + 24, 74, WHITE, al * up(T, a))
            box(f, 400, y - 30, 400 + 100, y - 6, (0.45, 0.95, 0.50), 0.95 * al * up(T, a), 6)
            box(f, 400, y + 4, 400 + 100 + 900 * smooth(t - 0.5, t + 0.4, T), y + 34, RED, 0.95 * al * up(T, a), 6)
            write(f, "×10", 1424, y + 34, 86, RED, al * up(T, t + 0.3), "l")
        write(f, "1980", 516, 254, 34, GREY, al * up(T, a), "l")
    tag(f, MODEL, y=1056)
    return f


AGAIN, SLOWER = 2.85, 0.80  # the second time we see it from the moment when the pillar goes
PILLARS = ((0.279, 0.455), (0.363, 0.495), (0.596, 0.590), (0.875, 0.685))


def pillars(T, a, b, i):
    ids = ("c4",)
    o, t = word("c4", "four") - 0.3, word("c4", "take") - 0.1
    q = 1.2 if T < t else AGAIN + (T - t) * SLOWER
    f = foot(film(g.model("big", q), i, 0.3), 200, 0.60)
    for j, (x, y) in enumerate(PILLARS):
        k = up(T, o + 0.16 * j, 0.15) * (1 - up(T, t + 0.5, 0.4))
        if k > 0.01:
            p.disc(f, x * W, y * H, 46, RED if j == 2 and T > t else YELLOW, k)
            write(f, str(j + 1), x * W, y * H + 26, 78, (0.08, 0.07, 0.06), k, shadow=0)
    if T < t:
        left(f, "ONE PIECE OF STEEL,", 170, 110, WHITE, up(T, a + 0.8))
        left(f, "FOUR PILLARS", 310, 140, YELLOW, up(T, o))
    else:
        left(f, "Take one away...", 180, 130, WHITE, up(T, t))
    tag(f, MODEL + (". Slowed down" if T > t else ""), y=1056)
    return f


def risk(T, a, b, i):
    ids = ("c5",)
    r = word("c5", "the") - 0.1
    f = foot(film(photo("br07", *drift(T, a, b, (820, 700, 1500), (1250, 760, 1150))), i, 0.45), 420, 0.88)
    if T < r:
        left(f, "Nobody had worked it out.", 930, 116, WHITE, up(T, a))
    else:
        k = up(T, word("c5", "thirty") - 0.1, 0.2)
        left(f, "RISK: ALMOST", 800, 90, WHITE, up(T, r))
        left(f, "30 × THE LIMIT", 940, 160, RED, k)
    label(f, "NTSB, 2025. The bridge’s owner, the MDTA, says the ship alone was to blame.", x=W - 100, an="r", y=1018, size=27)
    label(f, "Real photograph: Frenchcheesemuseum", x=W - 100, an="r", y=1054, size=25)
    return f


# ---------------------------------------------------------------- the lesson
def fast(T, a, b, i):
    ids = ("x1",)
    s = word("x1", "said") - 0.25
    f, m = g.car(30 + (T - a), i, mix((0.52, 0.52, 1.0), (0.48, 0.50, 1.14), smooth(a, b, T)), blink=0.8, lit=0.42, T=T)
    f = dim(corner(film(f, i, 0.45)), 0.15)
    if T < s:
        left(f, "When it has to go fast, we choose", 880, 100, WHITE, up(T, a))
        left(f, "between what we’re shown.", 1000, 120, YELLOW, up(T, word("x1", "things") - 0.2))
    else:
        options(f, T, word("x1", "go", 1) - 0.1, word("x1", "wait") - 0.1, y=560)
    tag(f, SEAT, y=1056)
    return f


def third(T, a, b, i):
    ids = ("x2",)
    m_, q = word("x2", "take") - 0.1, word("x2", "third") - 0.1
    f, m = g.car(48 + (T - a), i, mix((0.48, 0.50, 1.14), (0.60, 0.58, 1.25), smooth(a, b, T)), blink=0.8 * (1 - up(T, m_, 0.8)), lit=0.42, T=T)
    f = dim(corner(film(f, i, 0.45)), 0.15)
    options(f, T, a - 1, a - 1, 1 - 0.75 * up(T, m_, 0.4), 1 - 0.75 * up(T, m_, 0.4), y=430)
    if T > q:
        k = up(T, q, 0.2)
        box(f, 104, 604, 624, 834, (0.10, 0.08, 0.06), 0.84 * k, 24, YELLOW, 6)
        write(f, "C", 178, 772, 160, YELLOW, k)
        write(f, "?", 400, 772, 170, WHITE, k)
    elif T > m_:
        left(f, "Take one more second.", 985, 120, WHITE, up(T, m_))
    tag(f, SEAT, y=1056)
    return f


def what(T, a, b, i):
    ids = ("x3",)
    f, m = g.car(56, i, mix((0.60, 0.58, 1.25), (0.70, 0.66, 1.65), smooth(a, b, T)), lit=0.5 + 0.5 * up(T, a, 1.0), T=T)
    f = corner(film(f, i, 0.45))
    left(f, "WHAT ELSE", 830, 170, WHITE, up(T, a))
    left(f, "DO I HAVE?", 1000, 190, YELLOW, up(T, a + 0.15))
    tag(f, SEAT, y=1056)
    return f


def end(T, a, b, i):
    ids = ("y1",)
    c, x = word("y1", "be") - 0.1, word("y1", "and", 1) - 0.1
    k = smooth(x, x + 0.8, T)
    f, m = g.car(20 + (T - a), i, mix((0.70, 0.66, 1.65), (0.52, 0.52, 1.0), smooth(a, x + 1.5, T)), lit=1.0 - 0.4 * k, T=T)
    f = dim(corner(film(f, i, 0.45), 0.84), 0.55 * k)
    if T < x:
        left(f, "Did you think of the phone?", 880, 104, YELLOW, up(T, a))
        left(f, "Be honest, in the comments.", 1000, 92, WHITE, up(T, c))
    else:
        left(f, "Want to be", 420, 130, WHITE, up(T, x, 0.3))
        left(f, "tested again?", 565, 160, YELLOW, up(T, x + 0.2))
        left(f, "The next film is right here.", 690, 92, WHITE, up(T, word("y1", "next") - 0.2))
    tag(f, SEAT, y=1056)
    return f


SHOTS = [
    ("o1", 0.08, fall), ("o2", 0.15, real), ("o3", 0.12, teaser),
    ("h1", 0.25, north), ("h2", 0.12, eight), ("h3", 0.12, number), ("h4", 0.12, rest),
    ("s1", 0.30, dali), ("s2", 0.15, out), ("s3", 0.25, again), ("s4", 0.12, drifting),
    ("w1", 0.25, calls), ("w5", 0.12, begin),
    ("k1", 0.10, order), ("n1", 0.12, across), ("k2", 0.35, holding), ("n2", 0.10, closed), ("k3", 0.12, foreman), ("n3", 0.12, choice), ("k4", 0.15, officer), ("n4", 0.12, waited), ("n5", 0.15, nobody),
    ("z1", 0.60, wreck), ("z2", 0.20, reached), ("z3", 0.40, six),
    ("t1", 0.50, three), ("t2", 0.12, dashboard), ("t3", 0.15, phone), ("t4", 0.25, true), ("t5", 0.15, blame), ("t6", 0.15, drive), ("t7", 0.15, lives), ("a1", 0.40, names),
    ("b1", 0.35, search), ("b2", 0.12, loose), ("b3", 0.15, breaker),
    ("c1", 0.35, ready), ("c2", 0.12, small), ("c3", 0.20, big), ("c4", 0.30, pillars), ("c5", 0.15, risk),
    ("x1", 0.35, fast), ("x2", 0.12, third), ("x3", 0.15, what), ("y1", 0.35, end),
]
