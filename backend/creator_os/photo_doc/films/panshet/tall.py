"""What the three Shorts share: the sand, the gates, the dam at night and the radio upright, and words where YouTube leaves room for them."""
from __future__ import annotations

from functools import lru_cache

import cv2
import numpy as np

from ..balloon.tall import TOP, H, W, link, shades  # noqa: F401
from ..keybridge.tall import bar, big, choices, film, mix, smooth  # noqa: F401
from ..titanic.tall import under
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, box, ease, line, ring, write  # noqa: F401
from . import board as g

LAKE = (1.0, 0.80, 0.42)
SKY = "Real picture from a satellite, 2016: EOxCloudless by EOX, CC BY 4.0"
NIGHT = "Reconstruction: computer picture by us"
GRAINS = "Simulation by us: about 20,000 grains, simplified"
GATES = "Simulation by us, simplified: water under a gate on a chain"
MODEL = "Reconstruction, simplified: the gate on its chains"
RADIO = "Reconstruction: a radio of about 1960"


def flood(T: float, a: float, b: float, i: int, name: str, one, two, t0: float = 2.0) -> np.ndarray:
    """How each Short begins since 31 December 2026: what happened, then what it did, with the water moving. The real pictures come right behind it."""
    f = g.torrent(T - a + t0, name)
    h, w = f.shape[:2]
    q = mix(one, two, min(1.0, max(0.0, (T - a) / max(0.1, b - a))))
    f = g.look(f, q[0] * w + 1.3 * float(np.sin(41 * T)), q[1] * h + 1.3 * float(np.sin(53 * T + 2)), q[2] * w, W, H)
    f = shades(p.film(g.rain(f, T, 0.7), i, 0.35), 620, 460, 0.80)
    under(f, NIGHT, y=1620)
    return f


def first(name: str, cam, i: int, source: str, way: float = 0.0) -> np.ndarray:
    """A real picture over the whole frame."""
    f = g.photo(name, *cam)
    if way > 0:
        g.flood(f, cam, way, 13)
    f = shades(p.film(f, i, 0.4), 700, 420, 0.86)
    under(f, source, y=1620)
    return f


@lru_cache(maxsize=4)
def _blur(name: str) -> np.ndarray:
    return cv2.GaussianBlur(cv2.resize(g.album.levels(name)[-1], (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 40)


def banded(name: str, cx: float, cy: float, wide: float, i: int, y0: int = 590, high: int = 790) -> np.ndarray:
    """A photograph as wide as the frame over a dark blur of itself."""
    im = g.album.levels(name)[0]
    h, w = im.shape[:2]
    f = cv2.convertScaleAbs(_blur(name), alpha=0.30)
    k = max(W / wide, high / h)
    half = W / 2 / k
    cx, cy = min(max(cx, half), w - half), min(max(cy, high / 2 / k), h - high / 2 / k)
    m = np.float32([[k, 0, W / 2 - k * cx], [0, k, high / 2 - k * cy]])
    f[y0 : y0 + high] = cv2.warpAffine(im, m, (W, high), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return p.film(f, i, 0.35)


def dam(T: float, i: int, cam, top: int = 760, low: int = 620, k: float = 0.80, wet: float = 1.0) -> np.ndarray:
    """The top of the dam before dawn. cam: middle and width, in parts of the picture."""
    f = g.night(14, T, "tall")
    h, w = f.shape[:2]
    f = g.look(f, cam[0] * w, cam[1] * h, cam[2] * w, W, H)
    return shades(p.film(g.rain(f, T, wet), i, 0.4), top, low, k)


def sand(run: str, t: float, wide: float = 1500, cx: float = 960, high: int = 620, foot: float = 960) -> np.ndarray:
    """The middle of the dam of sand, 1080 wide: `foot` is the line of the picture that comes to the lower edge."""
    k = W / wide
    m = np.float32([[k, 0, W / 2 - k * cx], [0, k, high - k * foot]])
    return cv2.warpAffine(g.sand(run, t), m, (W, high), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def two(t: float, i: int, y=(430, 1090), high: int = 600, wide: float = 1500) -> np.ndarray:
    """Both dams, one above the other."""
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = 14
    for run, q in zip(("alone", "bags"), y):
        f[q : q + high] = sand(run, t, wide, high=high)
    return p.film(f, i, 0.25)


def gate(name: str, t: float, i: int, high: int = 1040, y0: int = 520, cam=(560, 390, 760), **kw) -> np.ndarray:
    """One gate as wide as the frame over a dark ground."""
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = (16, 14, 13)
    f[y0 : y0 + high] = g.look(g.water(name, t, **kw), *cam, W, high)
    return p.film(f, i, 0.25)


def room(h: float, i: int, cam=(0.5, 0.5, 1.0), top: int = 560, low: int = 520) -> np.ndarray:
    f = g.radio(h, "tall")
    more = cv2.GaussianBlur(cv2.resize(f[:, -3:], (120, f.shape[0]), interpolation=cv2.INTER_AREA), (0, 0), 22)
    f = np.hstack([f, more])                                            # some more wall: the clock hangs right at the picture's edge
    hh, w = f.shape[:2]
    return shades(p.film(g.look(f, cam[0] * w, cam[1] * hh, cam[2] * w, W, H), i, 0.4), top, low, 0.80)
