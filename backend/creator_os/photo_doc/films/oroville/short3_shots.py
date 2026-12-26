"""Short 3 of Oroville, shot by shot: the hole first, then what made it."""
from __future__ import annotations

from ...kit import starts, word
from ..balloon import tall as upright
from ..tricks import panel as p
from ..tricks.panel import RED, WHITE, YELLOW, arrow, ease, ring, write
from . import board as g
from . import tall
from .board import SLAB, drift, on
from .tall import TOP, W, credit, cut, link, say, still, under

BASED_ON = (p, g, tall, upright)
TAIL = 1.6
THEN = ": 7 February 2017"


def bang(T, a, b, i):
    ids = ("w1",)
    h, n = word("w1", "and") - 0.05, word("w1", "next") - 0.15
    if T < n:
        f = still("hole", drift(T, a, n, (1410, 560, 604), (1410, 620, 540)), i, 560, 560)
        write(f, "What did this?", W / 2, TOP - 20, 150, YELLOW)
        say(f, T, 0.0, h, "2 workers heard a BANG.", TOP + 100, 92)
        say(f, T, h, 99, "Then there was a hole.", TOP + 100, 92)
    else:
        f = still("ramp", drift(T, n, b, (700, 1240, 1000), (700, 949, 1067)), i)
        say(f, T, -1, 99, "Next to the tallest dam", TOP - 60, 100)
        say(f, T, -1, 99, "in America", TOP + 56, 100)
    credit(f, THEN)
    return f


def nothing(T, a, b, i):
    ids = ("w2",)
    w = word("w2", "water") - 0.55
    f = still("ramp", drift(T, a, b, (745, 560, 600), (750, 700, 470)), i)
    say(f, T, -1, w, "Nothing had hit it.", TOP - 40, 120)
    say(f, T, w, 99, "It was just WATER.", TOP - 40, 124, YELLOW)
    credit(f, THEN)
    return f


def cracks(T, a, b, i):
    ids = ("w3",)
    s, d = word("w3", "people") - 0.05, word("w3", "decided") - 0.35
    f, at = cut(T, i, 0.0, 0.34, SLAB, 1.25 + 0.10 * ease(0, b, T), 0.42)
    x, y = at["crack"]
    ring(f, x, y - 8, 78, YELLOW, 12, ease(word("w3", "cracks") - 0.1, word("w3", "cracks") + 0.3, T))
    say(f, T, -1, s, "The concrete had cracks.", TOP - 40, 108)
    say(f, T, s, d, "People had seen them.", TOP - 40, 112)
    if T >= d:
        write(f, "“… quickly deemed", W / 2, TOP - 70, 108, YELLOW, ease(d, d + 0.2, T))
        write(f, "to be ‘normal’ …”", W / 2, TOP + 50, 108, YELLOW, ease(d, d + 0.2, T))
        under(f, "Report of the Independent Forensic Team, page S-1", ease(d, d + 0.3, T), TOP + 118, 29)
    under(f, "Reconstruction, simplified: our own shapes and sizes", y=1560)
    return f


def lifted(T, a, b, i):
    ids = ("w4", "w5")
    c, u, l, e, q = word("w4", "cracks") - 0.35, word("w4", "under") - 0.10, word("w4", "pushes") - 0.30, starts("w5") - 0.05, word("w5", "umbrella") - 0.45
    k = 0.6 * ease(c, u + 0.4, T) + 2.4 * ease(l, l + 1.0, T) + 5.0 * ease(word("w5", "comes") - 0.2, b - 0.3, T)
    z = 1.35 - 0.33 * ease(l, b - 0.4, T)
    f, at = cut(T, i, min(k, 8.0), 0.34 + 0.05 * ease(l, b, T), SLAB, z, 0.44)
    x, y = at["crack"]
    ring(f, x, y - 8, 78, YELLOW, 12, 1.0, 1 - ease(l, l + 0.3, T))
    if u <= T < e + 1.0:
        arrow(f, (x + 30, y + 220), (x + 165, y + 76), YELLOW, 15, 1.0, 0.10, 52, ease(u, u + 0.3, T))
    say(f, T, -1, u, "Fast water gets in …", TOP - 40, 112)
    say(f, T, u, l, "… and under it.", TOP - 40, 120)
    say(f, T, l, e, "And it pushes UP.", TOP - 40, 124, YELLOW)
    say(f, T, e, q, "Once an edge is up …", TOP - 40, 112)
    say(f, T, q, 99, "… it’s an umbrella in the wind.", TOP - 40, 88, YELLOW)
    under(f, "Reconstruction, simplified: our own shapes and sizes", y=1560)
    return f


def sunday(T, a, b, i):
    """The last picture goes from the hole to the wall next to it."""
    ids = ("w6",)
    s, d, r, l = word("w6", "sunday") - 0.10, word("w6", "danger") - 0.35, word("w6", "right") - 0.35, word("w6", "full") - 0.55
    if T < s:
        f = still("hole", (1410, 600, 580), i)
        say(f, T, -1, 99, "That was Tuesday.", TOP - 40, 124)
        credit(f, THEN)
    elif T < d:
        f = still("sunday", drift(T, s, d, (1190, 633, 712), (1110, 690, 640)), i, 560, 560)
        write(f, "Sunday:", W / 2, TOP - 60, 110, WHITE)
        write(f, "188,000 people", W / 2, TOP + 70, 146, YELLOW, ease(s + 0.6, s + 0.8, T))
        write(f, "have to leave.", W / 2, TOP + 176, 110, WHITE, ease(s + 0.6, s + 0.8, T))
        credit(f, ": 12 February 2017")
    else:
        k = ease(r - 0.1, r + 0.8, T)
        cam = (960 - 180 * k, 863 - 40 * k, 860 - 60 * k)
        f = still("wide", cam, i, 480, 760, 0.90)
        x, y = on("wide", cam, 800, 700)
        ring(f, x, y, 205, RED, 13, ease(r + 0.4, r + 0.8, T))
        say(f, T, -1, r, "But the danger wasn’t the hole.", TOP - 40, 84)
        say(f, T, r, 99, "It was right NEXT to it.", TOP - 40, 104, RED)
        link(f, T, l) if T >= l else None
        credit(f, ": 15 February 2017", 1620)
    return f


SHOTS = [("w1", 0.08, bang), ("w2", 0.15, nothing), ("w3", 0.20, cracks), ("w4", 0.15, lifted), ("w6", 0.25, sunday)]
