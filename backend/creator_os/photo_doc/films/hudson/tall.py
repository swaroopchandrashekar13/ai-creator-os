"""What the three Shorts share: the captain's seat, the map, the photographs and the report upright, and words where YouTube leaves room for them."""
from __future__ import annotations

from functools import lru_cache

import cv2
import numpy as np

from ..balloon.tall import TOP, H, W, link, say, shades
from ..titanic.tall import under
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, box, ease, write
from . import board as g
from . import seat as s_
from .board import LGA, STRIKE, TEB, Cam, Sky

SEAT = Cam(1090.0, 1033.0, 0.95)  # his own window, and the panel under it
MADE = "Reconstruction. A real A320 cockpit, but another plane"
MAP = "Drawn by us, simplified. Satellite picture: Antti Lipponen, Sentinel-2"
RIVER = "Real photograph: Greg Lam Pak Ng, 15 January 2009"
PAGE = "Real page: accident report NTSB/AAR-10/03, page 50"
RECORD = "Real words: cockpit voice recorder. Map drawn by us, simplified"


def cockpit(t: float, i: int, cam: Cam = SEAT, top: int = 640, low: int = 560, k: float = 0.62) -> np.ndarray:
    """The view from his seat, t seconds after the birds, dark where the words are."""
    return shades(p.film(s_.seat(t, i, cam), i, 0.5), top, low, k)


def banded(name: str, cx: float, cy: float, wide: float, i: int, y0: int = 560, high: int = 800, light: float = 1.0) -> np.ndarray:
    """A photograph as wide as the frame over a dark blur of itself: these are too small to fill a telephone."""
    im = g.album.levels(name)[0]
    h, w = im.shape[:2]
    f = cv2.convertScaleAbs(_blur(name), alpha=0.32 * light)
    k = max(W / wide, high / h)
    half = W / 2 / k
    cx, cy = min(max(cx, half), w - half), min(max(cy, high / 2 / k), h - high / 2 / k)
    m = np.float32([[k, 0, W / 2 - k * cx], [0, k, high / 2 - k * cy]])
    f[y0 : y0 + high] = cv2.convertScaleAbs(cv2.warpAffine(im, m, (W, high), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), alpha=light)
    return p.film(f, i, 0.35)


@lru_cache(8)
def _blur(name: str) -> np.ndarray:
    im = g.album.levels(name)[0]
    w = im.shape[1]
    return cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, w // 2 - 230 : w // 2 + 230], (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC)


def ground(cam: Sky, light: float = 1.0, top: int = 560, low: int = 700, k: float = 0.95) -> np.ndarray:
    """New York from above. The satellite picture ends above and below: there it is nearly black, and that is where the words are."""
    return shades(g.above(cam, light), top, low, k)


def on(x: float, y: float, wide: float, at: float = 960.0) -> Sky:
    """A camera that has the place (x, y) at the height `at` of the screen, between the words above and below."""
    return Sky(x, y + (H / 2 - at) * wide / W, wide)


def way(f, cam: Sky, t: float, size: float = 44.0) -> tuple[float, float]:
    """What the plane has flown, t seconds after the birds, and the plane."""
    line, k0 = g.flown()
    k = g.share(t)
    g.trace(f, cam, g.part(line, 0.0, min(k, k0)), WHITE, 7, 0.75)
    if k > k0 + 0.002:
        g.trace(f, cam, g.part(line, k0, k), YELLOW, 11)
    x, y = cam.at(STRIKE)
    p.ring(f, x, y, 30, RED, 7)
    q, h = g.along(line, k)
    x, y = cam.at(q)
    g.plane(f, x, y, size, h)
    return x, y


def strips(f, cam: Sky, laguardia: float = 1.0, teterboro: float = 1.0) -> None:
    """The runways, and the names of the two airports."""
    for home, names, k in ((LGA, ("13", "4"), laguardia), (TEB, ("19", "24"), teterboro)):
        for n in names:
            if k > 0:
                g.runway(f, cam, home[n], k, WHITE, 11)
    g.named(f, cam, (2370, 1496), "LaGuardia", 72, -30, 170, laguardia)
    g.named(f, cam, (1068, 866), "Teterboro", 72, 110, 190, teterboro)


@lru_cache(6)
def _sheet(name: str, crop: tuple[int, int, int, int], wide: int) -> np.ndarray:
    x0, y0, x1, y1 = crop
    k = wide / (x1 - x0)
    im = cv2.resize(g.album.levels(name)[0][y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    return np.clip((1 - (1 - im) * 0.96) * np.float32([0.84, 0.92, 0.95]), 0, 1)


def page(f, name: str, crop: tuple[int, int, int, int], marks, y: float, al: float = 1.0, turn: float = 0.0, scale: float = 1.0) -> None:
    """A piece of a page, a little wider than the frame, with its important words marked: (x0, y0, x1, y1, how far) in pixels of the capture."""
    wide = 1160
    k = wide / (crop[2] - crop[0])
    m = [((a - crop[0]) * k, (b - crop[1]) * k, (c - crop[0]) * k, (d - crop[1]) * k, q) for a, b, c, d, q in marks]
    p.paper(f, _sheet(name, crop, wide), W / 2, y, m, turn, al, scale)


def bar(f, T: float, a: float, b: float, y: float, half: float = 400.0) -> None:
    """How long there is left to decide."""
    if a < T < b:
        k = 1 - (T - a) / (b - a)
        box(f, W / 2 - half * k, y - 8, W / 2 + half * k + 1, y + 8, YELLOW, 1.0, 7)


def big(f, T: float, t: float, s: str, y: float, size: float, col=WHITE, until: float = 1e9) -> None:
    if t <= T < until:
        k = ease(t, t + 0.14, T)
        write(f, s, W / 2, y, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


__all__ = ["GREY", "H", "MADE", "MAP", "PAGE", "RECORD", "RIVER", "SEAT", "TOP", "W", "banded", "bar", "big", "cockpit", "ground", "link", "on", "page", "say", "shades", "strips", "under", "way"]
