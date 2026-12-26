"""Short 2 of the balloon film, shot by shot: what is missing from a poster, and what was missing from a chart."""
from __future__ import annotations

import math

import cv2
import numpy as np

from ...kit import ends, starts, word
from ..tricks import panel
from ..tricks.panel import GREEN, GREY, RED, WHITE, YELLOW, box, dark, dim, disc, ease, film, line, paper, ring, write
from . import evidence, tall
from .evidence import BAD, COLD, GOOD, WARM, chart, lay_chart, on_chart, photo, travel, wood
from .shots import fall
from .tall import COLS, GOLD, H, ROWS, SEAT, SHADE, TEN, TOP, W, above, crowd, link, person, poster, say, shades, spot, under

BASED_ON = (panel, evidence, tall, fall)
TAIL = 1.4
PLACE = (594, 1700, 0.0)  # the chart on the table
MIDDLE = (594, 1690, 1.44)


def missing_(T, a, b, i):
    """The poster, a pause to think, and everybody who is not on it."""
    ids = ("r1", "r2")
    ask, u = word("r1", "whats") - 0.05, starts("r2") - 0.05
    if T < u:
        cam = above(T, 594, 1700, 1.0)
        f = wood(cam)
        k = ease(-0.15, 0.25, T)
        paper(f, poster(), W / 2, 880 + 50 * (1 - k), turn=-1.2 + 3 * (1 - k), al=1.0, scale=0.98 + 0.008 * T)
        f = shades(film(f, i, 0.5), 300, 420, 0.90)
        say(f, T, -1, ask, "10 toppers on a poster.", 190, 104)
        say(f, T, ask, 99, "What’s missing?", 190, 136, YELLOW)
        if T >= ask:
            end = u - 0.2
            box(f, 220, 1512, 860, 1526, (0.30, 0.30, 0.30), 0.8, 7)
            left = float(np.clip((end - T) / (end - ends("r1")), 0, 1))
            if left > 0.02:
                box(f, 220, 1512, 220 + 640 * left, 1526, YELLOW, 1, 7)
    else:
        k = ease(u, u + 0.9, T)
        f = cv2.addWeighted(crowd(), k, dark(), 1 - k, 0)
        for j, s in enumerate(TEN):
            (x0, y0), (x1, y1) = spot(j), SEAT(*s)
            x0, y0 = W / 2 + (x0 - 430), 880 + (y0 - 620)
            person(f, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, 132 + (62 - 132) * k, GOLD)
        f = shades(film(f, i, 0.4), 420, 520, 0.95)
        say(f, T, u, word("r2", "did") - 0.05, "Everybody else.", 230, 136, YELLOW)
        say(f, T, word("r2", "did") - 0.05, word("r2", "or") - 0.05, "Were there 50 students?", 230, 104)
        say(f, T, word("r2", "or") - 0.05, 99, "Or 5,000?", 230, 136, YELLOW)
    under(f, "Drawing", y=1580, size=26)
    return f


def look(T, a, b, i):
    ids = ("r3", "r4")
    t, cold, warm, so = word("r3", "now") - 0.35, word("r4", "some") - 0.05, word("r4", "some", 1) - 0.05, word("r4", "cant") - 0.40
    cam = travel(T, [(0, 1, 594, 1690, 1.30), (t, 1.0, *MIDDLE)])
    f = wood(cam)
    lay_chart(f, cam, PLACE, chart(), ease(t, t + 0.4, T))
    f = shades(film(f, i, 0.45), 380, 520)
    for q, col, which in ((cold, COLD, (0, 1, 2)), (warm, WARM, (4, 6))):
        for n, j in enumerate(which):
            x, y = on_chart(cam, PLACE, *BAD[j])
            ring(f, x, y, 27, col, 8, ease(q + 0.12 * n, q + 0.3 + 0.12 * n, T), seed=j)
    say(f, T, starts("r3") - 0.05, t, "On a poster, that’s harmless.", 420, 88)
    for p_, q, s, col in ((t, starts("r4") - 0.05, "But now look at this.", WHITE), (starts("r4") - 0.05, cold, "Every dot: a burnt seal", WHITE), (cold, warm, "Some on COLD days …", COLD), (warm, so, "… some on WARM days.", WARM), (so, 99, "So it can’t be the cold?", YELLOW)):
        say(f, T, p_, q, s, 420, 96, col)
    under(f, "Real chart, 1986. The words in blue are ours", ease(t + 0.4, t + 0.6, T), y=1290)
    return f


def rest(T, a, b, i):
    ids = ("r5", "r6")
    t0, warm, here = word("r5", "flights") - 0.05, starts("r6") - 0.05, word("r6", "going") - 0.35
    x = PLACE[0] + (evidence.C(-2.2) - 710.5) * evidence.CHART_W / 1421
    cam = travel(T, [(0, 1, *MIDDLE), (word("r6", "and") - 0.05, 1.3, x + 215, 1690, 1.44)])
    f = wood(cam)
    lay_chart(f, cam, PLACE, chart())
    for j, (gx, gy) in enumerate(GOOD):
        h = fall(j, T, t0)
        if h < 1:
            gx, gy = on_chart(cam, PLACE, gx, gy)
            disc(f, gx, gy - h * (gy + 40), 9.5, (0.20, 0.72, 0.28))
    f = shades(film(f, i, 0.45), 380, 520)
    k = ease(warm, warm + 0.35, T)
    if k > 0:
        (x0, y), (x1, _) = on_chart(cam, PLACE, GOOD[0][0] - 16, evidence.ZERO - 58), on_chart(cam, PLACE, GOOD[-1][0] + 16, evidence.ZERO - 58)
        m = (x0 + x1) / 2
        line(f, [(m - (m - x0) * k, y + 22), (m - (m - x0) * k, y), (m + (x1 - m) * k, y), (m + (x1 - m) * k, y + 22)], WARM, 8)
    (x0, y0), (x1, _) = on_chart(cam, PLACE, evidence.C(-2.2), evidence.ZERO), on_chart(cam, PLACE, evidence.AX, evidence.ZERO)
    for q in range(15):
        if ease(word("r6", "and"), here + 0.5, T) > q / 15:
            line(f, [(x1 + (x0 - x1) * q / 15, y0), (x1 + (x0 - x1) * (q + 0.55) / 15, y0)], WHITE, 6)
    q = ease(here + 0.25, here + 0.55, T)
    if q > 0:
        for sg in (-1, 1):
            line(f, [(x0 - 32 * q, y0 - sg * 32 * q), (x0 + 32 * q, y0 + sg * 32 * q)], RED, 14)
        write(f, "−2°", x0 + 8, y0 - 76, 140, RED, q)
    for p_, u, s, col in ((starts("r5") - 0.05, t0 + 0.5, "Now add the flights", WHITE), (t0 + 0.5, warm, "WITHOUT any damage.", GREEN), (warm, word("r6", "and") - 0.05, "All of them were warm.", WARM), (word("r6", "and") - 0.05, 99, "The next launch: HERE", RED)):
        say(f, T, p_, u, s, 420, 100, col)
    k = ease(word("r6", "and"), word("r6", "and") + 0.3, T)
    under(f, "Real chart. Green dots: figure 7 of the same report", ease(t0, t0 + 0.3, T) * (1 - k), y=1290)
    under(f, "The line is ours. −2 °C is the report’s estimate for the ring", k, y=1290)
    return f


def was(T, a, b, i):
    ids = ("r7",)
    t, only = word("r7", "and") - 0.05, word("r7", "only") - 0.05
    if T < t:
        f = shades(film(photo("launch", 640, 470 - 20 * T, 552 - 8 * T), i, 0.6), 420, 560, 0.75)
        say(f, T, starts("r7") - 0.05, 99, "That was Challenger.", 260, 116)
        write(f, "1986", W / 2, 380, 110, YELLOW, ease(word("r7", "nineteen") - 0.1, word("r7", "nineteen") + 0.1, T))
        under(f, "Real photograph: NASA, 28 January 1986")
    else:
        cam = above(T, *MIDDLE)
        f = wood(cam)
        lay_chart(f, cam, PLACE, chart(1.0, 0.0))
        f = shades(film(f, i, 0.45), 380, 620)
        for j, (x, y) in enumerate(BAD):
            x, y = on_chart(cam, PLACE, x, y)
            ring(f, x, y, 22, RED, 7, ease(only + 0.06 * j, only + 0.25 + 0.06 * j, T), seed=j)
        say(f, T, t, only, "The managers had …", 420, 100)
        say(f, T, only, 99, "… ONLY compared these.", 420, 100, YELLOW)
        under(f, "Real chart: report of the Commission, 1986, page 146", y=1290)
    return f


def best(T, a, b, i):
    """The others light up."""
    ids = ("r8",)
    t = word("r8", "ask") - 0.10
    f = crowd().copy()
    if T >= t:
        q = (T - t) / 0.9
        for r in range(ROWS):
            for c in range(COLS):
                d = math.hypot(c - (COLS - 1) / 2, r - 11) / 17
                k = ease(0, 0.25, q - d)
                if k > 0 and (c, r) not in TEN:
                    person(f, *SEAT(c, r), 58, tuple(p_ + (q_ - p_) * k for p_, q_ in zip(SHADE, (0.92, 0.94, 0.95))))
    for s in TEN:
        person(f, *SEAT(*s), 62, GOLD)
    f = shades(film(f, i, 0.4), 640, 560, 0.97)
    write(f, "When somebody shows", W / 2, 210, 92, WHITE, ease(starts("r8") - 0.05, starts("r8") + 0.1, T))
    write(f, "you their BEST,", W / 2, 320, 122, GOLD, ease(word("r8", "their") - 0.05, word("r8", "their") + 0.1, T))
    k = ease(t, t + 0.15, T)
    write(f, "ask to see the REST.", W / 2, 452, 122, WHITE, k)
    under(f, "Drawing", y=1580, size=26)
    return f


def last(T, a, b, i):
    ids = ("r9",)
    f = dim(film(photo("ice", 700, 760, 700 - 10 * T), i, 0.7), 0.55)
    t = word("r9", "you", 1) - 0.05
    write(f, "Would you have", W / 2, 420, 116, WHITE, 1)
    write(f, "said NO?", W / 2, 560, 160, YELLOW, 1)
    write(f, "Try it yourself.", W / 2, 1100, 100, WHITE, ease(t, t + 0.2, T))
    link(f, T, t)
    under(f, "Real photograph: ice on the launch tower. NASA", y=1640, size=26)
    return f


SHOTS = [("r1", 0.08, missing_), ("r3", 0.15, look), ("r5", 0.15, rest), ("r7", 0.15, was), ("r8", 0.20, best), ("r9", 0.15, last)]
