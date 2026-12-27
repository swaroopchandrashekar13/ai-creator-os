"""What explains the evening of 12 November 1996: the radar in Delhi, the two heights above the city, the recordings as pictures, and the report.

The heights and times are those of the court's report. The radar is drawn the way such a screen works: a beam goes round, and a plane is a dot that
lights up when the beam passes and fades until it comes again. It shows a place, never a height."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

from ... import kit
from ..balloon.tall import person
from ..tricks import panel as p
from ..tricks.panel import GREY, WHITE, ease, write
from .night import CUE, THEIRS, album

Colour = tuple[float, float, float]
PHOSPHOR = (0.45, 1.0, 0.55)


# ---------------------------------------------------------------- the radar
BEAM = 3.6  # seconds for one turn of the beam
FAR = 60.0  # nautical miles at the edge


@lru_cache(4)
def _polar(r: int) -> tuple[np.ndarray, np.ndarray]:
    y, x = np.mgrid[-r : r + 1, -r : r + 1].astype(np.float32)
    return (np.degrees(np.arctan2(x, -y)) % 360).astype(np.float32), np.hypot(x, y)


@lru_cache(4)
def _screen(r: int) -> tuple[np.ndarray, np.ndarray]:
    """The empty screen: dark green glass, rings every 20 miles, marks around it, and its edge."""
    n = 2 * r + 1
    _, d = _polar(r)
    f = np.zeros((n, n, 3), np.float32) + np.float32([12, 20, 11]) * np.clip(1.25 - d / r, 0.25, 1)[..., None]
    f = np.clip(f + np.random.default_rng(5).normal(0, 1.4, (n, n)).astype(np.float32)[..., None], 0, 255).astype(np.uint8)
    for m in (20, 40):
        cv2.circle(f, (r, r), round(r * m / FAR), (34, 62, 36), 2, cv2.LINE_AA)
    for a in range(0, 360, 10):
        c, s = math.sin(math.radians(a)), -math.cos(math.radians(a))
        k = 0.955 if a % 30 else 0.925
        cv2.line(f, (round(r + c * r * k), round(r + s * r * k)), (round(r + c * r * 0.985), round(r + s * r * 0.985)), (50, 92, 54), 2, cv2.LINE_AA)
    a = np.clip(r - d, 0, 1)
    return f, a[..., None]


def scope(f: np.ndarray, cx: float, cy: float, r: int, t: float, planes, names: bool = True, light: float = 1.0, start: float = 214.0) -> list[tuple[float, float]]:
    """The radar at the time t. `planes`: for each one a function of time that gives its distance in miles and its direction, or None if it is gone.
    Gives back where the dots are now."""
    g, a = _screen(r)
    ang, d = _polar(r)
    beam = (start + 360 * t / BEAM) % 360
    trail = np.exp(-((beam - ang) % 360) / 38.0)
    lit = g.astype(np.float32) + (trail * 0.26 * np.clip(d / 26, 0, 1))[..., None] * np.float32([120, 235, 128])
    where = []
    for plane in planes:
        now = None
        for back in range(4, -1, -1):  # the dots of the last turns, the oldest first
            now_at = plane(t)
            if now_at is None and back == 0:
                break
            q = plane(t - back * BEAM) or (None, None)
            if q[0] is None:
                continue
            since = ((beam - q[1]) % 360) / 360 * BEAM + back * BEAM  # how long ago the beam was there
            q = plane(t - since)
            if q is None:
                continue
            x, y = r + r * q[0] / FAR * math.sin(math.radians(q[1])), r - r * q[0] / FAR * math.cos(math.radians(q[1]))
            k = math.exp(-since / 2.6)
            e = 20
            X0, Y0 = int(x) - e, int(y) - e
            if 0 <= X0 and 0 <= Y0 and X0 + 2 * e < lit.shape[1] and Y0 + 2 * e < lit.shape[0]:
                yy, xx = np.mgrid[Y0 : Y0 + 2 * e, X0 : X0 + 2 * e].astype(np.float32)
                b = np.exp(-(((xx - x) / 5.2) ** 2 + ((yy - y) / 5.2) ** 2) ** 1.4) + 0.35 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 120)
                lit[Y0 : Y0 + 2 * e, X0 : X0 + 2 * e] += (b * (0.16 + 0.94 * k))[..., None] * np.float32([190, 255, 200])
            now = (cx - r + x, cy - r + y)
        where.append(now or (cx, cy))
    x0, y0 = round(cx - r), round(cy - r)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(f.shape[1], x0 + 2 * r + 1), min(f.shape[0], y0 + 2 * r + 1)
    p.disc(f, cx, cy, r + 26, (0.13, 0.13, 0.13))
    p.disc(f, cx, cy, r + 12, (0.05, 0.05, 0.05))
    s = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    f[Y0:Y1, X0:X1] = np.clip(f[Y0:Y1, X0:X1] * (1 - a[s]) + lit[s] * light * a[s], 0, 255).astype(np.uint8)
    if names:
        p.disc(f, cx, cy, 5, (0.45, 0.85, 0.50))
        write(f, "DELHI", cx, cy + 46, 34, (0.45, 0.85, 0.50), 0.9 * light)
    return where


def mine(t0: float, a: float = 52.0, b: float = 40.0, long: float = 26.0):
    """The viewer's plane on the radar: from the west towards Delhi. It gets from a to b miles in so many seconds; then it is gone."""
    return lambda t: None if t > t0 + long else (a + (b - a) * (t - t0) / long, 270.0)


def theirs(t0: float, a: float = 27.0, b: float = 40.0, long: float = 26.0):
    return lambda t: None if t > t0 + long else (a + (b - a) * (t - t0) / long, 270.0)


# ---------------------------------------------------------------- two planes from the side
JUMBO = [(0.000, -0.004), (0.018, 0.022), (0.060, 0.052), (0.105, 0.074), (0.160, 0.082), (0.255, 0.078), (0.345, 0.055), (0.400, 0.050), (0.800, 0.050), (0.905, 0.205), (0.972, 0.205), (0.945, 0.048), (0.985, 0.036),
         (1.000, 0.024), (0.960, 0.004), (0.860, -0.026), (0.760, -0.048), (0.680, -0.054), (0.120, -0.054), (0.050, -0.040), (0.012, -0.020)]
JUMBO_MORE = [[(0.330, -0.040), (0.440, -0.036), (0.660, 0.006), (0.625, 0.012), (0.420, -0.016)], [(0.340, -0.092), (0.425, -0.092), (0.445, -0.072), (0.425, -0.056), (0.345, -0.056), (0.330, -0.074)],
              [(0.475, -0.070), (0.550, -0.070), (0.568, -0.052), (0.550, -0.036), (0.478, -0.036), (0.466, -0.052)], [(0.885, 0.028), (1.020, 0.052), (1.030, 0.044), (0.940, 0.018)]]
CARGO = [(0.000, -0.012), (0.020, 0.014), (0.055, 0.034), (0.090, 0.062), (0.150, 0.076), (0.330, 0.080), (0.400, 0.104), (0.560, 0.100), (0.650, 0.080), (0.800, 0.072), (0.905, 0.268), (0.985, 0.268), (0.955, 0.060),
         (0.975, 0.046), (0.900, 0.018), (0.760, -0.040), (0.690, -0.058), (0.600, -0.070), (0.420, -0.070), (0.120, -0.058), (0.040, -0.044)]
CARGO_MORE = [[(0.350, 0.086), (0.470, 0.080), (0.665, 0.050), (0.690, 0.060), (0.440, 0.104)], [(0.325, 0.020), (0.425, 0.020), (0.440, 0.036), (0.425, 0.054), (0.330, 0.054), (0.318, 0.036)],
              [(0.455, 0.024), (0.545, 0.024), (0.560, 0.038), (0.545, 0.054), (0.460, 0.054), (0.448, 0.038)], [(0.865, 0.262), (1.045, 0.284), (1.050, 0.270), (0.890, 0.250)]]


def side(f: np.ndarray, x: float, y: float, long: float, which: str, col: Colour, al: float = 1.0, dive: float = 0.0, blink: float = 0.0) -> None:
    """A plane from the side, its middle at (x, y). The cargo plane flies to the right, the jumbo to the left. `dive`: degrees nose down."""
    if al <= 0.01:
        return
    body, more = (CARGO, CARGO_MORE) if which == "cargo" else (JUMBO, JUMBO_MORE)
    s = -1 if which == "cargo" else 1
    a = math.radians(dive) * (1 if which == "cargo" else -1)
    c, q = math.cos(a), math.sin(a)

    def at(pts):
        o = [((u - 0.5) * long * s, -(v - 0.01) * long) for u, v in pts]
        return np.round(np.float32([(x + u * c - v * q, y + u * q + v * c) for u, v in o]) * 16).astype(np.int32)

    o = f.copy()
    cv2.polylines(o, [at(body)], True, (6, 6, 8), max(2, round(long * 0.035)), cv2.LINE_AA, 4)
    cv2.addWeighted(o, 0.55 * al, f, 1 - 0.55 * al, 0, f)
    o = f.copy()
    cv2.fillPoly(o, [at(body)], [255 * k for k in col], cv2.LINE_AA, 4)
    for j, m in enumerate(more):
        cv2.fillPoly(o, [at(m)], [255 * k * (0.62 if j in (1, 2) else 0.80) for k in col], cv2.LINE_AA, 4)
    cv2.addWeighted(o, al, f, 1 - al, 0, f)
    if blink > 0.02:
        u, v = at([(0.55, 0.112 if which == "cargo" else 0.062)])[0] / 16
        _glow(f, u, v, long * 0.055, (0.35, 0.35, 1.0), blink * al)


def _glow(f: np.ndarray, x: float, y: float, r: float, col: Colour, k: float) -> None:
    e = int(r * 4) + 2
    x0, y0, x1, y1 = max(0, int(x) - e), max(0, int(y) - e), min(f.shape[1], int(x) + e), min(f.shape[0], int(y) + e)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = (xx - x) ** 2 + (yy - y) ** 2
    a = np.exp(-d / (2 * (0.35 * r) ** 2)) + 0.30 * np.exp(-d / (2 * (1.3 * r) ** 2))
    f[y0:y1, x0:x1] = np.clip(f[y0:y1, x0:x1] + (a * k)[..., None] * np.float32([255 * c for c in col]), 0, 255).astype(np.uint8)


HIGH, LOW = 330.0, 520.0  # where 15,000 and 14,000 feet are on the screen


def delhi(cx: float = 1050.0, cy: float = 1200.0, wide: float = 2100.0, light: float = 0.62) -> np.ndarray:
    """Delhi at night from the space station, darker, so that lines and planes can be seen on it."""
    f = cv2.convertScaleAbs(album.photo("delhi", cx, cy, wide), alpha=light)
    n = 130  # the last line of the picture belongs to the small print
    f[-n:] = (f[-n:] * (1 - 0.82 * np.linspace(0, 1, n, dtype=np.float32)[:, None, None] ** 0.8)).astype(np.uint8)
    return f


def road(f: np.ndarray, y: float, col: Colour, k: float = 1.0, name: str = "", x0: float = 60.0, x1: float = 1860.0, an: str = "l") -> None:
    """One height as a line across the sky, with its number."""
    if k <= 0.01:
        return
    n = 46
    for j in range(n):
        u = x0 + (x1 - x0) * j / n
        if (j + 1) / n <= k:
            p.line(f, [(u, y), (u + (x1 - x0) / n * 0.62, y)], col, 4, 0.62)
    if name:
        write(f, name, x0 if an == "l" else x1, y - 18, 58, col, ease(0.3, 0.9, k), an)


# ---------------------------------------------------------------- the recordings as pictures
@lru_cache(64)
def bars(path: str, rate: int = 50) -> np.ndarray:
    """How loud a recording is, fifty times a second, 0 to 1."""
    a, sr = sf.read(path, dtype="float32")
    a = a if a.ndim == 1 else a.mean(1)
    n = sr // rate
    e = np.sqrt((a[: len(a) // n * n].reshape(-1, n) ** 2).mean(1))
    return np.clip(e / (np.percentile(e, 97) + 1e-6), 0, 1) ** 0.75


def strip(f: np.ndarray, i: str, x: float, y: float, sec: float, t0: float, half: float, col: Colour, al: float = 1.0, upto: float = 1e9) -> None:
    """The recording of line i as a row of bars. x is the time t0 on the screen, `sec` the pixels of one second; bars after `upto` are dim."""
    q = kit.LINES[i]
    e = bars(q["audio"])
    a = q["start"] - kit._offset
    for j in range(0, len(e)):
        t = a + j / 50
        u = x + (t - t0) * sec
        h = 3 + half * float(e[j])
        k = al if t <= upto else 0.30 * al
        cv2.line(f, (round(u * 16), round((y - h) * 16)), (round(u * 16), round((y + h) * 16)), [255 * c * k for c in col], max(2, round(sec / 50 * 0.56)), cv2.LINE_AA, 4)


# ---------------------------------------------------------------- the report
CREAM = np.float32([0.80, 0.90, 0.93])


@lru_cache(16)
def leaf(words: str, wide: int = 1240, size: int = 60, head: str = "", mark: str = "") -> tuple[np.ndarray, tuple]:
    """A sheet with a passage of the report, set by us in typewriter letters. `|` breaks a line. Gives the picture and the boxes of the marked words."""
    rows = words.split("|")
    font, small = p._font("special-elite.ttf", size), p._font("special-elite.ttf", 34)
    top = 150 if head else 74
    high = top + int(size * 1.42) * len(rows) + 46
    im = Image.new("L", (wide, high), 255)
    d = ImageDraw.Draw(im)
    if head:
        d.text((66, 52), head, font=small, fill=95)
        d.line([(66, 106), (wide - 66, 106)], fill=150, width=2)
    boxes = []
    for j, s in enumerate(rows):
        y = top + int(size * 1.42) * j
        d.text((66, y), s, font=font, fill=22)
        for m in mark.split("|") if mark else ():
            if m and m in s:
                a = 66 + font.getlength(s[: s.index(m)])
                boxes.append((a - 8, y - size * 0.10, a + font.getlength(m) + 8, y + size * 0.98))
    g = np.asarray(im, np.float32)[..., None] / 255
    r = np.random.default_rng(len(words))
    tex = cv2.resize(r.normal(0, 1, (high // 6 + 1, wide // 6 + 1)).astype(np.float32), (wide, high), interpolation=cv2.INTER_CUBIC)[..., None] * 0.012
    return np.clip(CREAM * (0.10 + 0.90 * g) + tex, 0, 1).astype(np.float32), tuple(boxes)


def report(f: np.ndarray, words: str, x: float, y: float, T: float, t0: float, mark: str = "", head: str = "", wide: int = 1240, size: int = 60, sweep: float = 0.6, turn: float = -0.6, al: float = 1.0, scale: float = 1.0) -> None:
    im, boxes = leaf(words, wide, size, head, mark)
    p.paper(f, im, x, y, [(*b, ease(t0 + j * sweep, t0 + (j + 1) * sweep, T)) for j, b in enumerate(boxes)], turn, al, scale)


# ---------------------------------------------------------------- the five people in the cockpit
CREW = ("CAPTAIN", "SECOND PILOT", "FLIGHT ENGINEER", "NAVIGATOR", "RADIO OPERATOR")


def crew(f: np.ndarray, y: float, size: float, on: float, col: Colour = CUE, x0: float = 300.0, step: float = 330.0, names: float = 1.0) -> None:
    """Five people in a row; the last one in colour as far as `on` says."""
    for j, s in enumerate(CREW):
        x = x0 + step * j
        c = tuple(0.46 + (q - 0.46) * (on if j == 4 else 0) for q in col) if j == 4 else (0.46, 0.46, 0.47)
        person(f, x, y, size, c)
        write(f, s, x, y + size * 0.74, 42, WHITE if j == 4 and on > 0.5 else GREY, names)


__all__ = ["BEAM", "CARGO", "CREW", "CUE", "HIGH", "JUMBO", "LOW", "PHOSPHOR", "THEIRS", "bars", "crew", "delhi", "leaf", "mine", "report", "road", "scope", "side", "strip", "theirs"]
