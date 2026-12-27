"""What the Shorts share: the cockpit at night, the two heights above Delhi and the photographs, upright, and words where YouTube leaves room for them."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ..balloon.tall import TOP, H, W, link, say, shades
from ..titanic.tall import under
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, arrow, box, ease, write
from . import board as g
from . import night as n_
from .board import road, scope, side
from .night import CUE, THEIRS, album

MADE = "Reconstruction: a real Ilyushin 76 cockpit, another plane, at night"
SPACE = "Real photograph: Delhi, NASA, 2025. Planes and lines drawn by us"
RADAR = "Drawn by us, simplified. Heights and places: court’s report, 1997"
UPPER, LOWER = 850.0, 1210.0  # where 15,000 and 14,000 feet are on the screen


def cabin(t: float, i: int, x: float = 520, y: float = 420, wide: float = 700, at: float = 960, inside: float = 0.0, light: float = 1.12) -> np.ndarray:
    """The cockpit at night, t seconds after the radio call, with the place (x, y) of the photograph in the middle of the frame at the height `at`.
    The photograph is wider than it is high: above and below it the picture ends in darkness, and there the words stand."""
    k = W / wide
    dx, dy = n_.tremble(t, 0.8)
    m = np.float64([[k, 0, W / 2 - k * x + dx], [0, k, at - k * y + dy]])
    half = m.copy()
    half[:, :2] *= 0.5
    night, lit = n_._dark()
    put = lambda a, q, how: cv2.warpAffine(a, q, (W, H), flags=how, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    sky = put(n_.outside(t, n_.INSIDE, inside).astype(np.uint8), m, cv2.INTER_CUBIC)
    room = put(np.clip(night * light + lit * (0.55 * inside * n_.flash(t)), 0, 255).astype(np.uint8), m, cv2.INTER_CUBIC)
    glass = put(n_._glass(), half, cv2.INTER_LINEAR)[..., None] / 255
    f = np.clip(room * (1 - glass) + sky * glass, 0, 255)
    up, low = at - k * y, at + k * (night.shape[0] - y)  # where the photograph ends
    rows = np.arange(H, dtype=np.float32)
    f *= (np.clip((rows - up) / 230, 0, 1) * np.clip((low - rows) / 230, 0, 1))[:, None, None] ** 1.2
    return p.film(f.astype(np.uint8), i, 0.4)


def city(T: float, light: float = 0.62) -> np.ndarray:
    """Delhi at night from the space station: its lights below, the dark sky above."""
    f = cv2.convertScaleAbs(album.photo("delhi", 1290 + 5 * T, 900, 1000), alpha=light)
    return shades(f, 560, 520, 0.80)


def pair(f, T: float, x1: float, x2: float, k: float = 1.0, long: float = 390, dive: float = 0.0, y1: float = UPPER) -> None:
    """The two planes, one above the other, on the two lines that they were given."""
    road(f, UPPER, CUE, k, x0=30, x1=1070)
    road(f, LOWER, THEIRS, k, x0=30, x1=1070)
    side(f, x1, y1, long, "cargo", CUE, 1, dive, 0.5 + 0.5 * math.sin(T * 7))
    side(f, x2, LOWER, long, "jumbo", THEIRS, 1, 0, 0.5 + 0.5 * math.sin(T * 7 + 2))


def gap(f, T: float, t: float, s: str = "300 metres", x: float = 330) -> None:
    """How much height there is between them."""
    k = ease(t, t + 0.4, T)
    if k > 0:
        m, d = (UPPER + LOWER) / 2, (LOWER - UPPER) / 2 - 24
        for sg in (-1, 1):
            arrow(f, (x, m), (x, m + sg * d), WHITE, 10, k, 0.0, 34, k)
        write(f, s, x + 44, m + 40, 120, WHITE, k, "l")


def banded(name: str, cx: float, cy: float, wide: float, i: int, y0: int = 600, high: int = 800, light: float = 1.0) -> np.ndarray:
    """A photograph as wide as the frame, over a dark blur of itself."""
    im = album.levels(name)[0]
    h, w = im.shape[:2]
    f = cv2.convertScaleAbs(_blur(name), alpha=0.30 * light)
    k = max(W / wide, high / h)
    half = W / 2 / k
    cx, cy = min(max(cx, half), w - half), min(max(cy, high / 2 / k), h - high / 2 / k)
    m = np.float32([[k, 0, W / 2 - k * cx], [0, k, high / 2 - k * cy]])
    f[y0 : y0 + high] = cv2.convertScaleAbs(cv2.warpAffine(im, m, (W, high), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), alpha=light)
    return p.film(f, i, 0.35)


@lru_cache(8)
def _blur(name: str) -> np.ndarray:
    im = album.levels(name)[0]
    h, w = im.shape[:2]
    half = min(w // 2, h * 9 // 32)
    return cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, w // 2 - half : w // 2 + half], (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC)


def big(f, T: float, t: float, s: str, y: float, size: float, col=WHITE, until: float = 1e9) -> None:
    if t <= T < until:
        k = ease(t, t + 0.14, T)
        write(f, s, W / 2, y, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


def bar(f, T: float, a: float, b: float, y: float, half: float = 400.0) -> None:
    """How long there is left to decide."""
    if a < T < b:
        k = 1 - (T - a) / (b - a)
        box(f, W / 2 - half * k, y - 8, W / 2 + half * k + 1, y + 8, YELLOW, 1.0, 7)


__all__ = ["CUE", "GREY", "H", "LOWER", "MADE", "RADAR", "RED", "SPACE", "THEIRS", "TOP", "UPPER", "W", "WHITE", "YELLOW", "banded", "bar", "big", "cabin", "city", "g", "gap", "link", "pair", "say", "scope", "shades", "under"]
