"""Short 2 of the Charkhi Dadri film, shot by shot: the controller's decision, and what became of it. What went wrong is left to the film."""
from __future__ import annotations

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from ..tricks.panel import GREY, WHITE, YELLOW, box, ease, write
from . import board as g
from . import night as n_
from . import tall
from .board import mine, report, theirs
from .tall import CUE, LOWER, MADE, RADAR, SPACE, THEIRS, TOP, UPPER, W, banded, bar, big, cabin, city, gap, link, pair, scope, under

BASED_ON = (p, g, n_, tall, upright, before, album)
TAIL = 1.6
SCOPE = (W / 2, 985.0, 455)  # the radar on the screen


def dots(T: float):
    """The two planes on the radar, from the first line to the controller's decision."""
    return mine(0.0, 53.0, 43.0, 40.0), theirs(0.0, 24.0, 34.0, 40.0)


def seat(T, a, b, i):
    ids = ("u1",)
    n, o, q, m = word("u1", "two") - 0.15, word("u1", "one") - 0.12, word("u1", "one", 1) - 0.25, word("u1", "three") - 0.2
    if T < o:
        f = p.dark()
        scope(f, *SCOPE, T, dots(T))
        f = p.film(f, i, 0.3)
        big(f, T, -1, "YOU’RE THE", TOP - 40, 150, WHITE, n)
        big(f, T, -1, "CONTROLLER.", TOP + 130, 186, YELLOW, n)
        big(f, T, n, "2 PLANES,", TOP - 40, 170, WHITE)
        big(f, T, word("u1", "straight") - 0.15, "HEAD-ON.", TOP + 130, 186, YELLOW)
        under(f, RADAR, y=1545)
        return f
    f = city(T)
    u = T - o
    pair(f, T, 260 + 9 * u, 820 - 9 * u, ease(0, 0.7, u))
    f = p.film(f, i, 0.35)
    k, z = ease(o + 0.1, o + 0.3, T), ease(q, q + 0.2, T)
    write(f, "15,000 feet", W / 2, UPPER - 130, 130, CUE, k)
    write(f, "14,000 feet", W / 2, LOWER + 210, 130, THEIRS, z)
    gap(f, T, m)
    big(f, T, o, "Same route.", TOP - 40, 130, WHITE, m)
    big(f, T, o, "Head-on.", TOP + 100, 130, WHITE, m)
    big(f, T, m, "Only", TOP - 40, 130, WHITE)
    big(f, T, m, "300 METRES", TOP + 120, 180, YELLOW)
    under(f, SPACE, y=1545)
    return f


def decide(T, a, b, i):
    """The rule says that he needn't say anything. What does the viewer do?"""
    ids = ("u2", "u1")
    d, e = word("u2", "do") - 0.12, ends("u2") + 0.1
    t = T + starts("u2") - starts("u1")
    f = p.dark()
    scope(f, W / 2, 905.0, 385, t, dots(t))
    f = p.film(f, i, 0.3)
    big(f, T, -1, "By the rules,", TOP - 50, 130, WHITE, d)
    big(f, T, word("u2", "thats") - 0.12, "THAT’S ENOUGH.", TOP + 100, 160, g.PHOSPHOR, d)
    big(f, T, d, "DO YOU WARN", TOP - 50, 160, YELLOW)
    big(f, T, d, "THEM ANYWAY?", TOP + 110, 160, YELLOW)
    for j, s in enumerate(("YES", "NO")):
        k = ease(d + 0.35 + 0.18 * j, d + 0.5 + 0.18 * j, T)
        x = W / 2 + (j - 0.5) * 430
        box(f, x - 195, 1345, x + 195, 1495, (0.10, 0.08, 0.07), 0.95 * k, 22, WHITE if k > 0.6 else None, 5)
        write(f, s, x, 1460, 116, WHITE, k)
    bar(f, T, e, b - 0.12, 1548)
    return f


def warned(T, a, b, i):
    ids = ("u3",)
    w, c, h, q = word("u3", "did") - 0.12, word("u3", "the", 1) - 0.12, word("u3", "didnt") - 0.15, word("u3", "clear") - 0.25
    if T < c:
        f = banded("tower", 482, 440 - 6 * T, 900 - 24 * T, i, 560, 860, 0.72)
        big(f, T, -1, "12 NOVEMBER 1996", TOP - 50, 128, WHITE, w)
        big(f, T, word("u3", "controller") - 0.15, "Delhi’s controller", TOP + 90, 128, WHITE, w)
        big(f, T, w, "HE DID", TOP - 40, 170, WHITE)
        big(f, T, word("u3", "warn") - 0.12, "WARN THEM.", TOP + 130, 186, YELLOW)
        under(f, "Real photograph: Delhi’s control tower today. Quintin Soloviev, CC BY 4.0", y=1490, size=26)
        return f
    f = p.dark()
    k = ease(c, c + 0.25, T)
    report(f, "“...clear and proper...”", W / 2, 1010, T, q, "clear and proper", "THE COURT, JULY 1997", 960, 70, 0.6, -1.6, k)
    f = p.film(f, i, 0.35)
    big(f, T, c, "The court said later:", TOP - 50, 104, GREY)
    big(f, T, h, "HE DIDN’T HAVE TO.", TOP + 100, 140, WHITE)
    big(f, T, word("u3", "his") - 0.12, "And his instructions were", 800, 84, WHITE)
    under(f, "Report of the Court of Inquiry, Government of India, 4.34.1 and 5.2 (l)", y=1490, size=26)
    return f


def vanished(T, a, b, i):
    ids = ("u4",)
    m, d, n = word("u4", "both") - 0.12, word("u4", "disappeared") - 0.05, word("u4", "three") - 0.15
    if T < n:
        f = p.dark()
        scope(f, *SCOPE, T, (mine(0.0, 41.5, 40.0, d), theirs(0.0, 38.5, 40.0, d)))
        f = p.film(f, i, 0.35)
        big(f, T, -1, "1 MINUTE LATER", TOP - 40, 150, WHITE)
        big(f, T, d, "BOTH: GONE.", TOP + 130, 180, WHITE)
        under(f, "Drawn by us, simplified. Court’s report, 2.2.6", y=1545)
        return f
    f = p.film(p.dim(city(T, 0.5), 0.15), i, 0.35)
    k = ease(n, n + 0.5, T)
    write(f, "349", W / 2, 860, 330, WHITE, k)
    write(f, "people on board", W / 2, 1010, 116, WHITE, k)
    under(f, "Real photograph: Delhi from the space station, NASA, 2025", y=1545)
    return f


def why(T, a, b, i):
    ids = ("u5",)
    f = cabin(4 + T, i, 500 - 4 * T, 430, 720 - 8 * T, 1000)
    write(f, "WHAT WENT", W / 2, TOP - 20, 180, WHITE)
    write(f, "WRONG?", W / 2, TOP + 180, 220, YELLOW)
    link(f, T, word("u5", "in") - 0.1, 1245)
    under(f, MADE, y=1545, size=26)
    return f


SHOTS = [("u1", 0.05, seat), ("u2", 0.12, decide), ("u3", 0.12, warned), ("u4", 0.12, vanished), ("u5", 0.12, why)]
