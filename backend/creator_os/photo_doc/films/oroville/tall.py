"""What the three Shorts share: the cuts through the ground in an upright picture, and words where YouTube leaves room for them.

The cuts are square here, at their full sharpness. Above them the sky of the picture goes on, and below them it gets dark."""
from __future__ import annotations

import cv2
import numpy as np

from ..balloon.tall import TOP, H, W, link, say, shades
from ..tricks import panel as p
from ..tricks.panel import WHITE
from . import board as g

Y0 = 400  # where the square begins


def cut(T: float, i: int, k: float | str, x: float, what: g.Ground = g.HILL, zoom: float = 1.0, y: float = 0.5) -> tuple[np.ndarray, dict]:
    """A square of the cut, with (x, y) of the wide picture in its middle. Returns the frame and where the places are on it."""
    if isinstance(k, str):
        f, at = what.one(k, T), {n: (a * 1920, b * 1080) for n, (a, b) in what._get(k)[1].items()}
    else:
        f, at = what.frame(T, k)
    h, w = f.shape[:2]
    half = W / 2 / zoom
    cx, cy = min(max(x * w, half), w - half), min(max(y * h, half), h - half)
    m = np.float32([[zoom, 0, W / 2 - zoom * cx], [0, zoom, W / 2 - zoom * cy]])
    q = cv2.warpAffine(f, m, (W, W), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    out = cv2.copyMakeBorder(q, Y0, H - Y0 - W, 0, 0, cv2.BORDER_REPLICATE)
    out[:Y0] = cv2.GaussianBlur(q[:40].mean(0, keepdims=True).astype(np.float32), (0, 1), 150, borderType=cv2.BORDER_REPLICATE).astype(np.uint8)
    out[Y0 + W :] = cv2.GaussianBlur(q[-40:].mean(0, keepdims=True).astype(np.float32), (0, 1), 150, borderType=cv2.BORDER_REPLICATE).astype(np.uint8)
    y = np.arange(H, dtype=np.float32)
    light = np.clip(0.06 + 0.94 * (y - 60) / (Y0 + 100), 0.06, 1) * np.clip(1 - (y - (Y0 + W - 190)) / 420, 0, 1) ** 1.1
    out = (out * light[:, None, None]).astype(np.uint8)
    return p.film(out, i, 0.45), {n: (zoom * (a - cx) + W / 2, zoom * (b - cy) + W / 2 + Y0) for n, (a, b) in at.items()}


def under(f, words: str, al: float = 1.0, y: float = 1500, size: float = 28) -> None:
    """What a picture is, or where it comes from, on a dark strip of its own: half of these pictures are white water."""
    if al > 0.02:
        half = p.width(words, size, p.LABEL) / 2 + 14
        p.box(f, W / 2 - half, y - size * 1.02, W / 2 + half, y + size * 0.42, (0.03, 0.03, 0.03), 0.52 * al, 9)
        p.write(f, words, W / 2, y, size, WHITE, 0.90 * al, face=p.LABEL, shadow=0)


def credit(f, when: str, y: float = 1500) -> None:
    """A photograph of the dam's owner, and when it was taken. They are all in the public domain."""
    under(f, f"Real photograph{when}", y=y)
    under(f, "California Department of Water Resources", y=y + 44)


def still(name: str, cam: tuple[float, float, float], i: int, top: int = 460, low: int = 620, k: float = 0.86) -> np.ndarray:
    """A photograph over the whole picture, dark where the words are."""
    return shades(p.film(g.photo(name, *cam), i, 0.6), top, low, k)


__all__ = ["H", "TOP", "W", "Y0", "credit", "cut", "link", "say", "still", "under"]
