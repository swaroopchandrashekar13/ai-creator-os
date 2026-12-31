"""What the Panshet film shows again and again: the dam of sand, the water under the gates, the dam at night, the clock, and words cut out of the records.

The sand and the water were computed beforehand (scenes/src); here they only get their surroundings. Everything is drawn at 1920 x 1080 and cut for the Shorts."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from ...album import Album, drift  # noqa: F401
from ..tricks import panel as p

HERE = Path(__file__).parent
SCENES = HERE / "scenes"
album = Album(HERE)
photo, on = album.photo, album.on
ease = p.ease
RUNS = json.loads((SCENES / "runs.json").read_text()) if (SCENES / "runs.json").exists() else {}
PLACES = json.loads((SCENES / "places.json").read_text()) if (SCENES / "places.json").exists() else {}


@lru_cache(maxsize=16)
def still(name: str) -> np.ndarray:
    f = cv2.imread(str(SCENES / f"{name}.jpg"))
    if f is None:
        raise FileNotFoundError(name)
    return f


class Clip:
    """A film that was computed beforehand, of any size. In order is cheap; a jump makes the reader look for its place again."""

    def __init__(self, name: str):
        self.file = cv2.VideoCapture(str(SCENES / f"{name}.mp4"))
        self.n, self.last, self.f = int(self.file.get(cv2.CAP_PROP_FRAME_COUNT)), -1, None
        if self.n < 1:
            raise FileNotFoundError(name)

    def at(self, k: int) -> np.ndarray:
        """Picture k, or the last one if the film is over. It is the caller's to change."""
        k = min(max(0, k), self.n - 1)
        if k != self.last:
            if not self.last < k <= self.last + 40:
                self.file.set(cv2.CAP_PROP_POS_FRAMES, k)
                self.last = k - 1
            for _ in range(k - self.last):
                ok, f = self.file.read()
                if not ok:
                    raise RuntimeError(f"picture {k} cannot be read")
            self.last, self.f = k, f
        return self.f.copy()


@lru_cache(maxsize=8)
def _flight(name: str) -> Clip:
    return Clip(name)


def look(f: np.ndarray, cx: float, cy: float, wide: float, W: int = 1920, H: int = 1080) -> np.ndarray:
    """A camera over a flat picture: `wide` of its pixels fill the frame, around (cx, cy); it stops at the edges."""
    h, w = f.shape[:2]
    wide = min(wide, w, h * W / H)
    k = W / wide
    x0, y0 = min(max(cx - wide / 2, 0), w - wide), min(max(cy - wide * H / W / 2, 0), h - wide * H / W)
    if k < 0.7:
        a, b, c, d = int(x0), int(y0), int(math.ceil(x0 + wide)), int(math.ceil(y0 + wide * H / W))
        return cv2.resize(f[b:d, a:c], (W, H), interpolation=cv2.INTER_AREA)
    return cv2.warpAffine(f, np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def spot(f, cx, cy, wide, x, y, W: int = 1920, H: int = 1080) -> tuple[float, float]:
    """Where a point of a flat picture is on the screen, for the same camera."""
    h, w = f.shape[:2]
    wide = min(wide, w, h * W / H)
    x0, y0 = min(max(cx - wide / 2, 0), w - wide), min(max(cy - wide * H / W / 2, 0), h - wide * H / W)
    return (x - x0) * W / wide, (y - y0) * W / wide


# ---------------------------------------------------------------- from the dam to the city
# The river's way on the satellite picture, read off its water: from the dam through the second lake and the second dam into the city.
WAY = 1.9467 * np.float32([(243, 668), (262, 650), (290, 652), (318, 640), (345, 630), (380, 637), (415, 650), (425, 625), (440, 606), (490, 605), (540, 612), (560, 590), (620, 585), (640, 555), (700, 550),
                           (720, 520), (735, 480), (760, 455), (800, 440), (818, 424), (826, 395), (836, 365), (870, 348), (905, 338), (945, 315), (980, 280), (1020, 262), (1045, 235), (1070, 195), (1090, 165),
                           (1110, 135), (1140, 110), (1165, 80)])
DAM, WALL, CITY = (460.0, 1318.0), (1591.0, 822.0), (2174.0, 281.0)


def along(k: float) -> np.ndarray:
    """The first part k of the river's way, as points."""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(WAY, axis=0).T))])
    t = np.linspace(0, max(1e-3, k) * d[-1], 160)
    return np.stack([np.interp(t, d, WAY[:, 0]), np.interp(t, d, WAY[:, 1])], 1)


def flood(f: np.ndarray, cam, k: float, wide: float = 16, al: float = 0.95) -> tuple[float, float]:
    """The water's way drawn on the satellite picture as far as k; returns where its head is on the screen."""
    pts = [on("satellite", cam, float(x), float(y)) for x, y in along(k)]
    p.line(f, pts, (0.10, 0.07, 0.04), wide + 8, 0.45 * al)
    p.line(f, pts, (1.0, 0.72, 0.30), wide, al)
    return pts[-1]


def place(f: np.ndarray, cam, at, name: str, al: float, dx: float = 0, dy: float = -64, col=(0.16, 0.8, 0.98), size: float = 76, an: str = "m") -> None:
    """A name with its ring on the satellite picture."""
    x, y = on("satellite", cam, *at)
    p.ring(f, x, y, 40, col, 8, al, al)
    p.write(f, name, x + dx, y + dy, size, (0.97, 0.97, 0.97), al, an)


# ---------------------------------------------------------------- the dam of sand
FLOOR, LAKE_Y, UNIT = 905.0, 905.0 - 122.0 * 3.84, 3.84          # as in scenes/src/grains.py


def sand(run: str, t: float) -> np.ndarray:
    """The dam at time t of the simulation, in its own units."""
    r = RUNS[run]
    return _flight(run).at(int(min(r["pictures"] - 1, max(0, t / r["every"]))))


def lake_line(f, al: float, x0: float = 40, x1: float = 1880, y: float = LAKE_Y, name: str = "THE LAKE", size: float = 40, col=(1.0, 0.80, 0.42)) -> None:
    """How high the water stands behind the sand: a broken line."""
    x = x0
    while x < x1:
        p.line(f, [(x, y), (min(x + 34, x1), y)], col, 5, 0.95 * al)
        x += 58
    if name:
        p.write(f, name, x0 + 6, y - 16, size, col, al, "l")


# ---------------------------------------------------------------- water under a gate
CELL = 2.4                                                       # pixels of the water's film for one cell of the simulation
GW, GH, UP, CUT = 1290, 726, 62, 1290                            # the picture around it: how much stands above the film, where the film ends
GATE, THICK, MOUTH, ROOF, BED, LIP = 172.0, 13.0, 190.0, 142.0, 18.0, 22.0
FAST = {"half": 1.25, "open": 1.0}                                # the water behind the half-open gate is shown a little faster than it was filmed


def _px(x: float) -> float:
    return x * CELL


def _py(y: float) -> float:
    return UP + 624 - 1 - y * CELL


@lru_cache(maxsize=1)
def _grid() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Every pixel's place, and the light that falls on the middle."""
    y, x = np.mgrid[0:GH, 0:GW].astype(np.float32)
    return y, x, (0.72 + 0.42 * np.exp(-(((x - 620) / 700) ** 2 + ((y - 440) / 380) ** 2)))[..., None]


def _noise(n: int, seed: int, a: float = 0.55) -> np.ndarray:
    r, o, k = np.random.default_rng(seed), np.zeros((n, n), np.float32), 1.0
    for j in range(5):
        m = 4 << j
        g = np.pad(r.random((m, m), np.float32), 2, "wrap")
        s = n // m
        o += k * cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[2 * s : 2 * s + n, 2 * s : 2 * s + n]
        k *= a
    return (o - o.min()) / (o.max() - o.min())


@lru_cache(maxsize=1)
def _walls() -> tuple[np.ndarray, np.ndarray]:
    """Everything that isn't water: rock below, the tower's wall, the stones of the roof and the earth on them. Colour, and how solid."""
    y, x = np.mgrid[0:GH, 0:GW].astype(np.float32)
    u, v = x / CELL, (UP + 624 - 1 - y) / CELL
    n1, n2 = np.tile(_noise(1024, 5), (1, 2))[:GH, :GW], np.tile(_noise(1024, 6, 0.7), (1, 2))[:GH, :GW]
    f = np.zeros((GH, GW, 3), np.float32)
    earth = np.float32([0.10, 0.19, 0.33]) * (0.50 + 0.75 * n1)[..., None] * (0.88 + 0.16 * np.sin(v * 0.42 + 3 * n1))[..., None]
    f[:] = earth
    rock = np.float32([0.21, 0.205, 0.20]) * (0.35 + 1.0 * n2)[..., None]
    low = v < BED + 0.0
    rough = v < BED - 0.6 + 2.6 * (n2 - 0.5)
    f[low | rough] = rock[low | rough]
    conc = np.float32([0.44, 0.45, 0.46]) * (0.66 + 0.42 * n1)[..., None]
    tower = (u > MOUTH) & (u < MOUTH + 26) & (v > ROOF)
    f[tower] = conc[tower]
    corner = (u < MOUTH + LIP) & (v < ROOF + LIP) & (np.hypot(u - MOUTH - LIP, v - ROOF - LIP) > LIP)
    solid = np.clip(0.5 + (BED - v) * CELL, 0, 1)
    roof = np.minimum((v - ROOF), (u - MOUTH)) * CELL
    round_ = (LIP - np.hypot(u - MOUTH - LIP, v - ROOF - LIP)) * CELL
    roof = np.where((u < MOUTH + LIP) & (v < ROOF + LIP), round_, roof)
    solid = np.maximum(solid, np.clip(0.5 + roof, 0, 1))
    del corner
    for w, d, k in ((1.0, 20, 0.45), (0.0, 60, 0.18)):           # darker away from the water
        del w
        e = np.clip(cv2.distanceTransform((solid > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / d, 0, 1)
        f *= (1 - k * e)[..., None]
    return f, solid


STONES = [(MOUTH + 27 + 37 * j, MOUTH + 27 + 37 * (j + 1)) for j in range(9)]      # the blocks of the roof, in cells
THICK_STONE = 23.0
LOOSE = 3


@lru_cache(maxsize=16)
def _block(j: int) -> np.ndarray:
    w, h = round(36 * CELL), round(THICK_STONE * CELL)
    n = _noise(256, 40 + j, 0.65)[:h, :w]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.minimum.reduce([x, y, w - 1 - x, h - 1 - y])
    tone_ = np.random.default_rng(j).uniform(0.88, 1.08)
    f = np.float32([0.52, 0.56, 0.60]) * tone_ * (0.62 + 0.55 * n)[..., None] * (0.60 + 0.40 * np.clip(e / 5, 0, 1))[..., None] * (1.10 - 0.25 * y / h)[..., None]
    return np.dstack([f, np.clip(e / 1.5 + 0.2, 0, 1)])


def _lay(f: np.ndarray, im: np.ndarray, x: float, y: float, turn: float = 0.0, al: float = 1.0) -> None:
    """A picture with its own transparency, its middle at (x, y), turned."""
    h, w = im.shape[:2]
    c, s = math.cos(turn), math.sin(turn)
    r = int(math.hypot(w, h) / 2) + 3
    x0, y0 = int(x) - r, int(y) - r
    m = np.float32([[c, -s, x - x0 - c * w / 2 + s * h / 2], [s, c, y - y0 - s * w / 2 - c * h / 2]])
    g = cv2.warpAffine(im, m, (2 * r, 2 * r), flags=cv2.INTER_LINEAR)
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(f.shape[1], x0 + 2 * r), min(f.shape[0], y0 + 2 * r)
    if a1 <= a0 or b1 <= b0:
        return
    g = g[b0 - y0 : b1 - y0, a0 - x0 : a1 - x0]
    a = g[..., 3:] * al
    q = f[b0:b1, a0:a1]
    q[:] = q * (1 - a) + g[..., :3] * a


@lru_cache(maxsize=1)
def _plate() -> np.ndarray:
    """The gate: a rusty steel plate with ribs and rivets, seen from its edge side, half a turn towards us."""
    w, h = round(THICK * CELL) + 6, 470
    n = _noise(512, 77, 0.7)[:h, :w]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    f = np.float32([0.13, 0.19, 0.40]) * (0.55 + 0.9 * n)[..., None] * (0.75 + 0.55 * np.exp(-(((x - w * 0.30) / (w * 0.22)) ** 2)))[..., None]
    for k in range(12, h, 58):
        f[(y > k) & (y < k + 7)] *= 1.35
        f[(y > k + 7) & (y < k + 10)] *= 0.45
    for k in range(40, h, 58):
        d = np.hypot(x - w / 2, y - k)
        f[d < 5.2] = np.float32([0.30, 0.36, 0.52]) * 0.9
    f[y > h - 5] *= 1.5
    return np.dstack([f, np.ones((h, w), np.float32)])


def _chain(f, x: float, y1: float) -> None:
    """Links going up from y1 to the top of the picture."""
    k, y = 0, y1
    while y > -14:
        if k % 2:
            cv2.line(f, (round(x), round(y)), (round(x), round(y - 20)), (0.30, 0.31, 0.33), 7, cv2.LINE_AA)
            cv2.line(f, (round(x) - 1, round(y)), (round(x) - 1, round(y - 20)), (0.62, 0.64, 0.66), 2, cv2.LINE_AA)
        else:
            cv2.ellipse(f, (round(x), round(y - 9)), (9, 15), 0, 0, 360, (0.22, 0.23, 0.24), 7, cv2.LINE_AA)
            cv2.ellipse(f, (round(x), round(y - 9)), (9, 15), 0, 0, 360, (0.58, 0.60, 0.62), 3, cv2.LINE_AA)
        y -= 19
        k += 1


@lru_cache(maxsize=2)
def _gate(name: str) -> tuple[np.ndarray, np.ndarray, float]:
    """Where the gate is in every picture, the pressure on the roof, and how many of its values belong to one second of the film."""
    d = np.load(SCENES / f"{name}.npz")
    return d["gate"], d["press"], 30 * FAST[name] * int(d["each"])


@lru_cache(maxsize=1)
def _dust() -> tuple[np.ndarray, np.ndarray]:
    r = np.random.default_rng(9)
    return r.uniform([4, BED + 3], [GATE - 9, 285], (1500, 2)), r.uniform(0, 6.28, (1500, 2))


_POUR = _noise(1024, 12, 0.75)


def water(name: str, t: float, broken: float = -1.0, worn: float = 0.0, gap: float = 0.4) -> np.ndarray:
    """The gate and the tunnel behind it, t seconds into the run. name: half, open, or shut (still water; the gate hangs `gap` cells above the floor). worn: how loose the
    roof is, 0 to 1. broken: seconds since a stone let go."""
    wall, solid = _walls()
    g = np.zeros((GH, GW), np.float32)
    if name == "shut":
        q, ph = _dust()
        low = BED + gap
        for a, b, k in zip(_px(q[:, 0] + 0.5 * np.sin(0.5 * t + ph[:, 0])), _py(q[:, 1] + 0.5 * np.sin(0.4 * t + ph[:, 1])), ph[:, 0]):
            cv2.circle(g, (round(a * 8), round(b * 8)), 9, 0.20 + 0.10 * math.sin(k * 3), -1, cv2.LINE_AA, 3)
    else:
        n = min(int(t * 30 * FAST[name]), len(_gate(name)[0]) - 1)
        im = _flight(name).at(n)[:, :CUT, 1].astype(np.float32) / 255
        g[UP : UP + 624] = im
        g[:UP] = im[0:1] * np.linspace(0.5, 1, UP, dtype=np.float32)[:, None]
        gate = _gate(name)[0]
        k = min(len(gate) - 1, n)
        low = float(gate[k])
    dark = np.float32([0.225, 0.135, 0.052])
    f = dark * (0.62 + 0.55 * g)[..., None] + np.float32([0.96, 0.90, 0.80]) * (np.clip(g, 0, 1) ** 1.25)[..., None] * 0.92
    y, x, light = _grid()
    if name == "shut":                                          # nothing runs in the tunnel: a dark, wet pipe
        dry = np.clip((x - _px(GATE + 4)) / 3, 0, 1)[..., None]
        pipe = np.float32([0.030, 0.028, 0.026]) * (1.0 + 1.6 * np.clip((y - _py(BED + 30)) / 70, 0, 1))[..., None]
        f = f * (1 - dry) + pipe * dry
    if broken >= 0:                                             # earth pours through the hole that the stone has left
        a, b = STONES[LOOSE]
        x0, x1, y0 = _px(a), _px(b), _py(ROOF)
        s = _py(BED) - y0
        top = round(_py(ROOF + THICK_STONE)) - 26
        f[top : round(y0) + 1, round(x0) : round(x1)] = np.float32([0.030, 0.058, 0.105]) * (0.6 + 0.8 * _POUR[: round(y0) + 1 - top, : round(x1) - round(x0)])[..., None]
        z = np.clip((y - y0) / s, 0, 1)
        push = 0.0 if name == "shut" else 190 * z**1.7
        m = cv2.remap(_POUR, ((x - push) * 5.0 % 1024).astype(np.float32), ((np.sqrt(np.maximum(0, y - y0) + 12) * 52 - broken * 900) % 1024).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        edge = np.clip(np.minimum(x - push - x0 - 6, x1 + 60 * z - (x - push) - 6) / 14, 0, 1) * (y > y0 - 60)
        reach = np.clip((min(1.0, broken * 1.5) * s - (y - y0)) / 30 + 1, 0, 1)
        al = (edge * reach * np.clip(0.35 + 1.1 * m, 0, 0.96) * (1 - 0.55 * z))[..., None]
        f = f * (1 - al) + np.float32([0.13, 0.25, 0.43]) * (0.45 + 0.9 * m)[..., None] * al
    keep = solid[..., None].copy()
    if broken >= 0:
        a, b = STONES[LOOSE]
        keep[round(_py(ROOF + THICK_STONE)) - 26 : round(_py(ROOF)) + 2, round(_px(a)) : round(_px(b))] = 0
    f = f * (1 - keep) + wall * keep
    r = np.random.default_rng(int(t * 30))
    for j, (a, b) in enumerate(STONES):
        u, v = _px((a + b) / 2), _py(ROOF + THICK_STONE / 2)
        if u > GW + 60:
            continue
        near = math.exp(-(((j - LOOSE) / 2.2) ** 2))
        sh = (0.0 if name != "half" else 1.1 * worn * near)
        dx, dy, turn = r.normal(0, sh) if sh else 0.0, r.normal(0, sh) + 3.0 * worn * near, 0.012 * worn * near * (1 if j % 2 else -1)
        if j == LOOSE and broken >= 0:
            z = min(1.0, broken / 0.62)
            v += (_py(BED + THICK_STONE / 2 + 1) - v) * z * z
            u += 60 * z + 330 * max(0.0, broken - 0.5) if name != "shut" else 0
            turn = -1.9 * z - 2.6 * max(0.0, broken - 0.62)
        _lay(f, _block(j), u + dx, v + dy, turn)
    _chain(f, _px(GATE), _py(low) - 464)
    _lay(f, _plate(), _px(GATE), _py(low) - 235)
    return (255 * np.clip(f * light, 0, 1)).astype(np.uint8)


def waiting(gap: float, t: float) -> np.ndarray:
    """The gate at one of its three heights before the water is let in: this is what the viewer chooses from, so nothing moves yet that would tell him."""
    return cv2.convertScaleAbs(water("shut", t, gap=gap), alpha=1.5, beta=6)


def beats(name: str, t: float, span: float = 3.0) -> np.ndarray:
    """The pressure on the roof during the last `span` seconds, as the simulation found it. The unit is the pressure that drives the water."""
    if name == "shut":
        return np.zeros(200, np.float32)
    _, q, per = _gate(name)
    i = np.clip(np.linspace((t - span) * per, t * per, 300).astype(int), 0, len(q) - 1)
    return (q[i] - q.mean()) / 0.024


def known(name: str, t: float, n: int, span: float = 3.0) -> int:
    """How many of the n values of `beats` lie after the beginning of the run."""
    return n if name == "shut" else max(2, min(n, int(n * t / span)))


# ---------------------------------------------------------------- night on the dam
_RAIN = np.random.default_rng(2).random((900, 4))


def rain(f: np.ndarray, t: float, k: float = 1.0) -> np.ndarray:
    """Three depths of rain: far drops are short and slow."""
    h, w = f.shape[:2]
    o = np.zeros((h // 2, w // 2), np.uint8)
    for n, (long, fast, c, count) in enumerate(((8, 900, 40, 420), (17, 1500, 54, 260), (34, 2500, 62, 90))):
        q = _RAIN[n * 300 % 600 : n * 300 % 600 + count]
        y = (q[:, 1] * (h / 2 + 80) + t * fast * (0.85 + 0.3 * q[:, 2])) % (h / 2 + 80) - 40
        x = (q[:, 0] * (w / 2 + 120) - 0.10 * y + 60 * np.floor(t * fast / (h / 2 + 80) + q[:, 3] * 9) * 7.3) % (w / 2 + 120) - 60
        for a, b in zip(x, y):
            cv2.line(o, (round(a * 8), round(b * 8)), (round((a - 0.10 * long) * 8), round((b + long) * 8)), int(c * k), 1, cv2.LINE_AA, 3)
    o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 0.7), (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None]
    return np.clip(f.astype(np.float32) * (1 - o / 700) + o * np.float32([0.95, 0.90, 0.84]), 0, 255).astype(np.uint8)


_WAVE = _noise(512, 31)


@lru_cache(maxsize=8)
def _lake(view: str, w: int, h: int) -> tuple[np.ndarray, ...]:
    """What the moving water needs of one picture size: where it is, how near, and the places of its waves."""
    m = cv2.resize(still(f"{view}_lake")[..., 1], (w, h), interpolation=cv2.INTER_AREA)
    y, x = np.mgrid[0 : h // 2, 0 : w // 2].astype(np.float32) * 2160 / h
    first = float(np.argmax(m.max(1) > 60)) * 2160 / h
    z = np.clip((2 * y - first) / (2160 - first), 0.02, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 1.5)[..., None].astype(np.float32) / 255, z**0.6 * h / 1080, x * 0.15 / z**0.6, 520 * np.log(z + 0.06), xx, yy


def ripple(f: np.ndarray, view: str, t: float, amp: float = 5.0) -> np.ndarray:
    """The lake moves a little: its reflections are pushed about by travelling waves, small in the distance."""
    h, w = f.shape[:2]
    m, z, u, v, xx, yy = _lake(view, w, h)
    d = cv2.remap(_WAVE, np.float32((u + 11 * t) % 512), np.float32((v + 26 * t) % 512), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) - 0.5
    d = np.float32(cv2.resize(np.float32(d * z), (w, h), interpolation=cv2.INTER_LINEAR) * amp * 2)
    g = cv2.remap(f, xx + 0.5 * d, yy + d, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return (f * (1 - m) + g * m).astype(np.uint8)


def night(n: int, t: float, view: str = "wide") -> np.ndarray:
    """The top of the dam, sunk by n decimetres, with the lake moving. The rain comes later, over the camera's picture."""
    return ripple(still(f"{view}{n:02d}"), view, t)


# ---------------------------------------------------------------- the flood
WORLD = (np.float32([1600, 1600, 400]), np.float32([0.5, 0.4, 0.5]))     # how scenes/src/wet.py writes places into colours
# the water's way from the lake through the gap: metres downstream of the crest, and the height of its surface there
_FALL = ((-1000, -400, -120, -60, -20, 0, 14, 34, 60, 86, 110, 160, 700), (-5, -5, -5.2, -6.5, -10.5, -14.5, -19.5, -29.5, -39.0, -44.6, -45.6, -46.6, -55))


def _streaks(n: int, seed: int, long: float, fine: float) -> np.ndarray:
    """A tile of foam: noise drawn out along the flow, with every size in it."""
    r = np.random.default_rng(seed)
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.rfftfreq(n), indexing="ij")
    k = np.hypot(fx, fy * long) * n
    a = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, n))) * np.where(k > 2.0, 1 / np.maximum(k, 1e-3) ** fine, 0), s=(n, n))
    return np.float32(a / a.std())


def _breach(x: np.ndarray, d: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How fast (0 to 1) and how white the water is behind the broken dam: it drifts, is caught, falls, and strikes the valley."""
    side = np.abs(x - 14)
    fast = np.clip((d + 30) / 45, 0, 1)
    white = 1.05 * np.exp(-(((d - 34) / 30) ** 2)) + 1.15 * np.exp(-(((d - 92) / 26) ** 2)) + 0.40 * np.exp(-np.clip(d - 100, 0, None) / 130) * (d > 92)
    return fast, (white + 0.55 * np.exp(-(((side - 25) / 7) ** 2)) * np.exp(-(((d - 20) / 42) ** 2))) * fast


def _street(x: np.ndarray, d: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Between the houses it runs everywhere, and foams where it meets a wall."""
    near = cv2.GaussianBlur(1 - m, (0, 0), 0.007 * max(m.shape)) * m
    return np.ones_like(x), 0.16 + 1.5 * near


# for each scene: how the water runs, its speed in metres a second, how fine its foam is drawn, how much of the grey air lies over what is far
KINDS = {"breach": (_breach, 17.0, 1.0, 0.0), "street": (_street, 4.2, 5.5, 0.0045)}


@lru_cache(maxsize=2)
def _flood(name: str) -> dict:
    """What the moving water needs of the still picture: where each of its pixels lies in the valley, how fast it runs there, how white it is."""
    f = still(name)
    h, w = f.shape[:2]
    run, speed, fine, air = KINDS[name.split("_")[0]]
    at = cv2.imread(str(SCENES / f"{name}_where.png"), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32) / 65535
    x, y, _ = cv2.split(cv2.resize((at - WORLD[1]) * WORLD[0], (w, h), interpolation=cv2.INTER_LINEAR))
    wet = np.float32(cv2.resize(cv2.imread(str(SCENES / f"{name}_wet.jpg"), 0), (w, h), interpolation=cv2.INTER_LINEAR)) / 255
    d = np.clip(-y, -990, 690)                                           # metres downstream
    way = d
    if name.startswith("breach"):                                        # along the slope of the falling water, not along the map
        g = np.linspace(-1000, 700, 3401)
        way = np.interp(d, g, np.cumsum(np.hypot(1, np.gradient(np.interp(g, *_FALL), g))) * (g[1] - g[0])).astype(np.float32)
    if air:
        c = json.loads((SCENES / f"{name.split('_')[0]}.json").read_text())[name.split("_")[1]]
        k = np.where(cv2.resize((at.max(2) > 0).astype(np.uint8), (w, h)) > 0, 1 - np.exp(-air * np.hypot(x - c["eye"][0], y - c["eye"][1])), 0)[..., None]
        f = np.uint8(np.clip(f * (1 - k) + np.float32([190, 186, 180]) * k, 0, 255))
    fast, white = run(x, d, wet)
    x0, y0, bw, bh = cv2.boundingRect((wet > 0.03).astype(np.uint8))
    cut = np.s_[y0 : y0 + bh, x0 : x0 + bw]
    layers = []
    for u, v in ((3.4, 2.4), (9.0, 6.0), (18.0, 11.0), (5.0, 16.0)):     # pixels of the tiles for a metre across and along
        u, v = u * fine, v * fine
        step = np.maximum(np.hypot(*np.gradient(x * u)), np.hypot(*np.gradient(way * v)))
        layers.append((u, v, np.float32(np.clip(2.6 - step, 0, 1))[cut]))  # what is finer than the picture's own pixels would only flicker
    soft = cv2.GaussianBlur(f, (0, 0), 9).astype(np.float32)
    return dict(f=f, wet=wet[cut][..., None], x=np.float32(x)[cut], way=np.float32(way)[cut], fast=np.float32(fast)[cut], white=np.float32(white)[cut], soft=soft[cut], cut=cut, speed=speed, layers=layers,
                tiles=(_streaks(1024, 5, 0.42, 1.35), _streaks(1024, 6, 0.60, 1.10)))


def _tile(im: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return cv2.remap(im, np.float32(u % 1024), np.float32(v % 1024), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def torrent(t: float, name: str = "breach_wide") -> np.ndarray:
    """A picture in which only the water moves, t seconds in. The scene stands still, and the foam is drawn along over the water's real shape: two layers of it at different
    speeds, lit from the side, and what the flood carries or throws up."""
    q = _flood(name)
    cut, X, way, fast, white = q["cut"], q["x"], q["way"], q["fast"], q["white"]
    a, b = q["tiles"]
    (u0, v0, k0), (u1, v1, k1), (u2, v2, k2), (u3, v3, k3) = q["layers"]
    run = q["speed"] * t
    wob = 1.6 * np.sin(way * 0.09 - 2.1 * t) * fast * (17 / 11 / (u1 / 9 + 6 / 11))
    U, V = (X + wob) * u1, (way - run) * v1
    n1, n2 = _tile(a, U, V) * k1, _tile(b, (X - 0.6 * wob) * u2 + 300, (way - 1.25 * run) * v2) * k2
    n0 = _tile(a, X * u0 + 90, (way - 0.8 * run) * v0) * k0
    light = n1 - _tile(a, U + 5, V + 7) * k1                             # the slope of the foam towards the light
    n = 0.62 * n0 + 0.60 * n1 + 0.42 * n2
    foam = (1 / (1 + np.exp(-(2.6 * n + 4.6 * white - 4.4)))) * np.clip(1.25 * fast - 0.1, 0, 1)
    base = q["soft"]
    grey = np.clip(base.mean(2, keepdims=True) / 128, 0.20, 1.25)
    mud = np.float32([46, 72, 98]) * (0.50 + 0.62 * grey) * (1 + np.clip(0.15 * n0 + 0.24 * light, -0.55, 0.8) * fast)[..., None]
    snow = np.float32([150, 172, 190]) * (0.52 + 0.45 * grey) * (1 + np.clip(0.17 * light + 0.07 * n2, -0.4, 0.4)[..., None])
    lap = _tile(b, X * u3, (way - 0.10 * run) * v3) * k3 * (1 - fast)    # small waves on the lake
    still_ = q["f"][cut].astype(np.float32) * (1 + 0.035 * lap)[..., None]
    if name.startswith("street"):                                        # slower water keeps the light and the shadows of the houses
        mud = still_ * (1 + np.clip(0.10 * n0 + 0.17 * light, -0.4, 0.5))[..., None]
        snow = 0.45 * snow + 0.75 * still_
    calm = still_ * (1 - fast[..., None]) + mud * fast[..., None]
    im = calm * (1 - foam[..., None]) + snow * foam[..., None]
    out = q["f"].copy()
    raw = q["f"][cut].astype(np.float32)
    out[cut] = np.clip(raw * (1 - q["wet"]) + im * q["wet"], 0, 255).astype(np.uint8)
    return spray(out, t, name) if name.startswith("breach") else drifting(out, t, name)


@lru_cache(maxsize=4)
def _camera(name: str) -> dict:
    kind, view = name.split("_")
    return {k: np.float64(v) for k, v in json.loads((SCENES / f"{kind}.json").read_text())[view].items()}


def _shot(name: str, x: float, y: float, z: float) -> tuple[float, float, float]:
    """Where a place in the scene is on the still picture, and how many of its pixels a metre is there."""
    c = _camera(name)
    v = np.float64([x, y, z]) - c["eye"]
    h, w = still(name).shape[:2]
    k = max(w, h) / 36.0 * c["lens"] / max(1.0, float(v @ c["ahead"]))
    return w / 2 + k * float(v @ c["right"]), h / 2 - k * float(v @ c["up"]), k


@lru_cache(maxsize=4)
def _puff(n: int) -> np.ndarray:
    y, x = np.mgrid[0:96, 0:96].astype(np.float32) / 47.5 - 1
    a = np.clip(1 - np.hypot(x, y), 0, 1) ** 1.3
    return np.float32(a * np.clip(0.55 + 0.42 * cv2.resize(_streaks(64, 40 + n, 1.0, 1.5), (96, 96), interpolation=cv2.INTER_CUBIC), 0, 1.4))


_JUMP = np.random.default_rng(23).uniform(0, 1, (170, 6))
_CLOD = np.random.default_rng(29).uniform(0, 1, (26, 7))


def spray(f: np.ndarray, t: float, name: str) -> np.ndarray:
    """What flies: spray where the water strikes the valley's floor and along the torn walls, and lumps of earth that the walls still lose."""
    h, w = f.shape[:2]
    o = np.zeros((h // 2, w // 2), np.float32)
    for n, (a, b, c, d, e, g_) in enumerate(_JUMP):
        life = 0.7 + 1.0 * c
        s = (t / life + d) % 1.0
        turn = math.floor(t / life + d)
        a2, b2 = (a + 0.37 * turn) % 1, (b + 0.61 * turn) % 1
        if n < 110:                                                      # at the foot
            x, y, z = 14 + 74 * (a2 - 0.5), -78 - 34 * b2 - 9 * s, -45 + (5 + 11 * e) * (1.9 * s - 1.5 * s * s)
            size, al = 5.0 + 13.0 * s, 0.30 * math.sin(math.pi * s) ** 0.8
        else:                                                            # along the walls
            y = -4 - 52 * b2
            x, z = 14 + (26 if a2 > 0.5 else -26) + 5 * (e - 0.5), float(np.interp(-y, *_FALL)) + 3 + (3 + 5 * e) * (1.8 * s - 1.4 * s * s)
            y -= 13 * s
            size, al = 1.6 + 3.6 * s, 0.34 * math.sin(math.pi * s)
        px, py, k = _shot(name, x, y, z)
        r = int(size * k / 2)
        if r < 2 or not (-r < px / 2 < w // 2 + r and -r < py / 2 < h // 2 + r):
            continue
        im = cv2.resize(_puff(n % 4), (2 * r, 2 * r), interpolation=cv2.INTER_AREA if r < 48 else cv2.INTER_LINEAR)
        x0, y0 = int(px / 2) - r, int(py / 2) - r
        i0, i1, j0, j1 = max(0, y0), min(h // 2, y0 + 2 * r), max(0, x0), min(w // 2, x0 + 2 * r)
        if i1 > i0 and j1 > j0:
            o[i0:i1, j0:j1] = 1 - (1 - o[i0:i1, j0:j1]) * (1 - al * im[i0 - y0 : i1 - y0, j0 - x0 : j1 - x0])
    o = cv2.resize(o, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]
    f = np.clip(f * (1 - o) + np.float32([196, 206, 213]) * o, 0, 255).astype(np.uint8)
    for a, b, c, d, e, g_, r_ in _CLOD:
        life = 1.5 + 0.9 * c
        s = ((t / life + d) % 1.0) * life
        turn = math.floor(t / life + d)
        side = 1 if (a + 0.41 * turn) % 1 > 0.5 else -1
        y, z = 3 - 34 * ((b + 0.3 * turn) % 1), -1.0 - 6 * e
        z -= max(0.0, -y - 4) / 1.75
        x = 14 + side * (33 - 5.5 * s + 4 * g_)
        z2 = z - 4.9 * s * s
        if z2 < float(np.interp(-y, *_FALL)) + 0.5:
            continue
        px, py, k = _shot(name, x, y - 1.5 * s, z2)
        r = (0.35 + 1.0 * r_**2) * k
        turn_ = 6 * c + 5 * s * (g_ - 0.5)
        pts = [(px + r * z_ * math.cos(j * 0.628 + turn_), py + r * z_ * math.sin(j * 0.628 + turn_)) for j, z_ in enumerate(0.62 + 0.5 * np.abs(np.sin(np.arange(10) * (2.3 + 4 * e) + 9 * c)))]
        cv2.fillPoly(f, [np.int32(np.round(np.float32(pts) * 8))], (22, 30, 48), cv2.LINE_AA, 3)
    return f


_DRIFT = np.random.default_rng(37).uniform(0, 1, (15, 6))


def drifting(f: np.ndarray, t: float, name: str) -> np.ndarray:
    """Beams, boards and a pot or two that come down the street with the water."""
    things = []
    for a, b, c, d, e, g_ in _DRIFT:
        speed = 3.4 + 1.2 * c
        run = (64 * d + speed * t) % 64
        things.append((44 - run, a, b, c, e, g_, int((64 * d + speed * t) // 64)))
    for y, a, b, c, e, g_, turn in sorted(things, reverse=True):
        x = 0.4 + 6.6 * ((a + 0.37 * turn) % 1 - 0.5) + 0.25 * math.sin(0.8 * t + 6 * b)
        px, py, k = _shot(name, x, y, 0.06 + 0.03 * math.sin(2.2 * t + 9 * a))
        if k < 9:
            continue
        long, thick = (1.0 + 2.2 * e), 0.13 + 0.10 * g_
        q = 3.1 * b + 0.35 * math.sin(0.5 * t + 7 * c)
        pts = [_shot(name, x + u * long / 2 * math.cos(q) - v * thick * math.sin(q), y + u * long / 2 * math.sin(q) + v * thick * math.cos(q), 0.08)[:2] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        low = np.float32(pts) + (0, 0.06 * k)
        col = np.float32([30, 42, 58]) * (0.7 + 0.8 * g_)
        cv2.fillPoly(f, [np.int32(np.round(low * 8))], tuple(float(z) for z in 0.45 * col), cv2.LINE_AA, 3)
        cv2.fillPoly(f, [np.int32(np.round(np.float32(pts) * 8))], tuple(float(z) for z in col), cv2.LINE_AA, 3)
    return f


# ---------------------------------------------------------------- the clock
def hands(f: np.ndarray, x: float, y: float, rx: float, ry: float, h: float) -> None:
    """The time h (hours, 0 to 24) on the clock at (x, y)."""
    for sh in (1, 0):
        for turn, long, wide in ((h % 12 / 12, 0.50, 0.050), (h % 1, 0.76, 0.034)):
            a = 2 * math.pi * turn
            q = [(-0.13, -0.8), (0.55, -1.0), (1.0, -0.45), (1.0, 0.45), (0.55, 1.0), (-0.13, 0.8)]
            pts = [(x + rx * (long * u * math.sin(a) + wide * v * math.cos(a)) + sh * 0.030 * rx, y - ry * (long * u * math.cos(a) - wide * v * math.sin(a)) + sh * 0.040 * ry) for u, v in q]
            o = f.copy()
            cv2.fillPoly(o, [np.round(np.float32(pts) * 16).astype(np.int32)], (60, 66, 66) if sh else (14, 14, 14), cv2.LINE_AA, 4)
            f[:] = cv2.addWeighted(o, 0.45, f, 0.55, 0) if sh else o
    cv2.circle(f, (round(x), round(y)), max(3, round(0.055 * rx)), (14, 14, 14), -1, cv2.LINE_AA)


def radio(h: float, view: str = "wide", on_air: float = 1.0) -> np.ndarray:
    """The radio on its shelf and the clock above it."""
    f = still(f"radio_{view}").copy()
    c = PLACES[f"clock_{view}"]
    hh, ww = f.shape[:2]
    hands(f, c[0] * ww, c[1] * hh, c[2] * ww, c[3] * hh, h)
    return f


# ---------------------------------------------------------------- the tap
_FOAM = _noise(1024, 51, 0.72)


def tap(how: str, t: float, view: str = "") -> np.ndarray:
    """The brass tap with its water: smooth when it is open, torn and beating when it is half open."""
    f = still(f"tap_{how}{view}").astype(np.float32)
    h, w = f.shape[:2]
    if how != "closed":
        q = PLACES[f"tap_{how}{view}"]
        x, y, half = q["mouth"][0] * w, q["mouth"][1] * h, 0.5 * abs(q["right"][0] - q["left"][0]) * w
        yy, xx = np.mgrid[int(y) - 6 : h, 0:w].astype(np.float32)
        z = np.clip((yy - y) / (h - y), 0, 1)
        if how == "open":
            wide = half * (0.98 - 0.22 * z) * (1 + 0.012 * np.sin(yy * 0.05 - 9 * t))
            c = x + 1.5 * np.sin(yy * 0.02 - 3 * t)
            n = cv2.remap(_FOAM, ((xx - x) * 3.2) % 1024, (yy * 0.55 - 760 * t) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            solid, tear = 0.62, 0.10
        else:
            beat = 0.5 + 0.5 * math.sin(2 * math.pi * 11 * t)
            wide = half * (0.80 + 0.55 * z + 0.28 * np.sin(yy * 0.045 - 60 * t) * (0.3 + z) + 0.14 * beat)
            c = x + half * (0.10 * np.sin(yy * 0.03 - 41 * t) * (1 + 3 * z))
            n = cv2.remap(_FOAM, ((xx - x) * 5.5 + 37 * np.sin(yy * 0.03)) % 1024, (yy * 1.7 - 1700 * t) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            solid, tear = 0.30, 0.95
        u = (xx - c) / np.maximum(4, wide)
        body = np.clip((1 - np.abs(u)) * wide / 5, 0, 1)
        al = np.clip(body * (solid + tear * np.clip((n - 0.36) * 2.2, 0, 1) + (1 - tear) * 0.10), 0, 0.96)
        rim = np.exp(-(((np.abs(u) - 0.80) / 0.13) ** 2)) * 0.35 + np.exp(-(((u + 0.38) / 0.12) ** 2)) * 0.45
        lightness = 0.40 + 0.55 * n * (0.5 + tear) + rim * (1 - 0.6 * tear)
        part = f[int(y) - 6 : h]
        part[:] = part * (1 - al[..., None]) + 255 * np.clip(np.float32([0.92, 0.88, 0.82]) * lightness[..., None], 0, 1) * al[..., None]
        lip = f.copy()[int(y) - 40 : int(y) + 8]
        del lip
    f = np.clip(f, 0, 255).astype(np.uint8)
    if how == "half":                                           # the whole pipe shakes
        k = w / 1920
        f = cv2.warpAffine(f, np.float32([[1, 0, k * 2.6 * math.sin(2 * math.pi * 11 * t)], [0, 1, k * 2.0 * math.sin(2 * math.pi * 13.3 * t + 1)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return f


# ---------------------------------------------------------------- words out of the records
WORDS = json.loads((SCENES / "words.json").read_text())


class Excerpt:
    """Words of a printed page, laid out in short lines. `lines`: each a list of (row, first word, last word) in scenes/words.json. The words are the page's own and in its
    order; only the line breaks are ours. `most`: how wide the slip may become; then its words get smaller."""

    def __init__(self, page: str, lines, size: float = 62, warm: bool = True, most: float = 1700):
        im = cv2.imread(str(HERE / "photos" / f"{page}.jpg"))
        rows = WORDS[page]
        high = float(np.median([b[3] - b[1] for r, a, z in sum(lines, []) for b in rows[r][a : z + 1]]))
        k, tall = size / high, round(1.52 * high)
        cut = []
        for ln in lines:
            bits = []
            for r, a, z in ln:
                b = rows[r][a : z + 1]
                x0, x1 = int(b[0][0]) - 2, int(math.ceil(b[-1][2])) + 3
                mid = float(np.median([(q[1] + q[3]) / 2 for q in b]))
                y0 = int(round(mid - tall / 2))
                f = np.full((tall, x1 - x0, 3), 255, np.uint8)
                c0, c1 = max(0, y0), min(im.shape[0], y0 + tall)
                f[c0 - y0 : c1 - y0] = im[c0:c1, max(0, x0) : max(0, x0) + x1 - x0]
                q = np.clip((np.minimum(np.arange(tall), np.arange(tall)[::-1]) - 0.10 * high) / (0.06 * high), 0, 1)[:, None, None]
                f = (255 - (255 - f.astype(np.float32)) * q).astype(np.uint8)      # nothing of the rows above and below
                bits += [f, np.full((tall, round(0.42 * high), 3), 255, np.uint8)]
            cut.append(np.hstack(bits[:-1]))
        k = min(k, (most - 68) / max(c.shape[1] for c in cut))
        for n, c in enumerate(cut):
            cut[n] = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
        self.rows, top, d = [], 0, 34
        for c in cut:
            self.rows.append((0, top, c.shape[1], top + c.shape[0]))
            top += c.shape[0]
        w = max(c.shape[1] for c in cut)
        g = np.full((top + 2 * d, w + 2 * d, 3), 255, np.uint8)
        for c, (_, a, x1, b) in zip(cut, self.rows):
            g[d + a : d + b, d : d + x1] = c
        g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX).astype(np.float32) / 255
        g = np.clip((g - 0.12) / 0.80, 0, 1)
        self.f = np.float32(np.clip(g * np.float32([0.80, 0.90, 0.95]) + 0.02, 0, 1) if warm else g)
        self.d = d

    def on(self, f: np.ndarray, x: float, y: float, marks=(), al: float = 1.0, turn: float = 0.0) -> None:
        """The slip with its middle at (x, y). marks: (line, how far the pen is, from which share of the line, to which)."""
        q = []
        for m in marks:
            n, k, a, b = (*m, 0.0, 1.0)[:4] if len(m) == 2 else m
            _, y0, x1, y1 = self.rows[n]
            q.append((self.d + a * x1 - 6, self.d + y0 + 0.16 * (y1 - y0), self.d + b * x1 + 6, self.d + y1 - 0.12 * (y1 - y0), k))
        p.paper(f, self.f, x, y, q, turn, al)
