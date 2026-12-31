"""Short 2 of the Panshet film: three gates. Nothing moves until the viewer has chosen."""
from __future__ import annotations

import cv2
import numpy as np

from ... import album
from ...kit import ends, word
from ..balloon import tall as upright
from ..keybridge import tall as before
from ..tricks import panel as p
from . import board as g
from . import tall
from .tall import GATES, GRAINS, RED, SKY, TOP, WHITE, YELLOW, H, W, bar, big, ease, film, first, flood, gate, mix, sand, shades, smooth, under, write

BASED_ON = (p, g, tall, upright, before, album)
TAIL = 1.4
THREE = (("1", "Closed", 0.0), ("2", "Half open", 52.0), ("3", "Wide open", 150.0))


def rows(T: float, i: int, shown: float = 0.0) -> np.ndarray:
    """The three gates one under the other; when the answer comes, the other two go dark."""
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = (16, 14, 13)
    for j, (n, s, gap) in enumerate(THREE):
        y = 480 + 356 * j
        im = g.look(g.waiting(gap, T), 640, 430, 1010, 700, 336)
        f[y : y + 336, 380:1080] = im if j == 1 else p.dim(im, 0.72 * shown)
        k = 1.0 if j == 1 else 1 - 0.7 * shown
        write(f, n, 80, y + 215, 190, YELLOW, k)
        write(f, s.split()[0], 146, y + 158 if " " in s else y + 200, 84, WHITE, k, "l")
        if " " in s:
            write(f, s.split()[1], 146, y + 250, 84, WHITE, k, "l")
    return p.film(f, i, 0.25)


def ask(T, a, b, i):
    ids = ("q1",)
    e, m, n = word("q1", "flood") - 0.25, word("q1", "one") - 0.2, word("q1", "closed") - 0.2
    if T < e:
        f = flood(T, a, e, i, "breach_tall", (0.50, 0.50, 0.98), (0.49, 0.49, 0.88))
        write(f, "THIS DAM BROKE", W / 2, TOP + 20, 150, YELLOW)
        return f
    if T < m:
        f = flood(T, e, m, i, "street_tall", (0.50, 0.50, 0.98), (0.50, 0.51, 0.88), 9.0)
        big(f, T, word("q1", "five") - 0.2, "5,000 HOMES", TOP + 20, 170, YELLOW)
        return f
    if T < n:
        f = first("satellite", mix((620, 1230, 640), (520, 1290, 420), smooth(m - 0.5, n + 0.4, T)), i, SKY)
        x, y = g.on("satellite", mix((620, 1230, 640), (520, 1290, 420), smooth(m - 0.5, n + 0.4, T)), *g.DAM)
        p.ring(f, x * 1.0, y, 90, YELLOW, 12, 1.0)
        write(f, "ONE OF 3 GATES", W / 2, TOP - 20, 146, WHITE)
        write(f, "BROKE THIS DAM", W / 2, TOP + 130, 146, YELLOW)
        return f
    f = rows(T, i)
    write(f, "WHICH ONE?", W / 2, TOP + 80, 200, YELLOW)
    bar(f, T, ends("q1") + 0.1, b - 0.05, 1590, 440)
    under(f, "Reconstruction, simplified: gate, lake (left) and tunnel (right)", y=1650)
    return f


def answer(T, a, b, i):
    ids = ("q2",)
    n = word("q2", "half") - 0.05
    if T < n + 0.5:
        f = rows(T, i, ease(n - 0.2, n + 0.2, T))
        write(f, "NUMBER 2", W / 2, TOP + 80, 200, YELLOW, ease(n, n + 0.16, T))
        under(f, "Reconstruction, simplified: gate, lake (left) and tunnel (right)", y=1650)
        return f
    f = gate("half", 0.4 + T - n, i, worn=0.4)
    big(f, T, -9, "HALF OPEN", TOP + 60, 220, YELLOW)
    under(f, GATES, y=1650)
    return f


def why(T, a, b, i):
    ids = ("q3",)
    n, m, go = word("q3", "wide") - 0.12, word("q3", "half") - 0.12, word("q3", "stones") + 0.05
    if T < n:
        f = gate("shut", T, i)
        s, col = "It stands still.", WHITE
    elif T < m:
        f = gate("open", T - n, i)
        s, col = "It just runs.", WHITE
    else:
        f = gate("half", 0.2 + T - m, i, cam=(600, 390, 900), worn=smooth(m, go, T), broken=T - go if T > go else -1.0)
        s, col = "IT HAMMERS", YELLOW
    big(f, T, a if T < n else n if T < m else m, "Closed" if T < n else "Wide open" if T < m else "Half open", TOP - 10, 150)
    big(f, T, a + 0.25 if T < n else n + 0.25 if T < m else word("q3", "hammers") - 0.1, s, TOP + 140, 150, col)
    under(f, GATES, y=1650)
    return f


def sinks(T, a, b, i):
    ids = ("q4",)
    n = word("q4", "that", 1) - 0.1
    over = g.RUNS["alone"]["over"]
    s = float(np.interp(T, (a, word("q4", "lake"), b), (70, over, over + 26)))
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = 14
    f[560:1560] = sand("alone", s, 1150, high=1000, foot=1000)
    f = shades(p.film(f, i, 0.25), 0, 380, 0.8)
    big(f, T, -9, "THE DAM ABOVE", TOP - 10, 140)
    big(f, T, a + 0.3, "SINKS INTO THE HOLE", TOP + 130, 130, YELLOW)
    big(f, T, n, "India, 1961", 1500, 150)
    under(f, GRAINS, y=1650)
    return f


def howl(T, a, b, i):
    ids = ("q5",)
    n = word("q5", "half") - 0.3
    f = g.tap("half", T, "_tall")
    more = cv2.GaussianBlur(cv2.resize(f[:3], (f.shape[1], 230), interpolation=cv2.INTER_AREA), (0, 0), 22)
    h, w = f.shape[:2]
    f = np.vstack([more, f])[:h]                                        # some more wall above, so that the words leave the tap free
    c = mix((0.5, 0.5, 1.0), (0.5, 0.47, 0.90), smooth(a, b, T))
    f = shades(p.film(g.look(f, c[0] * w, c[1] * h, c[2] * w, W, H), i, 0.35), 620, 460, 0.82)
    big(f, T, -9, "An old tap", TOP - 10, 150)
    big(f, T, n, "HALF OPEN: IT HOWLS", TOP + 130, 124, YELLOW)
    under(f, "Reconstruction, simplified: an old tap", y=1620)
    return f


def more(T, a, b, i):
    ids = ("q6",)
    cam = mix((1000, 1000, 760), (1700, 640, 860), smooth(a, b, T))
    f = first("satellite", cam, i, SKY, way=0.25 + 0.7 * smooth(a, b - 0.6, T))
    big(f, T, -9, "The gate is only", TOP - 10, 130)
    big(f, T, word("q6", "half") - 0.1, "HALF THE STORY", TOP + 130, 150, YELLOW)
    film(f, T, word("q6", "full") - 0.4)
    return f


SHOTS = [("q1", 0.05, ask), ("q2", 0.10, answer), ("q3", 0.12, why), ("q4", 0.15, sinks), ("q5", 0.15, howl), ("q6", 0.15, more)]
__all__ = ["RED", "SHOTS", "TAIL"]
