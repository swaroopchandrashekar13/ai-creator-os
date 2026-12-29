"""Short 4 of the Key Bridge film: how long does a warning take from the ship to the first police officer?"""
from __future__ import annotations

import cv2
import numpy as np

from ... import album
from ...kit import ends, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from . import board as g
from . import side as s_
from . import tall
from .tall import GREEN, GREY, NIGHT, RED, SEAT, TOP, WHITE, YELLOW, H, W, bar, big, car, choices, counter, film, first, mix, night, shades, smooth, under, way, write

BASED_ON = (p, g, s_, tall, upright, before, album)
TAIL = 1.4
STOPS = (("PILOT", "on the ship"), ("HIS OFFICE", "on land"), ("BRIDGE POLICE", "duty officer"), ("THE OFFICERS", "at the bridge"))
REPORT = "Reconstruction, drawn by us. Times: accident report NTSB/MIR-25-40"


def lost(T, a, b, i):
    ids = ("p1",)
    n, h = word("p1", "and") - 0.1, word("p1", "just") - 0.1
    if T < h:
        f = first("ntsb", mix((1000, 560, 620), (960, 560, 540), smooth(a - 0.5, h + 0.3, T)), i, "Real photograph: NTSB, Baltimore, 2024")
        write(f, "THIS SHIP,", W / 2, TOP - 20, 130, WHITE)
        write(f, "BALTIMORE, 2024", W / 2, TOP + 115, 130, YELLOW)
        return f
    if T < n:
        f, _ = night("bow", mix((0.63, 0.55, 1.12), (0.63, 0.55, 1.0), smooth(a, n, T)), i, g.lights_out(T, word("p1", "lost") - 0.1))
        write(f, "THIS SHIP JUST LOST", W / 2, TOP - 20, 120, WHITE)
        write(f, "ALL ITS POWER", W / 2, TOP + 125, 158, YELLOW)
    else:
        f, _ = night("close", mix((0.60, 0.55, 1.0), (0.55, 0.55, 1.08), smooth(n, b, T)), i, 0.0)
        big(f, T, n, "AND IT DRIFTS", TOP - 20, 130)
        big(f, T, n + 0.1, "TOWARDS A BRIDGE", TOP + 125, 134, YELLOW)
    under(f, NIGHT, y=1560)
    return f


def ask(T, a, b, i):
    ids = ("p2",)
    s, o = word("p2", "so") - 0.1, [word("p2", w) - 0.12 for w in ("ten", "one", "or")]
    o[1] = word("p2", "minute") - 0.35
    f, _ = night("close", mix((0.55, 0.55, 1.08), (0.53, 0.56, 1.18), smooth(a, b, T)), i, 1.0, 640, 900)
    if T < s:
        big(f, T, -9, "THE PILOT PHONES:", TOP - 20, 120)
        big(f, T, word("p2", "close") - 0.1, "CLOSE THE BRIDGE.", TOP + 125, 128, YELLOW)
    else:
        big(f, T, s, "HOW LONG UNTIL THE", TOP - 40, 112)
        big(f, T, s + 0.1, "FIRST OFFICER KNOWS?", TOP + 85, 112, YELLOW)
    choices(f, T, o, ("10 seconds", "1 minute", "2 minutes"), 1010, 128, size=92)
    bar(f, T, ends("p2") + 0.1, b - 0.1, 1500, 460)
    under(f, NIGHT, y=1620)
    return f


def took(T, a, b, i):
    ids = ("p3", "p4")
    go = [(word("p3", w, n) - 0.1, word("p3", w, n) + 0.9) for w, n in (("pilot", 0), ("office", 1), ("police", 1))]
    f = shades(p.dim(p.film(g.night("close", mix((0.53, 0.56, 1.18), (0.50, 0.55, 1.34), T / b), 1.0)[0], i, 0.4), 0.72), 0, 0)
    n = 114 if T < go[0][0] else int(np.interp(T, [go[0][0], go[0][1], go[1][0], go[1][1], go[2][0], go[2][1]], [0, 45, 45, 98, 98, 114]))
    if T < go[0][0]:
        big(f, T, word("p3", "hundred") - 0.35, "114", 860, 520, YELLOW)
        big(f, T, word("p3", "seconds") - 0.1, "SECONDS", 1040, 170)
    else:
        counter(f, n, TOP + 60, RED if n >= 114 else WHITE)
        way(f, T, STOPS, go)
    under(f, REPORT, y=1560)
    return f


def quick(T, a, b, i):
    ids = ("p4", "p3")
    f = shades(p.dim(p.film(g.night("close", mix((0.50, 0.55, 1.34), (0.49, 0.55, 1.40), T / b), 1.0)[0], i, 0.4), 0.72), 0, 0)
    counter(f, 114, TOP + 60, RED)
    way(f, T, STOPS, [(-3, -2), (-2, -1), (-1.5, -0.5)])
    big(f, T, word("p4", "everybody") - 0.1, "And everybody was quick.", 1470, 100, GREEN)
    under(f, REPORT, y=1560)
    return f


def band(cam, T: float, t: float, crew: bool = False, people: float = 1.0):
    """The whole bridge does not fit into an upright picture: as wide as the frame, with the night above and below it. cam: metres, metres, metres across."""
    src = g._side(0)
    k = W / (cam[2] * g.PX)
    x, y = g.at(cam[0], cam[1])
    m = np.float32([[k, 0, W / 2 - k * x], [0, k, 900 - k * y]])
    f = cv2.warpAffine(src, m, (W, H), flags=cv2.INTER_AREA if k < 0.8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    g.ship_side(f, m, t)
    s_.traffic(f, m, t)
    if crew:
        s_.crew(f, m, T, people)
    return f, m


def closed(T, a, b, i):
    ids = ("p5",)
    c, s = word("p5", "closed") - 0.1, word("p5", "that", 1) - 0.1
    f, m = band((240, 62, 1730), T, 28 * min(1.0, T / max(0.1, c)))
    f = p.film(f, i, 0.4)
    for w in (s_.NORTH, s_.SOUTH):
        x, y = s_.police(f, m, T, w)
        if T > c:
            p.line(f, [(x, y - 40), (x, y + 30)], RED, 13)
            write(f, "CLOSED", min(max(x, 160), W - 160), y - 74, 84, RED)
    counter(f, int(28 * min(1.0, T / max(0.1, c))), TOP + 60, YELLOW, 300, "SECONDS LATER")
    big(f, T, s, "THAT SAVED LIVES", 1330, 134, GREEN)
    under(f, "Reconstruction, simplified. Times: accident report NTSB/MIR-25-40", y=1560)
    return f


def eight(T, a, b, i):
    ids = ("p6",)
    n = word("p6", "and") - 0.1
    f, m = band(mix((240, 62, 1730), (300, 58, 760), smooth(a, a + 1.8, T)), T, 28 + (T - a), True)
    f = p.film(f, i, 0.4)
    big(f, T, a, "8 MEN", TOP + 40, 230, YELLOW)
    big(f, T, word("p6", "still") - 0.1, "ARE STILL UP THERE", TOP + 170, 110)
    big(f, T, n, "48 SECONDS LEFT", 1330, 140, RED)
    under(f, "Reconstruction, simplified. Places: accident report NTSB/MIR-25-40", y=1560)
    return f


def yours(T, a, b, i):
    ids = ("p7",)
    n = word("p7", "in") - 0.1
    f, _ = car(28 + (T - a), i, mix((0.60, 0.50, 1.0), (0.66, 0.50, 1.05), smooth(a, b, T)), T, blink=1.0, lit=0.0, card=0.0)
    big(f, T, -9, "WHAT WOULD", TOP - 20, 150, WHITE, n)
    big(f, T, -9, "YOU HAVE DONE?", TOP + 135, 150, YELLOW, n)
    big(f, T, n, "YOU’RE THE OFFICER.", TOP - 20, 122)
    big(f, T, word("p7", "clock") - 0.1, "THE CLOCK IS REAL.", TOP + 120, 128, YELLOW)
    film(f, T, n + 0.1)
    under(f, SEAT, y=1560)
    return f


SHOTS = [("p1", 0.05, lost), ("p2", 0.12, ask), ("p3", 0.15, took), ("p4", 0.10, quick), ("p5", 0.15, closed), ("p6", 0.12, eight), ("p7", 0.15, yours)]
__all__ = ["GREY", "SHOTS", "TAIL"]
