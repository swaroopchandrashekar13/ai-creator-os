"""Short 3 of the Hudson film, shot by shot: the viewer is the judge, first with half of the evidence, and then with the rest of it."""
from __future__ import annotations

import numpy as np

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, box, ease, write
from . import board as g
from . import seat, tall
from .board import LGA, STRIKE, flight
from .tall import MADE, PAGE, RIVER, TOP, W, banded, bar, big, cockpit, ground, link, page, strips, under

BASED_ON = (p, g, seat, tall, upright, before, album)
TAIL = 1.6
OURS = "Accident report, page 50. The flight paths are drawn by us"
AT_ONCE = [STRIKE, (2292, 846), (2212, 838), (2130, 900), (2096, 1030), (2128, 1180), (2222, 1326), LGA["13"][0], (2331, 1462)]


def fan(f, cam, T: float, t: float, gap: float = 0.10, long: float = 1.4) -> list[bool]:
    """The fifteen attempts, one started after the other from t. Gives back how the finished ones ended."""
    out = []
    for j, (line, ok, _) in enumerate(g.tries()):
        k = (T - t - gap * j) / long
        if k <= 0:
            continue
        k = min(k, 1.0)
        g.trace(f, cam, g.part(line, 0, max(k, 0.01)), WHITE if k < 1 else g.GREEN if ok else RED, 6, 0.9)
        if k < 1:
            q, h = g.along(line, k)
            g.plane(f, *cam.at(q), 24, h)
        else:
            out.append(ok)
            if not ok:
                g.cross(f, *cam.at(line[-1]), 17, 1, RED, 8)
    return out


def score(f, got: list[bool], y: float) -> None:
    for j in range(15):
        col = (0.42, 0.42, 0.44) if j >= len(got) else g.GREEN if got[j] else RED
        g.plane(f, W / 2 + (j - 7) * 66, y, 29, 0, col)


def both(T, a, b, i):
    """A river, and a runway."""
    ids = ("x1",)
    n, q = word("x1", "but") - 0.12, word("x1", "so") - 0.12
    if T < n:
        f = banded("wings", 700, 430, 1190 - 30 * T, i, 600, 830)
        write(f, "He landed on", W / 2, TOP - 20, 150, WHITE)
        write(f, "A RIVER.", W / 2, TOP + 180, 230, YELLOW)
        under(f, RIVER, y=1465)
        return f
    cam = tall.on(2120, 1150, 1500)
    f = ground(cam)
    strips(f, cam, 1.0, 0.0)
    one = g.smooth(AT_ONCE)
    k = ease(n + 0.3, q - 0.5, T)
    g.trace(f, cam, g.part(one, 0, max(k, 0.01)), g.GREEN, 11)
    x, y = cam.at(STRIKE)
    p.ring(f, x, y, 30, RED, 7)
    o, h = g.along(one, k)
    g.plane(f, *cam.at(o), 44, h)
    if T < q:
        big(f, T, n, "In a simulator:", TOP - 20, 130)
        big(f, T, word("x1", "runway") - 0.3, "A RUNWAY.", TOP + 170, 200, g.GREEN)
    else:
        big(f, T, q, "So was he", TOP - 20, 150)
        big(f, T, word("x1", "wrong") - 0.12, "WRONG?", TOP + 180, 230, YELLOW)
    under(f, OURS)
    return p.film(f, i, 0.4)


def geese(T, a, b, i):
    ids = ("x2",)
    n, r = word("x2", "right") - 0.1, word("x2", "he") - 0.12
    if T < n:
        f = banded("geese", 735 + 12 * T, 420, 1100 - 40 * T, i, 580, 860)
        big(f, T, -1, "Geese.", TOP, 150)
        big(f, T, word("x2", "both") - 0.12, "BOTH engines.", TOP + 180, 160, YELLOW)
        under(f, "Real photograph: Canada geese, 2025. US Fish and Wildlife Service", y=1490)
    elif T < r:
        f = banded("feather", 474, 800 + 30 * (T - n), 900 - 30 * (T - n), i, 560, 900)
        big(f, T, n, "Right after take-off", TOP - 10, 116)
        under(f, "Real photograph: a feather from its left engine. NTSB", y=1510)
    else:
        f = banded("ferries", 700, 420, 1190 - 30 * (T - r), i, 580, 840)
        big(f, T, r, "He chose the river.", TOP - 10, 122)
        big(f, T, word("x2", "everybody") - 0.12, "Everybody LIVED.", TOP + 160, 138, YELLOW)
        under(f, RIVER, y=1465)
    return f


def runs(T, a, b, i):
    ids = ("x3",)
    n = word("x3", "eight") - 0.12
    s, q = word("x3", "same") - 0.12, word("x3", "same", 1) - 0.12
    if T < s:
        f = cockpit(1.0 + T, i, tall.SEAT)
        big(f, T, -1, "Pilots in a", TOP - 10, 130)
        big(f, T, word("x3", "simulator") - 0.4, "SIMULATOR", TOP + 160, 190, YELLOW)
        under(f, MADE)
        return f
    cam = tall.on(1850, 1080, 1830)
    f = ground(cam)
    strips(f, cam)
    got = fan(f, cam, T, s + 0.4, (n - s - 1.6) / 14)
    p.ring(f, *cam.at(STRIKE), 26, YELLOW, 6)
    if T < n:
        big(f, T, s, "The same plane.", TOP - 20, 130)
        big(f, T, q, "The same place.", TOP + 130, 130)
    else:
        big(f, T, n, "8 of 15", TOP + 30, 270, YELLOW)
        big(f, T, word("x3", "landed") - 0.12, "landed on a runway.", TOP + 170, 110)
    score(f, got, 1420)
    under(f, OURS)
    return p.film(f, i, 0.4)


def judge(T, a, b, i):
    """The viewer's verdict, on half of the evidence."""
    ids = ("x4",)
    q, e = word("x4", "was") - 0.12, ends("x4") + 0.1
    f = banded("wings", 700, 430, 1130 - 14 * T, i, 600, 830, 0.42)
    big(f, T, -1, "You’re the JUDGE.", TOP - 20, 142)
    big(f, T, q, "Was he", TOP + 200, 170)
    big(f, T, q + 0.15, "WRONG?", TOP + 420, 270, YELLOW)
    if T > e:
        for x, s in ((W * 0.29, "YES"), (W * 0.71, "NO")):
            box(f, x - 185, 940, x + 185, 1130, (0.10, 0.08, 0.06), 0.78, 28, WHITE, 6)
            write(f, s, x, 1086, 150, WHITE)
    bar(f, T, e, b - 0.2, 1220)
    under(f, RIVER, y=1465)
    return f


def knew(T, a, b, i):
    ids = ("x5",)
    n, m = word("x5", "the") - 0.12, word("x5", "immediately") - 0.35
    f = p.desk()
    k = ease(0.0, 0.3, T)
    page(f, "page50", (330, 14, 960, 224), [(376, 34, 778, 70, ease(n + 0.5, n + 1.1, T))], 760 + 40 * (1 - k), k, -0.8)
    if T > n:
        page(f, "page50", (430, 604, 1060, 730), [(798, 650, 996, 684, ease(m, m + 0.4, T))], 1180, ease(n, n + 0.25, T), 0.6)
    if T < n:
        big(f, T, -1, "What the numbers", TOP - 10, 124)
        big(f, T, -1, "don’t tell you:", TOP + 130, 124)
    else:
        big(f, T, n, "They KNEW.", TOP - 10, 170, WHITE)
        big(f, T, m, "And turned AT ONCE.", TOP + 160, 118, YELLOW)
    under(f, PAGE)
    return p.film(f, i, 0.4)


def waiting() -> tuple[float, float, float]:
    """When he begins to wait, when the reason comes, and when the plane is down."""
    return word("x6", "wait") - 0.35, word("x6", "because") - 0.12, word("x6", "didnt") - 0.35


def wait(T, a, b, i):
    """One plane flies on for 35 seconds, and then turns like the others."""
    ids = ("x6",)
    w, c, last = waiting()
    cam = flight(T, [(0, 1, tall.on(2130, 1130, 1440)), (0.0, b, tall.on(2130, 1120, 1300))])
    f = ground(cam)
    strips(f, cam, 1.0, 0.0)
    line, k0 = g.flown()
    on_ = g.part(line, k0, g.share(35.0))
    x, y = on_[-1]
    back = g.smooth([(x, y), (x - 66, y + 14), (x - 118, y + 78), (x - 108, y + 172), (x - 40, y + 330)])
    k1 = float(np.clip((T - w) / max(0.5, c + 1.2 - w), 0, 1))
    k2 = float(np.clip((T - (last - 1.5)) / 2.0, 0, 1))
    g.trace(f, cam, g.part(line, 0.0, k0), WHITE, 7, 0.75)
    if k1 > 0:
        g.trace(f, cam, g.part(on_, 0, max(0.02, k1)), YELLOW, 12)
    if k2 > 0:
        g.trace(f, cam, g.part(back, 0, max(0.02, k2)), RED, 12)
    p.ring(f, *cam.at(STRIKE), 30, RED, 7)
    q, h = g.along(back, k2) if k2 > 0 else g.along(on_, max(k1, 0.01))
    X, Y = cam.at(q)
    g.plane(f, X, Y, 46, h)
    if k2 >= 1:
        g.cross(f, X, Y, 44, 1, RED, 14)
    t = 35 * k1
    if T < w:
        big(f, T, -1, "1 of the pilots", TOP - 10, 136)
        big(f, T, -1, "had to wait first.", TOP + 140, 124)
    elif T < last:
        write(f, f"{t:.0f} seconds", W / 2, TOP + 40, 200, YELLOW)
        big(f, T, c, "to understand what happened", TOP + 180, 88)
    else:
        big(f, T, last, "It didn’t", TOP - 10, 170)
        big(f, T, last + 0.15, "make it.", TOP + 190, 210, YELLOW)
    under(f, "Drawn by us, simplified. The result: accident report, page 50")
    return p.film(f, i, 0.4)


def yours(T, a, b, i):
    ids = ("x7",)
    y = word("x7", "you") - 0.12
    f = cockpit(6.0 + T, i, tall.SEAT, 900, 900, 0.80)
    write(f, "Now it’s", W / 2, TOP - 20, 140, WHITE)
    write(f, "YOUR 35 SECONDS.", W / 2, TOP + 140, 138, YELLOW)
    link(f, T, y, 1230)
    under(f, MADE, y=1545)
    return f


SHOTS = [("x1", 0.05, both), ("x2", 0.12, geese), ("x3", 0.12, runs), ("x4", 0.12, judge), ("x5", 0.12, knew), ("x6", 0.12, wait), ("x7", 0.15, yours)]
