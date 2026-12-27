"""Short 2 of the Hudson film, shot by shot: four runways, four times no. Every quoted word is on the recording, at the time that stands above it."""
from __future__ import annotations

from typing import NamedTuple

import numpy as np

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, box, ease, write
from . import board as g
from . import seat, tall
from .board import LGA, TEB, Sky, flight
from .tall import RECORD, RIVER, TOP, W, banded, big, ground, link, under, way

BASED_ON = (p, g, seat, tall, upright, before, album)
TAIL = 1.6
CAPTAIN, TOWER = "The captain", "The controller"


class Offer(NamedTuple):
    """A runway, and when it is offered and refused: in the Short, and on the recording."""
    name: str
    home: dict
    offered: float
    no: float
    at: tuple[float, float]


def offers() -> list[Offer]:
    return [
        Offer("13", LGA, word("v2", "runway") - 0.1, word("v2", "were") - 0.12, (54, 59)),
        Offer("31", LGA, word("v3", "runway") - 0.1, word("v3", "unable") - 0.12, (80, 84)),
        Offer("4", LGA, word("v3", "runway", 1) - 0.1, word("v3", "im") - 0.12, (95, 99)),
        Offer("1", TEB, word("v4", "runway") - 0.1, word("v4", "we") - 0.12, (130, 134)),
    ]


def talk() -> list[tuple[float, str, str, str, float]]:
    """When a line comes, who says it, its time on the recording, the words, and their size."""
    a, b, c, d = offers()
    return [
        (a.offered, TOWER, "15:28:05", "“...do you want to try|to land runway one three?”", 84),
        (a.no, CAPTAIN, "15:28:10", "“we’re unable.”", 150),
        (b.offered, TOWER, "15:28:31", "“...left traffic for|runway three one.”", 92),
        (b.no, CAPTAIN, "15:28:35", "“unable.”", 170),
        (c.offered, TOWER, "15:28:46", "“...runway four’s|available...”", 100),
        (c.no, CAPTAIN, "15:28:50", "“I’m not sure we can|make any runway.”", 104),
        (d.offered, TOWER, "15:29:21", "“...you can land|runway one at Teterboro.”", 88),
        (d.no, CAPTAIN, "15:29:25", "“we can’t do it.”", 140),
        (word("v4", "okay") - 0.12, TOWER, "15:29:27", "“kay which runway would|you like at Teterboro?”", 90),
        (starts("v5") - 0.05, CAPTAIN, "15:29:28", "“we’re gonna be|in the Hudson.”", 126),
        (word("v5", "im") - 0.12, TOWER, "15:29:33", "“I’m sorry|say again Cactus?”", 112),
    ]


def boxes(f, T, y: float = 330, al: float = 1.0) -> None:
    """The four runways side by side: green while one is offered, crossed out after the answer."""
    for j, o in enumerate(offers()):
        x = W / 2 + (j - 1.5) * 236
        k, no = ease(o.offered, o.offered + 0.15, T) * al, ease(o.no + 0.1, o.no + 0.35, T)
        col = g.GREEN if k > 0 and no <= 0 else (0.42, 0.42, 0.44)
        box(f, x - 104, y - 110, x + 104, y + 110, (0.05, 0.05, 0.05), 0.72 * al, 22, col, 6)
        if k > 0:
            write(f, "RUNWAY", x, y - 52, 46, GREY, k)
            write(f, o.name, x, y + 74, 140, g.GREEN if no <= 0 else WHITE, k * (1 - 0.35 * no))
        if no > 0:
            g.cross(f, x, y, 88, no, RED, 9)


def spoken(f, T, y: float = 1290) -> None:
    now = [q for q in talk() if q[0] <= T]
    if now:
        t, who, when, words, size = now[-1]
        k, col = ease(t, t + 0.14, T), YELLOW if who == CAPTAIN else WHITE
        write(f, f"{who}, {when}", W / 2, y - 120, 54, GREY, k)
        rows = words.split("|")
        for j, row in enumerate(rows):
            write(f, row, W / 2, y + (0 if len(rows) > 1 else 40) + j * size * 1.08, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


def clock(T: float) -> float:
    """The real time after the birds that belongs to this moment of the Short."""
    q = offers()
    at = [(word("v2", "the") - 0.12, 40.0)] + [(t, s) for o in q for t, s in zip((o.offered, o.no), o.at)] + [(starts("v5"), 137.0), (ends("v5") + 1.0, 150.0)]
    return float(np.interp(T, *zip(*at)))


def hudson(T, a, b, i):
    ids = ("v1",)
    c, s = word("v1", "and") - 0.12, word("v1", "say") - 0.15
    f = banded("wings", 700, 430, 1190 - 30 * T, i, 600, 830)
    if T < c:
        write(f, "“we’re gonna be", W / 2, TOP - 10, 138, YELLOW)
        write(f, "in the Hudson.”", W / 2, TOP + 150, 150, YELLOW)
        big(f, T, word("v1", "thats") - 0.1, "The captain, on the radio", 1540, 74)
    else:
        big(f, T, c, "The controller:", TOP - 10, 100, GREY)
        big(f, T, s, "“...say again Cactus?”", TOP + 150, 118)
    under(f, RIVER, y=1465)
    return f


def look(T) -> Sky:
    """One camera over the map for the whole conversation, through all its shots."""
    c, t, n = word("v2", "the") - 0.12, word("v4", "then") - 0.12, starts("v5") - 0.05
    return flight(T, [(0, 1, tall.on(2110, 1130, 1420, 860)), (c, t - c, tall.on(2040, 1120, 1500, 860)), (t - 0.45, 1.25, tall.on(1720, 1090, 1580, 860)), (n - 0.2, 2.8, tall.on(1600, 1200, 1240, 860))])


def radio(T, i):
    """The conversation: the plane where it was, the four runways, and what was said last."""
    cam = look(T)
    f = ground(cam, 0.95, 620, 900)
    q = offers()
    for o in q:
        if o.offered <= T:
            no = ease(o.no + 0.1, o.no + 0.35, T)
            g.runway(f, cam, o.home[o.name], ease(o.offered, o.offered + 0.3, T), g.GREEN if no <= 0 else (0.62, 0.62, 0.66), 13)
    g.named(f, cam, LGA["31"][0], "LaGuardia", 66, 20, -64, 1 - ease(q[3].offered - 1.0, q[3].offered - 0.6, T))
    g.named(f, cam, (1068, 866), "Teterboro", 66, 110, 180, ease(q[3].offered + 0.25, q[3].offered + 0.55, T))
    way(f, cam, clock(T))
    boxes(f, T)
    spoken(f, T)
    under(f, RECORD, y=1545)
    return p.film(f, i, 0.4)


def geese(T, a, b, i):
    ids = ("v2", "v3", "v4", "v5")
    n, c = word("v2", "and") - 0.12, word("v2", "the") - 0.12
    if T >= c:
        return radio(T, i)
    if T < n:
        f = banded("geese", 735 + 12 * T, 420, 1100 - 40 * T, i, 580, 860)
        big(f, T, -1, "2 minutes earlier:", TOP - 10, 124)
        big(f, T, word("v2", "geese") - 0.35, "GEESE.", TOP + 180, 210, YELLOW)
        under(f, "Real photograph: Canada geese, 2025. US Fish and Wildlife Service", y=1490)
    else:
        f = banded("engine", 690, 440, 1150 - 40 * (T - n), i, 580, 860)
        big(f, T, n, "BOTH ENGINES", TOP - 10, 168)
        big(f, T, word("v2", "gone") - 0.15, "GONE.", TOP + 180, 210, YELLOW)
        under(f, "Real photograph: one of them, 23 January 2009. US Army Corps of Engineers", y=1490, size=26)
    return f


def three(T, a, b, i):
    """The next two, at the same airport."""
    ids = ("v2", "v3", "v4", "v5")
    return radio(T, i)


def last(T, a, b, i):
    """The one in New Jersey, and the last words from the plane."""
    ids = ("v2", "v3", "v4", "v5")
    return radio(T, i)


def silence(T, a, b, i):
    ids = ("v6", "v2", "v3", "v4", "v5")
    m, e = word("v6", "about") - 0.12, word("v6", "and") - 0.12
    if T < m:
        f = ground(tall.on(1580 - 10 * T, 1230, 1200, 860), 0.62, 620, 900)
        way(f, tall.on(1580 - 10 * T, 1230, 1200, 860), 150 + 6 * T)
        big(f, T, 0.0, "No answer.", 1330, 190)
        under(f, RECORD, y=1545)
        return p.film(f, i, 0.4)
    if T < e:
        f = banded("alone", 735, 440, 1100 - 40 * (T - m), i, 620, 800)
        big(f, T, m, "1 minute later:", TOP - 10, 124)
        big(f, T, word("v6", "river") - 0.3, "IN THE RIVER.", TOP + 160, 172, YELLOW)
    else:
        f = banded("ferries", 700, 420, 1190 - 40 * (T - e), i, 580, 840)
        big(f, T, e, "ALL 155", TOP - 10, 220, YELLOW)
        big(f, T, word("v6", "lived") - 0.2, "LIVED.", TOP + 190, 200)
    under(f, RIVER, y=1480)
    return f


def why(T, a, b, i):
    ids = ("v7", "v2", "v3", "v4", "v5")
    cam = tall.on(1800, 1100, 1780, 960)
    f = ground(cam, 0.70, 900, 900)
    boxes(f, T, 800)
    write(f, "WHY NO,", W / 2, TOP - 20, 190, WHITE)
    write(f, "4 TIMES?", W / 2, TOP + 180, 210, YELLOW)
    link(f, T, word("v7", "thats") - 0.1, 1130)
    under(f, "Map drawn by us, simplified. Satellite picture: Antti Lipponen, Sentinel-2", y=1545, size=26)
    return p.film(f, i, 0.4)


SHOTS = [("v1", 0.05, hudson), ("v2", 0.12, geese), ("v3", 0.12, three), ("v4", 0.12, last), ("v6", 0.15, silence), ("v7", 0.12, why)]
