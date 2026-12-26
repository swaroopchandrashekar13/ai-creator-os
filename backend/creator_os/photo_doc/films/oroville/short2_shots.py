"""Short 2 of Oroville, shot by shot. Everything on the screen is a real photograph."""
from __future__ import annotations

import math

import numpy as np

from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..tricks import panel as p
from ..tricks.panel import GREEN, RED, WHITE, YELLOW, arrow, box, dim, ease, line, ring, write
from . import board as g
from . import tall
from .board import drift, on, photo_in
from .tall import TOP, H, W, credit, link, say, shades, still, under

BASED_ON = (p, g, tall, upright)
TAIL = 1.6


def wall(T, a, b, i):
    ids = ("v1",)
    n = word("v1", "hundred") - 0.20
    f = still("sunday", drift(T, a, b, (1190, 633, 712), (1110, 700, 630)), i, 560, 560)
    write(f, "This wall is about to break.", W / 2, TOP - 60, 92, WHITE)
    write(f, "What would YOU do?", W / 2, TOP + 56, 128, YELLOW, 1.0 if T < n else 0.0)
    say(f, T, n, 99, "188,000 people live below it.", TOP + 50, 92, RED)
    credit(f, ": that Sunday, 12 February 2017")
    return f


def one_way(T, a, b, i):
    ids = ("v2",)
    o, r = word("v2", "only") - 0.30, word("v2", "ramp") - 0.35
    k = ease(o, r + 0.1, T)
    cam = (1500 - 520 * k, 863, 971 - 150 * k)
    f = still("wide", cam, i)
    if T >= r:
        q = [on("wide", cam, x, y) for x, y in ((1015, 735), (960, 860), (850, 1010))]
        arrow(f, q[0], q[-1], YELLOW, 17, 1.0, 0.10, 60, ease(r, r + 0.5, T))
    say(f, T, -1, o, "Get the lake down. Fast.", TOP - 40, 104)
    say(f, T, o, r, "There’s only 1 way:", TOP - 40, 112)
    say(f, T, r, 99, "THIS RAMP.", TOP - 30, 150, YELLOW)
    credit(f, ": 15 February 2017")
    return f


def broken(T, a, b, i):
    """The hole, and the way from the hole up to the gates."""
    ids = ("v3",)
    u, l = word("v3", "breaks") - 0.30, word("v3", "lose") - 0.10
    if T < u:
        f = still("hole", drift(T, a, u, (1410, 560, 604), (1410, 600, 560)), i)
        say(f, T, -1, 99, "But it’s already BROKEN.", TOP - 40, 108, RED)
    else:
        cam = (690, 849, 954)  # the gates stay below the words
        f = still("ramp", cam, i, 230, 560)
        k = ease(u + 0.1, l, T)
        q = [on("ramp", cam, x, y) for x, y in ((706, 1300), (770, 420))]
        e = tuple(q[0][j] + (q[1][j] - q[0][j]) * k for j in (0, 1))
        if k > 0.12:
            arrow(f, q[0], e, RED, 18, 1.0, 0.0, 62)
        if T >= l:
            x, y = on("ramp", cam, 795, 262)
            ring(f, x, y, 128, RED, 13, ease(l, l + 0.35, T))
        say(f, T, u, l, "If it breaks up to here …", 150, 100)
        say(f, T, l, 99, "… you lose the gates, too.", 150, 100, RED)
    credit(f, ": 7 February 2017")
    return f


def two(i: int, T: float) -> np.ndarray:
    """The two things that can break, one above the other."""
    f = np.zeros((H, W, 3), np.uint8)
    h = H // 2
    f[:h] = photo_in("spray", 860, 560, 1.36 + 0.004 * T, W, h)
    f[h:] = photo_in("sunday", 1210, 690, 1.22 + 0.004 * T, W, H - h)
    line(f, [(0, h), (W, h)], (0, 0, 0), 14)
    return p.film(f, i, 0.6)


def vote(T, a, b, i):
    ids = ("v4",)
    s, l, five = word("v4", "send") - 0.30, word("v4", "leave") - 0.30, word("v4", "five") - 0.10
    f = shades(dim(two(i, T), 0.22), 430, 480, 0.80)
    k = ease(starts("v4"), starts("v4") + 0.2, T)
    write(f, "What do you do?", W / 2, 200, 124, YELLOW, k)
    for words, y, on_ in (("OPEN THE GATES", 760, s <= T < l), ("LEAVE THEM", 1250, l <= T < five)) if k > 0.4 else ():  # a dark frame looks like a mistake
        col = YELLOW if on_ else WHITE
        box(f, 120, y - 92, W - 120, y + 88, (0.07, 0.065, 0.06), 0.90 * k, 28, tuple(c * k for c in col), 7)
        write(f, words, W / 2, y + 46, 128, col, k, shadow=0)
    say(f, T, s, 99, "twice as much water, broken ramp", 900, 62)
    say(f, T, l, 99, "and the wall may break", 1390, 62)
    start, end = ends("v4") + 0.15, b - 0.30
    if T >= five:
        q = float(np.clip((end - T) / (end - start), 0, 1))
        box(f, 120, 1470, W - 120, 1488, (0.30, 0.30, 0.30), 0.8, 9)
        if q > 0.02:
            box(f, 120, 1470, 120 + (W - 240) * q, 1488, YELLOW, 1, 9)
        if T < end:
            write(f, str(min(5, math.ceil(q * 5))), W / 2, 1060, 190, YELLOW)
    under(f, "Real photographs: California Department of Water Resources", y=1560)
    return f


def opened(T, a, b, i):
    ids = ("v5",)
    h = word("v5", "held") - 0.45
    f = still("wide", drift(T, a, b, (930, 900, 900), (840, 980, 700)), i)
    say(f, T, -1, h, "They OPENED them.", TOP - 40, 124, YELLOW)
    say(f, T, h, 99, "And the ramp held.", TOP - 40, 124, GREEN)
    credit(f, ": almost twice as much water, 15 February 2017")
    return f


def standing(T, a, b, i):
    ids = ("v6",)
    s = word("v6", "still") - 0.35
    f = still("crews", drift(T, a, b, (800, 900, 1012), (650, 860, 900)), i)
    say(f, T, -1, s, "8 pm: no more water over it.", TOP - 40, 96)
    say(f, T, s, 99, "The wall is still there.", TOP - 40, 112, GREEN)
    credit(f, ": 3 days later")
    return f


def why(T, a, b, i):
    ids = ("v7",)
    d, w, l = word("v7", "turned") - 0.30, word("v7", "why") - 0.05, word("v7", "full") - 0.55
    cam = drift(T, a, b, (1740, 500, 604), (1730, 440, 500))
    f = still("gates", cam, i, 480, 700, 0.90)
    say(f, T, -1, d, "But 2 days earlier …", TOP - 40, 116)
    say(f, T, d, w, "… they turned them DOWN.", TOP - 40, 104, YELLOW)
    say(f, T, w, 99, "Why?", TOP - 10, 210, YELLOW)
    link(f, T, l) if T >= l else None
    credit(f, ": the gates, 7 February 2017", 1620)
    return f


SHOTS = [("v1", 0.08, wall), ("v2", 0.15, one_way), ("v3", 0.15, broken), ("v4", 0.15, vote), ("v5", 0.15, opened), ("v6", 0.15, standing), ("v7", 0.20, why)]
