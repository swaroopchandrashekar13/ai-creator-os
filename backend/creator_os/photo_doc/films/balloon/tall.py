"""What the two Shorts of this film share: the table and its cards, upright, and words where YouTube leaves room for them."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ...kit import starts, word
from ..tricks import panel as p
from ..tricks.panel import GREY, LABEL, WHITE, YELLOW, arrow, box, dark, disc, ease, write
from .evidence import Cam

W, H = 1080, 1920
TOP = 300
GOLD, SHADE = (0.18, 0.70, 0.96), (0.27, 0.27, 0.28)


def say(f, T, a, b, s, y=TOP, size=104, col=WHITE) -> None:
    """Words from a to b, in the middle, with a small push."""
    if a <= T < b:
        k = ease(a, a + 0.13, T)
        write(f, s, W / 2, y, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


def under(f, s, al=1.0, y=1480, size=30) -> None:
    """What a picture is, or where it comes from."""
    write(f, s, W / 2, y, size, GREY, 0.92 * al, face=LABEL, shadow=0.9)


def shades(f, top=430, low=560, k=0.86) -> np.ndarray:
    """The upper and the lower edge, darkened, so that words can be read on wood and paper."""
    if top:
        f[:top] = (f[:top] * (1 - k * np.linspace(1, 0, top, dtype=np.float32)[:, None, None] ** 0.9)).astype(np.uint8)
    if low:
        f[H - low :] = (f[H - low :] * (1 - k * np.linspace(0, 1, low, dtype=np.float32)[:, None, None] ** 0.9)).astype(np.uint8)
    return f


def link(f, T, t, y=1330) -> None:
    """Where the film is."""
    k = ease(t, t + 0.25, T)
    write(f, "Full video:", W / 2, y, 92, WHITE, k)
    write(f, "tap the link below", W / 2, y + 96, 92, WHITE, k)
    arrow(f, (W / 2, y + 128), (W / 2, y + 228 + 8 * math.sin(T * 5)), YELLOW, 11, k, 0.0, 34)


def person(f, x, y, s, col, al=1.0) -> None:
    """Nobody in particular."""
    disc(f, x, y - 0.30 * s, 0.19 * s, col, al)
    q = np.linspace(math.pi, 2 * math.pi, 18)
    pts = np.stack([x + 0.36 * s * np.cos(q), y + 0.36 * s + 0.40 * s * np.sin(q)], 1)
    o = f.copy() if al < 0.99 else f
    cv2.fillPoly(o, [np.round(pts * 16).astype(np.int32)], tuple(255 * c for c in col), cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


STEP, COLS, ROWS = 72, 15, 27
SEAT = lambda c, r: (W / 2 + (c - (COLS - 1) / 2) * STEP, 60 + r * STEP)
TEN = [(5 + 4 * (k % 2), 7 + 2 * (k // 2)) for k in range(10)]  # the ones on the poster


@lru_cache(1)
def crowd(col=SHADE) -> np.ndarray:
    f = dark()
    for r in range(ROWS):
        for c in range(COLS):
            person(f, *SEAT(c, r), 58, col)
    return f


@lru_cache(1)
def poster() -> np.ndarray:
    f = np.full((1240, 860, 3), np.uint8((236, 242, 244)), np.uint8)
    box(f, 0, 0, 860, 178, (0.45, 0.16, 0.10), 1, 2)
    write(f, "OUR TOPPERS", 430, 134, 140, WHITE, shadow=0)
    for k in range(10):
        x, y = spot(k)
        box(f, x - 86, y - 92, x + 86, y + 84, (0.86, 0.80, 0.72), 1, 12, GOLD, 6)
        person(f, x, y - 4, 132, (0.42, 0.30, 0.22))
        write(f, f"{k + 1}", x - 128, y + 18, 62, (0.45, 0.16, 0.10), shadow=0)
    return f.astype(np.float32) / 255 * np.float32([0.92, 0.95, 0.96])


def spot(k: int) -> tuple[float, float]:
    """Where number k + 1 is on the poster."""
    return 258 + 390 * (k % 2), 300 + 206 * (k // 2)


def above(T: float, x: float, y: float, z: float) -> Cam:
    """A camera that hangs still, or nearly."""
    return Cam(x + 3 * math.sin(T * 0.43) / z, y + 2.4 * math.sin(T * 0.37 + 1) / z, z)


__all__ = ["COLS", "GOLD", "H", "ROWS", "SEAT", "SHADE", "TEN", "TOP", "W", "above", "crowd", "link", "p", "person", "poster", "say", "shades", "spot", "starts", "under", "word"]
