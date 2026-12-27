"""The night outside, and the cockpit in it.

The cockpit is a real photograph of another Ilyushin 76, taken by day. Its windows are cut out, its light is taken away, and what glows at night (the
marks on its instruments) is left. Outside them everything is made: stars, a broken layer of cloud, the lights of villages in its gaps, the glow of
Delhi far ahead, and later the inside of a cloud, lit by the plane's own flashing light. There was no moon to see on 12 November 1996: it was a day
after new moon.

Times in this file are seconds since the radio call "now reached one five zero"."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

from ... import kit
from ...album import Album, drift
from ..tricks import panel as p
from ..tricks.panel import WHITE, YELLOW, ease, write

HERE = Path(__file__).parent
album = Album(HERE)
photo, on = album.photo, album.on
CUE = (0.35, 0.72, 1.0)  # blue, green, red: the colour of the viewer's own plane and its number
THEIRS = (1.0, 0.80, 0.45)  # and that of the other plane


# ---------------------------------------------------------------- things that are the same in every picture
@lru_cache(4)
def cloud(seed: int = 7, n: int = 1024, rough: float = 1.75) -> np.ndarray:
    """A pattern like broken cloud that can be laid side by side without a seam, 0 to 1."""
    r = np.random.default_rng(seed)
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])
    f[0, 0] = 1
    a = np.fft.irfft2((r.standard_normal((n, n // 2 + 1)) + 1j * r.standard_normal((n, n // 2 + 1))) / np.maximum(f, 3 / n) ** rough, s=(n, n))
    a = (a - a.mean()) / a.std()
    return np.clip(a * 0.25 + 0.5, 0, 1).astype(np.float32)


@lru_cache(2)
def villages(n: int = 1024) -> np.ndarray:
    """Lights on the ground: many weak ones, a few towns."""
    r = np.random.default_rng(3)
    a = np.zeros((n, n), np.float32)
    for x, y, k in zip(r.integers(0, n, 700), r.integers(0, n, 700), r.gamma(0.7, 0.5, 700)):
        a[y, x] += k
    for _ in range(9):
        x, y = r.integers(0, n, 2)
        q = (r.normal(0, 9, (60, 2)) + (x, y)).astype(int) % n
        a[q[:, 1], q[:, 0]] += r.gamma(1.0, 0.5, 60)
    return np.clip(cv2.GaussianBlur(a, (0, 0), 0.75) * 5.5, 0, 1.6).astype(np.float32)


class Lens(NamedTuple):
    """How a picture looks outside: its size, where the horizon is, where straight ahead is, and how many pixels one unit of slope has."""
    w: int
    h: int
    sky: float
    ahead: float
    f: float


@lru_cache(6)
def _ground(lens: Lens) -> tuple[np.ndarray, ...]:
    """For every pixel under the horizon: which place of the cloud pattern it shows, how far away that is, and how strong the haze in between."""
    w, h = lens.w // 2, lens.h // 2
    x, y = np.meshgrid(np.arange(w, dtype=np.float32) * 2, np.arange(h, dtype=np.float32) * 2)
    down = np.maximum(y - lens.sky, 0.6)
    away = lens.f / down
    return ((x - lens.ahead) / lens.f * away).astype(np.float32), away.astype(np.float32), np.clip((y - lens.sky) / 3, 0, 1).astype(np.float32), np.exp(-away / 9.0).astype(np.float32)


@lru_cache(6)
def _air(lens: Lens) -> np.ndarray:
    """The dark sky, a little lighter towards the horizon, and the glow of the city that lies ahead."""
    x, y = np.meshgrid(np.arange(lens.w // 2, dtype=np.float32) * 2, np.arange(lens.h // 2, dtype=np.float32) * 2)
    up = np.clip((lens.sky - y) / lens.f, 0, 2)
    a = np.float32([15, 9, 6]) + np.float32([30, 19, 12]) * np.exp(-up / 0.16)[..., None]
    d = (x - lens.ahead - 0.12 * lens.f) / lens.f
    q = np.exp(-((d / 0.34) ** 2) - np.abs(y - lens.sky) / (0.050 * lens.f))
    q2 = np.exp(-((d / 0.13) ** 2) - np.abs(y - lens.sky) / (0.020 * lens.f))
    return a + np.float32([44, 60, 70])[None, None] * q[..., None] + np.float32([66, 92, 112])[None, None] * q2[..., None]


@lru_cache(6)
def stars(lens: Lens, seed: int = 11, many: int = 900) -> np.ndarray:
    """Stars above the horizon, weaker near it. No picture of a real sky."""
    r = np.random.default_rng(seed)
    a = np.zeros((lens.h, lens.w, 3), np.float32)
    top = max(8, int(lens.sky - 6))
    for x, y, m, c in zip(r.uniform(2, lens.w - 3, many), r.uniform(2, top, many), r.uniform(0, 1, many), r.uniform(0, 1, many)):
        low = min(1.0, (lens.sky - y) / (0.10 * lens.f))
        k = min(1.0, 0.10 * (1 - m + 0.004) ** -0.42) * low  # few bright ones, many weak ones
        col = np.float32([1.0, 0.92 + 0.05 * c, 0.80 + 0.18 * c])
        cv2.circle(a, (round(x * 16), round(y * 16)), round((0.62 + 1.05 * k) * 16), (col * k * 235).tolist(), -1, cv2.LINE_AA, 4)
    for x, y, c in zip(r.uniform(2, lens.w - 3, 26), r.uniform(2, 0.86 * top, 26), r.uniform(0, 1, 26)):
        cv2.circle(a, (round(x * 16), round(y * 16)), round((1.1 + 0.8 * c) * 16), (np.float32([1.0, 0.95, 0.86 + 0.12 * c]) * (150 + 105 * c)).tolist(), -1, cv2.LINE_AA, 4)
    a = a + 0.5 * cv2.GaussianBlur(a, (0, 0), 1.6)
    for x, y, c in zip(r.normal(lens.ahead + 0.12 * lens.f, 0.10 * lens.f, 150), r.exponential(0.0042 * lens.f, 150), r.uniform(0.2, 1, 150)):
        if 0 <= x < lens.w and lens.sky + y < lens.h:
            cv2.circle(a, (round(x * 16), round((lens.sky + 1 + y) * 16)), 13, (float(120 * c), float(180 * c), float(225 * c)), -1, cv2.LINE_AA, 4)
    return a


def flash(t: float) -> float:
    """The plane's own flashing light, seen when there is cloud around it: twice a short blow, and then a wait."""
    u = t % 1.36
    return math.exp(-u / 0.045) + (0.75 * math.exp(-(u - 0.15) / 0.05) if u > 0.15 else 0.0)


# ---------------------------------------------------------------- outside
def outside(t: float, lens: Lens, inside: float = 0.0, high: float = 1.0, turn: float = 0.0) -> np.ndarray:
    """What is behind the glass, t seconds into the flight. `inside`: how deep in the cloud. `high`: how far above the layer, 1 at the start."""
    w, h = lens.w // 2, lens.h // 2
    x, away, below, near = _ground(lens)
    go = 0.62 * t
    u, v = x * high, away * high + go
    pat = cloud()
    n = pat.shape[0]
    q = cv2.remap(pat, (u * 118 + 300 + turn) % n, (v * 118) % n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    fine = cv2.remap(pat, (u * 395 + 90 + turn) % n, (v * 395) % n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    q = q + (fine - 0.5) * 0.34 * near
    thick = np.clip((q - 0.47) / 0.13, 0, 1) * below
    lit = 0.34 + 2.5 * np.clip(q - 0.47, 0, 0.42)
    f = _air(lens)
    town = np.exp(-(((np.arange(w) * 2 - lens.ahead) / (0.8 * lens.f)) ** 2)).astype(np.float32)[None]
    far = 1 - near
    grey = lit * (0.55 + 0.45 * near)
    col = np.stack([grey * (72 + 26 * town * far), grey * (62 + 40 * town * far), grey * (52 + 54 * town * far)], 2)
    ground = np.float32([12, 9, 7])[None, None] + cv2.remap(villages(), (u * 150 + 40) % n, (v * 150) % n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)[..., None] * np.float32([120, 200, 250]) * np.sqrt(near)[..., None]
    land = ground * (1 - thick[..., None]) + col * thick[..., None]
    haze = np.clip(1 - np.exp(-away / 26.0), 0, 1)[..., None]
    land = land * (1 - haze) + f * haze
    f = f * (1 - below[..., None]) + land * below[..., None]
    f = cv2.resize(f, (lens.w, lens.h), interpolation=cv2.INTER_LINEAR)
    f = f + stars(lens)
    if inside > 0.003:
        g = _fog(t, lens)
        f = f * (1 - inside) + g * inside
    return np.clip(f, 0, 255)


def _fog(t: float, lens: Lens) -> np.ndarray:
    """The inside of a cloud at night: dark grey that streams past, and bright for a moment when the light flashes."""
    a, r = _round(lens)
    n = 1024
    pat = cloud(19, n, 1.5)
    s = 0.0
    for k, speed, scale in ((0.6, 190, 210), (0.4, 330, 420)):
        s = s + k * cv2.remap(pat, a * scale, (r * scale * 0.9 - t * speed) % n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    s = cv2.GaussianBlur(s, (0, 0), 2.0)
    light = 0.62 + 0.85 * np.clip(s - 0.30, 0, 0.6)
    b = flash(t)
    g = light * (34 + 120 * b)
    return cv2.resize(np.stack([g * 1.04, g * 0.98, g * 0.90], 2), (lens.w, lens.h), interpolation=cv2.INTER_LINEAR)


@lru_cache(6)
def _round(lens: Lens) -> tuple[np.ndarray, np.ndarray]:
    x, y = np.meshgrid(np.arange(lens.w // 2, dtype=np.float32) * 2 - lens.ahead, np.arange(lens.h // 2, dtype=np.float32) * 2 - lens.sky - 0.02 * lens.f)
    a = np.arctan2(y, x)
    a = np.abs(a) / np.pi * 2  # both sides alike: no seam where the angle jumps
    return a.astype(np.float32), np.log(np.hypot(x, y) / lens.f + 0.06).astype(np.float32)


def spark(f: np.ndarray, x: float, y: float, r: float, col, k: float = 1.0) -> None:
    """A light far away: a bright point and a little glow, added."""
    if k <= 0.01:
        return
    e = int(r * 7) + 3
    x0, y0, x1, y1 = max(0, int(x) - e), max(0, int(y) - e), min(f.shape[1], int(x) + e + 1), min(f.shape[0], int(y) + e + 1)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = (xx - x) ** 2 + (yy - y) ** 2
    a = np.exp(-d / (2 * (0.52 * r) ** 2)) + 0.20 * np.exp(-d / (2 * (2.0 * r) ** 2))
    q = f[y0:y1, x0:x1]
    q[:] = np.clip(q.astype(np.float32) + (a * k)[..., None] * np.float32([255 * c for c in col]), 0, 255).astype(f.dtype)


# ---------------------------------------------------------------- the cockpit
INSIDE = Lens(1534, 797, 404.0, 262.0, 900.0)  # what is outside, in the pixels of the cockpit photograph


@lru_cache(None)
def _glass() -> np.ndarray:
    return cv2.imread(str(HERE / "scenes" / "windows.png"), 0)


@lru_cache(None)
def _dark() -> tuple[np.ndarray, np.ndarray]:
    """The photograph twice: as it would be at night, and as the flash from outside lights it."""
    a = album.levels("cockpit")[0].astype(np.float32)
    lum = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    glass = cv2.resize(_glass(), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    soft = cv2.GaussianBlur(glass, (0, 0), 46)
    y, x = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(np.float32)
    # the marks on the instruments glow: whatever is small and brighter than what is around it, on the panels
    small = np.clip(lum - cv2.GaussianBlur(lum, (0, 0), 7) - 10, 0, 90) / 90
    front = ((y > 448) & (y < 640) & (x < 470)) * 1.0
    side = np.clip((x - 965 - (y - 440) * -0.18) / 30, 0, 1) * np.clip((y - 455 - (x - 980) * 0.30) / 30, 0, 1)
    over = ((y > 150) & (y < 262) & (x < 445)) * 1.0
    people = np.zeros(lum.shape, np.uint8)
    for q in ([(120, 470), (170, 438), (250, 438), (296, 480), (300, 580), (345, 640), (365, 800), (-5, 800), (-5, 640), (130, 575)], [(395, 540), (425, 420), (455, 385), (520, 385), (560, 440), (556, 500), (632, 570), (640, 640), (330, 640)]):
        cv2.fillPoly(people, [np.int32(q)], 255)
    clear = 1 - cv2.GaussianBlur(people, (0, 0), 2).astype(np.float32) / 255
    glow = small * np.clip(front + side * 0.62 + over * 0.45, 0, 1) * clear
    glow[484:512, 40:102] *= 0.12  # a sign with the photographed plane's own call sign
    glow[470:520, 372:420] *= 0.35
    glow = cv2.GaussianBlur(glow, (0, 0), 0.8) + 0.55 * cv2.GaussianBlur(glow, (0, 0), 6)
    plain = cv2.GaussianBlur(a, (0, 0), 0.9)
    night = plain * np.float32([0.31, 0.27, 0.215]) * (0.85 + 1.4 * soft[..., None])
    lamp = np.clip(front + side * 0.8 + over * 0.7, 0, 1)
    night += plain * np.float32([0.115, 0.175, 0.150]) * cv2.GaussianBlur(lamp.astype(np.float32), (0, 0), 18)[..., None] * clear[..., None]
    night += glow[..., None] * np.float32([118, 186, 196])
    edge = np.clip(cv2.GaussianBlur(glass, (0, 0), 7) * 2.6, 0, 1)[..., None]  # by day the panes were so bright that their edges turned violet
    night = night * (1 - edge) + night.mean(2, keepdims=True) * np.float32([1.02, 1.0, 0.94]) * edge
    night = 255 * (np.clip(night, 0, 255) / 255) ** 0.76 * 1.04  # a real cockpit at night is darker than this, but a telephone in daylight shows nothing darker
    return np.clip(night, 0, 255), np.clip(plain * (0.10 + 2.1 * soft[..., None]) * np.float32([0.62, 0.58, 0.52]), 0, 255)


class Seat(NamedTuple):
    """The point of the cockpit photograph in the middle of the screen, and how many of its pixels fill the width."""
    x: float
    y: float
    wide: float

    def view(self, dx: float = 0.0, dy: float = 0.0) -> np.ndarray:
        h, w = album.levels("cockpit")[0].shape[:2]
        wide = min(self.wide, w, h * kit.W / kit.H)
        high = wide * kit.H / kit.W
        x, y = min(max(self.x, wide / 2), w - wide / 2), min(max(self.y, high / 2), h - high / 2)
        k = kit.W / wide
        return np.float64([[k, 0, kit.W / 2 - k * x + dx], [0, k, kit.H / 2 - k * y + dy], [0, 0, 1]])


def tremble(t: float, k: float = 1.0) -> tuple[float, float]:
    """The small movements of a plane in the air."""
    return k * (1.8 * math.sin(t * 1.7) + 1.1 * math.sin(t * 3.1 + 1) + 0.5 * math.sin(t * 9.7)), k * (1.6 * math.sin(t * 1.3 + 2) + 1.2 * math.sin(t * 2.7) + 0.6 * math.sin(t * 11.3))


def cockpit(t: float, cam: Seat, inside: float = 0.0, high: float = 1.0, lights=None, light: float = 1.0) -> np.ndarray:
    """The cockpit at night, t seconds after the radio call. `lights(picture)` may put something into the sky, in pixels of the photograph."""
    f = outside(t, INSIDE, inside, high)
    if lights:
        lights(f)
    view = cam.view(*tremble(t))
    size = (kit.W, kit.H)
    night, lit = _dark()
    sky = cv2.warpAffine(f.astype(np.uint8), view[:2], size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    room = night * light + lit * (0.55 * inside * flash(t))
    room = cv2.warpAffine(np.clip(room, 0, 255).astype(np.uint8), view[:2], size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    half = view.copy()
    half[:, :2] *= 0.5
    g = cv2.warpAffine(_glass(), half[:2], size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)[..., None] / 255
    return np.clip(room * (1 - g) + sky * g, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the window, close
PANE = Lens(1920, 1080, 585.0, 930.0, 1500.0)
ALT = (1600.0, 914.0, 112.0)  # the altimeter: its middle and its radius on the screen
MARK = (0.62, 0.90, 0.94)  # what glows on the instruments


def height(t: float) -> float:
    """The plane's height in feet, t real seconds after the call. 16,348, 14,886 and 14,495 are the recorder's, 14,100 at the end as well (COURT 4.10, 4.20, 4.21)."""
    return float(np.interp(t, (-40, 0, 33.2, 44.5, 60, 78), (18100, 16348, 14886, 14495, 14290, 14100)))


@lru_cache(4)
def _frame(H: int = 1080) -> tuple[np.ndarray, np.ndarray]:
    """Two posts, the edge of the roof and the panel with its instruments, and how solid each pixel is. Drawn, dark, seen by what little light there is."""
    W, k = 1920, 2
    solid = np.zeros((1080 * k, W * k), np.uint8)
    for q in ([(250, -10), (352, -10), (166, 800), (28, 800)], [(1592, -10), (1690, -10), (1898, 800), (1764, 800)], [(-10, -10), (1930, -10), (1930, 40), (1300, 24), (620, 24), (-10, 40)]):
        cv2.fillPoly(solid, [np.int32(np.float32(q) * k)], 255, cv2.LINE_AA)
    hood = [(-10, 786), (120, 768), (420, 750), (960, 742), (1500, 750), (1800, 768), (1930, 786), (1930, 1100), (-10, 1100)]
    cv2.fillPoly(solid, [np.int32(np.float32(hood) * k)], 255, cv2.LINE_AA)
    solid = cv2.GaussianBlur(cv2.resize(solid, (W, 1080), interpolation=cv2.INTER_AREA), (0, 0), 1.1)
    y, x = np.mgrid[0:1080, 0:W].astype(np.float32)
    f = np.zeros((1080, W, 3), np.float32) + np.float32([15, 14, 12])
    edge = cv2.GaussianBlur(255 - solid, (0, 0), 7).astype(np.float32) / 255
    f += edge[..., None] * np.float32([34, 36, 38]) * (solid[..., None] / 255.0)
    low = np.clip((y - 778) / 40, 0, 1)[..., None]
    f = f * (1 - low) + low * (np.float32([22, 24, 18]) + 7 * np.exp(-(((y - 1000) / 160) ** 2))[..., None])
    f += np.random.default_rng(2).normal(0, 0.9, f.shape[:2]).astype(np.float32)[..., None]
    g = np.clip(f, 0, 255).astype(np.uint8)
    for cx, cy, r, what in ((430, 922, 98, "speed"), (715, 914, 108, "level"), (1010, 922, 104, "compass"), (1300, 922, 92, "climb"), (*ALT, "height")):
        _dial(g, cx, cy, r, what)
    p.box(g, 96, 842, 268, 984, (0.10, 0.10, 0.09), 1.0, 12, (0.22, 0.22, 0.20), 3)
    write(g, "RADIO", 182, 884, 40, MARK, 0.62)
    return g, solid


def radio(f: np.ndarray, k: float) -> None:
    """The lamp and the bars of the radio while somebody speaks. k: how loud, from 0 to 1."""
    n = int(round(k * 7))
    for j in range(7):
        p.box(f, 116 + 19.5 * j, 960 - 5.4 * (j + 2), 116 + 19.5 * j + 13, 962, (0.40, 0.95, 0.55) if j < n else (0.16, 0.20, 0.17), 0.95 if j < n else 0.8, 2)


def _dial(f: np.ndarray, cx: float, cy: float, r: float, what: str) -> None:
    p.disc(f, cx, cy, r + 13, (0.27, 0.27, 0.25))
    p.disc(f, cx, cy, r + 11, (0.115, 0.115, 0.10))
    p.disc(f, cx, cy, r, (0.022, 0.022, 0.020))
    if what == "level":
        m = np.zeros(f.shape[:2], np.uint8)
        cv2.circle(m, (int(cx), int(cy)), int(r * 0.90), 255, -1, cv2.LINE_AA)
        yy = np.arange(f.shape[0])[:, None, None]
        pic = np.where(yy < cy + 9, np.float32([50, 38, 26]), np.float32([20, 30, 40])).astype(np.float32) * np.ones(f.shape, np.float32)
        a = m[..., None] / 255.0
        f[:] = (f * (1 - a) + pic * a).astype(np.uint8)
        p.line(f, [(cx - r * 0.62, cy), (cx - r * 0.24, cy), (cx, cy + r * 0.2), (cx + r * 0.24, cy), (cx + r * 0.62, cy)], (0.42, 0.72, 0.86), 4, 0.9)
        return
    n = 12 if what == "compass" else 10
    for j in range(n * 5):
        a = math.radians(j * 360 / (n * 5) - 90)
        big = j % 5 == 0
        p.line(f, [(cx + math.cos(a) * r * (0.80 if big else 0.87), cy + math.sin(a) * r * (0.80 if big else 0.87)), (cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95)], MARK, 3.4 if big else 1.6, 0.62)
    if what != "compass":
        for j in range(10):
            a = math.radians(j * 36 - 90)
            write(f, str(j), cx + math.cos(a) * r * 0.64, cy + math.sin(a) * r * 0.64 + r * 0.085, r * 0.27, MARK, 0.66)
    if what in ("speed", "climb", "compass"):
        a = {"speed": 200, "climb": 118, "compass": -94}[what]
        q = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        p.line(f, [(cx - q[0] * r * 0.16, cy - q[1] * r * 0.16), (cx + q[0] * r * 0.72, cy + q[1] * r * 0.72)], MARK, 4.5, 0.70)
        p.disc(f, cx, cy, r * 0.085, (0.20, 0.20, 0.18))


def altimeter(f: np.ndarray, feet: float, cx: float = ALT[0], cy: float = ALT[1], r: float = ALT[2], k: float = 0.86) -> None:
    """The needle goes round once in a thousand feet, and the window shows the whole number."""
    w, h = r * 1.02, r * 0.30
    box_ = (round(cx - w / 2), round(cy + r * 0.22), round(cx + w / 2), round(cy + r * 0.22 + h))
    p.box(f, box_[0] - 5, box_[1] - 4, box_[2] + 5, box_[3] + 4, (0.0, 0.0, 0.0), 1.0, 5, (0.30, 0.34, 0.34), 2)
    s = f"{int(round(feet / 20) * 20):,}".replace(",", " ")
    write(f, s, cx, cy + r * 0.22 + h * 0.86, h * 1.12, MARK, k)
    a = math.radians((feet % 1000) / 1000 * 360 - 90)
    q = (math.cos(a), math.sin(a))
    p.line(f, [(cx - q[0] * r * 0.20, cy - q[1] * r * 0.20), (cx + q[0] * r * 0.80, cy + q[1] * r * 0.80)], (0.0, 0.0, 0.0), r * 0.085, 0.6)
    p.line(f, [(cx - q[0] * r * 0.20, cy - q[1] * r * 0.20), (cx + q[0] * r * 0.80, cy + q[1] * r * 0.80)], (0.80, 0.95, 0.98), r * 0.05, k)
    p.disc(f, cx, cy, r * 0.10, (0.24, 0.24, 0.22))


def window(t: float, feet: float, inside: float = 0.0, high: float = 1.0, lights=None, talk: float = 0.0) -> np.ndarray:
    """The window in front of the viewer, t seconds after the radio call, and the instruments under it."""
    f = outside(t, PANE, inside, high)
    if lights:
        lights(f)
    dx, dy = tremble(t, 1.0)
    sky = cv2.warpAffine(f.astype(np.uint8), np.float32([[1.012, 0, dx * 1.6 - 11], [0, 1.012, dy * 1.6 - 7]]), (kit.W, kit.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g, solid = _frame()
    room = g if inside < 0.003 else cv2.convertScaleAbs(g, alpha=1 + 1.5 * inside * flash(t), beta=5 * inside * flash(t))
    room = room.copy()
    altimeter(room, feet)
    radio(room, talk)
    a = cv2.merge([solid] * 3)
    return cv2.add(cv2.multiply(room, a, scale=1 / 255), cv2.multiply(sky, 255 - a, scale=1 / 255))


__all__ = ["ALT", "CUE", "HERE", "INSIDE", "THEIRS", "WHITE", "YELLOW", "Lens", "PANE", "Seat", "album", "altimeter", "cloud", "cockpit", "drift", "ease", "flash", "height", "on", "outside", "p", "photo", "radio", "spark", "stars", "tremble", "window", "write"]
