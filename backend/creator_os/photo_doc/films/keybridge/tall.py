"""What the four Shorts share: the night, the police car, the model and the photographs upright, and words where YouTube leaves room for them."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ..balloon.tall import TOP, H, W, link, shades
from ..titanic.tall import under
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, box, ease, write
from . import board as g

GREEN = (0.45, 0.95, 0.50)
NIGHT = "Reconstruction, simplified: computer picture by us"
SEAT = "Reconstruction, simplified: computer picture by us"
MODEL = "Reconstruction: computer model by us, simplified. It falls by its own weight."
SLOW = "Reconstruction: computer model by us, simplified. Slowed down."
WIRE = "Reconstruction by us, after the accident report NTSB/MIR-25-40"


def smooth(a: float, b: float, T: float) -> float:
    k = min(max((T - a) / max(1e-6, b - a), 0.0), 1.0)
    return k * k * k * (k * (6 * k - 15) + 10)


def mix(one, two, k: float) -> tuple[float, ...]:
    return tuple(x + (y - x) * k for x, y in zip(one, two))


def big(f, T: float, t: float, s: str, y: float, size: float, col=WHITE, until: float = 1e9) -> None:
    if t <= T < until:
        k = ease(t, t + 0.14, T)
        write(f, s, W / 2, y, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


def bar(f, T: float, a: float, b: float, y: float, half: float = 430.0, x: float = W / 2) -> None:
    """How long there is left to decide."""
    if a < T < b:
        k = 1 - (T - a) / (b - a)
        box(f, x - half, y - 9, x + half, y + 9, (0.30, 0.30, 0.30), 0.6, 8)
        box(f, x - half, y - 9, x - half + max(18, 2 * half * k), y + 9, YELLOW, 1.0, 8)


def choices(f, T: float, times, rows, y: float = 1080, high: float = 134, right: int | None = None, shown: float = 0.0, x0: float = 80, x1: float = W - 80, size: float = 84) -> None:
    """A, B and C, one under the other. When the answer comes, it stays bright and the others go."""
    for j, (s, t) in enumerate(zip(rows, times)):
        k = ease(t, t + 0.16, T)
        if right is not None:
            k *= 1 - 0.72 * shown * (j != right)
        if k <= 0.01:
            continue
        q = y + (high + 22) * j
        box(f, x0, q, x1, q + high, (0.10, 0.08, 0.06), 0.84 * k, 24, YELLOW, 6)
        if right == j and shown > 0:
            box(f, x0, q, x1, q + high, YELLOW, 0.95 * shown, 24)
        dark = right == j and shown > 0.5
        write(f, "ABC"[j], x0 + 70, q + high / 2 + 40, 118, (0.08, 0.07, 0.06) if dark else YELLOW, k, shadow=0 if dark else 0.9)
        write(f, s, x0 + 136, q + high / 2 + size * 0.34, size, (0.08, 0.07, 0.06) if dark else WHITE, k, "l", shadow=0 if dark else 0.9)


def night(view: str, cam, i: int, ship: float = 1.0, top: int = 640, low: int = 640, k: float = 0.72) -> tuple[np.ndarray, np.ndarray]:
    f, m = g.night(view, cam, ship)
    return shades(p.film(f, i, 0.45), top, low, k), m


def car(t: float, i: int, cam, T: float, top: int = 560, low: int = 420, k: float = 0.62, **how) -> tuple[np.ndarray, np.ndarray]:
    f, m = g.car(t, i, cam, T=T, **how)
    return shades(p.film(f, i, 0.45), top, low, k), m


def model(name: str, t: float, i: int, zoom: float = 1.0, at: tuple[float, float] = (0.5, 0.5), top: int = 520, low: int = 0) -> np.ndarray:
    return shades(p.film(g.close_up(g.model(name, t), *at, zoom), i, 0.3), top, low, 0.66)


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


@lru_cache(8)
def _blur(name: str) -> np.ndarray:
    im = g.album.levels(name)[0]
    w = im.shape[1]
    return cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, w // 2 - 230 : w // 2 + 230], (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H), interpolation=cv2.INTER_CUBIC)


def first(name: str, cam, i: int, source: str) -> np.ndarray:
    """The first second of a Short: a real photograph over the whole frame. The owner, 29 December 2026: "real image should come in begining itself"."""
    f = shades(p.film(g.photo(name, *cam), i, 0.4), 640, 420, 0.86)
    under(f, source, y=1620)
    return f


def counter(f, n: int, y: float = TOP + 60, col=WHITE, size: float = 300, words: str = "SECONDS") -> None:
    write(f, str(n), W / 2, y, size, col)
    write(f, words, W / 2, y + 110, 96, WHITE)


def film(f, T: float, t: float, y: float = 1180) -> None:
    """Where the film is, on a dark ground, because it stands on pictures."""
    k = ease(t, t + 0.25, T)
    if k > 0.01:
        y0 = int(y - 190)
        f[y0:] = (f[y0:] * (1 - 0.78 * k * _fall(H - y0))).astype(np.uint8)
        link(f, T, t, y)


@lru_cache(4)
def _fall(n: int) -> np.ndarray:
    return np.clip(np.arange(n, dtype=np.float32) / 170, 0, 1)[:, None, None]


def way(f, T: float, stops, go, y: float = 650, x: float = 300, step: float = 198) -> None:
    """The warning on its way from one telephone to the next, from top to bottom."""
    n = len(stops)
    p.line(f, [(x, y), (x, y + step * (n - 1))], (0.42, 0.42, 0.42), 8, 0.8)
    for j, (s, e) in enumerate(go):
        k = smooth(s, e, T)
        if k > 0:
            p.line(f, [(x, y + step * j), (x, y + step * (j + k))], YELLOW, 13)
            if k < 1:
                g.glow(f, x, y + step * (j + k), 28, YELLOW, 1.0)
    arrive = [go[0][0], *(e for _, e in go)]
    for j, (who, what) in enumerate(stops):
        q, lit = y + step * j, T >= arrive[j] - 0.02
        p.disc(f, x, q, 60 + 12 * lit * (1 - min(1.0, (T - arrive[j]) * 3)), YELLOW if lit else (0.30, 0.30, 0.30))
        write(f, str(j + 1), x, q + 33, 96, (0.08, 0.07, 0.06), 1, shadow=0)
        write(f, who, x + 104, q + 10, 92, WHITE if lit else GREY, 1.0 if lit else 0.6, "l")
        write(f, what, x + 106, q + 66, 52, GREY, 1.0 if lit else 0.5, "l")


__all__ = ["GREEN", "GREY", "H", "MODEL", "NIGHT", "RED", "SEAT", "SLOW", "TOP", "W", "WHITE", "WIRE", "YELLOW", "banded", "bar", "big", "box", "car", "choices", "counter", "ease", "film", "g", "link", "math", "mix", "model", "night", "p", "shades", "smooth",
           "under", "way", "write"]
