"""Reconstructions: pictures made in 3D beforehand (films/<film>/scenes), moved and lit here while the film is drawn.

Rendering a room takes minutes a frame on an ordinary computer; moving a finished picture takes milliseconds. So a scene is
rendered once, together with how far away everything in it is, and the camera then moves a hand's width through it. Things that
really change, like the joint opening, are rendered as a row of states. Fire is drawn here, because it never repeats.

Every reconstruction says so on the screen. None of them shows a person."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from . import kit


class Still:
    """One rendered picture. `near.png` beside it holds 1/distance; with it, close things move more than far ones."""

    def __init__(self, file: Path):
        f = cv2.imread(str(file))
        if f is None:
            raise FileNotFoundError(file)
        self.m, self.h, self.w = f, f.shape[0], f.shape[1]
        z = file.with_name(file.stem + "_z.png")
        self.near = None
        if z.exists():
            d = cv2.resize(cv2.imread(str(z), cv2.IMREAD_GRAYSCALE), (240, 135), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            self.near = cv2.GaussianBlur(d, (0, 0), 1.6)

    def at(self, cx: float, cy: float, w: float, dx: float = 0.0, dy: float = 0.0, focus: float | None = None) -> np.ndarray:
        """The picture seen around (cx, cy), w of its pixels wide. dx and dy are how far the closest thing slides, in the same pixels;
        whatever is at the distance `focus` (0 far, 1 close) stays where it is."""
        n, k = (240, 135), w / kit.W
        u = cx + ((np.arange(n[0], dtype=np.float32) + 0.5) * kit.W / n[0] - kit.W / 2) * k
        v = cy + ((np.arange(n[1], dtype=np.float32) + 0.5) * kit.H / n[1] - kit.H / 2) * k
        u, v = np.meshgrid(u, v)
        if self.near is not None and (dx or dy):
            d = cv2.remap(self.near, u * 240 / self.w, v * 135 / self.h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            f = float(self.near[67, 120]) if focus is None else focus
            u, v = u - dx * (d - f), v - dy * (d - f)
        size = (kit.W, kit.H)
        return cv2.remap(self.m, cv2.resize(u, size), cv2.resize(v, size), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------------------------------------ light
_x = np.arange(65536, dtype=np.float32) / 65535 * 8.0
_FILM = (255 * np.clip((_x * (2.51 * _x + 0.03)) / (_x * (2.43 * _x + 0.59) + 0.14), 0, 1) ** (1 / 2.2) + 0.5).astype(np.uint8)
_BACK = (np.arange(256, dtype=np.float32) / 255) ** 2.2 * 4.0  # what scenes/src/pack.py squeezed into eight bits


def film(x: np.ndarray) -> np.ndarray:
    """Light to picture, with a soft shoulder: bright things glow instead of clipping. 0 to 8 in, 8 bits out."""
    return _FILM[np.clip(x * (65535 / 8.0), 0, 65535).astype(np.uint16)]


def glow(x: np.ndarray, k: float) -> np.ndarray:
    s = cv2.resize(x, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    s = np.maximum(s - 0.9, 0)
    s = cv2.addWeighted(cv2.GaussianBlur(s, (0, 0), 6), 0.6, cv2.GaussianBlur(s, (0, 0), 24), 0.6, 0)
    return cv2.addWeighted(x, 1, cv2.resize(s, (x.shape[1], x.shape[0])), k, 0)


# ------------------------------------------------------------------------------------------------ fire
def _noise(n: int, seed: int) -> np.ndarray:
    """Cloud that repeats at its edges, 0 to 1."""
    r, o, a = np.random.default_rng(seed), np.zeros((n, n), np.float32), 1.0
    for k in range(5):
        m = 4 << k
        s = n // m
        g = np.pad(r.random((m, m), np.float32), 2, "wrap")
        o += a * cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2 * s : 2 * s + n, 2 * s : 2 * s + n]
        a *= 0.55
    return (o - o.min()) / (o.max() - o.min())


_N = [_noise(512, k) for k in (1, 2, 3)]


def _look(k: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return cv2.remap(_N[k], (x % 512).astype(np.float32), (y % 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def heat(w: int, h: int, t: float) -> np.ndarray:
    """Burning gas rushing to the right, 0 to 1."""
    x, y = np.meshgrid(np.arange(w, dtype=np.float32) * 480 / w, np.arange(h, dtype=np.float32) * 270 / h)
    p, q = _look(0, x * 0.75 - 230 * t, y * 1.5 + 20 * t) - 0.5, _look(1, x * 0.75 - 270 * t + 90, y * 1.5 - 26 * t) - 0.5
    a = _look(2, x * 0.9 - 380 * t + 95 * p, y * 2.3 + 95 * q)
    b = _look(0, x * 2.0 - 640 * t + 120 * q, y * 4.6 + 120 * p + 200)
    return np.clip(0.68 * a + 0.42 * b, 0, 1)


def burn(v: np.ndarray) -> np.ndarray:
    """Heat to light: red, orange, yellow, nearly white (BGR)."""
    v = np.clip(v, 0, 1.4)
    return cv2.merge([1.5 * v**6.0, 2.0 * v**3.0, 3.4 * v**1.6])


def flicker(t: float) -> float:
    return 1 + 0.10 * math.sin(t * 23.0 + 2 * math.sin(t * 7.1)) + 0.07 * math.sin(t * 41.0 + 1.3)


# ------------------------------------------------------------------------------------------------ the joint
class Joint:
    """The rocket's joint cut open, lying on its side: fire comes from the left, the outside is on the right, the rubber ring sits in
    its groove in the middle. States A00 to A16 open the gap; B01 to B12 let the ring follow."""

    W, H = 1440, 810
    SLIT, RING, MOUTH, EXIT = 0.452, (0.405, 0.590), 0.096, 0.955  # in parts of the picture

    def __init__(self, folder: Path):
        self.folder = folder
        self.get = lru_cache(maxsize=14)(self._get)

    def _get(self, state: str, light: str) -> np.ndarray:
        f = cv2.imread(str(self.folder / f"{state}_{light}.{'png' if light == 'cover' else 'jpg'}"), cv2.IMREAD_GRAYSCALE if light == "cover" else cv2.IMREAD_COLOR)
        if f is None:
            raise FileNotFoundError(self.folder / f"{state}_{light}")
        return f.astype(np.float32) / 255 if light == "cover" else _BACK[f]

    def between(self, gap: float, spring: float, light: str) -> np.ndarray:
        q = 16 * kit.clamp(gap) if spring <= 0 or gap < 1 else 16 + 12 * kit.clamp(spring)
        name = lambda k: f"A{k:02d}" if k <= 16 else f"B{k - 16:02d}"
        k = min(27, int(q))
        r = q - k
        a = self.get(name(k), light)
        return a if r < 0.02 else cv2.addWeighted(a, 1 - r, self.get(name(k + 1), light), r, 0)

    def frame(self, t: float, gap: float = 0.0, spring: float = 0.0, fire: float = 0.0, through: float = 0.0, lamp: float = 0.30, soot: float = 0.0,
              cam: tuple = (720, 405, 1440), size: tuple | None = None) -> np.ndarray:
        """fire: how much of it there is on the left. through: how far gas has got past the ring. soot: what it left behind."""
        cool, cover = self.between(gap, spring, "cool"), self.between(gap, spring, "cover")
        x = cool * lamp
        w, h = self.W // 3, self.H // 3
        u = np.linspace(0, 1, w, dtype=np.float32)[None]
        v = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        back = np.full((h, w, 3), (0.045, 0.028, 0.018), np.float32) * (0.4 + 0.6 * (u > 0.5))[..., None]
        if fire > 0:
            x = x + self.between(gap, spring, "fire") * (1.35 * fire * flicker(t))
            e = heat(w, h, t)
            stop = self.MOUTH + (self.RING[0] + 0.055 - self.MOUTH) * kit.clamp(fire * 1.6 - 0.3)
            m = np.clip((stop - u) / 0.05, 0, 1) * min(1.0, fire * 1.3)
            if through > 0:
                far = 0.5 + 0.75 * through
                past = np.clip((far - u) / 0.12, 0, 1) * (u > 0.45)
                spread = 0.05 + 0.55 * np.clip(u - self.EXIT + 0.02, 0, 1) ** 0.8
                past = past * np.exp(-(((v - self.SLIT) / spread) ** 2))
                m = np.maximum(m, past * min(1.0, through * 1.5))
                gleam = np.exp(-((np.clip(self.EXIT - u, 0, 1) / 0.16) ** 1.3) - ((v - self.SLIT) / 0.30) ** 2) * kit.clamp(through * 1.8 - 0.6)
                x += cool * cv2.resize(gleam * flicker(t + 5), (self.W, self.H))[..., None] * np.float32((0.10, 0.62, 1.9))
            back = np.maximum(back, burn(0.16 + 0.80 * e + 0.10 * np.exp(-(((v - self.SLIT) / 0.05) ** 2))) * m[..., None])
        if soot > 0:
            d = _look(1, *np.broadcast_arrays(u * 900 + 40, v * 900)) * np.exp(-(((u - 0.625) / 0.075) ** 2) - ((v - 0.50) / 0.075) ** 2)
            x *= (1 - 0.93 * soot * np.clip(cv2.resize(d.astype(np.float32), (self.W, self.H)) * 2.6 - 0.35, 0, 1))[..., None]
        back = cv2.resize(back.astype(np.float32), (self.W, self.H), interpolation=cv2.INTER_CUBIC)
        f = film(glow(x * cover[..., None] + back * (1 - cover[..., None]), 0.45 if fire > 0 else 0.1))
        cx, cy, cw = cam
        W, H = size or (kit.W, kit.H)
        s = W / cw
        return cv2.warpAffine(f, np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    @staticmethod
    def to(cam: tuple, u: float, v: float) -> tuple[float, float]:
        """Where a point of the picture (in parts of it) is on the screen."""
        s = kit.W / cam[2]
        return (u * Joint.W - cam[0]) * s + kit.W / 2, (v * Joint.H - cam[1]) * s + kit.H / 2
