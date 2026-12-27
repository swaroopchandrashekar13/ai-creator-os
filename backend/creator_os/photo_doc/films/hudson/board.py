"""Two places of the Hudson film: the captain's seat, and New York from above.

The seat is a real photograph of another A320. What is outside its windows is computed: the satellite picture of New York as the ground, a plain
sky, and simple blocks for the towers of Manhattan. The needles, the warning light and the clock in the CHR window are drawn. The clock runs from
the thud, and it is in every picture of the seat until the viewer's time is up. No shot may leave it out, because later the film says it was there.

Places on the ground are pixels of the satellite picture, 12.33 metres each, north up."""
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
from ..tricks.panel import RED, WHITE, YELLOW, ease, write

HERE = Path(__file__).parent
METRE = 1 / 12.33  # pixels of the satellite picture
album = Album(HERE)
photo, on = album.photo, album.on
GREEN = (0.45, 0.95, 0.40)  # blue, green, red, as everywhere here
AMBER = (0.08, 0.58, 1.0)
LIT = (0.62, 0.90, 0.98)  # the numbers of the clock, a little brighter than those of the real one under them


# ---------------------------------------------------------------- the ground, and what stands on it
LGA = {"13": ((2309, 1449), (2466, 1543)), "31": ((2466, 1543), (2309, 1449)), "4": ((2273, 1571), (2366, 1417)), "22": ((2366, 1417), (2273, 1571))}  # from the threshold to the other end
TEB = {"19": ((1069, 804), (1064, 936)), "1": ((1064, 936), (1069, 804)), "24": ((1107, 781), (989, 890))}
STRIKE = (2330.0, 915.0)
DITCH = (1449.0, 1566.0)
#            the runway, the climb to the north, the birds, the turn to the left, the bridge, the river
WAY = [(2273, 1571), (2366, 1417), (2399, 1330), (2392, 1190), (2358, 1040), STRIKE, (2292, 790), (2204, 700), (2080, 665), (1960, 700), (1866, 775), (1802, 850), (1735, 960), (1660, 1105), (1560, 1320), DITCH]
#            when it was where: seconds after the birds, from the report's transcript and the time of the landing
LONG = 212.0


def smooth(pts, n: int = 24) -> np.ndarray:
    """A curve through the points."""
    q = np.float64(pts)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    out = []
    for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t**3))
    return np.vstack([out, q[-2]])


def along(line: np.ndarray, k: float) -> tuple[np.ndarray, float]:
    """The point at the share k of a line's length, and the direction there in degrees, north 0, east 90."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    at = min(max(k, 0.0), 1.0) * s[-1]
    q = np.array([np.interp(at, s, line[:, 0]), np.interp(at, s, line[:, 1])])
    r = np.array([np.interp(min(at + 6, s[-1]), s, line[:, 0]), np.interp(min(at + 6, s[-1]), s, line[:, 1])])
    o = np.array([np.interp(max(at - 6, 0), s, line[:, 0]), np.interp(max(at - 6, 0), s, line[:, 1])])
    d = r - o
    return q, math.degrees(math.atan2(d[0], -d[1]))


@lru_cache(None)
def flown() -> tuple[np.ndarray, float]:
    """The way of the plane, and which share of it came before the birds."""
    line = smooth(WAY)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    j = int(np.argmin(np.hypot(*(line - np.float64(STRIKE)).T)))
    return line, float(s[j] / s[-1])


def share(seconds: float) -> float:
    """Where on its way the plane is so many seconds after the birds."""
    _, k = flown()
    return k + (1 - k) * seconds / LONG if seconds >= 0 else k + k * seconds / 101.0


# ---------------------------------------------------------------- the view from the seat
F, CU, CV = 1900.0, 1540.0, 330.0  # the lens of the cockpit photograph, about
HAZE, BLUE = np.float32([226, 214, 200]), np.float32([196, 146, 92])


class Eye(NamedTuple):
    x: float
    y: float
    high: float  # metres
    head: float  # degrees, north 0
    pitch: float = 3.0
    roll: float = 0.0  # to the left


@lru_cache(None)
def _towers() -> list[tuple[float, float, float, float, float]]:
    """Midtown and downtown Manhattan as blocks: place, height and width in metres, and how light. A few real heights, the rest made up."""
    r = np.random.default_rng(12)
    out = [(1575, 1640, 381, 44, 0.3), (1655, 1600, 319, 32, 0.5), (1640, 1540, 259, 48, 0.4), (1700, 1545, 279, 40, 0.8), (1545, 1590, 319, 44, 0.5), (1590, 1600, 366, 42, 0.7)]
    for _ in range(190):  # between 34th and 60th street
        a, b = r.uniform(-1, 1), r.uniform(-1, 1)
        out.append((1610 + 62 * a + 34 * b, 1590 - 22 * a + 74 * b, float(r.gamma(3.0, 34) + 45), float(r.uniform(18, 40)), float(r.uniform(0.0, 1))))
    for _ in range(70):  # the upper west and east side
        a, b = r.uniform(-1, 1), r.uniform(-1, 1)
        out.append((1745 + 95 * a + 70 * b, 1400 - 34 * a + 170 * b, float(r.uniform(30, 90)), float(r.uniform(18, 38)), float(r.uniform(0.0, 1))))
    return out


NEAR = (1650, 330, 2750, 1450)  # the part of the satellite picture that is ever close to the plane


@lru_cache(None)
def _roofs() -> np.ndarray:
    """Something as small as houses for the ground close by, where one pixel of the satellite picture is as large as a block. Four metres a pixel,
    128 is no change. None on the water."""
    x0, y0, x1, y1 = NEAR
    ny = album.levels("newyork")[0][y0:y1, x0:x1]
    h, w = ny.shape[0] * 3, ny.shape[1] * 3
    r = np.random.default_rng(8)
    fine = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 0.7)
    block = cv2.resize(r.standard_normal((h // 4, w // 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)
    n = fine / fine.std() * 17 + block * 13
    b, g, red = (cv2.GaussianBlur(ny, (0, 0), 1.2)[..., j].astype(np.float32) for j in range(3))
    land = np.clip((red - 0.62 * b - 6) / 14, 0, 1)
    return np.clip(128 + n * cv2.resize(land, (w, h), interpolation=cv2.INTER_LINEAR), 0, 255).astype(np.uint8)


def _lens(eye: Eye) -> np.ndarray:
    """From metres to the right, ahead and up of the plane's own spot on the ground to pixels of the photograph, as a 3 x 4 matrix."""
    t, q = math.radians(eye.pitch), math.radians(eye.roll)
    cam = np.array([[1, 0, 0, 0], [0, math.sin(t), -math.cos(t), eye.high * math.cos(t)], [0, math.cos(t), math.sin(t), -eye.high * math.sin(t)]])
    turn = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]])
    return np.array([[F, 0, CU], [0, F, CV], [0, 0, 1]]) @ turn @ cam


def outside(eye: Eye, view: np.ndarray) -> np.ndarray:
    """What is behind the glass, at half size. `view`: from the photograph to the screen."""
    w, h = kit.W // 2, kit.H // 2
    A = np.vstack([view[:2] * 0.5, [0, 0, 1]])
    P = A @ _lens(eye)
    c, s = math.cos(math.radians(eye.head)), math.sin(math.radians(eye.head))
    # from a pixel of the satellite picture to metres right and ahead
    G = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1 / METRE, 0, -eye.x / METRE], [0, -1 / METRE, eye.y / METRE], [0, 0, 1]])
    M = P[:, [0, 1, 3]] @ G
    ny = album.levels("newyork")
    f = cv2.warpPerspective(ny[0], M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    far = cv2.warpPerspective(ny[1], M @ np.diag([2.0, 2.0, 1.0]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    # how far below the horizon each pixel looks, coarse, because it is all smooth
    gw, gh = w // 8, h // 8
    x, y = np.meshgrid((np.arange(gw) + 0.5) * 8, (np.arange(gh) + 0.5) * 8)
    B = np.linalg.inv(A)
    u, v = (B[0, 0] * x + B[0, 1] * y + B[0, 2] - CU) / F, (B[1, 0] * x + B[1, 1] * y + B[1, 2] - CV) / F
    q = math.radians(eye.roll)
    down = np.arctan(-u * math.sin(q) + v * math.cos(q)) - math.radians(eye.pitch)
    away = eye.high / np.maximum(np.tan(np.maximum(down, 1e-4)), 1e-4) / 1000  # kilometres
    k_far = np.clip((away - 6.5) / 4, 0, 1).astype(np.float32)
    k_near = np.clip((8.0 - away) / 4.5, 0, 1).astype(np.float32) * (down > 0)
    k_haze = np.where(down > 0, 1 - np.exp(-away / 23.0) * 0.95, 1.0).astype(np.float32)
    sky = np.clip(-down / math.radians(24), 0, 1)[..., None] ** 0.72
    air = (HAZE * (1 - sky) + BLUE * sky).astype(np.float32)
    k_far, k_haze = (cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR) for a in (k_far, k_haze))
    air = cv2.resize(air, (w, h), interpolation=cv2.INTER_LINEAR)
    land = cv2.blendLinear(f, far, 1 - k_far, k_far + 1e-6)
    if k_near.max() > 0.02:
        T = np.array([[1 / 3, 0, NEAR[0]], [0, 1 / 3, NEAR[1]], [0, 0, 1]])
        n = cv2.warpPerspective(_roofs(), M @ T, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=128).astype(np.float32) - 128
        n *= cv2.resize(k_near, (w, h), interpolation=cv2.INTER_LINEAR)
        land = np.clip(land + n[..., None], 0, 255).astype(np.uint8)
    land = cv2.convertScaleAbs(cv2.addWeighted(land, 1.40, cv2.blur(land, (31, 31)), -0.20, -2))
    out = cv2.blendLinear(land.astype(np.float32), air, 1 - k_haze, k_haze + 1e-6)
    _city(out, eye, P, c, s)
    return cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (kit.W, kit.H), interpolation=cv2.INTER_LINEAR)


def _city(f: np.ndarray, eye: Eye, P: np.ndarray, c: float, s: float) -> None:
    jobs = []
    for x, y, tall, wide, light in _towers():
        e, n = (x - eye.x) / METRE, (eye.y - y) / METRE
        X, Y = e * c - n * s, e * s + n * c
        if Y < 1500 or abs(X) > 1.3 * Y:
            continue
        jobs.append((Y, X, tall, wide, light))
    for Y, X, tall, wide, light in sorted(jobs, reverse=True):
        q = P @ np.array([[X - wide / 2, X + wide / 2, X + wide / 2, X - wide / 2], [Y] * 4, [0, 0, tall, tall], [1] * 4])
        k = 1 - math.exp(-Y / 1000 / 23.0) * 0.95
        k *= 0.80
        col = np.float32([92, 78, 70]) * (0.45 + 0.95 * light) * (1 - k) + HAZE * 0.94 * k
        cv2.fillConvexPoly(f, np.round((q[:2] / q[2]).T * 8).astype(np.int32), col.tolist(), cv2.LINE_AA, 3)


# ---------------------------------------------------------------- the seat
CLOCK = (1956.0, 1741.0)  # the middle of the CHR window in the photograph
DIALS = ((1460.0, 1537.0), (1630.0, 1537.0))  # the middle of the two engine dials
CAUTION = ((143, 1160, 201, 1213), (2830, 1164, 2888, 1217))  # the amber lights on both sides, in the photograph


class Cam(NamedTuple):
    """The point of the photograph in the middle of the screen, and how many screen pixels one of its pixels gets."""
    x: float
    y: float
    z: float

    def view(self, dx: float = 0.0, dy: float = 0.0) -> np.ndarray:
        h, w = album.levels("cockpit")[0].shape[:2]
        z = max(self.z, kit.W / w, kit.H / h)
        x, y = min(max(self.x, kit.W / 2 / z), w - kit.W / 2 / z), min(max(self.y, kit.H / 2 / z), h - kit.H / 2 / z)
        return np.float64([[z, 0, kit.W / 2 - z * x + dx], [0, z, kit.H / 2 - z * y + dy], [0, 0, 1]])


def between(T: float, steps: list[tuple[float, float, Cam]]) -> Cam:
    """A camera that goes from place to place: (when it starts, how long it takes, where to). The first is where it stands."""
    cam = steps[0][2]
    for t, long, to in steps[1:]:
        k = min(max((T - t) / long, 0.0), 1.0)
        k = k * k * (3 - 2 * k)
        cam = Cam(cam.x + (to.x - cam.x) * k, cam.y + (to.y - cam.y) * k, cam.z * (to.z / cam.z) ** k)
    return cam


@lru_cache(None)
def _glass() -> np.ndarray:
    return cv2.imread(str(HERE / "scenes" / "windows.png"), 0)


def digits(f: np.ndarray, s: str, x: float, y: float, high: float, col=GREEN, al: float = 1.0) -> None:
    """Numbers of seven bars, their middle at (x, y). A blank is a small gap."""
    wide, gap, t = high * 0.50, high * 0.26, max(1.0, high * 0.105)
    bars = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
    long = sum(wide + gap if c != " " else gap * 0.9 for c in s) - gap
    o = f.copy() if al < 0.99 else f
    x0 = x - long / 2
    lean = 0.06
    for c in s:
        if c == " ":
            x0 += gap * 0.9
            continue
        a, b, m = y - high / 2, y + high / 2, y
        e = t * 0.7
        ends = {"a": ((0, a), (1, a)), "g": ((0, m), (1, m)), "d": ((0, b), (1, b)), "f": ((0, a), (0, m)), "b": ((1, a), (1, m)), "e": ((0, m), (0, b)), "c": ((1, m), (1, b))}
        for q in bars[c]:
            (u0, v0), (u1, v1) = ends[q]
            du, dv = (e, 0) if v0 == v1 else (0, e)
            pts = [(x0 + u * wide + lean * (y - v) + sg * du, v + sg * dv) for (u, v), sg in (((u0, v0), 1), ((u1, v1), -1))]
            cv2.line(o, *[(round(X * 16), round(Y * 16)) for X, Y in pts], [255 * k for k in col], max(1, round(t)), cv2.LINE_AA, 4)
        x0 += wide + gap
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


def _glow(f: np.ndarray, x: float, y: float, wide: float, high: float, col, al: float) -> None:
    """A little light around something bright, added."""
    x0, y0, x1, y1 = (int(round(v)) for v in (max(0, x - wide), max(0, y - high), min(kit.W, x + wide), min(kit.H, y + high)))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    a = np.exp(-(((xx - x) / wide * 1.9) ** 2 + ((yy - y) / high * 1.9) ** 2)) * al
    f[y0:y1, x0:x1] = np.clip(f[y0:y1, x0:x1] + a[..., None] * np.float32([255 * k for k in col]), 0, 255).astype(np.uint8)


def needle(f: np.ndarray, view: np.ndarray, j: int, power: float) -> None:
    """One engine's needle. The dial's own 50 is at 155 degrees and its 100 at 50."""
    x, y = p.seen(view, DIALS[j])
    a = math.radians(155 - (power - 50) * 2.1)
    r = 44 * view[0, 0]
    cv2.line(f, (round(x * 16), round(y * 16)), (round((x + r * math.cos(a)) * 16), round((y - r * math.sin(a)) * 16)), [255 * k for k in GREEN], max(2, round(3.4 * view[0, 0])), cv2.LINE_AA, 4)


class State(NamedTuple):
    """What the instruments show."""
    clock: float | None = None  # seconds in the CHR window
    left: float = 84.0  # the power of both engines, as on their dials
    right: float = 84.0
    light: float = 0.0  # the amber caution light


def cockpit(cam: Cam, eye: Eye, state: State, i: int, shake: tuple[float, float] = (0.0, 0.0), dark: float = 1.0) -> np.ndarray:
    """The seat with everything in it. `dark` below 1 takes the light from the panel and leaves the windows."""
    view = cam.view(*shake)
    im = album.levels("cockpit")
    j = 1 if view[0, 0] < 0.55 else 0
    m = view[:2].copy()
    m[:, :2] *= 2**j
    f = cv2.warpAffine(im[j], np.float32(m), (kit.W, kit.H), flags=cv2.INTER_CUBIC if view[0, 0] > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = cv2.convertScaleAbs(f, alpha=1.12 * dark, beta=5 * dark)
    glass = cv2.warpAffine(_glass(), np.float32(view[:2]), (kit.W, kit.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if glass.max() > 3:
        g = glass.astype(np.float32) / 255
        f = cv2.blendLinear(f, outside(eye, view), 1 - g, g + 1e-6)
    z = view[0, 0]
    needle(f, view, 0, state.left)
    needle(f, view, 1, state.right)
    if state.light > 0.02:
        for x0, y0, x1, y1 in CAUTION:
            (a, b), (c, d) = p.seen(view, (x0, y0)), p.seen(view, (x1, y1))
            if c > 0 and a < kit.W:
                p.box(f, a + 3 * z, b + 3 * z, c - 3 * z, d - 3 * z, AMBER, 0.92 * state.light, 3)
                _glow(f, (a + c) / 2, (b + d) / 2, 110 * z, 110 * z, AMBER, 0.34 * state.light)
    if state.clock is not None:
        x, y = p.seen(view, CLOCK)
        n = int(state.clock + 1e-6)
        _glow(f, x, y, 74 * z, 34 * z, LIT, 0.10)
        digits(f, f"{n // 60:02d} {n % 60:02d}", x, y, 33 * z, LIT)
    return f


def clock_at(cam: Cam) -> tuple[float, float]:
    return p.seen(cam.view(), CLOCK)


# ---------------------------------------------------------------- birds
def goose(f: np.ndarray, x: float, y: float, size: float, beat: float, al: float = 1.0) -> None:
    """A goose that comes towards us: a body, a long neck seen from the front, and two wings that beat."""
    if size < 1.2:
        return
    lift = math.sin(beat) * 0.42
    top = [(0, -0.05), (0.22, -0.10 - 0.5 * lift), (0.62, -0.10 - 1.0 * lift), (1.0, 0.06 - 0.7 * lift), (0.60, 0.05 - 0.8 * lift), (0.20, 0.07 - 0.25 * lift)]
    pts = [(u, v) for u, v in top] + [(-u, v) for u, v in reversed(top[1:])]
    o = f.copy() if al < 0.99 else f
    q = np.round(np.float32([(x + u * size, y + v * size) for u, v in pts]) * 16).astype(np.int32)
    cv2.fillPoly(o, [q], (52, 50, 46), cv2.LINE_AA, 4)
    cv2.ellipse(o, (round(x * 16), round((y + 0.03 * size) * 16)), (max(1, round(0.13 * size * 16)), max(1, round(0.17 * size * 16))), 0, 0, 360, (70, 74, 78), -1, cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


FLOCK = [(-0.62, -0.10, 0.0), (-0.36, 0.05, 0.4), (-0.12, -0.02, 0.1), (0.10, 0.10, 0.7), (0.33, -0.04, 0.2), (0.58, 0.07, 0.5), (0.80, -0.12, 0.8), (-0.86, 0.09, 0.9), (0.02, -0.17, 0.6)]


# ---------------------------------------------------------------- New York from above
class Sky(NamedTuple):
    """The place on the ground in the middle of the screen, and how many of its pixels fill the width."""
    x: float
    y: float
    wide: float

    def at(self, q) -> tuple[float, float]:
        k = kit.W / self.wide
        return (q[0] - self.x) * k + kit.W / 2, (q[1] - self.y) * k + kit.H / 2


def flight(T: float, steps: list[tuple[float, float, Sky]]) -> Sky:
    cam = steps[0][2]
    for t, long, to in steps[1:]:
        k = min(max((T - t) / long, 0.0), 1.0)
        k = k * k * (3 - 2 * k)
        cam = Sky(cam.x + (to.x - cam.x) * k, cam.y + (to.y - cam.y) * k, cam.wide * (to.wide / cam.wide) ** k)
    return cam


def above(cam: Sky, light: float = 0.72) -> np.ndarray:
    """The satellite picture as a map: a little darker, so that lines and words can be read on it."""
    f = album.view("newyork", *cam, edge=cv2.BORDER_REFLECT_101)
    g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.convertScaleAbs(cv2.addWeighted(f, 0.72, g, 0.28, 0), alpha=light)


def trace(f: np.ndarray, cam: Sky, pts, col=YELLOW, wide: float = 7, al: float = 1.0, under: bool = True) -> None:
    q = [cam.at(x) for x in pts]
    if len(q) < 2 or al <= 0.01:
        return
    if under:
        p.line(f, q, (0.02, 0.02, 0.03), wide + 6, 0.45 * al)
    p.line(f, q, col, wide, al)


def part(line: np.ndarray, a: float, b: float) -> np.ndarray:
    """A line from the share a of its length to the share b."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))]) / 1.0
    s /= s[-1]
    keep = (s > a) & (s < b)
    return np.vstack([along(line, a)[0], line[keep], along(line, b)[0]])


PLANE = [(0, -1.0), (0.075, -0.86), (0.095, -0.30), (0.98, 0.22), (0.98, 0.36), (0.095, 0.12), (0.07, 0.66), (0.36, 0.86), (0.36, 0.97), (0.0, 0.86)]
ENGINES = [(0.34, -0.06), (0.34, 0.12)]


def plane(f: np.ndarray, x: float, y: float, size: float, head: float, col=WHITE, al: float = 1.0) -> None:
    """The plane from above, its nose where it is going. `size` is half its length."""
    if al <= 0.01:
        return
    c, s = math.cos(math.radians(head)), math.sin(math.radians(head))

    def put(o, pts, colour, dx=0.0, dy=0.0):
        q = np.float32([(x + dx + (u * c - v * s) * size, y + dy + (u * s + v * c) * size) for u, v in pts])
        cv2.fillPoly(o, [np.round(q * 16).astype(np.int32)], [255 * k for k in colour], cv2.LINE_AA, 4)

    whole = PLANE + [(-u, v) for u, v in reversed(PLANE[1:-1])]
    o = f.copy()
    put(o, whole, (0.02, 0.02, 0.03), size * 0.16, size * 0.22)
    cv2.addWeighted(o, 0.45 * al, f, 1 - 0.45 * al, 0, f)
    o = f.copy() if al < 0.99 else f
    put(o, whole, col)
    for sg in (-1, 1):
        put(o, [(sg * u + d, v) for u, v in ENGINES for d in (-0.05, 0.05)][:2] + [(sg * u + d, v) for u, v in ENGINES[1:] for d in (0.05, -0.05)], [k * 0.82 for k in col])
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


def runway(f: np.ndarray, cam: Sky, q, k: float = 1.0, col=WHITE, wide: float = 8.0) -> None:
    """A runway that lights up."""
    if k > 0.01:
        a, b = cam.at(q[0]), cam.at(q[1])
        p.line(f, [a, b], (0.02, 0.02, 0.03), wide + 8, 0.6 * k)
        p.line(f, [a, b], col, wide, k)


def cross(f: np.ndarray, x: float, y: float, r: float, k: float = 1.0, col=RED, wide: float = 11) -> None:
    if k <= 0.01:
        return
    for sg in (-1, 1):
        a, b = (x - r, y - sg * r), (x + r, y + sg * r)
        p.line(f, [a, b], (0.02, 0.02, 0.03), wide + 7, 0.5 * k)
        p.line(f, [a, b], col, wide, k)


def tick(f: np.ndarray, x: float, y: float, r: float, k: float = 1.0, col=GREEN, wide: float = 11) -> None:
    if k <= 0.01:
        return
    q = [(x - r, y), (x - r * 0.25, y + r * 0.75), (x + r * 1.1, y - r * 0.85)]
    p.line(f, q, (0.02, 0.02, 0.03), wide + 7, 0.5 * k)
    p.line(f, q, col, wide, k)


def named(f: np.ndarray, cam: Sky, q, s: str, size: float = 56, dx: float = 0, dy: float = -34, al: float = 1.0, col=WHITE, an: str = "m") -> None:
    x, y = cam.at(q)
    write(f, s, x + dx, y + dy, size, col, al, an)


# ---------------------------------------------------------------- fifteen attempts, drawn by us
def tries() -> list[tuple[np.ndarray, bool, str]]:
    """For each counted attempt a way to its runway, and whether it got there: 5 of 7, 2 of 6 and 1 of 2, as the report says. The ways are made up,
    and so is the place where the others end."""
    return _tries()


@lru_cache(None)
def _tries() -> list[tuple[np.ndarray, bool, str]]:
    r = np.random.default_rng(4)
    ways = {
        "13": ([STRIKE, (2300, 822), (2214, 772), (2110, 812), (2050, 950), (2086, 1130), (2206, 1320)], LGA["13"], (1, 1, 0, 1, 1, 0, 1)),
        "22": ([STRIKE, (2348, 872), (2402, 858), (2476, 900), (2560, 1000), (2590, 1100), (2520, 1230)], LGA["22"], (0, 1, 0, 0, 1, 0)),
        "19": ([STRIKE, (2300, 815), (2200, 720), (2020, 640), (1700, 600), (1350, 600), (1150, 640), (1080, 710)], TEB["19"], (1, 0)),
    }
    order, out = ["13", "22", "13", "19", "22", "13", "13", "22", "22", "13", "13", "22", "19", "22", "13"], []
    seen = {k: 0 for k in ways}
    for name in order:
        pts, strip, got = ways[name]
        n = seen[name]
        seen[name] += 1
        size = 1 + {"13": 0.22, "22": 0.42, "19": 0.10}[name] * (n - (len(got) - 1) / 2) / max(1, (len(got) - 1) / 2)
        mid = np.float64([STRIKE, strip[0]]).mean(0)  # a wider or a tighter way between the same two places
        way = [STRIKE] + [tuple(mid + (np.float64(q) - mid) * size + r.normal(0, 7, 2)) for q in pts[1:]]
        end = np.float64(strip[0]) * 0.86 + np.float64(strip[1]) * 0.14
        line = smooth([*way, tuple(np.float64(strip[0])), tuple(end)])
        if not got[n]:
            line = part(line, 0.0, float(r.uniform(0.80, 0.93)))
        out.append((line, bool(got[n]), name))
    return out


__all__ = ["DITCH", "FLOCK", "LGA", "STRIKE", "TEB", "Cam", "Eye", "Sky", "State", "above", "album", "along", "between", "clock_at", "cockpit", "cross", "digits", "drift", "ease", "flight", "flown", "goose", "named", "on", "part", "photo",
           "plane", "runway", "share", "tick", "trace", "tries"]
