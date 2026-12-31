"""Short 1 of the Panshet film: two dams of sand, and only one of them gets bags."""
from __future__ import annotations

import numpy as np

from ... import album
from ...kit import ends, word
from ..balloon import tall as upright
from ..keybridge import tall as before
from ..tricks import panel as p
from . import board as g
from . import tall
from .tall import GRAINS, NIGHT, RADIO, RED, TOP, WHITE, YELLOW, H, W, bar, big, choices, dam, ease, film, flood, mix, room, smooth, two, under, write

BASED_ON = (p, g, tall, upright, before, album)
TAIL = 1.4


def city(T, a, b, i):
    ids = ("q1",)
    e, n = word("q1", "flood") - 0.25, word("q1", "day") - 0.25
    if T < e:
        f = flood(T, a, e, i, "breach_tall", (0.50, 0.50, 0.98), (0.49, 0.49, 0.88))
        write(f, "THIS DAM BROKE", W / 2, TOP + 20, 150, YELLOW)
        return f
    if T < n:
        f = flood(T, e, n, i, "street_tall", (0.50, 0.50, 0.98), (0.50, 0.51, 0.88), 4.0)
        big(f, T, word("q1", "five") - 0.2, "5,000 HOMES", TOP + 20, 170, YELLOW)
        return f
    f = dam(T, i, mix((0.50, 0.50, 1.0), (0.46, 0.55, 0.78), smooth(n, b, T)))
    big(f, T, n, "THE DAY BEFORE", TOP - 20, 140)
    big(f, T, word("q1", "almost") - 0.1, "1 CM", TOP + 200, 230, YELLOW)
    big(f, T, word("q1", "every") - 0.1, "every minute", TOP + 325, 120, YELLOW)
    under(f, NIGHT, y=1620)
    return f


PAGE = "Real page: R. B. Jansen, US Interior Department, 1980"


@g.lru_cache(maxsize=1)
def slip() -> g.Excerpt:
    return g.Excerpt("report", [[(3, 0, 1)], [(3, 2, 3)], [(3, 4, 6)]], 116, most=960)


def bags(T, a, b, i):
    ids = ("q2",)
    f = dam(T, i, mix((0.46, 0.55, 0.78), (0.44, 0.58, 0.62), smooth(a, b, T)), 700, 900, 0.86)
    big(f, T, -9, "Bags of earth", TOP - 20, 140)
    n, m = word("q2", "bags") - 0.2, word("q2", "does") - 0.15
    if T < m:                                                   # the real record, as far as it doesn't give the answer away
        slip().on(f, W / 2, 900, [(0, ease(n + 0.3, n + 0.9, T)), (1, ease(n + 0.9, n + 1.4, T))], ease(a, a + 0.16, T))
        under(f, PAGE, y=1575)
        under(f, NIGHT, y=1620)
        return f
    big(f, T, word("q2", "does") - 0.1, "DOES THAT HELP?", TOP + 130, 146, YELLOW)
    choices(f, T, (word("q2", "yes") - 0.1, word("q2", "no") - 0.1), ("Yes, it does", "No, too late"), 1160)
    bar(f, T, ends("q2") + 0.1, b - 0.05, 1530, 440)
    under(f, NIGHT, y=1620)
    return f


def _t(T: float) -> float:
    """Both dams at the same time of the simulation."""
    one, last = g.RUNS["alone"]["over"], g.RUNS["bags"]["over"]
    a, e, f = word("q3", "we"), ends("q3"), ends("q4")
    return float(np.interp(T, (a, e, e + 2.0, f + 0.4, f + 2.5, f + 4.5), (6, one - 45, one, last - 18, last, last + 24)))


def twice(T, a, b, i):
    ids = ("q3", "q4")
    s = _t(T)
    f = two(s, i)
    write(f, "THE SAME DAM, TWICE", W / 2, TOP + 20, 120, WHITE)
    for j, (run, t, name, col) in enumerate((("alone", word("q3", "nobody") - 0.1, "Nobody helps", WHITE), ("bags", word("q3", "into") - 0.1, "With bags", YELLOW))):
        y = 430 + 660 * j
        write(f, name, 50, y + 86, 84, col, ease(t, t + 0.16, T), "l")
        x = 960 * 1080 / 1500
        del x
        q = y + 600 - (960 - g.LAKE_Y) * 1080 / 1500
        for k in range(0, 1080, 44):
            p.line(f, [(k, q), (k + 26, q)], (1.0, 0.80, 0.42), 4, 0.8)
        if s > g.RUNS[run]["over"]:
            write(f, "GONE", W / 2, y + 380, 230, RED, ease(g.RUNS[run]["over"], g.RUNS[run]["over"] + 5, s))
    under(f, GRAINS + ". Blue line: the lake behind it", y=1735)
    return f


def buys(T, a, b, i):
    ids = ("q5",)
    f = two(_t(T), i)
    f = p.dim(f, 0.62)
    one, last = g.RUNS["alone"]["over"], g.RUNS["bags"]["over"]
    k = smooth(a, a + 0.9, T)
    for j, (name, v, col) in enumerate((("Nobody helps", one, WHITE), ("With bags", last, YELLOW))):
        y = 760 + 300 * j
        write(f, name, 90, y - 30, 96, col, 1.0, "l")
        p.box(f, 90, y, 90 + 900 * v / last * k, y + 96, col, 0.95, 12)
    big(f, T, word("q5", "but") - 0.1, "THEY BUY TIME", TOP + 90, 160, YELLOW)
    under(f, GRAINS, y=1735)
    return f


def held(T, a, b, i):
    ids = ("q6",)
    n = word("q6", "twenty") - 0.1
    f = dam(T, i, mix((0.44, 0.58, 0.62), (0.46, 0.54, 0.80), smooth(a, b, T)), 900, 500, 0.80)
    z = 1 + int(24 * smooth(word("q6", "one") - 0.1, n + 0.35, T))
    write(f, str(z), W / 2, TOP + 290, 400, YELLOW)
    write(f, "HOUR" if z == 1 else "HOURS", W / 2, TOP + 440, 150, WHITE)
    big(f, T, -9, "On the real dam", TOP - 60, 110)
    under(f, NIGHT, y=1620)
    return f


def silent(T, a, b, i):
    ids = ("q7",)
    f = room(6.5, i, mix((0.5, 0.5, 1.0), (0.55, 0.52, 0.88), smooth(a, b, T)))
    big(f, T, -9, "THE CITY’S RADIO", TOP - 20, 130)
    big(f, T, word("q7", "nothing") - 0.2, "HEARD NOTHING", TOP + 120, 150, YELLOW)
    film(f, T, word("q7", "full") - 0.4)
    under(f, RADIO, y=1620)
    return f


SHOTS = [("q1", 0.05, city), ("q2", 0.12, bags), ("q3", 0.12, twice), ("q5", 0.12, buys), ("q6", 0.15, held), ("q7", 0.15, silent)]
__all__ = ["H", "SHOTS", "TAIL"]
