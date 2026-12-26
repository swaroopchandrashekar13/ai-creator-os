"""Short 1 of Oroville, shot by shot: three times the same sentence, and the hole that walks towards the wall."""
from __future__ import annotations

from ...kit import starts, word
from ..balloon import tall as upright
from ..tricks import panel as p
from ..tricks.panel import RED, WHITE, YELLOW, arrow, dim, ease, ring, write
from . import board as g
from . import tall
from .board import drift, on, photo, said
from .tall import TOP, W, credit, cut, link, say, still, under

BASED_ON = (p, g, tall, upright)
TAIL = 1.6


def told(T, a, b, i):
    ids = ("o1",)
    t, u = word("o1", "told") - 0.10, word("o1", "right") - 0.06
    f = still("sunday", drift(T, a, b, (1190, 633, 712), (1120, 690, 640)), i, 620, 560)
    write(f, "188,000 people …", W / 2, TOP - 20, 142, YELLOW)
    if T >= t:
        write(f, "had to leave their homes.", W / 2, TOP + 104, 96, WHITE, ease(t, t + 0.15, T))
    if T >= u:
        write(f, "RIGHT NOW.", W / 2, TOP + 268, 168, RED, ease(u, u + 0.12, T), scale=0.92 + 0.08 * ease(u, u + 0.15, T))
    credit(f, ": that Sunday, 12 February 2017")
    return f


def drill(T, a, b, i):
    ids = ("o2",)
    f = dim(p.film(photo("spray", *drift(T, a, b, (840, 560, 640), (870, 520, 580))), i, 0.8), 0.62)
    t = word("o2", "three") - 0.10
    write(f, "The sheriff’s message:", W / 2, 470, 88, WHITE, ease(0.1, 0.3, T))
    for j in range(3):
        write(f, "This is NOT A Drill.", W / 2, 700 + 170 * j, 146, WHITE if j < 2 else YELLOW, ease(t + 0.34 * j, t + 0.34 * j + 0.12, T))
    under(f, "Butte County Sheriff on Facebook, 12 February 2017", ease(t, t + 0.2, T), 1160)
    credit(f, " behind it: 11 February 2017")
    return f


def below(T, a, b, i):
    """From the dam to the wall next to it."""
    ids = ("o3",)
    w, o = word("o3", "wall") - 0.10, word("o3", "expected") - 0.05
    k = ease(w - 0.55, w + 0.45, T)
    cam = (1900 - 1110 * k, 863 - 60 * k, 971 - 190 * k)
    f = still("wide", cam, i)
    x, y = on("wide", cam, 800, 700)
    ring(f, x, y, 205, RED, 13, ease(w + 0.35, w + 0.8, T))
    say(f, T, -1, w - 0.35, "The tallest dam in America", TOP - 40, 96)
    say(f, T, w - 0.1, o, "This wall next to it …", TOP - 40, 108)
    say(f, T, o, 99, "… was expected to break", TOP - 60, 104, RED)
    say(f, T, o, 99, "within the hour.", TOP + 60, 104, RED)
    credit(f, ": 15 February 2017")
    return f


def hill(T, a, b, i):
    ids = ("s1",)
    n, h = word("s1", "first") - 0.35, word("s1", "below") - 0.20
    if T < h:
        f = still("sunday", drift(T, a, h, (900, 633, 712), (1010, 633, 700)), i)
        say(f, T, -1, n, "The lake ran over it.", TOP - 40, 108)
        say(f, T, n, 99, "For the first time ever.", TOP - 40, 108, YELLOW)
        credit(f, ": 12 February 2017")
        return f
    f, at = cut(T, i, 0.0, 0.42)
    say(f, T, -1, 99, "Below it: just a hill.", TOP - 40, 116, YELLOW)
    under(f, "Reconstruction, simplified: our own shapes and sizes", y=1560)
    return f


def dig(T, a, b, i):
    ids = ("h4",)
    m, w = word("h4", "move") - 0.35, word("h4", "wall") - 0.10
    k = 1.0 + 1.0 * ease(0, 1.2, T) + 9.0 * ease(m, b + 0.2, T)
    q = ease(m, b, T)
    f, at = cut(T, i, k, 0.70 - 0.24 * q)
    x, y = at["head"]
    if T >= m:
        arrow(f, (x + 130, y - 150), (x - 170, y - 230), YELLOW, 15, ease(m, m + 0.25, T), -0.10, 56)
    say(f, T, -1, m, "The water dug a hole.", TOP - 40, 112)
    say(f, T, m, w, "Then the hole MOVED …", TOP - 40, 112, YELLOW)
    say(f, T, w, 99, "… towards the wall.", TOP - 40, 120, RED)
    under(f, "Reconstruction, simplified: our own shapes and sizes", y=1560)
    return f


def feared(T, a, b, i):
    ids = ("k2",)
    n = word("k2", "nothing") - 0.10
    f, at = cut(T, i, 14.5 + 3.4 * ease(0.0, b, T), 0.34)
    x, y = at["foot"]
    ring(f, x - 30, y - 60, 190, RED, 13, ease(0.35, 0.8, T))
    say(f, T, -1, n, "Without that wall …", TOP - 40, 116)
    say(f, T, n, 99, "… nothing holds the lake.", TOP - 40, 108, RED)
    under(f, "Reconstruction of what they were afraid of.", y=1546, size=34)
    under(f, "It did not happen.", y=1592, size=34)
    return f


def asked(T, a, b, i):
    """The wall held. And the question had been there all the time."""
    ids = ("s2", "s3")
    n, q, l = word("s2", "but") - 0.05, word("s2", "geologists") - 0.15, word("s3", "full") - 0.55
    if T < n:
        f = still("crews", drift(T, a, n, (760, 900, 1012), (680, 860, 920)), i)
        say(f, T, -1, 99, "The wall held.", TOP - 40, 132, p.GREEN)
        credit(f, ": 15 February 2017")
        return f
    f = dim(p.film(photo("gates", *drift(T, n, b, (900, 440, 604), (960, 440, 560))), i, 0.6), 0.66)
    write(f, "4 days earlier:", W / 2, TOP - 40, 116, YELLOW, ease(n, n + 0.2, T))
    said(f, "flaw", [(1, 2, 3, 234), (1, 4, 6), (1, 7, 9), (1, 10, 10)], 106, W / 2, 740, T, word("s2", "fatal") - 0.45, 0.32, -1.6, ease(q, q + 0.25, T))
    write(f, "(the engineers’ name for that wall)", W / 2, 1196, 64, YELLOW, ease(q + 0.6, q + 0.9, T))
    under(f, "Real page: notes of 8 February 2017, in the report", ease(q, q + 0.3, T), 1650)
    under(f, "of the Independent Forensic Team, page L-4", ease(q, q + 0.3, T), 1694)
    s = starts("s3") - 0.05
    if s <= T < l:
        say(f, T, s, l, "What happened to it?", 1370, 112)
    link(f, T, l) if T >= l else None
    return f


SHOTS = [("o1", 0.08, told), ("o2", 0.20, drill), ("o3", 0.20, below), ("s1", 0.20, hill), ("h4", 0.15, dig), ("k2", 0.15, feared), ("s2", 0.15, asked)]
