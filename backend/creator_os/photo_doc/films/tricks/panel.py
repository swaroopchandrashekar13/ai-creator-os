"""The dark room in which the tests of this film happen, and everything that is written on top of it.

The panels come out of Blender in linear light, one picture for the room and one for each lamp on its own, so a lamp is switched on by
adding its picture: its light then falls on everything around it, as it would. Whatever moves in every frame (needles, digits, the horizon)
is drawn here, in the plane of its dial. The film and its Shorts share this file."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ... import kit

HERE = Path(__file__).parent
Colour = tuple[float, float, float]  # blue, green, red, from 0 to 1
IVORY, WHITE, YELLOW = (0.88, 0.94, 0.97), (0.97, 0.97, 0.97), (0.16, 0.80, 0.98)
RED, GREEN, GREY, BLACK = (0.22, 0.26, 0.96), (0.45, 0.95, 0.50), (0.80, 0.80, 0.80), (0.0, 0.0, 0.0)
HEAD, LABEL, DIAL = "barlow-condensed.ttf", "inter-medium.otf", "b612-bold.ttf"
SPAN = 16.0  # the brightest light that a packed picture can hold


def ease(a: float, b: float, t: float) -> float:
    return kit.ease(a, b, t)


# ---------------------------------------------------------------- light
def pack(x: np.ndarray) -> np.ndarray:
    """Linear light in eight bits. The steps are the same three per cent in the shadows as in the lamps, so neither shows bands."""
    dither = np.random.default_rng(1).random(x.shape, np.float32) - 0.5
    return np.clip(np.log2(1 + np.maximum(x, 0) * 64) / math.log2(1 + 64 * SPAN) * 255 + 0.5 + dither, 0, 255).astype(np.uint8)


_UNPACK = ((2.0 ** (np.arange(256, dtype=np.float32) / 255 * math.log2(1 + 64 * SPAN)) - 1) / 64).astype(np.float32)


def tone(x: np.ndarray, ev: float) -> np.ndarray:
    """Like film: a soft shoulder, and very bright colours lean towards white. Gives 8 bit."""
    x = np.maximum(x, 0) * (2.0**ev)
    lum = cv2.transform(x, np.array([[0.0722, 0.7152, 0.2126]], np.float32))[..., None]
    k = np.clip((lum - 0.8) / 4.0, 0, 1) * 0.55
    x = (x * (1 - k) + lum * k) * 0.62
    y = np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    return (cv2.pow(y, 1 / 2.2) * 255 + 0.5).astype(np.uint8)


def bloom(x: np.ndarray) -> np.ndarray:
    """What bright things do in a lens: a narrow glow and a wide one, both worked out small."""
    s = cv2.resize(np.maximum(x - 0.9, 0), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    g = 0.10 * cv2.GaussianBlur(s, (0, 0), 5) + 0.05 * cv2.GaussianBlur(s, (0, 0), 22)
    return cv2.resize(g, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR)


@lru_cache(None)
def places() -> dict:
    """Where the dials and lamps are in each picture (scenes/src/pack.py writes this down)."""
    return json.loads((HERE / "scenes" / "places.json").read_text(encoding="utf-8"))


class Panel:
    """One view of the room. `name` is the picture without any lamp, `name-lamp` the light of one lamp alone."""

    def __init__(self, name: str, ev: float = 1.15):
        self.name, self.ev = name, ev
        self.base = self._load(name)
        self.h, self.w = self.base.shape[:2]
        m = places()[name]
        self.marks = {n: np.array(v, np.float32) * (self.w / m["size"][0]) for n, v in m.items() if n != "size"}
        self.lamps: dict[str, np.ndarray] = {}
        self.kept: dict[tuple, np.ndarray] = {}

    @staticmethod
    def _load(name: str) -> np.ndarray:
        x = cv2.imread(str(HERE / "scenes" / f"{name}.webp"))
        if x is None:
            raise FileNotFoundError(name)
        x = _UNPACK[x]
        return x + bloom(x)

    def lamp(self, n: str) -> np.ndarray:
        """The light of one lamp. If six lamps were rendered together (`-all`), each gets the share that its distance gives it."""
        if n not in self.lamps:
            if (HERE / "scenes" / f"{self.name}-{n}.webp").exists():
                x = self._load(f"{self.name}-{n}")
                self.lamps[n] = x if x.shape == self.base.shape else cv2.resize(x, (self.w, self.h), interpolation=cv2.INTER_CUBIC)  # a draft
            else:
                every = sorted(k for k in self.marks if k[0] == n[0] and k[1:].isdigit())
                y, x = np.mgrid[0 : self.h, 0 : self.w].astype(np.float32)
                near = {k: 1 / ((x - self.marks[k][0][0]) ** 2 + (y - self.marks[k][0][1]) ** 2 + 900) ** 1.6 for k in every}
                x = self._load(f"{self.name}-all")
                x = x if x.shape == self.base.shape else cv2.resize(x, (self.w, self.h), interpolation=cv2.INTER_CUBIC)
                self.lamps[n] = x * (near[n] / sum(near.values()))[..., None]
        return self.lamps[n]

    def lit(self, **lamps: float) -> np.ndarray:
        """The picture with these lamps on. Steps of a fiftieth are finer than anyone can see."""
        key = tuple(sorted((n, round(k * 50)) for n, k in lamps.items() if round(k * 50)))
        if key not in self.kept:
            if len(self.kept) > 9:
                self.kept.pop(next(k for k in self.kept if k))
            x = self.base
            for n, k in key:
                x = x + self.lamp(n) * (k / 50)
            self.kept[key] = tone(x, self.ev)
        return self.kept[key].copy()

    # -------- things in the plane of a dial. A dial is drawn as 1024 x 1024, whatever its size
    def plane(self, dial: str) -> np.ndarray:
        return cv2.getPerspectiveTransform(np.float32([[0, 0], [1024, 0], [1024, 1024], [0, 1024]]), self.marks[dial])

    def middle(self, name: str) -> np.ndarray:
        return self.marks[name].mean(0)

    def radius(self, dial: str) -> float:
        q = self.marks[dial]
        return float(np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[1])) / 4

    def shape(self, f: np.ndarray, m: np.ndarray, pts, col: Colour, soft: float = 0.0, al: float = 1.0) -> None:
        p = cv2.perspectiveTransform(np.float32(pts)[None], m)[0]
        pad = int(6 + soft * 4)
        x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - pad, 0)
        x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + pad, (self.w, self.h))
        if x1 <= x0 or y1 <= y0:
            return
        s = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(s, [np.round((p - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        if soft:
            s = cv2.GaussianBlur(s, (0, 0), soft)
        a = s.astype(np.float32)[..., None] * (al / 255)
        r = f[y0:y1, x0:x1]
        r[:] = (r * (1 - a) + a * 255 * np.float32(col)).astype(np.uint8)

    def needle(self, f: np.ndarray, dial: str, deg: float, length: float = 400, wide: float = 15, col: Colour = IVORY, tail: float = 92) -> None:
        """A needle with its shadow and its hub. `deg` counts from the right, against the clock, as in school."""
        m, a, c = self.plane(dial), math.radians(deg), np.array([512.0, 512.0])
        u, v, k = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]), self.radius(dial) / 150
        pts = [c + u * length, c + u * (length - 74) + v * wide, c - u * tail + v * wide * 0.8, c - u * tail - v * wide * 0.8, c + u * (length - 74) - v * wide]
        self.shape(f, m, [p + (9, 14) for p in pts], BLACK, max(0.8, 5.0 * k), 0.55)
        self.shape(f, m, pts, col)
        hub = [c + 44 * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        self.shape(f, m, hub, (0.055,) * 3)
        self.shape(f, m, [c + (p - c) * 0.45 for p in hub], (0.13,) * 3)

    def lay(self, f: np.ndarray, im: np.ndarray, mask: np.ndarray, corners: np.ndarray, al: float = 1.0) -> None:
        """A flat picture onto the four corners of something in the room."""
        h, w = im.shape[:2]
        x0, y0 = np.maximum(np.floor(corners.min(0)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(corners.max(0)).astype(int) + 2, (self.w, self.h))
        if x1 <= x0 or y1 <= y0:
            return
        t = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(corners - (x0, y0)))
        size = (int(x1 - x0), int(y1 - y0))
        k = w / max(8.0, float(np.linalg.norm(corners[1] - corners[0])))
        if k > 1.6:  # drawn much larger than it is seen: blur first, or its edges crawl when the camera moves
            im, mask = cv2.GaussianBlur(im, (0, 0), k * 0.32), cv2.GaussianBlur(mask, (0, 0), k * 0.32)
        a = cv2.warpPerspective(mask, t, size, flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] * (al / 255)
        s = cv2.warpPerspective(im, t, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        r = f[y0:y1, x0:x1]
        r[:] = (r * (1 - a) + s * a).astype(np.uint8)

    def counter(self, f: np.ndarray, feet: float) -> None:
        """The digits of the altimeter of test 1, on their drums."""
        d = drum(feet)
        round_ = np.sin(np.linspace(0.42, math.pi - 0.42, d.shape[0]))[:, None]  # a drum is dark at its upper and its lower edge
        box = np.float32([[512 - 143, 512 + 129], [512 + 143, 512 + 129], [512 + 143, 512 + 223], [512 - 143, 512 + 223]])
        im = np.empty((*d.shape, 3), np.uint8)
        im[:] = [int(255 * q) for q in IVORY]
        self.lay(f, im, (d * round_).astype(np.uint8), cv2.perspectiveTransform(box[None], self.plane("alt"))[0])

    def altimeter(self, f: np.ndarray, feet: float) -> None:
        self.counter(f, feet)
        self.needle(f, "alt", 225.0 - feet / 2500.0 * 270.0)

    def display(self, f: np.ndarray, window: str, s: str, col: Colour, size: float = 0.62, al: float = 1.0, back: Colour | None = None) -> None:
        """Glowing characters behind a window of the panel. `back` covers whatever stands behind the glass."""
        q = self.marks[window]
        if back is not None:
            flat = np.empty((64, 64, 3), np.uint8)
            flat[:] = [int(255 * c) for c in back]
            self.lay(f, flat, np.full((64, 64), 255, np.uint8), q)
        wide, high = 900, int(900 * np.linalg.norm(q[3] - q[0]) / np.linalg.norm(q[1] - q[0]))
        m = np.zeros((high, wide), np.uint8)
        font = _font(DIAL, high * size)
        Image_ = Image.fromarray(m)
        ImageDraw.Draw(Image_).text((wide / 2, high * 0.52), s, font=font, fill=255, anchor="mm")
        m = np.array(Image_)
        glow = cv2.GaussianBlur(m, (0, 0), high * 0.09)
        im = np.empty((high, wide, 3), np.uint8)
        im[:] = [int(255 * c) for c in col]
        self.lay(f, im, cv2.max(m, (glow * 0.55).astype(np.uint8)), q, al)


@lru_cache(None)
def _digits() -> np.ndarray:
    """0 to 9 and 0 again, one under the other, the way they stand on a drum."""
    w, h = 90, 130
    im = Image.new("L", (w, h * 11), 0)
    d = ImageDraw.Draw(im)
    for i in range(11):
        d.text((w / 2, h * i + h / 2), str(i % 10), font=_font(DIAL, 112), fill=255, anchor="mm")
    return np.array(im)


def drum(feet: float, w: int = 4) -> np.ndarray:
    """The digits of a counter. A wheel turns while the one to its right goes from nine to zero, like in a car."""
    strip, h, feet = _digits(), 130, max(0.0, feet)
    out = np.zeros((h, 90 * w), np.uint8)
    for k in range(w):
        unit = 10 ** (w - 1 - k)
        v = 0.0  # the last digit is painted on: this instrument counts in tens
        if unit > 1:
            v = feet / unit
            low = v - math.floor(v)
            edge = 1 - 1.0 / (unit / 10) if unit > 10 else 0.0
            v = math.floor(v) % 10 + (max(0.0, (low - edge) / (1 - edge)) if unit > 10 else low)
        y = round(v * h)
        out[:, 90 * k : 90 * (k + 1)] = strip[y : y + h]
    return out


# ---------------------------------------------------------------- camera and film
def view(f: np.ndarray, cx: float, cy: float, zoom: float, turn: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """The camera. `zoom` 1 fills the frame with the whole picture; (cx, cy) in the picture comes to the middle, as far as the edges allow."""
    W, H = kit.W, kit.H
    h, w = f.shape[:2]
    k = max(W / w, H / h) * zoom
    cx, cy = min(max(cx, W / 2 / k), w - W / 2 / k), min(max(cy, H / 2 / k), h - H / 2 / k)
    c, s = math.cos(math.radians(turn)) * k, math.sin(math.radians(turn)) * k
    m = np.float32([[c, -s, W / 2 - c * cx + s * cy], [s, c, H / 2 - s * cx - c * cy]])
    how = cv2.INTER_AREA if k < 0.8 else cv2.INTER_LINEAR if k < 1.02 else cv2.INTER_CUBIC
    return cv2.warpAffine(f, m, (W, H), flags=how, borderMode=cv2.BORDER_REPLICATE), m


def seen(m: np.ndarray, p) -> tuple[float, float]:
    """Where a point of the picture is on the screen."""
    x, y = float(p[0]), float(p[1])
    return m[0, 0] * x + m[0, 1] * y + m[0, 2], m[1, 0] * x + m[1, 1] * y + m[1, 2]


@lru_cache(None)
def _grain(H: int, W: int) -> list[np.ndarray]:
    r, out = np.random.default_rng(7), []
    for _ in range(5):
        n = cv2.GaussianBlur(r.standard_normal((H + 64, W + 64)).astype(np.float32), (0, 0), 0.8)
        out.append(np.clip(n / n.std() * 3.0 + 128, 0, 255).astype(np.uint8))
    return out


@lru_cache(None)
def _vignette(H: int, W: int, k: float) -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((x - W / 2) / (W * 0.75), (y - H / 2) / (H * 0.70))
    return (np.clip(1 - k * np.clip(r - 0.35, 0, 1) ** 1.6, 0, 1) * 255).astype(np.uint8)[..., None].repeat(3, 2)


def film(f: np.ndarray, i: int, k: float = 0.55) -> np.ndarray:
    H, W = f.shape[:2]
    f = cv2.multiply(f, _vignette(H, W, k), scale=1 / 255)
    dx, dy = (i * 37) % 64, (i * 23) % 64
    g = _grain(H, W)[i % 5][dy : dy + H, dx : dx + W]
    return cv2.addWeighted(f, 1.0, cv2.merge([g, g, g]), 0.62, -0.62 * 128)


def sway(t: float, k: float = 1.0) -> tuple[float, float]:
    """An aeroplane in calm air: hardly anything, but never still."""
    return (k * (1.1 * math.sin(t * 2.1) + 0.6 * math.sin(t * 5.3 + 1) + 0.30 * math.sin(t * 61)),
            k * (0.9 * math.sin(t * 1.7 + 2) + 0.5 * math.sin(t * 6.1) + 0.30 * math.sin(t * 57 + 1)))


# ---------------------------------------------------------------- words and marks
@lru_cache(64)
def _font(face: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(kit.FONTS / face), size)


@lru_cache(400)
def sprite(s: str, size: float, col: Colour = WHITE, face: str = HEAD, shadow: float = 0.9) -> tuple[np.ndarray, np.ndarray, float, float]:
    """Words as a picture: colour times alpha, alpha, how far in they start, and where their baseline is."""
    font, pad = _font(face, size), int(size * 0.5) + 8
    w, h, base = int(font.getlength(s)) + 2 * pad, int(size * 1.35) + 2 * pad, pad + size
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text((pad, base), s, font=font, fill=255, anchor="ls")
    a = np.array(im, np.float32)[..., None] / 255
    rgb = a * np.float32(col)
    if shadow:
        b = np.clip(cv2.GaussianBlur(a, (0, 0), size * 0.11)[..., None] * 1.5, 0, 1) * shadow
        a = a + b * (1 - a)
    return rgb, a, float(pad), float(base)


def width(s: str, size: float, face: str = HEAD) -> float:
    return _font(face, size).getlength(s)


def stamp(f: np.ndarray, rgb: np.ndarray, a: np.ndarray, x0: float, y0: float, al: float = 1.0) -> None:
    """A picture with its own transparency (colour already multiplied) onto the frame."""
    h, w = rgb.shape[:2]
    x0, y0 = round(x0), round(y0)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(f.shape[1], x0 + w), min(f.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    q = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    r = f[Y0:Y1, X0:X1]
    r[:] = np.clip(r * (1 - a[q] * al) + rgb[q] * (255 * al), 0, 255).astype(np.uint8)


def write(f: np.ndarray, s: str, x: float, y: float, size: float, col: Colour = WHITE, al: float = 1.0, an: str = "m", scale: float = 1.0,
          face: str = HEAD, shadow: float = 0.9) -> None:
    """Words on the frame, with their baseline at y. `an`: x is their left end (l), middle (m) or right end (r)."""
    if al <= 0.004 or not s:
        return
    rgb, a, pad, base = sprite(s, size, col, face, shadow)
    if abs(scale - 1) > 0.004:
        rgb = cv2.resize(rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
        a = cv2.resize(a, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None]
        pad, base = pad * scale, base * scale
    w = rgb.shape[1]
    stamp(f, rgb, a, x - (w / 2 if an == "m" else pad if an == "l" else w - pad), y - base, al)


def line(f: np.ndarray, pts, col: Colour, wide: float, al: float = 1.0, closed: bool = False) -> None:
    p = np.round(np.float32(pts) * 16).astype(np.int32)
    o = f.copy() if al < 0.99 else f
    cv2.polylines(o, [p], closed, tuple(255 * q for q in col), max(1, round(wide)), cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


def disc(f: np.ndarray, x: float, y: float, r: float, col: Colour, al: float = 1.0) -> None:
    if r <= 0.3 or al <= 0.01:
        return
    o = f.copy() if al < 0.99 else f
    cv2.circle(o, (round(x * 16), round(y * 16)), round(r * 16), tuple(255 * q for q in col), -1, cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


def ring(f: np.ndarray, x: float, y: float, r: float, col: Colour = YELLOW, wide: float = 9, k: float = 1.0, al: float = 1.0, seed: int = 3) -> None:
    """A ring drawn by hand with a marker: a little more than once round, and not quite a circle."""
    if k <= 0.01 or al <= 0.01:
        return
    t = np.linspace(0, 1, 90)[: max(3, int(90 * k))]
    a = -2.2 + t * (2 * math.pi + 0.55)
    q = r * (1 + 0.030 * np.sin(a * 2 + seed) + 0.055 * (t - 0.5))
    p = np.stack([x + q * np.cos(a) * 1.02, y + q * np.sin(a)], 1)
    line(f, p, BLACK, wide + 7, 0.35 * al)
    line(f, p, col, wide, al)


def arrow(f: np.ndarray, a, b, col: Colour = YELLOW, wide: float = 10, al: float = 1.0, bend: float = 0.18, head: float = 38, k: float = 1.0) -> None:
    if al <= 0.01 or k <= 0.02:
        return
    a, b = np.float32(a), np.float32(b)
    d, t = b - a, np.linspace(0, k, max(8, int(40 * k)))[:, None]
    c = (a + b) / 2 + np.float32([-d[1], d[0]]) * bend
    p = (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
    u = p[-1] - p[-4]
    u /= np.linalg.norm(u) + 1e-6
    tip = [p[-1] - head * (u * math.cos(0.55) + np.float32([-u[1], u[0]]) * math.sin(0.55) * s) for s in (1, -1)]
    for q, w, al_ in ((BLACK, wide + 7, 0.35 * al), (col, wide, al)):
        line(f, p, q, w, al_)
        line(f, [tip[0], p[-1], tip[1]], q, w, al_)


def box(f: np.ndarray, x0: float, y0: float, x1: float, y1: float, col: Colour, al: float = 1.0, r: float = 18, rim: Colour | None = None, wide: float = 4) -> None:
    """A box with round corners, filled as strongly as `al` says, and its edge."""
    X0, Y0, X1, Y1 = max(0, int(x0) - 6), max(0, int(y0) - 6), min(f.shape[1], int(x1) + 7), min(f.shape[0], int(y1) + 7)
    if X1 <= X0 or Y1 <= Y0:
        return
    t = np.linspace(0, math.pi / 2, 12)
    corners = [(x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)]
    p = np.concatenate([np.stack([cx + r * np.cos(t + q * math.pi / 2), cy + r * np.sin(t + q * math.pi / 2)], 1) for cx, cy, q in corners]) - (X0, Y0)
    m = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
    cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    a, part = m.astype(np.float32)[..., None] * (al / 255), f[Y0:Y1, X0:X1]
    part[:] = (part * (1 - a) + a * 255 * np.float32(col)).astype(np.uint8)
    if rim:
        cv2.polylines(part, [np.round(p * 16).astype(np.int32)], True, tuple(255 * q for q in rim), round(wide), cv2.LINE_AA, 4)


def dim(f: np.ndarray, k: float) -> np.ndarray:
    """The whole picture darker: 0 leaves it, 1 is black."""
    return f if k <= 0.003 else cv2.convertScaleAbs(f, alpha=max(0.0, 1 - k))


def smoke(f: np.ndarray, t: float, k: float) -> np.ndarray:
    """Thin smoke in front of the camera: two layers of the same slow noise."""
    if k <= 0.01:
        return f
    H, W = f.shape[:2]
    a = np.zeros((H // 8, W // 8), np.float32)
    for size, vx, vy in ((3.1, 21, -9), (1.7, -13, -16)):
        big = cv2.resize(cv2.GaussianBlur(kit.TILE, (0, 0), 7), None, fx=size, fy=size, interpolation=cv2.INTER_CUBIC).astype(np.float32)
        x, y = int(t * vx + 400) % (big.shape[1] - a.shape[1]), int(t * vy + 9000) % (big.shape[0] - a.shape[0])
        a += np.clip((big[y : y + a.shape[0], x : x + a.shape[1]] - 108) / 70, 0, 1)
    a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * (0.5 * k)
    return np.clip(f * (1 - a) + a * np.float32([112, 118, 124]), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- paper
@lru_cache(24)
def sheet(name: str, wide: int, crop: tuple[float, float, float, float] = (0, 0, 1, 1), warm: bool = True) -> np.ndarray:
    """A page of a report, printed: a little warmer and a little less even than a screen. `crop` as shares of the picture."""
    im = cv2.imread(str(HERE / "photos" / f"{name}.jpg"))
    h, w = im.shape[:2]
    im = im[round(h * crop[1]) : round(h * crop[3]), round(w * crop[0]) : round(w * crop[2])]
    k = wide / im.shape[1]
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).astype(np.float32) / 255
    if warm:
        n = cv2.GaussianBlur(np.random.default_rng(5).standard_normal(im.shape[:2]).astype(np.float32), (0, 0), 1.2) * 0.018
        im = (1 - (1 - im) * 0.93) * np.float32([0.82, 0.91, 0.94]) + n[..., None]
    return np.clip(im, 0, 1)


def paper(f: np.ndarray, im: np.ndarray, x: float, y: float, marks=(), turn: float = 0.0, al: float = 1.0, scale: float = 1.0) -> None:
    """A sheet with its shadow, its middle at (x, y). `marks`: (x0, y0, x1, y1, how far) in the sheet's own pixels, for a yellow marker."""
    if al <= 0.004:
        return
    if any(k > 0 for *_, k in marks):
        im = im.copy()
        for x0, y0, x1, y1, k in marks:
            if k > 0:
                im[int(y0) : int(y1), int(x0) : int(x0 + (x1 - x0) * k)] *= np.float32([0.42, 0.93, 1.0])
    h, w = im.shape[:2]
    pad = 46
    a = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    a[pad:-pad, pad:-pad] = 1
    big = np.zeros((*a.shape, 3), np.float32)
    big[pad:-pad, pad:-pad] = im
    c, s = math.cos(math.radians(turn)) * scale, math.sin(math.radians(turn)) * scale
    W, H = a.shape[1], a.shape[0]
    ew, eh = int(abs(c) * W + abs(s) * H) + 2, int(abs(s) * W + abs(c) * H) + 2
    m = np.float32([[c, -s, ew / 2 - c * W / 2 + s * H / 2], [s, c, eh / 2 - s * W / 2 - c * H / 2]])
    a, big = cv2.warpAffine(a, m, (ew, eh), flags=cv2.INTER_LINEAR), cv2.warpAffine(big, m, (ew, eh), flags=cv2.INTER_LINEAR)
    low = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 5], [0, 1, 11]]), (ew, eh)), (0, 0), 13) * 0.62
    stamp(f, big, (a + low * (1 - a))[..., None], x - ew / 2, y - eh / 2, al)


def desk() -> np.ndarray:
    """A dark table under one lamp, for papers to lie on."""
    return _desk(kit.W, kit.H).copy()


@lru_cache(4)
def _desk(W: int, H: int) -> np.ndarray:
    r = np.random.default_rng(2)
    n = cv2.resize(r.standard_normal((H // 3, W // 40)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 0.5 + r.standard_normal((H, W)).astype(np.float32) * 0.35
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    lamp = np.exp(-(((x - W * 0.47) / (W * 0.46)) ** 2 + ((y - H * 0.42) / (H * 0.62)) ** 2))
    v = (15 + 25 * lamp)[..., None] * np.float32([0.86, 0.95, 1.08]) + (cv2.GaussianBlur(n, (0, 0), 0.8) * (0.8 + 1.6 * lamp))[..., None]
    return np.clip(v, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- pictures and small things that the film and its Shorts share
def foot(f: np.ndarray, high: int = 260, k: float = 0.80) -> np.ndarray:
    """The lower edge of a bright photograph, darkened so that small words can be read on it."""
    g = 1 - k * np.linspace(0, 1, high, dtype=np.float32)[:, None, None] ** 1.3
    f[kit.H - high :] = (f[kit.H - high :] * g).astype(np.uint8)
    return f


def cap(f, T, a, b, s, y=905, size=104, col=WHITE, x=None, an="m") -> None:
    """Words that stand from a to b and come up with a small push."""
    if a <= T < b:
        k = ease(a, a + 0.13, T)
        write(f, s, kit.W / 2 if x is None else x, y, size, col, min(1.0, 0.25 + k), an, 0.95 + 0.05 * k)


def label(f, s, x=None, y=982, al=1.0, an="m", size=30) -> None:
    """What stands under a picture: where it comes from."""
    write(f, s, kit.W / 2 if x is None else x, y, size, GREY, 0.95 * al, an, face=LABEL, shadow=0.85)


def tag(f, s, al=1.0, x=100, y=1004, size=26) -> None:
    """What the picture is, small and always in the same place."""
    write(f, s, x, y, size, GREY, 0.80 * al, "l", face=LABEL, shadow=0.85)


def dark() -> np.ndarray:
    """An empty dark room."""
    return _dark(kit.W, kit.H).copy()


@lru_cache(4)
def _dark(W: int, H: int) -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 9 + 17 * np.exp(-(((x - W / 2) / (W * 0.47)) ** 2 + ((y - H * 0.45) / (H * 0.52)) ** 2))
    return (v[..., None] * np.float32([1.12, 1.0, 0.94])).astype(np.uint8)


def quote(f, name, crop, marks, wide, x, y, T, t0, sweep=0.55, al=1.0, turn=0.0) -> None:
    """A passage of a printed page, large enough to read, and its important words marked while he says them. All places in pixels of the photograph."""
    h, w = PAGE[name]
    k = wide / (crop[2] - crop[0])
    im = sheet(name, wide, (crop[0] / w, crop[1] / h, crop[2] / w, crop[3] / h))
    m = [((a - crop[0]) * k, (b - crop[1]) * k, (c - crop[0]) * k, (d - crop[1]) * k, ease(t0 + j * sweep, t0 + (j + 1) * sweep, T)) for j, (a, b, c, d) in enumerate(marks)]
    paper(f, im, x, y, m, turn, al)


PAGE = {"finding3": (959, 1257), "finding13": (959, 1257), "page28": (590, 1180), "page23": (520, 1130)}  # height and width of the photographs


def photo(name: str, cx: float, cy: float, wide: float, con: float = 1.0) -> np.ndarray:
    """A colour photograph under the camera: `wide` pixels of it fill the frame, around (cx, cy)."""
    if name not in _PHOTOS:
        im = cv2.imread(str(HERE / "photos" / f"{name}.jpg"))
        _PHOTOS[name] = [im]
        while _PHOTOS[name][-1].shape[1] > 900:
            _PHOTOS[name].append(cv2.pyrDown(_PHOTOS[name][-1]))
    levels, j = _PHOTOS[name], 0
    while j + 1 < len(levels) and wide / 2**j / kit.W > 1.6:
        j += 1
    k = kit.W / wide * 2**j
    m = np.float32([[k, 0, kit.W / 2 - k * cx / 2**j], [0, k, kit.H / 2 - k * cy / 2**j]])
    f = cv2.warpAffine(levels[j], m, (kit.W, kit.H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return f if con == 1.0 else cv2.convertScaleAbs(f, alpha=con)


_PHOTOS: dict[str, list[np.ndarray]] = {}


def on(cx, cy, wide, x, y) -> tuple[float, float]:
    """Where a point of a photograph is on the screen, for the same camera."""
    return (x - cx) * kit.W / wide + kit.W / 2, (y - cy) * kit.W / wide + kit.H / 2


def sky() -> np.ndarray:
    """Night air, a little lighter towards the horizon."""
    y = np.linspace(0, 1, kit.H, dtype=np.float32)[:, None, None]
    return np.broadcast_to((np.float32([30, 21, 15]) + y**2 * np.float32([34, 24, 20])), (kit.H, kit.W, 3)).astype(np.uint8)
