"""What the three Shorts share: the desk, the chart and the photographs upright, and words where YouTube leaves room for them."""
from __future__ import annotations

import cv2
import numpy as np

from ..balloon.tall import TOP, H, W, link, say, shades
from ..tricks import panel as p
from ..tricks.panel import WHITE
from . import board as g
from .board import Cam

JOB = Cam(1440.0, 1165.0, 1.19)  # one telegram fills the width
LOW = 170  # so much further down lies everything than in the film
CLOCK = Cam(1440.0, 812.0, 1.19)  # with the watch above the telegram
CHART = Cam(0.0, -20.0, 1.30)  # the six warnings


def under(f, words: str, al: float = 1.0, y: float = 1500, size: float = 28) -> None:
    """What a picture is, or where it comes from, on a dark strip of its own."""
    if al > 0.02:
        half = p.width(words, size, p.LABEL) / 2 + 14
        p.box(f, W / 2 - half, y - size * 1.02, W / 2 + half, y + size * 0.42, (0.03, 0.03, 0.03), 0.52 * al, 9)
        p.write(f, words, W / 2, y, size, WHITE, 0.90 * al, face=p.LABEL, shadow=0)


def still(name: str, cam: tuple[float, float, float], i: int, top: int = 460, low: int = 620, k: float = 0.86) -> np.ndarray:
    """A photograph over the whole picture, dark where the words are."""
    return shades(p.film(g.photo(name, *cam), i, 0.6), top, low, k)


def banded(name: str, cx: float, cy: float, wide: float, i: int, y0: int = 610, high: int = 800) -> np.ndarray:
    """A photograph as wide as the frame, whole, over a dark blur of itself."""
    im = g.album.levels(name)[0]
    h, w = im.shape[:2]
    back = cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, w // 2 - 230 : w // 2 + 230], (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC)
    f = cv2.convertScaleAbs(back, alpha=0.30)
    k = W / wide
    cy = min(max(cy, high / 2 / k), h - high / 2 / k)
    m = np.float32([[k, 0, W / 2 - k * cx], [0, k, high / 2 - k * cy]])
    f[y0 : y0 + high] = cv2.warpAffine(im, m, (W, high), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return p.film(f, i, 0.35)


def table(T: float, i: int, cam: Cam, minutes: float, draw=None, top: int = 460, low: int = 560, k: float = 0.80) -> np.ndarray:
    """The desk upright, with whatever `draw` lays on it."""
    f = g.room(cam)
    g.watch(f, cam, minutes)
    if draw:
        draw(f, cam)
    return shades(p.film(f, i, 0.6), top, low, k)


__all__ = ["CHART", "CLOCK", "H", "JOB", "LOW", "TOP", "W", "banded", "link", "say", "shades", "still", "table", "under"]
