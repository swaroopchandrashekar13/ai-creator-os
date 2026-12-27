"""Short 1 of the Hudson film, shot by shot: both engines are gone, and the viewer has five seconds."""
from __future__ import annotations

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, box, ease, write
from . import board as g
from . import seat, tall
from .board import between, flight
from .tall import MADE, MAP, RIVER, SEAT, TOP, W, banded, bar, big, cockpit, ground, link, strips, under, way

BASED_ON = (p, g, seat, tall, upright, before, album)
TAIL = 1.6
CHOICES = (("LAGUARDIA", "the airport behind you", "laguardia"), ("TETERBORO", "an airport in New Jersey", "teterboro"), ("THE RIVER", "right below you", "river"))
START = 0.6  # so many seconds after the birds this Short begins


def gone(T, a, b, i):
    ids = ("w1",)
    h, n = word("w1", "youre") - 0.12, word("w1", "with") - 0.10
    f = cockpit(START + T, i, between(T, [(0, 1, g.Cam(1545, 1420, 1.75)), (0.0, h - 0.3, g.Cam(1545, 1440, 1.62)), (h - 0.35, 0.8, SEAT)]))
    if T < h:
        write(f, "BOTH ENGINES", W / 2, TOP + 20, 176, WHITE)
        big(f, T, word("w1", "stopped") - 0.35, "ARE GONE.", TOP + 210, 210, YELLOW)
    else:
        big(f, T, h, "3,000 feet", TOP + 20, 190, YELLOW)
        big(f, T, h, "over New York", TOP + 170, 130)
        big(f, T, n, "150 passengers", TOP + 330, 140)
    under(f, MADE)
    return f


def where(T, a, b, i):
    """Three places, and five seconds."""
    ids = ("w2", "w1")
    f = cockpit(START + 6.6 + T, i, SEAT, 900, 560, 0.62)
    write(f, "WHERE DO", W / 2, TOP - 30, 176, YELLOW)
    write(f, "YOU LAND?", W / 2, TOP + 140, 176, YELLOW)
    e = word("w2", "you", 1) - 0.1
    for j, (name, place, _) in enumerate(CHOICES):
        k = ease(e - 0.55 + 0.22 * j, e - 0.40 + 0.22 * j, T)
        if k > 0:
            y = 620 + 196 * j
            box(f, 90, y - 84, W - 90, y + 88, (0.10, 0.08, 0.06), 0.80 * k, 24, YELLOW, 5)
            write(f, "ABC"[j], 180, y + 48, 150, YELLOW, k)
            write(f, name, 290, y + 14, 104, WHITE, k, "l")
            write(f, place, 290, y + 68, 50, GREY, k, "l")
    bar(f, T, ends("w2") + 0.1, b - 0.15, 1190)
    under(f, MADE)
    return f


def took(T, a, b, i):
    """Back was his first idea. Then the river."""
    ids = ("w3",)
    n = word("w3", "but") - 0.12
    r = word("w3", "river") - 0.2
    one, two = tall.on(2150, 1130, 1500), tall.on(1800, 1130, 1780)
    cam = flight(T, [(0, 1, one), (n, b - n - 0.2, two)])
    f = ground(cam)
    strips(f, cam, 1.0, ease(n, n + 0.4, T))
    t = 20 + 18 * min(T / n, 1.0) if T < n else 38 + (205 - 38) * ease(n, b - 0.1, T)
    x, y = way(f, cam, t)
    k = ease(0.2, 0.8, T) * (1 - ease(n, n + 0.3, T))
    if k > 0:
        p.arrow(f, (x, y), cam.at((2330, 1425)), WHITE, 11, k, -0.42)
    big(f, T, -1, "His first idea:", TOP - 10, 120, WHITE, n)
    big(f, T, 0.15, "BACK.", TOP + 180, 210, WHITE, n)
    big(f, T, n, "But then he took", TOP - 10, 120, WHITE)
    big(f, T, r, "THE RIVER.", TOP + 180, 210, YELLOW)
    under(f, MAP)
    return p.film(f, i, 0.4)


def alive(T, a, b, i):
    ids = ("w4",)
    n = word("w4", "and") - 0.12
    if T < n:
        f = banded("ferry", 720 - 20 * T, 430, 1200 - 40 * T, i, 580, 800)
        big(f, T, -1, "The first ferry:", TOP, 120)
        big(f, T, word("w4", "within") - 0.1, "in 3 minutes", TOP + 150, 160, YELLOW)
    else:
        f = banded("wings", 700, 430, 1130 - 40 * (T - n), i, 580, 800)
        big(f, T, n, "ALL 155", TOP + 10, 220, YELLOW)
        big(f, T, word("w4", "lived") - 0.2, "LIVED.", TOP + 210, 200)
    under(f, RIVER, y=1440)
    return f


def runs(T, a, b, i):
    """The fifteen attempts, all at once."""
    ids = ("w5",)
    n = word("w5", "in", 1) - 0.12
    cam = tall.on(1850, 1080, 1830)
    f = ground(cam)
    strips(f, cam)
    for j, (line, ok, _) in enumerate(g.tries()):
        k = ease(0.5 + 0.10 * j, 1.9 + 0.10 * j, T)
        if k > 0:
            g.trace(f, cam, g.part(line, 0, max(k, 0.01)), WHITE if k < 1 else g.GREEN if ok else RED, 6, 0.9)
            if k >= 1 and not ok:
                g.cross(f, *cam.at(line[-1]), 17, 1, RED, 8)
    if T < n:
        write(f, "IN A", W / 2, TOP - 40, 130, WHITE)
        write(f, "SIMULATOR", W / 2, TOP + 120, 190, WHITE)
    else:
        big(f, T, n, "8 of 15", TOP + 30, 270, YELLOW)
        big(f, T, word("w5", "made") - 0.15, "made it to a runway.", TOP + 170, 110)
    under(f, "Accident report, page 50. The flight paths are drawn by us", y=1480)
    return p.film(f, i, 0.4)


def wrong(T, a, b, i):
    """Everybody lived, and still there is a question. The answer is in the film."""
    ids = ("w5",)
    s = word("w5", "so") - 0.12
    if T < s:
        return runs(T, a, s, i)
    f = banded("alone", 735, 445, 1240 - 26 * (T - s), i, 620, 700)
    write(f, "So was he", W / 2, TOP - 20, 150, WHITE)
    big(f, T, s + 0.25, "WRONG?", TOP + 180, 240, YELLOW)
    link(f, T, word("w5", "the") - 0.1, 1440)
    under(f, RIVER, y=1300)
    return f


SHOTS = [("w1", 0.05, gone), ("w2", 0.12, where), ("w3", 0.12, took), ("w4", 0.12, alive), ("w5", 0.12, wrong)]
