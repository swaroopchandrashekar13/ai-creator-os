"""What the film and its Shorts share: the photographs, the table with its four cards, the report's own words, and the running water.

Lengths on the table are in the pixels of `scenes/table.jpg`. The two cuts through the ground come out of Blender without any water
(`scenes/src/cut.py`). A second picture says for every pixel of the water how many metres down the stream it is and how far across, and the
water is poured over the first one here, frame by frame."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from ... import kit
from ...parts import printed_words
from ..balloon.evidence import HAND, MARKER, Cam, travel
from ..tricks import panel as p

HERE = Path(__file__).parent
INK, RUST, WET = (0.13, 0.10, 0.09), (0.12, 0.17, 0.80), (0.60, 0.42, 0.16)  # blue, green, red
ease = p.ease


# ---------------------------------------------------------------- photographs
@lru_cache(8)
def _levels(name: str) -> list[np.ndarray]:
    """A picture in halves, quarters and so on, so that a wide view of a large one doesn't flicker."""
    out = [cv2.imread(str(next(HERE.glob(f"*/{name}.jpg"))))]
    while out[-1].shape[1] > 900:
        out.append(cv2.pyrDown(out[-1]))
    return out


def photo(name: str, cx: float, cy: float, wide: float, con: float = 1.0) -> np.ndarray:
    """A photograph under the camera: `wide` pixels of it fill the frame, around (cx, cy). The camera stops at its edges."""
    levels, j = _levels(name), 0
    cx, cy, wide = held(name, cx, cy, wide)
    while j + 1 < len(levels) and wide / 2**j / kit.W > 1.6:
        j += 1
    k = kit.W / wide * 2**j
    m = np.float32([[k, 0, kit.W / 2 - k * cx / 2**j], [0, k, kit.H / 2 - k * cy / 2**j]])
    f = cv2.warpAffine(levels[j], m, (kit.W, kit.H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return f if con == 1.0 else cv2.convertScaleAbs(f, alpha=con)


def photo_in(name: str, cx: float, cy: float, k: float, w: int, h: int) -> np.ndarray:
    """A part of a picture in a window of its own, around (cx, cy). One of its pixels becomes k."""
    m = np.float32([[k, 0, w / 2 - k * cx], [0, k, h / 2 - k * cy]])
    return cv2.warpAffine(_levels(name)[0], m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))


def held(name: str, cx: float, cy: float, wide: float) -> tuple[float, float, float]:
    h, w = _levels(name)[0].shape[:2]
    wide = min(wide, w, h * kit.W / kit.H)
    high = wide * kit.H / kit.W
    return min(max(cx, wide / 2), w - wide / 2), min(max(cy, high / 2), h - high / 2), wide


def on(name: str, cam: tuple[float, float, float], x: float, y: float) -> tuple[float, float]:
    """Where a point of the photograph is on the screen."""
    cx, cy, wide = held(name, *cam)
    return (x - cx) * kit.W / wide + kit.W / 2, (y - cy) * kit.W / wide + kit.H / 2


def drift(T: float, a: float, b: float, one, two) -> tuple[float, float, float]:
    """The camera from one place to another over the whole shot, evenly: (x, y, how wide)."""
    k = min(max((T - a) / max(0.1, b - a), 0.0), 1.0)
    return tuple(u * (v / u) ** k if j == 2 else u + (v - u) * k for j, (u, v) in enumerate(zip(one, two)))


# ---------------------------------------------------------------- the report's own words
@lru_cache(16)
def passage(name: str, lines: tuple, size: float, warm: bool = True) -> tuple[np.ndarray, tuple]:
    """Words cut out of the page and laid out again in short lines, so that a phone can show them: the page's own pixels in the page's own
    order, only the breaks are ours. A line is (row on the page, first word, last word), where a fourth number cuts something off on its
    left, or two of those where the page breaks in the middle of it. Returns the paper and the box of every line on it."""
    page = _levels(name)[0]
    rows = printed_words(page)
    high = float(np.median([r[0][3] - r[0][1] for r in rows]))
    k, pad, tall = size / high, round(0.62 * size), round(1.42 * size)
    cut = []
    for each in lines:
        parts = []
        for row, one, two, *rest in each if isinstance(each[0], tuple) else (each,):
            y0, y1 = min(b[1] for b in rows[row]), max(b[3] for b in rows[row])
            x0, x1 = rest[0] if rest else rows[row][one][0] - 2, rows[row][two][2] + 2
            q = page[max(0, y0 - 2) : y1 + 2, x0:x1]
            parts.append(cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA))
        high_ = max(q.shape[0] for q in parts)
        gap = np.full((high_, round(0.26 * size), 3), 255, np.uint8)
        parts = [np.vstack([q, np.full((high_ - q.shape[0], q.shape[1], 3), 255, np.uint8)]) for q in parts]
        cut.append(np.hstack([x for q in parts for x in (q, gap)][:-1]))
    f = np.full((tall * len(cut) + 2 * pad, max(c.shape[1] for c in cut) + 2 * pad, 3), 255, np.uint8)
    boxes = []
    for j, c in enumerate(cut):
        y = pad + j * tall + (tall - c.shape[0]) // 2
        f[y : y + c.shape[0], pad : pad + c.shape[1]] = c
        boxes.append((pad - 6, pad + j * tall + 0.08 * tall, pad + c.shape[1] + 6, pad + (j + 0.96) * tall))
    f = f.astype(np.float32) / 255
    n = cv2.GaussianBlur(np.random.default_rng(5).standard_normal(f.shape[:2]).astype(np.float32), (0, 0), 1.2) * 0.014
    return np.clip((1 - (1 - f) * 0.93) * np.float32([0.84, 0.92, 0.95]) + n[..., None], 0, 1), tuple(boxes)


def said(f, name, lines, size, x, y, T, t0, each=0.45, turn=0.0, al=1.0, marks=None) -> None:
    """The passage on the screen, its middle at (x, y), and a yellow marker that runs over the lines while he reads them."""
    im, boxes = passage(name, tuple(lines), size)
    which = range(len(boxes)) if marks is None else marks
    p.paper(f, im, x, y, [(*boxes[j], ease(t0 + n * each, t0 + (n + 1) * each, T)) for n, j in enumerate(which)], turn, al)


# ---------------------------------------------------------------- the table
FINE = 2.0  # the cards are drawn this much larger than they lie on the table
CW, CH = 590, 640
SLOTS = {1: (478, 1010, -1.5), 2: (1120, 1000, 1.1), 3: (1762, 1012, -0.7), 4: (2404, 1003, 1.5)}
ALL = (1440.0, 905.0, 0.70)  # the camera when it sees everything
PHONE = (1440.0, 330.0)
NAMES = {1: ("THE RAMP", "The hole stopped growing"), 2: ("THE WALL", "“Is there a fatal flaw?”"), 3: ("THE POWER PLANT", "60 cm from flooding"), 4: ("THE FORECAST", "The lake stays below it")}
VIEWS = {1: ("hole", 1430, 660, 1010), 2: ("gates", 900, 400, 860), 3: ("wide", 1950, 1070, 800)}


def room(cam: Cam, bright: float = 1.0) -> np.ndarray:
    """The table under the camera."""
    im = _levels("table")[0]
    m = np.float32([[cam.z, 0, kit.W / 2 - cam.z * cam.x], [0, cam.z, kit.H / 2 - cam.z * cam.y]])
    f = cv2.warpAffine(im, m, (kit.W, kit.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return f if bright == 1.0 else cv2.convertScaleAbs(f, alpha=bright)


@lru_cache(8)
def card(n: int) -> np.ndarray:
    """One piece of evidence. 0 is the back of a card."""
    s = FINE
    w, h, b, ph = round(CW * s), round(CH * s), round(14 * s), round(428 * s)
    f = np.full((h, w, 3), np.uint8(255 * np.float32((0.93, 0.955, 0.965))), np.uint8)
    if n == 0:
        f[:] = np.uint8(255 * np.float32((0.30, 0.27, 0.24)))
        p.box(f, b * 2, b * 2, w - b * 2, h - b * 2, (0.30, 0.27, 0.24), 1, 20, (0.50, 0.47, 0.43), 6)
        p.write(f, "?", w / 2, h * 0.68, 620, (0.62, 0.59, 0.55), face=MARKER, shadow=0)
        return f.astype(np.float32) / 255
    if n in VIEWS:
        name, x, y, wide = VIEWS[n]
        im, k = _levels(name)[0], (w - 2 * b) / wide
        f[b : b + ph, b : w - b] = cv2.warpAffine(im, np.float32([[k, 0, (w - 2 * b) / 2 - k * x], [0, k, ph / 2 - k * y]]), (w - 2 * b, ph), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    else:  # the forecast: the top of the wall and the two levels
        f[b : b + ph, b : w - b] = np.uint8((66, 48, 36))
        for x0, x1, y in ((0.10, 0.46, 0.66), (0.54, 0.90, 0.33)):
            q = f[b + round(ph * y) : b + ph, b + round((w - 2 * b) * x0) : b + round((w - 2 * b) * x1)]
            q[:] = np.uint8((150, 112, 52))
            p.write(f, "46 cm" if x0 < 0.3 else "9 cm", b + (w - 2 * b) * (x0 + x1) / 2, b + ph * (0.53 if x0 < 0.3 else 0.62), 150, p.WHITE, shadow=0)
        p.line(f, [(b, b + ph * 0.24), (w - b, b + ph * 0.24)], p.YELLOW, 12)
        p.write(f, "TOP OF THE WALL", w / 2, b + ph * 0.18, 92, p.YELLOW, shadow=0)
    title, words = NAMES[n]
    x, y = 74 * s, (428 + 28 + 84) * s
    p.disc(f, x, y, 52 * s, RUST)
    p.write(f, str(n), x, y + 33 * s, 92 * s, p.WHITE, shadow=0)
    z = min(84.0, 84.0 * (w - 150 * s - b) / p.width(title, 84 * s))
    p.write(f, title, 146 * s, y - 2 * s, z * s, INK, 1, "l", shadow=0)
    z = min(56.0, 56.0 * (w - 150 * s - b) / p.width(words, 56 * s, HAND))
    p.write(f, words, 146 * s, y + 58 * s, z * s, (0.55, 0.22, 0.08), 1, "l", face=HAND, shadow=0)
    return (f.astype(np.float32) / 255) * np.float32([0.93, 0.96, 0.975])


def lay(f: np.ndarray, cam: Cam, n: int, down: float = 1.0, back: bool = False, al: float = 1.0) -> None:
    """A card on its place. `down`: 0 is still in the hand, 1 lies on the table."""
    if down <= 0 or al <= 0:
        return
    x, y, turn = SLOTS[n]
    q = 1 - down
    sx, sy = cam.at(x, y - 34 * q)
    p.paper(f, card(0 if back else n), sx, sy, turn=turn + 5 * q, al=min(1.0, down * 2.2) * al, scale=cam.z / FINE * (1 + 0.12 * q))


def number(f: np.ndarray, n: int, title: str, k: float = 1.0, x: float = 128, y: float = 132) -> None:
    """Which piece of evidence this is: the same corner every time."""
    if k > 0:
        p.disc(f, x, y, 66, p.BLACK, 0.35 * k)
        p.disc(f, x, y, 60, RUST, k)
        p.write(f, str(n), x, y + 38, 108, p.WHITE, k, shadow=0)
        p.write(f, title, x + 92, y + 34, 96, p.WHITE, k, "l")


# ---------------------------------------------------------------- water
@lru_cache(1)
def _foam() -> np.ndarray:
    """Streaks whose ends fit together, so that they can run for ever."""
    h, w = 512, 2048
    rng, out = np.random.default_rng(11), np.zeros((h, w), np.float32)
    fy, fx = np.meshgrid(np.fft.fftfreq(h) * h, np.fft.fftfreq(w) * w, indexing="ij")
    for a, sx, sy in ((1.0, 7, 16), (0.9, 18, 44), (0.7, 42, 100)):
        n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * np.exp(-((fx / sx) ** 2) - (fy / sy) ** 2)).real
        out += a * (n / n.std()).astype(np.float32)
    return np.clip(0.5 + 0.20 * out, 0, 1).astype(np.float32)


def _run(u: np.ndarray, v: np.ndarray, du: float, gain: float = 1.75) -> np.ndarray:
    """Two layers of the streaks at different speeds: 0 is water, 1 is foam."""
    n = _foam()
    h, w = n.shape
    a, b = (cv2.remap(n, ((u * q + r - du * z) % 1 * w).astype(np.float32), ((v * s + r) % 1 * h).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) for q, z, s, r in ((1.0, 1.0, 1.0, 0.0), (1.6, 1.56, 1.7, 0.37)))
    return np.clip((0.55 * a + 0.55 * b - 0.30) * gain, 0, 1)


def mist(f: np.ndarray, x: float, y: float, rx: float, ry: float, T: float, k: float) -> None:
    """Spray that hangs in the air where water hits the ground."""
    X0, X1, Y0, Y1 = max(0, int(x - rx)), min(f.shape[1], int(x + rx)), max(0, int(y - ry)), min(f.shape[0], int(y + ry))
    if k <= 0.01 or X1 - X0 < 8 or Y1 - Y0 < 8:
        return
    Y, X = np.mgrid[Y0:Y1:4, X0:X1:4].astype(np.float32)
    r = np.clip(1 - np.hypot((X - x) / rx, (Y - y) / ry), 0, 1) ** 1.3
    n = _run(X / 900, Y / 900 + 0.3 * T, 0.08 * T, 1.4)
    a = cv2.resize(cv2.GaussianBlur(r * (0.25 + 0.95 * n), (0, 0), 2.5), (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)[..., None] * k
    q = f[Y0:Y1, X0:X1]
    q[:] = np.clip(q * (1 - a) + a * np.float32([236, 238, 238]), 0, 255).astype(np.uint8)


class Ground:
    """One of the two cuts through the ground, in all its states."""

    def __init__(self, kind: str):
        self.kind, self.kept = kind, {}

    def _get(self, k: int | str):
        if k not in self.kept:
            name = f"{self.kind}{k:02d}" if isinstance(k, int) else self.kind + k
            im = cv2.imread(str(HERE / "scenes" / f"{name}.webp"))
            at = json.loads((HERE / "scenes" / "places.json").read_text(encoding="utf-8"))[name]
            wet = HERE / "scenes" / f"{name}.png"
            if wet.exists():
                q = cv2.imread(str(wet), cv2.IMREAD_UNCHANGED)  # half as large: metres down the stream, share across; what kind of water in the third
                y, x = np.where(q[..., 0] > 0)
                x0, y0, x1, y1 = x.min() // 2 * 2, y.min() // 2 * 2, x.max() + 2, y.max() + 2
                q = q[y0:y1, x0:x1]
                size = (q.shape[1] * 2, q.shape[0] * 2)
                kind_ = q[..., 0].astype(np.float32) / 65535
                here = (kind_ > 0).astype(np.uint8)
                far = q[..., 1:3].astype(np.float32) / 65535
                grown = cv2.dilate(far, np.ones((5, 5)))  # so that the edge isn't mixed with nothing
                far = np.where(here[..., None] > 0, far, grown)
                u, v = cv2.split(cv2.resize(far, size, interpolation=cv2.INTER_LINEAR))
                parts = [cv2.GaussianBlur(cv2.resize(((kind_ > lo) & (kind_ < hi)).astype(np.float32), size, interpolation=cv2.INTER_LINEAR), (0, 0), 0.9) for lo, hi in ((0.8, 1.1), (0.4, 0.6), (0.2, 0.3))]
                self.kept[k] = im, at, (x0 * 2, y0 * 2), v * 200, u, parts
            else:
                self.kept[k] = im, at, None, None, None, None
            while len(self.kept) > 5:
                self.kept.pop(next(iter(self.kept)))
        return self.kept[k]

    def one(self, k: int | str, T: float) -> np.ndarray:
        im, at, corner, s, g, parts = self._get(k)
        f = im.copy()
        if corner is None:
            return f
        x0, y0 = corner
        h, w = s.shape
        q = f[y0 : y0 + h, x0 : x0 + w].astype(np.float32) / 255
        h, w = q.shape[:2]
        s, g, parts = s[:h, :w], g[:h, :w], [m[:h, :w] for m in parts]
        if self.kind == "hill":
            foam = _run(s / 70, g * 1.1, 0.16 * T)[..., None]
            mud = np.clip((s - 22) / 26, 0, 1)[..., None]  # it is clear on the wall and brown once it has touched the hill
            deep = np.float32([0.60, 0.56, 0.42]) * 0.72 * (1 - mud) + np.float32([0.26, 0.42, 0.60]) * 0.80 * mud
            high = np.float32([0.97, 0.97, 0.95]) * (1 - mud) + np.float32([0.68, 0.82, 0.93]) * mud
            a = parts[0][..., None] * (0.36 + 0.60 * foam + 0.18 * mud)
            q[:] = q * (1 - np.minimum(a, 1)) + (deep * (1 - foam) + high * foam) * np.minimum(a, 1)
        else:
            for m, across, speed, low, more in zip(parts, (6.0, 0.16, 0.3), (0.50, 0.50, 0.22), (0.72, 0.52, 0.72), (0.25, 0.36, 0.25)):
                if m.max() > 0:
                    foam = _run(s / 30, g * across, speed * T)[..., None]
                    a = m[..., None] * (low + more * foam)
                    q[:] = q * (1 - a) + (np.float32([0.55, 0.48, 0.30]) * (1 - foam) + np.float32([0.98, 0.97, 0.94]) * foam) * a
        f[y0 : y0 + h, x0 : x0 + w] = np.clip(q * 255, 0, 255).astype(np.uint8)
        if self.kind == "hill":
            W_, H_ = f.shape[1], f.shape[0]
            mist(f, at["toe"][0] * W_ + 40, at["toe"][1] * H_ - 24, 150, 74, T, 0.55)
            mist(f, at["foot"][0] * W_, at["foot"][1] * H_ - 12, 190, 105, T + 3, 0.80)
        return f

    def frame(self, T: float, k: float) -> tuple[np.ndarray, dict]:
        """The picture between two states and the places to point at, in its own pixels."""
        i = int(math.floor(k))
        q = k - i
        a, b = self._get(i)[1], self._get(i + 1)[1] if q > 0.02 else None
        f = self.one(i, T) if q < 0.98 else self.one(i + 1, T)
        if 0.02 < q < 0.98:
            f = cv2.addWeighted(f, 1 - q, self.one(i + 1, T), q, 0)
        h, w = f.shape[:2]
        return f, {n: ((x + ((b[n][0] - x) * q if b else 0)) * w, (y + ((b[n][1] - y) * q if b else 0)) * h) for n, (x, y) in a.items()}


HILL, SLAB = Ground("hill"), Ground("slab")


def cut(T: float, i: int, k: float | str, x: float, y: float, zoom: float, what: Ground = HILL) -> tuple[np.ndarray, dict]:
    """The cut on the screen. The camera looks at (x, y), as shares of the picture. Returns the frame and where the places are on it."""
    if isinstance(k, str):
        f, at = what.one(k, T), {n: (a * 1920, b * 1080) for n, (a, b) in what._get(k)[1].items()}
    else:
        f, at = what.frame(T, k)
    h, w = f.shape[:2]
    f, m = p.view(f, w * x, h * y, zoom)
    return p.film(f, i, 0.45), {n: p.seen(m, q) for n, q in at.items()}


__all__ = ["ALL", "CH", "CW", "HAND", "HILL", "MARKER", "PHONE", "RUST", "SLAB", "SLOTS", "WET", "Cam", "card", "cut", "drift", "ease", "held", "lay", "mist", "number", "on", "passage", "photo", "photo_in", "room", "said", "travel"]
