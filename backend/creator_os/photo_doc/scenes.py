"""Reconstructions: pictures made in 3D beforehand (films/<film>/scenes), moved and lit here while the film is drawn.

Rendering a room takes minutes a frame on an ordinary computer; moving a finished picture takes milliseconds. So a scene is
rendered once, together with how far away everything in it is, and the camera then moves a hand's width through it. Things that
really change, like the joint opening, are rendered as a row of states. Fire is drawn here, because it never repeats.

Every reconstruction says so on the screen. None of them shows a person."""
from __future__ import annotations

import math
from collections.abc import Callable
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


class Cut:
    """A thing rendered on nothing (a picture with transparency), so that it can move against whatever is behind it."""

    def __init__(self, file: Path):
        f = cv2.imread(str(file), cv2.IMREAD_UNCHANGED)
        if f is None or f.shape[2] != 4:
            raise FileNotFoundError(f"{file} (a picture with transparency)")
        self.through = cv2.merge([cv2.bitwise_not(f[..., 3])] * 3)
        self.m = cv2.multiply(f[..., :3], cv2.merge([f[..., 3]] * 3), scale=1 / 255)
        self.h, self.w = f.shape[:2]

    def over(self, back: np.ndarray, cx: float, cy: float, w: float) -> np.ndarray:
        """In front of `back`, seen by a camera that looks at (cx, cy), w of this picture's pixels wide."""
        s = kit.W / w
        t = np.float32([[s, 0, kit.W / 2 - s * cx], [0, s, kit.H / 2 - s * cy]])
        q = cv2.INTER_AREA if s < 0.8 else cv2.INTER_LINEAR
        a = cv2.warpAffine(self.through, t, (kit.W, kit.H), flags=q, borderValue=(255, 255, 255))
        return cv2.add(cv2.multiply(back, a, scale=1 / 255), cv2.warpAffine(self.m, t, (kit.W, kit.H), flags=q))

    def stamp(self, f: np.ndarray, x: float, y: float, size: float) -> np.ndarray:
        """Small, somewhere on a frame: `size` is the width it gets on the screen."""
        n = max(2, round(size))
        x, y = round(x - n / 2), round(y - n / 2)
        if x < 0 or y < 0 or x + n > f.shape[1] or y + n > f.shape[0]:
            return f
        s = f[y : y + n, x : x + n]
        s[:] = cv2.add(cv2.multiply(s, cv2.resize(self.through, (n, n), interpolation=cv2.INTER_AREA), scale=1 / 255), cv2.resize(self.m, (n, n), interpolation=cv2.INTER_AREA))
        return f


def put(cut: Cut, back: np.ndarray, x: float, y: float, size: float, turn: float = 0.0) -> tuple[np.ndarray, Callable]:
    """A cut-out with its middle at (x, y) of the screen, `size` screen pixels wide and turned by some degrees. Also returns where a point of
    this picture ends up, so that fire can be drawn exactly at an engine."""
    s, q = size / cut.w, math.radians(turn)
    c, d = s * math.cos(q), s * math.sin(q)
    t = np.float32([[c, d, x - c * cut.w / 2 - d * cut.h / 2], [-d, c, y + d * cut.w / 2 - c * cut.h / 2]])
    k = cv2.INTER_AREA if s < 0.6 else cv2.INTER_LINEAR
    a = cv2.warpAffine(cut.through, t, (kit.W, kit.H), flags=k, borderValue=(255, 255, 255))
    f = cv2.add(cv2.multiply(back, a, scale=1 / 255), cv2.warpAffine(cut.m, t, (kit.W, kit.H), flags=k))
    return f, lambda u, v: (float(t[0] @ (u, v, 1)), float(t[1] @ (u, v, 1)))


class Monitor:
    """A rendered room with a white screen in it. What stands on the screen is put there while the film is drawn, so it can change."""

    def __init__(self, room: Still, corners, size: tuple[int, int]):
        """corners: where the screen is in the room's picture, in its pixels, clockwise from the top left. size: of what is shown on it."""
        self.room, self.size = room, size
        w, h = size
        self.map = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(corners))
        self.wide = float(np.hypot(*np.subtract(corners[1], corners[0]))) / w

    def at(self, shown: np.ndarray, cx: float, cy: float, w: float, glow: float = 0.10) -> np.ndarray:
        f, s = self.room.at(cx, cy, w), kit.W / w
        t = np.float64([[s, 0, kit.W / 2 - s * cx], [0, s, kit.H / 2 - s * cy], [0, 0, 1]]) @ self.map
        k = s * self.wide
        if k < 0.85:  # smaller first, then into place: straight to its place, thin strokes would break up
            n = (round(self.size[0] * k), round(self.size[1] * k))
            shown, t = cv2.resize(shown, n, interpolation=cv2.INTER_AREA), t @ np.diag([self.size[0] / n[0], self.size[1] / n[1], 1.0])
        a = cv2.warpPerspective(np.full(shown.shape, 255, np.uint8), t, (kit.W, kit.H), flags=cv2.INTER_LINEAR)
        lit = cv2.multiply(cv2.warpPerspective(shown, t, (kit.W, kit.H), flags=cv2.INTER_LINEAR), (1.0, 0.965, 0.905, 0.0))
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255), lit)
        soft = cv2.GaussianBlur(cv2.resize(lit, (kit.W // 8, kit.H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7)
        return cv2.addWeighted(f, 1.0, cv2.resize(soft, (kit.W, kit.H)), glow, 0)


class Flight:
    """A camera flight that was computed beforehand (films/<film>/scenes/src), read one picture at a time."""

    def __init__(self, file: Path):
        self.file, self.film, self.next, self.f = file, None, 0, None
        film = cv2.VideoCapture(str(file))
        self.n = int(film.get(cv2.CAP_PROP_FRAME_COUNT))
        film.release()
        if self.n < 1:
            raise FileNotFoundError(file)

    def at(self, k: int) -> np.ndarray:
        """Picture k, or the last one if the flight is over. In order is cheap; anything else reads from the start of that second."""
        k = min(max(0, k), self.n - 1)
        if self.f is None or k != self.next - 1:
            if self.film is None or k < self.next or k > self.next + 45:
                self.film = self.film or cv2.VideoCapture(str(self.file))
                self.next = max(0, k - 45)
                self.film.set(cv2.CAP_PROP_POS_FRAMES, self.next)
            while self.next <= k:
                ok, f = self.film.read()
                if not ok:
                    raise ValueError(f"{self.file.name} ends at picture {self.next} of {self.n}")
                self.f, self.next = f, self.next + 1
        if abs(self.f.shape[1] * kit.H - self.f.shape[0] * kit.W) > 8 * kit.W:
            raise ValueError(f"{self.file.name} was not flown for a picture of {kit.W} x {kit.H}")
        return cv2.resize(self.f, (kit.W, kit.H), interpolation=cv2.INTER_CUBIC) if self.f.shape[:2] != (kit.H, kit.W) else self.f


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


def _jet() -> np.ndarray:
    """The fire of a small rocket engine in empty space: it opens like a fan. From left to right, from the engine outwards."""
    x, y = np.meshgrid(np.linspace(0, 1, 320, dtype=np.float32), np.linspace(-1, 1, 160, dtype=np.float32))
    r = np.abs(y) / (0.10 + 0.62 * x**0.85)
    core, fan = np.exp(-((r * 2.6) ** 2)) * (1 - x) ** 2.6, np.exp(-((r * 1.25) ** 2)) * (1 - x) ** 1.5 / (1 + 3.2 * x)
    return np.clip(cv2.merge([0.62 * core + 0.10 * fan, 0.84 * core + 0.34 * fan, 1.0 * core + 0.80 * fan]) * np.clip(x / 0.02, 0, 1)[..., None], 0, 1)


JET = _jet()


def jet(f: np.ndarray, at: tuple[float, float], to: tuple[float, float], length: float, wide: float, k: float, t: float, seed: int = 0) -> None:
    """Fire from an engine at `at`, in the direction of `to`, added to the picture. k is how strongly it burns."""
    k *= 0.90 + 0.10 * math.sin(t * 61 + seed * 2.1) * math.sin(t * 37 + seed) + 0.05 * math.sin(t * 13 + seed * 1.3)
    n = math.hypot(to[0] - at[0], to[1] - at[1])
    if k <= 0.01 or n < 1e-3:
        return
    u, v = (to[0] - at[0]) / n, (to[1] - at[1]) / n
    length *= 0.92 + 0.08 * math.sin(t * 47 + seed * 3)
    ends = [(at[0] + u * a - v * b, at[1] + v * a + u * b) for a in (0, length) for b in (-wide, wide)]
    x0, y0 = max(0, int(min(p[0] for p in ends))), max(0, int(min(p[1] for p in ends)))
    x1, y1 = min(f.shape[1], int(max(p[0] for p in ends)) + 2), min(f.shape[0], int(max(p[1] for p in ends)) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    h, w = JET.shape[:2]
    a, b = length / w, 2 * wide / h
    m = np.float32([[u * a, -v * b, at[0] - x0 + v * wide], [v * a, u * b, at[1] - y0 - u * wide]])
    s = f[y0:y1, x0:x1]
    s[:] = cv2.add(s, cv2.convertScaleAbs(cv2.warpAffine(JET, m, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR), alpha=255 * min(1.6, k)))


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


# ------------------------------------------------------------------------------------------------ water finding a way through soil
class Seep:
    """Rock, soil, rock, cut open (films/teton/scenes/src/crack.py). States s00 to s13 open a tunnel through the soil; the gap in them is
    empty, and the water is painted into it here: clear where it comes in, and carrying the soil away once it has touched it."""

    W, H = 1440, 810

    def __init__(self, folder: Path):
        self.folder = folder
        d = np.load(folder / "gap.npz")  # the middle of the gap and half its height, for every column of every state
        self.mid, self.half, self.soil = d["mid"], d["half"], tuple(d["soil"])
        self.last = len(self.half) - 1
        self.get = lru_cache(maxsize=4)(self._get)
        r = np.random.default_rng(6)
        self.grains = np.stack([r.random(900), r.random(900), r.uniform(-1, 1, 900), 0.5 + 1.3 * r.random(900) ** 3, r.uniform(0.75, 1.25, 900)], 1)

    def _get(self, k: int) -> tuple[np.ndarray, np.ndarray]:
        f = cv2.imread(str(self.folder / f"s{k:02d}.webp"), cv2.IMREAD_UNCHANGED)
        if f is None:
            raise FileNotFoundError(self.folder / f"s{k:02d}.webp")
        a = cv2.merge([f[..., 3]] * 3)
        return cv2.multiply(f[..., :3], a, scale=1 / 255), a

    def ground(self, grow: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        q = self.last * kit.clamp(grow)
        k = min(self.last - 1, int(q))
        r = q - k
        (f, a), (g, b) = self.get(k), self.get(k + 1)
        h = self.half[k] * (1 - r) + self.half[k + 1] * r
        return (f, a, h) if r < 0.01 else (cv2.addWeighted(f, 1 - r, g, r, 0), cv2.addWeighted(a, 1 - r, b, r, 0), h)

    def frame(self, t: float, grow: float = 0.0, reach: float = 0.0, mud: float = 0.0, cam: tuple = (720, 405, 1440), lamp: float = 1.0) -> np.ndarray:
        """grow: how far the tunnel has opened. reach: how far the water has come, 0 left to 1 right. mud: how much soil it carries."""
        f, a, half = self.ground(grow)
        if reach < 1 and grow > 0:  # the soil opens where the water has been, not ahead of it
            f0, a0 = self.get(0)
            k = np.clip((reach * 1.04 * self.W - np.arange(self.W, dtype=np.float32)) / 70, 0, 1)
            m = np.repeat(cv2.merge([(255 * k).astype(np.uint8)[None]] * 3), self.H, 0)
            n = cv2.bitwise_not(m)
            f, a = (cv2.add(cv2.multiply(p, m, scale=1 / 255), cv2.multiply(q, n, scale=1 / 255)) for p, q in ((f, f0), (a, a0)))
            half = half * k + self.half[0] * (1 - k)
        w, h = self.W // 2, self.H // 2
        x = np.arange(w, dtype=np.float32)[None]
        y = np.arange(h, dtype=np.float32)[:, None]
        m, hh = (cv2.resize(np.float32(v)[None], (w, 1), interpolation=cv2.INTER_AREA) / 2 for v in (self.mid, half))
        v = (y - m) / np.maximum(hh, 3.0)
        s0, s1 = (q / 2 for q in self.soil)
        far = np.clip((reach * 1.06 * w - x + 9 * np.sin(y * 0.4 + t * 5)) / 22, 0, 1) * (v * v < 60)
        way = np.cumsum(0.45 + np.minimum(cv2.blur(hh, (41, 1)), 60) / 45, 1)  # how long the water has been on its way: a narrow place runs faster
        n = _look(0, *np.broadcast_arrays(way * 0.9 - 190 * t, v * hh * 2.1 + 60 + 9 * np.sin(x * 0.03 - t * 2.4)))
        n = 0.55 * n + 0.45 * _look(1, *np.broadcast_arrays(way * 2.1 - 460 * t, v * hh * 5.2 + 200))
        dirt = np.clip((x - s0) / (0.30 * (s1 - s0)) + 0.25, 0, 1) * mud * np.clip(0.55 + 0.9 * n, 0, 1)
        body = 0.50 + 0.50 * n + 0.30 * np.clip(-v, -1, 1) * 0.5
        clear, brown = np.float32((168, 142, 104)), np.float32((66, 98, 134))
        c = (clear * (1 - dirt[..., None]) + brown * dirt[..., None]) * body[..., None]
        c += (np.clip(n - 0.62, 0, 1) * (210 - 120 * dirt))[..., None]  # light on the moving surface
        c = np.clip(c * far[..., None] * lamp + np.float32((13, 11, 10)) * (1 - far[..., None]), 0, 255).astype(np.uint8)
        if grow > 0.005:
            for p, q, u, r, k in self.grains[: int(900 * min(1.0, 0.2 + grow))]:
                z = (p + t * 0.34 * k) % 1.0
                if z > reach:
                    continue
                px = s0 + (w - s0 + 30) * z
                j = int(min(w - 1, max(0, px)))
                side = u * (0.96 - 0.62 * min(1.0, z * 2.2)) + 0.10 * math.sin(9 * z + 6 * q + t)
                col = [int(g * (0.68 + 0.52 * q)) for g in (62, 92, 124)]
                s = r * (0.5 + 0.5 * min(1, hh[0, j] / 14))
                cv2.ellipse(c, (int(px * 8), int((m[0, j] + side * hh[0, j]) * 8)), (int(s * 12), int(s * 7)), 20 * q - 10, 0, 360, col, -1, cv2.LINE_AA, 3)
        c = cv2.resize(c, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        fills = np.clip((1.0 - np.abs(v)) * hh / 1.2, 0, 1) * far * (hh > 1.0)  # the water stands right up to the cut, not only far behind it
        o = cv2.max(cv2.bitwise_not(a), cv2.merge([cv2.resize((222 * fills).astype(np.uint8), (self.W, self.H), interpolation=cv2.INTER_LINEAR)] * 3))
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(cv2.subtract(o, cv2.bitwise_not(a))), scale=lamp / 255), cv2.multiply(c, o, scale=1 / 255))
        s = kit.W / cam[2]
        return cv2.warpAffine(f, np.float32([[s, 0, kit.W / 2 - s * cam[0]], [0, s, kit.H / 2 - s * cam[1]]]), (kit.W, kit.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def to(self, cam: tuple, x: float, y: float) -> tuple[float, float]:
        """Where a point of the picture (in its own pixels) is on the screen."""
        s = kit.W / cam[2]
        return (x - cam[0]) * s + kit.W / 2, (y - cam[1]) * s + kit.H / 2
