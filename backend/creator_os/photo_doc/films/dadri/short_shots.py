"""Short 1 of the Charkhi Dadri film, shot by shot: find somebody in a crowd, and listen. The umbrella is really there, and the last picture but one shows where."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from ..tricks.panel import GREY, WHITE, YELLOW, box, ease, ring, write
from . import board as g
from . import night as n_
from . import tall
from .tall import H, MADE, TOP, W, bar, big, cabin, link, under

BASED_ON = (p, g, n_, tall, upright, before, album)
TAIL = 1.6
PLACE = "Real photograph: Dum Dum Junction, Kolkata, 2024. Umbrella drawn by us"
UMBRELLA, BAG = (706.0, 318.0), (606.0, 838.0)  # where they are in the photograph
Y0, HIGH = 560, 930  # the photograph on the screen
ALL = (672.0, 690.0, 1240.0)  # its middle and how much of it is shown: the whole crowd
GREEN = (0.45, 0.95, 0.50)


@lru_cache(1)
def platform() -> np.ndarray:
    """The photograph in the evening, with an open umbrella in the dark under the roof, half behind somebody's head. It has to be found, not seen:
    whoever has it in the first second listens to the loudspeaker again."""
    im = n_.album.levels("station")[0].astype(np.float32) * np.float32([0.90, 0.80, 0.74])
    n, wide, high = 8, 62, 27
    a = np.zeros((110 * n, 130 * n, 4), np.float32)
    cx, cy = 65 * n, 50 * n
    q = np.linspace(math.pi, 2 * math.pi, 40)
    top = np.stack([cx + wide / 2 * n * np.cos(q), cy + high * n * np.sin(q)], 1)
    rim = []
    for j in range(5):  # its lower edge hangs in five small bows
        u = np.linspace(0, 1, 12)
        x1, x0 = cx + wide * n * (0.5 - j / 5), cx + wide * n * (0.5 - (j + 1) / 5)
        rim += [(x1 + (x0 - x1) * k, cy - 4.2 * n * math.sin(math.pi * k)) for k in u]
    shape = np.round(np.vstack([top, np.float32(rim)])).astype(np.int32)
    cv2.line(a, (cx, cy - 4 * n), (cx, cy + 34 * n), (24, 24, 26, 1), int(2.2 * n))
    cv2.fillPoly(a, [shape], (35, 31, 96, 1))
    for j in range(1, 5):  # a panel of cloth between two ribs is lighter on the side of the light
        x = cx + wide * n * (j / 5 - 0.5)
        pts = np.stack([np.linspace(cx, x, 14), cy - high * n + (high - 3) * n * np.linspace(0, 1, 14) ** 1.7], 1)
        cv2.polylines(a, [np.round(pts).astype(np.int32)], False, (28, 25, 68, 1), int(1.3 * n), cv2.LINE_AA)
    light = np.clip(1.24 - 0.60 * (np.arange(130 * n) / (130 * n)), 0, 2)[None, :, None]
    a[..., :3] *= light
    cv2.line(a, (cx, cy - (high + 5) * n), (cx, cy - high * n), (30, 30, 34, 1), 2 * n)
    a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.15 * n), (130, 110), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:110, 0:130].astype(np.float32)
    for hx, hy, rx, ry in ((52, 62, 17, 18), (92, 70, 20, 18)):  # the heads in front of it
        a *= np.clip((((xx - hx) / rx) ** 2 + ((yy - hy) / ry) ** 2 - 0.86) / 0.30, 0, 1)[..., None]
    x0, y0 = int(UMBRELLA[0]) - 65, int(UMBRELLA[1]) - 36
    s = im[y0 : y0 + 110, x0 : x0 + 130]
    s[:] = s * (1 - a[..., 3:]) + a[..., :3] + np.random.default_rng(4).normal(0, 2.2, s.shape[:2])[..., None] * a[..., 3:]
    return np.clip(im, 0, 255).astype(np.uint8)


@lru_cache(1)
def _blurred() -> np.ndarray:
    im = platform()
    return cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, 300:1080], (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC), alpha=0.26)


def crowd(cam: tuple[float, float, float], i: int, light: float = 1.0):
    """The photograph as a band across the frame, and where a place in it is on the screen."""
    im, (cx, cy, wide) = platform(), cam
    h, w = im.shape[:2]
    k = max(W / wide, HIGH / h)
    cx, cy = min(max(cx, W / 2 / k), w - W / 2 / k), min(max(cy, HIGH / 2 / k), h - HIGH / 2 / k)
    f = _blurred().copy()
    f[Y0 : Y0 + HIGH] = cv2.convertScaleAbs(cv2.warpAffine(im, np.float32([[k, 0, W / 2 - k * cx], [0, k, HIGH / 2 - k * cy]]), (W, HIGH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), alpha=light)
    return p.film(f, i, 0.4), lambda q: (W / 2 + k * (q[0] - cx), Y0 + HIGH / 2 + k * (q[1] - cy))


def between(T: float, a: float, b: float, one, two):
    """A camera that goes from one part of the crowd to another."""
    k = min(max((T - a) / max(1e-3, b - a), 0.0), 1.0)
    k = k * k * (3 - 2 * k)
    return one[0] + (two[0] - one[0]) * k, one[1] + (two[1] - one[1]) * k, one[2] * (two[2] / one[2]) ** k


def ticket(f, k: float = 1.0) -> None:
    """Which train it is. Without it nobody could know what to listen for."""
    if k > 0.01:
        box(f, W - 536, 1352, W - 34, 1468, (0.08, 0.76, 0.96), k, 12, (0.04, 0.04, 0.04), 7)
        write(f, "YOUR TRAIN:", W - 508, 1428, 53, (0.05, 0.05, 0.05), k, "l", shadow=0)
        write(f, "DELHI", W - 62, 1438, 84, (0.05, 0.05, 0.05), k, "r", shadow=0)


def find(T, a, b, i):
    ids = ("s1",)
    d, n = word("s1", "waiting") - 0.12, word("s1", "and") - 0.12
    f, _ = crowd(between(T, 0, b, ALL, (700, 668, 1160)), i)
    write(f, "FIND THE", W / 2, TOP - 50, 160, WHITE, 1 - ease(n, n + 0.1, T))
    write(f, "RED UMBRELLA", W / 2, TOP + 120, 184, YELLOW, 1 - ease(n, n + 0.1, T))
    big(f, T, n, "...AND LISTEN TO", TOP - 40, 130, WHITE)
    big(f, T, n + 0.02, "THE ANNOUNCEMENTS", TOP + 110, 130, WHITE)
    ticket(f, ease(d, d + 0.2, T))
    under(f, PLACE, y=1528, size=26)
    return f


def left(T, a, b, i):
    """An announcement, and somebody who talks to you at the same time."""
    ids = ("s2", "t1")
    t = starts("s2")
    o, v, n = t - 0.1, word("s2", "over") - 0.1, word("s2", "no") - 0.1
    f, at = crowd(between(T, o, o + 0.7, between(T, 0, o, (700, 668, 1160), (690, 660, 1120)), (640, 860, 760)), i)
    big(f, T, -1, "WHERE IS SHE?", TOP + 40, 170, YELLOW, o)
    big(f, T, o, "OVER THERE!", TOP + 40, 184, YELLOW, n)
    big(f, T, n, "No.", TOP - 50, 130, WHITE)
    big(f, T, word("s2", "only") - 0.1, "Only a red bag.", TOP + 100, 150, WHITE)
    ring(f, *at(BAG), 108, YELLOW if T < n else GREY, 11, ease(v, v + 0.45, T))
    ticket(f)
    under(f, PLACE, y=1528, size=26)
    return f


def where(T, a, b, i):
    ids = ("t2", "s2")
    f, _ = crowd(between(T, 0, 0.9, (640, 860, 760), (690, 670, 1130)), i)
    write(f, "WHERE IS SHE?", W / 2, TOP + 40, 170, YELLOW)
    ticket(f)
    under(f, PLACE, y=1528, size=26)
    return f


def which(T, a, b, i):
    ids = ("s3",)
    w, e = word("s3", "which") - 0.12, ends("s3") + 0.1
    f, _ = crowd(between(T, 0, 1.2, (690, 670, 1130), (1000, 760, 1160)), i, 1 - 0.62 * ease(w - 0.2, w + 0.2, T))
    big(f, T, -1, "YOUR TRAIN!", TOP + 40, 190, WHITE, w)
    big(f, T, w, "WHICH", 850, 250, YELLOW)
    big(f, T, w, "PLATFORM?", 1080, 210, YELLOW)
    big(f, T, w + 0.5, "Say it out loud.", 1240, 92, WHITE)
    bar(f, T, e, b - 0.12, 1330)
    under(f, PLACE, y=1528, size=26)
    return f


def board(f, y: float, n: str, to: str, k: float, col) -> None:
    """A sign the way stations in India have them: black on yellow."""
    if k <= 0.01:
        return
    q = 0.94 + 0.06 * k
    box(f, W / 2 - 440 * q, y - 150 * q, W / 2 + 440 * q, y + 150 * q, (0.08, 0.76, 0.96), k, 16, (0.04, 0.04, 0.04), 10)
    write(f, "PLATFORM", W / 2 - 372, y - 48, 62, (0.05, 0.05, 0.05), k, "l", shadow=0)
    write(f, n, W / 2 - 330, y + 122, 206, (0.05, 0.05, 0.05), k, "l", shadow=0)
    write(f, to, W / 2 + 395, y + 58, 160, col, k, "r", shadow=0)


def boards(T, a, b, i):
    ids = ("s4", "t1", "s2")
    m, t, h, j = word("s4", "mumbai") - 0.35, word("s4", "your", 2) - 0.12, word("s4", "you", 4) - 0.12, word("s4", "but") - 0.12
    dark = (0.05, 0.05, 0.05)
    if T < h:
        f, _ = crowd((1000, 760, 1160), i, 0.38)
        big(f, T, -1, "If you said 4:", TOP - 10, 130, WHITE, t)
        big(f, T, t, "YOUR train:", TOP - 10, 130, YELLOW)
        board(f, 830, "4", "MUMBAI", ease(m, m + 0.2, T), dark)
        board(f, 1190, "5", "DELHI", ease(t + 0.35, t + 0.55, T), dark)
        under(f, PLACE, y=1528, size=26)
        return f
    # what the ears got: her voice and the loudspeaker, one above the other, as they sounded a moment ago
    f = p.dark()
    t0 = starts("t1")
    sec, x = 134.0, 86.0
    c, d = word("t1", "platform") - 0.10, ends("t1") + 0.02
    k = ease(h, h + 0.3, T)
    box(f, x + (c - t0) * sec, 650, x + (d - t0) * sec, 1230, (0.10, 0.42, 0.52), 0.45 * k, 10, YELLOW, 5)
    if T > j:
        g.strip(f, "s2", x, 800, sec, t0, 92, WHITE, ease(j, j + 0.25, T))
    g.strip(f, "t1", x, 1080, sec, t0, 92, GREEN, k)
    write(f, "ME", x, 672, 60, WHITE, ease(j, j + 0.25, T), "l")
    write(f, "LOUDSPEAKER", x, 960, 60, GREEN, k, "l")
    write(f, "“platform five”", x + ((c + d) / 2 - t0) * sec, 1310, 76, YELLOW, k)
    f = p.film(f, i, 0.35)
    big(f, T, h, "YOU HEARD IT.", TOP - 30, 170, WHITE)
    big(f, T, j, "But I was talking to you.", TOP + 130, 104, YELLOW)
    under(f, "The sound of this Short, as you heard it", y=1528, size=26)
    return f


def there(T, a, b, i):
    ids = ("s5",)
    n = word("s5", "in") - 0.12
    if T < n:
        f, at = crowd(between(T, 0, 0.8, (700, 560, 1100), (706, 420, 640)), i)
        ring(f, *at((UMBRELLA[0], UMBRELLA[1] + 4)), 112, YELLOW, 11, ease(0.35, 0.85, T))
        big(f, T, -1, "And she’s", TOP - 50, 130, WHITE)
        big(f, T, -1, "HERE.", TOP + 130, 200, YELLOW)
        under(f, PLACE, y=1528, size=26)
        return f
    r = word("s5", "words") - 0.15
    f = cabin(4 + T, i, 500 - 4 * T, 430, 720 - 8 * T, 1000)
    big(f, T, n, "NOW IN A", TOP - 20, 170, WHITE, r)
    big(f, T, n, "COCKPIT.", TOP + 170, 210, YELLOW, r)
    big(f, T, r, "WITH THE", TOP - 20, 170, WHITE)
    big(f, T, r, "REAL WORDS.", TOP + 170, 186, YELLOW)
    link(f, T, word("s5", "full") - 0.1, 1245)
    under(f, MADE, y=1545, size=26)
    return f


SHOTS = [("s1", 0.05, find), ("t1", 0.12, left), ("t2", 0.12, where), ("s3", 0.12, which), ("s4", 0.12, boards), ("s5", 0.12, there)]
