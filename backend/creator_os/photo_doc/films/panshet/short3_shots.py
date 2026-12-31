"""Short 3 of the Panshet film: when did the radio know?"""
from __future__ import annotations

from ... import album
from ...kit import ends, word
from ..balloon import tall as upright
from ..keybridge import tall as before
from ..tricks import panel as p
from . import board as g
from . import shots as wide
from . import tall
from .tall import NIGHT, RADIO, RED, TOP, WHITE, YELLOW, H, W, bar, big, choices, dam, ease, film, flood, mix, room, shades, smooth, under, write

BASED_ON = (p, g, wide, tall, upright, before, album)
TAIL = 1.4
ROWS = ("Before it broke", "At 7 a.m.", "At 10 a.m.")
HOUSE = "Real page: Lok Sabha Debates, 19 June 1962"


def ask(T, a, b, i):
    ids = ("q1",)
    e, n = word("q1", "flood") - 0.25, word("q1", "when") - 0.12
    if T < e:
        f = flood(T, a, e, i, "breach_tall", (0.50, 0.50, 0.98), (0.49, 0.49, 0.86))
        write(f, "6:30 A.M.", W / 2, TOP - 10, 190, YELLOW)
        write(f, "the dam breaks", W / 2, TOP + 130, 130, WHITE)
        return f
    if T < n:
        f = flood(T, e, n, i, "street_tall", (0.50, 0.50, 0.98), (0.50, 0.51, 0.88), 14.0)
        big(f, T, word("q1", "five") - 0.2, "5,000 HOMES", TOP + 20, 170, YELLOW)
        return f
    f = room(6.5, i, mix((0.5, 0.5, 1.0), (0.535, 0.48, 0.92), smooth(n, b, T)), 560, 1000)
    big(f, T, n, "WHEN DID", TOP - 20, 170)
    big(f, T, n + 0.15, "THE RADIO KNOW?", TOP + 130, 144, YELLOW)
    e = ends("q1") - 0.9
    choices(f, T, (e, e + 0.35, e + 0.7), ROWS, 1080, 126)
    bar(f, T, ends("q1") + 0.2, b - 0.05, 1580, 440)
    under(f, RADIO, y=1650)
    return f


def ten(T, a, b, i):
    ids = ("q2",)
    n = word("q2", "ten", 1) + 0.2
    h = 6.5 + (10 + 10 / 60 - 6.5) * smooth(a - 0.2, n, T)
    f = room(h, i, mix(mix((0.535, 0.48, 0.92), (0.68, 0.38, 0.62), smooth(a, n, T)), (0.70, 0.38, 0.58), smooth(n - 0.3, b + 0.6, T)), 620, 560)
    big(f, T, n - 0.2, "10:10 A.M.", TOP + 40, 230, YELLOW)
    big(f, T, word("q2", "almost") - 0.1, "Almost 4 hours later", TOP + 170, 110)
    under(f, RADIO, y=1620)
    return f


def rang(T, a, b, i):
    ids = ("q3",)
    t = word("q3", "somebody") - 0.1
    f = page("call", 900, [(1, ease(t, t + 0.5, T)), (2, ease(t + 0.4, t + 0.9, T))], (T - a) / (b - a), i)
    big(f, T, -9, "ONLY BECAUSE", TOP - 10, 140)
    big(f, T, t, "SOMEBODY RANG UP", TOP + 130, 136, YELLOW)
    under(f, HOUSE, y=1620)
    return f


@g.lru_cache(maxsize=1)
def _desk():
    im = p.desk()
    return g.look(im, 960, 540, 607, W, H)


@g.lru_cache(maxsize=4)
def slip(name: str) -> g.Excerpt:
    lines, size = {
        "call": ([[(8, 1, 5)], [(9, 1, 4)], [(9, 5, 6), (10, 0, 0)], [(10, 1, 4)]], 74),
        "none": ([[(2, 6, 6), (3, 0, 0)], [(3, 1, 5)], [(4, 0, 3)], [(4, 4, 5), (5, 0, 1)], [(5, 2, 6)], [(6, 0, 2)], [(6, 3, 5)], [(6, 6, 6), (7, 0, 1)]], 84),
    }[name]
    return g.Excerpt("answer", lines, size, most=1000)


def page(name: str, y: int, marks: list, k: float, i: int) -> np.ndarray:
    """A real page on the desk. The camera comes a little closer all the time: a page that stands still looks like a frozen film."""
    f = p.dim(_desk(), 0.15)
    slip(name).on(f, W / 2, y, marks)
    return shades(p.film(g.look(f, W / 2, y + (H / 2 - y) * (1 - 0.05 * k), W * (1 - 0.05 * k), W, H), i, 0.3), 490, 300, 0.7)


def none(T, a, b, i):
    ids = ("q4",)
    t, m = word("q4", "no") - 0.05, word("q4", "any", 1) - 0.05
    f = page("none", 1000, [(0, ease(t, t + 0.6, T)), (7, ease(m, m + 0.5, T))], (T - a) / (b - a), i)
    big(f, T, -9, "IN PARLIAMENT:", TOP - 20, 140)
    under(f, HOUSE, y=1620)
    return f


def late(T, a, b, i):
    ids = ("q5",)
    n = word("q5", "half") - 0.1
    h = 10 + 10 / 60 + (12.5 - 10 - 10 / 60) * smooth(a - 0.2, n + 0.2, T)
    f = room(h, i, mix((0.68, 0.38, 0.62), (0.705, 0.38, 0.57), smooth(a, b, T)), 620, 760)
    big(f, T, -9, "The first warning", TOP - 62, 124)
    big(f, T, n, "12:30 P.M.", TOP + 138, 220, YELLOW)
    m = word("q5", "gone") - 0.5
    if T > m:
        k = ease(m, m + 0.16, T)
        p.box(f, 90, 1320, 90 + 900 * smooth(m, m + 0.9, T), 1364, RED, 0.95, 18)
        write(f, "dam: 6:30", 90, 1290, 76, WHITE, k, "l")
        write(f, "warning: 12:30", 990, 1290, 76, YELLOW, k, "r")
        write(f, "6 HOURS", W / 2, 1530, 210, RED, ease(word("q5", "six") - 0.15, word("q5", "six"), T))
    under(f, RADIO, y=1620)
    return f


def more(T, a, b, i):
    ids = ("q6",)
    f = dam(T, i, mix((0.50, 0.50, 1.0), (0.46, 0.55, 0.80), smooth(a, b, T)))
    big(f, T, -9, "At the dam, they knew", TOP - 20, 112)
    big(f, T, word("q6", "more") - 0.15, "FOR MORE THAN A DAY", TOP + 110, 122, YELLOW)
    film(f, T, word("q6", "full") - 0.4)
    under(f, NIGHT, y=1620)
    return f


SHOTS = [("q1", 0.05, ask), ("q2", 0.10, ten), ("q3", 0.15, rang), ("q4", 0.12, none), ("q5", 0.15, late), ("q6", 0.15, more)]
