"""Short 3 of the Charkhi Dadri film, shot by shot: a question, 18 seconds, and the right answer that came too late."""
from __future__ import annotations

from ... import album
from ...kit import starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from ..tricks.panel import WHITE, YELLOW, ease, write
from . import board as g
from . import night as n_
from . import tall
from .tall import LOWER, MADE, SPACE, TOP, W, banded, big, cabin, city, gap, link, pair, under

BASED_ON = (p, g, n_, tall, upright, before, album)
TAIL = 1.6
WORDS = "Reconstruction. Cockpit voice recorder, translated: court’s report, 4.21"


def asked(T, a, b, i):
    """The first picture has to say what is at stake: nobody in the feed knows yet who asks, or why it matters."""
    ids = ("p1", "v1")
    c, o, h = starts("v1") - 0.05, word("v1", "on") - 0.12, word("v1", "he") - 0.12
    f = cabin(30 + T, i, 520 - 3 * T, 420, 700 - 9 * T, 1010, 0.55)
    if T < h:
        write(f, "18 seconds left:", W / 2, TOP - 70, 116, WHITE)
        write(f, "“What level", W / 2, TOP + 100, 170, YELLOW)
        write(f, "we were given?”", W / 2, TOP + 262, 156, YELLOW)
        big(f, T, c, "A captain, to his crew", 1390, 92, WHITE, o)
        big(f, T, o, "Near Delhi, 12 November 1996", 1390, 78, WHITE)
    else:
        big(f, T, h, "HE HAD", TOP - 20, 170, WHITE)
        big(f, T, word("v1", "eighteen") - 0.15, "18 SECONDS.", TOP + 170, 200, YELLOW)
    under(f, WORDS if T < h else MADE, y=1500, size=26)
    return f


def coming(T, a, b, i):
    """The other plane, and why nobody worried."""
    ids = ("v2",)
    n, m = word("v2", "that") - 0.12, word("v2", "three") - 0.2
    if T < n:
        f = banded("hzaih", 600 + 34 * T, 470, 1208, i, 620, 800, 0.92)
        big(f, T, -1, "ANOTHER PLANE", TOP - 20, 164, WHITE)
        big(f, T, word("v2", "towards") - 0.2, "HEAD-ON.", TOP + 160, 200, YELLOW)
        under(f, "Real photograph: this very plane, London, 1986. Lewis Grant, CC BY 2.0", y=1480, size=26)
        return f
    f = city(T)
    u = T - n
    pair(f, T, 250 + 10 * u, 830 - 10 * u, ease(0, 0.6, u))
    f = p.film(f, i, 0.35)
    big(f, T, n, "That was", TOP - 30, 130, WHITE, m)
    big(f, T, n, "NORMAL.", TOP + 140, 190, WHITE, m)
    big(f, T, m, "Always", TOP - 30, 130, WHITE)
    big(f, T, m, "300 METRES", TOP + 140, 186, YELLOW)
    gap(f, T, m, "of height")
    under(f, SPACE, y=1545)
    return f


def knew(T, a, b, i):
    ids = ("v3", "p3")
    s = starts("p3") - 0.06
    f = cabin(44 + T, i, 800 + 4 * T, 440, 700 - 6 * T, 1010, 0.55)
    big(f, T, -1, "The radio operator", TOP - 30, 124, WHITE, s)
    big(f, T, word("v3", "right") - 0.2, "KNEW IT.", TOP + 150, 200, YELLOW, s)
    big(f, T, s, "“keep the 150th,", TOP - 20, 156, YELLOW)
    big(f, T, word("p3", "dont") - 0.1, "don’t descend”", TOP + 150, 156, YELLOW)
    under(f, WORDS, y=1500, size=26)
    return f


def late(T, a, b, i):
    ids = ("v4",)
    n, m = word("v4", "three") - 0.15, word("v4", "and", 1) - 0.12
    if T < n:
        f = city(T, 0.55)
        pair(f, T, 212 + 7 * T, 868 - 7 * T, 1.0, 370, 0.0, LOWER - 74)  # far apart, and there they stay: what came next is not shown
        f = p.film(f, i, 0.35)
        big(f, T, -1, "ALREADY", TOP - 20, 170, WHITE)
        big(f, T, word("v4", "too") - 0.12, "TOO LOW.", TOP + 160, 200, YELLOW)
        under(f, SPACE, y=1545)
        return f
    f = p.film(p.dim(city(T, 0.5), 0.15), i, 0.35)
    k = ease(n, n + 0.5, T)
    write(f, "349 people", W / 2, 760, 220, WHITE, k)
    big(f, T, m, "No collision in the air", 960, 104, WHITE)
    big(f, T, m + 0.02, "has ever killed more.", 1080, 104, WHITE)
    under(f, "Guinness World Records. Real photograph: Delhi, NASA, 2025", y=1545)
    return f


def why(T, a, b, i):
    ids = ("v5",)
    f = cabin(4 + T, i, 500 - 4 * T, 430, 720 - 8 * T, 1000)
    write(f, "WHY DIDN’T", W / 2, TOP - 20, 176, WHITE)
    write(f, "THEY KNOW?", W / 2, TOP + 170, 190, YELLOW)
    link(f, T, word("v5", "in") - 0.1, 1245)
    under(f, MADE, y=1545, size=26)
    return f


SHOTS = [("p1", 0.05, asked), ("v2", 0.12, coming), ("v3", 0.12, knew), ("v4", 0.12, late), ("v5", 0.12, why)]
