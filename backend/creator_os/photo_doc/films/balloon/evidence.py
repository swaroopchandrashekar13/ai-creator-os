"""The table on which the evidence lies: prints, slips of paper and one chart, and a camera that moves over them.

Every card has two faces. The first belongs to the made-up story and the second to the real one, and the numbers on both are the same. The chart
is one picture all the time: figure 6 of the Commission's report, with its words painted out and others written in, until the film gives them back.
Lengths are in the pixels of `scenes/table.jpg`. The film and its Shorts share this file."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

from ... import kit
from ..tricks import panel as p

HERE = Path(__file__).parent
INK, BLUE, RUST, PAPER = (0.13, 0.10, 0.09), (0.62, 0.30, 0.10), (0.10, 0.16, 0.72), (0.86, 0.93, 0.95)  # blue, green, red
COLD, WARM = (0.98, 0.74, 0.36), (0.26, 0.56, 0.98)
MARKER, TYPED, HAND = "permanent-marker.ttf", "special-elite.ttf", "caveat-brush.ttf"
FINE = 2.4  # the cards are drawn this much larger than they lie on the table, because the camera comes close
ease = p.ease


class Scene(p.Panel):
    """A picture out of Blender with its lights apart, as in the dark room of the other film, but from this film's folder."""

    def __init__(self, name: str, ev: float):
        self.name, self.ev, self.kept, self.lamps, self.marks = name, ev, {}, {}, {}
        self.base = self._load(name)
        self.h, self.w = self.base.shape[:2]

    @staticmethod
    def _load(name: str) -> np.ndarray:
        x = cv2.imread(str(HERE / "scenes" / f"{name}.webp"))
        if x is None:
            raise FileNotFoundError(name)
        x = p._UNPACK[x]
        return x + p.bloom(x)

    def lamp(self, n: str) -> np.ndarray:
        if n not in self.lamps:
            x = self._load(f"{self.name}-{n}")
            self.lamps[n] = x if x.shape == self.base.shape else cv2.resize(x, (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        return self.lamps[n]


@lru_cache(8)
def scene(name: str, ev: float) -> Scene:
    return Scene(name, ev)


@lru_cache(1)
def places() -> dict[str, tuple[float, float]]:
    """Where the two seals are in the picture of the joint, as shares of its width and height (scenes/src/pack.py writes this down)."""
    return json.loads((HERE / "scenes" / "places.json").read_text(encoding="utf-8"))


@lru_cache(12)
def _picture(name: str) -> np.ndarray:
    return cv2.imread(str(next(HERE.glob(f"*/{name}.jpg"))))


def photo(name: str, cx: float, cy: float, wide: float) -> np.ndarray:
    """A photograph under the camera: `wide` pixels of it fill the frame, around (cx, cy)."""
    im = _picture(name)
    k = kit.W / wide
    m = np.float32([[k, 0, kit.W / 2 - k * cx], [0, k, kit.H / 2 - k * cy]])
    return cv2.warpAffine(im, m, (kit.W, kit.H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)


def fire(T: float, blasts) -> float:
    """How bright the burner's flame is: a small one always, and a big one that comes at once and dies away. A blast: line, how long after it, for how long."""
    k = 0.10
    for i, at, long in blasts:
        t = T - kit.starts(i) - at
        if 0 <= t < long + 1.2:
            up = min(1.0, t / 0.07) * (1.0 if t < long else math.exp(-(t - long) / 0.24))
            k = max(k, 0.10 + up * (0.74 + 0.06 * math.sin(T * 47) + 0.05 * math.sin(T * 31 + 1)))
    return k


# ---------------------------------------------------------------- the gas in the pipe
@lru_cache(1)
def _streams() -> np.ndarray:
    """A strip of turbulence whose ends fit together, so that it can run for ever."""
    h, w = 256, 2048
    rng, out = np.random.default_rng(11), np.zeros((h, w), np.float32)
    fy, fx = np.meshgrid(np.fft.fftfreq(h) * h, np.fft.fftfreq(w) * w, indexing="ij")
    for a, sx, sy in ((1.0, 5, 3.0), (0.75, 13, 7.0), (0.45, 34, 17.0)):
        n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * np.exp(-((fx / sx) ** 2) - (fy / sy) ** 2)).real
        out += a * (n / n.std()).astype(np.float32)
    return np.clip(0.5 + 0.20 * out, 0, 1)


def gas(f: np.ndarray, T: float) -> None:
    """Burning gas that runs through the pipe from left to right."""
    n = _streams()
    w = n.shape[1]
    a, b = (np.roll(q, int(v * T) % w, 1) for q, v in ((n, 1500), (n[::-1], 980)))
    y = np.linspace(-1, 1, n.shape[0], dtype=np.float32)[:, None]
    k = np.clip((0.62 * a + 0.62 * b - 0.30) * 1.55, 0, 1) * np.clip(1.06 - np.abs(y) ** 2.6, 0, 1)
    rgba = cv2.merge([np.clip(k * 1.7 - 1.02, 0, 1) * 0.70, np.clip(k * 1.55 - 0.30, 0, 1) * 0.90, np.clip(k * 2.3, 0, 1), np.clip(k * 1.9, 0, 1)])
    H_, W_ = f.shape[:2]
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, 256], [0, 256]]), np.float32([(x * W_, y_ * H_) for x, y_ in (places()[q] for q in ("b0", "b1", "b2", "b3"))]))
    y0, y1 = (int(np.clip(q(places()[c][1] for c in ("b0", "b1", "b2", "b3")) * H_ + d, 0, H_)) for q, d in ((min, -4), (max, 4)))
    m = np.float32([[1, 0, 0], [0, 1, -y0], [0, 0, 1]]) @ m
    g = cv2.warpPerspective(rgba, m, (W_, y1 - y0), flags=cv2.INTER_LINEAR)
    al = g[..., 3:]
    f[y0:y1] = np.clip(f[y0:y1] * (1 - al) + 255 * g[..., :3] * al, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the camera over the table
class Cam(NamedTuple):
    x: float
    y: float
    z: float

    def at(self, x: float, y: float) -> tuple[float, float]:
        return (x - self.x) * self.z + kit.W / 2, (y - self.y) * self.z + kit.H / 2


def travel(T: float, keys: list[tuple[float, float, float, float, float]]) -> Cam:
    """From place to place. A key: when the camera sets off, how long it takes, and where it goes (x, y, zoom). Between two moves it drifts a little."""
    _, _, x, y, z = keys[0]
    for t, long, X, Y, Z in keys[1:]:
        k = ease(t, t + long, T)
        x, y, z = x + (X - x) * k, y + (Y - y) * k, z * (Z / z) ** k
    return Cam(x + 3.0 * math.sin(T * 0.43) / z, y + 2.4 * math.sin(T * 0.37 + 1) / z, z * (1 + 0.004 * math.sin(T * 0.31)))


@lru_cache(1)
def _upright() -> np.ndarray:
    """The table for a Short: the same boards, running away from the viewer."""
    return cv2.rotate(_picture("table"), cv2.ROTATE_90_COUNTERCLOCKWISE)


def wood(cam: Cam, bright: float = 1.0) -> np.ndarray:
    im = _picture("table") if kit.W > kit.H else _upright()
    m = np.float32([[cam.z, 0, kit.W / 2 - cam.z * cam.x], [0, cam.z, kit.H / 2 - cam.z * cam.y]])
    f = cv2.warpAffine(im, m, (kit.W, kit.H), flags=cv2.INTER_LINEAR if cam.z >= 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    return f if bright == 1.0 else cv2.convertScaleAbs(f, alpha=bright)


def lay(f: np.ndarray, cam: Cam, im: np.ndarray, x: float, y: float, turn: float = 0.0, down: float = 1.0, fine: float = FINE, al: float = 1.0) -> None:
    """A paper on the table. `down`: 0 is still in the hand, 1 has come to rest."""
    if down <= 0:
        return
    q = 1 - down
    sx, sy = cam.at(x, y - 26 * q)
    if abs(sx - kit.W / 2) < kit.W / 2 + im.shape[1] * cam.z / fine and abs(sy - kit.H / 2) < kit.H / 2 + im.shape[0] * cam.z / fine:
        p.paper(f, im, sx, sy, turn=turn + 5 * q, al=min(1.0, down * 2.2) * al, scale=cam.z / fine * (1 + 0.10 * q))


def turned(front: np.ndarray, back: np.ndarray, k: float) -> np.ndarray:
    """A card half way over: 0 shows its front, 1 its back."""
    if k <= 0.0 or k >= 1.0:
        return front if k <= 0 else back
    im, c = (front, 1 - 2 * k) if k < 0.5 else (back, 2 * k - 1)
    c = max(0.03, math.sin(c * math.pi / 2))
    return cv2.resize(im, (max(8, round(im.shape[1] * c)), im.shape[0]), interpolation=cv2.INTER_AREA) * (0.72 + 0.28 * c)


# ---------------------------------------------------------------- the cards
CW, CH = 372, 306
WORDS = {  # card: (number, words of the story), (number, words of the record)
    "flights": (("24", "flights. All came home."), ("24", "shuttle flights. All came home.")),
    "seals": (("7", "with a burnt seal"), ("7", "with a damaged ring")),
    "delays": (("4", "times put off"), ("4", "times put off")),
    "teacher": (("", ""), ("", "")),
    "cold": (("−2°", "tomorrow morning"), ("−2°", "28 January 1986")),
    "note": (("", ""), ("", "")),
}


def _crop(im: np.ndarray, x: float, y: float, wide: float, w: int, h: int) -> np.ndarray:
    k = w / wide
    return cv2.warpAffine(im, np.float32([[k, 0, w / 2 - k * x], [0, k, h / 2 - k * y]]), (w, h), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def _share(im: np.ndarray, x: float, y: float, wide: float, w: int, h: int) -> np.ndarray:
    """The same, with the place given as shares of the picture."""
    return _crop(im, x * im.shape[1], y * im.shape[0], wide * im.shape[1], w, h)


@lru_cache(64)
def card(name: str, real: bool = False, words: float = 1.0, crosses: int = 4, stage: int = 9) -> np.ndarray:
    """One card. `words`: how much of the words is left; the number always stays. `stage`: how many of its lines have been written so far."""
    s = FINE
    w, h = round(CW * s), round(CH * s)
    f = np.full((h, w, 3), np.uint8(255 * np.float32((0.93, 0.955, 0.965))), np.uint8)
    b, ph = round(13 * s), round(214 * s)
    W_, inner = w - 2 * b, None
    number, text = WORDS[name][int(real)]
    if name == "flights":
        inner = _crop(_picture("launch"), 640, 430, 900, W_, ph) if real else _share(_picture("fieldprint"), 0.60, 0.49, 0.70, W_, ph)
    elif name == "seals":
        if real:
            inner = np.full((ph, W_, 3), 246, np.uint8)
            q = _crop(_picture("joint"), 235, 300, 330, W_, ph)
            inner = cv2.convertScaleAbs(q, alpha=0.97)
        else:
            inner = _share(_picture("jointprint"), 0.475, 0.31, 0.34, W_, ph)
    elif name == "cold" and real:
        inner = _crop(_picture("ice"), 700, 1000, 1150, W_, ph)
    if inner is not None:
        f[b : b + ph, b : b + W_] = inner
    elif name == "delays":
        p.write(f, "JANUARY 1986" if real else "JANUARY", w / 2, 46 * s, 30 * s, RUST, 1.0 if real else words, shadow=0)
        for j in range(20):
            x, y = b + (j % 7 + 0.5) * W_ / 7, (92 + 48 * (j // 7)) * s
            p.write(f, str(j + 12), x, y, 26 * s, (0.30, 0.28, 0.27), 1.0, shadow=0, face=p.LABEL)
        for j, d in enumerate((22, 23, 26, 27)[:crosses]):  # the days that Challenger was put off: three times postponed, once scrubbed
            q = d - 12
            x, y = b + (q % 7 + 0.5) * W_ / 7, (83 + 48 * (q // 7)) * s
            for sg in (-1, 1):
                p.line(f, [(x - 17 * s, y - sg * 15 * s), (x + 3 * s, y + sg * 2 * s), (x + 18 * s, y + sg * 17 * s)], RUST, 4.6 * s)
    elif name == "cold":
        x, y0, y1 = 86 * s, 38 * s, 172 * s
        p.box(f, x - 13 * s, y0 - 12 * s, x + 13 * s, y1 + 14 * s, (0.80, 0.80, 0.80), 1, 13 * s, (0.35, 0.33, 0.32), 2.4 * s)
        Y = lambda c: y1 - (c + 10) / 35 * (y1 - y0)
        for c in range(-10, 26, 5):
            p.line(f, [(x + 17 * s, Y(c)), (x + (30 if c % 10 == 0 else 24) * s, Y(c))], (0.35, 0.33, 0.32), 1.8 * s)
            if c % 10 == 0:
                p.write(f, f"{c}°".replace("-", "−"), x + 36 * s, Y(c) + 6 * s, 17 * s, (0.35, 0.33, 0.32), 1, "l", face=p.LABEL, shadow=0)
        p.disc(f, x, y1 + 12 * s, 17 * s, RUST)
        p.line(f, [(x, y1 + 12 * s), (x, Y(-2))], RUST, 11 * s)
        if stage > 1:
            p.write(f, "coldest so far:", 238 * s, 74 * s, 27 * s, INK, words, face=HAND, shadow=0)
            p.write(f, "12°", 238 * s, 128 * s, 52 * s, BLUE, 1, face=MARKER, shadow=0)
    elif name == "teacher":
        p.box(f, b, b, w - b, 82 * s, RUST if not real else (0.30, 0.20, 0.12), 1.0, 6 * s)
        p.write(f, "LIVE ON TV", w / 2, 60 * s, 40 * s, p.WHITE, words if not real else 1.0, shadow=0)
        if stage > 1:
            for t, y, z, face in (("On board:", 128, 30, HAND), ("a school teacher", 176, 41, MARKER), ("Her whole class", 232, 34, HAND), ("will be watching.", 268, 34, HAND)) if not real else (("On board:", 128, 30, HAND), ("Christa McAuliffe", 176, 38, MARKER), ("school teacher", 226, 36, HAND)):
                p.write(f, t, w / 2, y * s, z * s, INK, words, face=face, shadow=0)
    elif name == "note":
        for t, y, z, face, col in (("I want to wait.", 104, 47, HAND, INK), ("It’s too cold.", 164, 47, HAND, INK), ("your technician", 248, 31, HAND, BLUE)) if not real else (("He wanted to wait.", 92, 40, HAND, INK), ("Roger Boisjoly", 178, 42, MARKER, INK), ("rocket engineer", 226, 34, HAND, INK)):
            p.write(f, t, w / 2, y * s, z * s, col, words, face=face, shadow=0)
    if number and not (name == "cold" and stage < 1):
        big = 60 if len(number) < 3 else 54
        p.write(f, number, (24 if name != "cold" else 20) * s, 288 * s, big * s, RUST if words < 1 or not text else INK, 1.0, "l", face=MARKER, shadow=0)
        room = 24 * s + p.width(number, big * s, MARKER) + 14 * s
        z = min(31.0, 31.0 * (w - b - room) / max(1.0, p.width(text, 31 * s, HAND)))
        p.write(f, text, room, 280 * s, z * s, INK, words, "l", face=HAND, shadow=0)
    return (f.astype(np.float32) / 255) * np.float32([0.93, 0.96, 0.975])


PLACES = {"flights": (1590, 262, -2.2), "seals": (1980, 252, 1.4), "delays": (2366, 264, -1.0), "teacher": (1586, 614, 1.8), "cold": (1976, 620, -1.6), "note": (2368, 616, 2.4)}
ALL = (2340.0, 594.0, 1.0)  # the camera when it sees everything
CHART = (2926, 604, -1.4)  # where the chart lies while the cards are there
ALONE = (1450, 600, 0.0)  # and where it lies later, with room to its left
CHART_W, CHART_H = 720, 760  # its width on the table, and how much of the page's figure is on it


@lru_cache(2)
def back() -> np.ndarray:
    """A card that nobody has turned over yet."""
    w, h = round(CW * FINE), round(CH * FINE)
    f = np.full((h, w, 3), np.uint8(255 * np.float32((0.80, 0.84, 0.86))), np.uint8)
    p.write(f, "?", w / 2, h * 0.68, 250, (0.62, 0.64, 0.65), 1.0, face=MARKER, shadow=0)
    n = cv2.GaussianBlur(np.random.default_rng(3).standard_normal((h, w)).astype(np.float32), (0, 0), 2.0) * 0.02
    return np.clip(f.astype(np.float32) / 255 + n[..., None], 0, 1)


# ---------------------------------------------------------------- the chart
AX, BX, TOP, ZERO = 122.0, 1366.0, 58.0, 592.0  # the lines of 45 and 80 °F, of three and of none, in figure 6
F = lambda f: AX + (f - 45) * (BX - AX) / 35
C = lambda c: F(c * 1.8 + 32)
BAD = [(F(f), y) for f, y in ((53, 58), (57, 411), (58, 411), (63, 411), (70, 402), (70, 420), (75, 237))]
_X7 = (838, 874, 874, 874, 912, 949, 982, 982, 1047, 1077, 1157, 1193, 1193, 1264, 1298, 1330, 1361)
_Y7 = (564, 549, 565, 581, 565, 564, 557, 574, 564, 565, 564, 560, 576, 566, 566, 565, 564)
GOOD = [(AX + (x - 110) * (BX - AX) / 1220, TOP + (y - 43) * (ZERO - TOP) / 521) for x, y in zip(_X7, _Y7)]  # read from figure 7, on the scale of figure 6
PRINTED = [(330, 8, 462, 45), (516, 360, 578, 396), (562, 424, 626, 462), (734, 360, 796, 396), (1022, 360, 1084, 394), (1022, 424, 1108, 462), (1196, 190, 1258, 228), (676, 128, 818, 168), (10, 236, 74, 386), (500, 648, 960, 692)]
CELSIUS = [(50, "10°"), (55, "13°"), (60, "16°"), (65, "18°"), (70, "21°"), (75, "24°"), (80, "27°")]


@lru_cache(24)
def chart(real: float = 0.0, words: float = 1.0, good: float = 0.0) -> np.ndarray:
    """The chart on its paper. `real`: how much of the Commission's own words is back; `words`: the words of the story; `good`: the flights without damage."""
    im = _picture("fig6")[:CHART_H].copy()
    im[736:, :640] = 252  # where the caption of the figure begins
    k = 1.25
    h, w = round(im.shape[0] * k), round(im.shape[1] * k)
    clean = im.copy()
    for x0, y0, x1, y1 in PRINTED:
        clean[y0:y1, x0:x1] = 252
    f = cv2.addWeighted(im, real, clean, 1 - real, 0) if 0 < real < 1 else im.copy() if real >= 1 else clean
    f = cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC)
    if words > 0:
        t = np.full((90, 420, 3), 252, np.uint8)
        p.write(t, "burnt seals", 210, 62, 60, BLUE, words, face=HAND, shadow=0)
        t = cv2.rotate(t, cv2.ROTATE_90_COUNTERCLOCKWISE)
        t = t[20:-20, 8:-6]
        y0 = round(325 * k - t.shape[0] / 2)
        f[y0 : y0 + t.shape[0], 4 : 4 + t.shape[1]] = np.minimum(f[y0 : y0 + t.shape[0], 4 : 4 + t.shape[1]], t)
        p.write(f, "how warm or cold the seal was", w / 2, 682 * k, 58, BLUE, words, face=HAND, shadow=0)
    for deg, s in CELSIUS:  # in °C, for everybody who doesn't think in °F; it stays when the words change
        p.write(f, s, F(deg) * k, 738 * k, 42, BLUE, face=MARKER, shadow=0)
    p.write(f, "C", (F(80) + 44) * k, 738 * k, 42, BLUE, face=MARKER, shadow=0)
    if good > 0:
        for x, y in GOOD:
            p.disc(f, x * k, y * k, 10.5 * k, (0.05, 0.05, 0.05), good)
    n = cv2.GaussianBlur(np.random.default_rng(5).standard_normal(f.shape[:2]).astype(np.float32), (0, 0), 1.2) * 0.012
    return np.clip((1 - (1 - f.astype(np.float32) / 255) * 0.95) * np.float32([0.85, 0.93, 0.955]) + n[..., None], 0, 1)


def on_chart(cam: Cam, place: tuple[float, float, float], x: float, y: float) -> tuple[float, float]:
    """Where a point of figure 6 is on the screen."""
    h, w = CHART_H, _picture("fig6").shape[1]
    k, a = CHART_W / w, math.radians(place[2])
    dx, dy = (x - w / 2) * k, (y - h / 2) * k
    return cam.at(place[0] + dx * math.cos(a) - dy * math.sin(a), place[1] + dx * math.sin(a) + dy * math.cos(a))


def lay_chart(f: np.ndarray, cam: Cam, place: tuple[float, float, float], im: np.ndarray, down: float = 1.0) -> None:
    lay(f, cam, im, *place[:2], place[2], down, fine=im.shape[1] / CHART_W)


def board(f: np.ndarray, cam: Cam, down: dict[str, float] | None = None, **how) -> None:
    """All cards that are on the table. `down`: how far each has come; `how`: what card() needs, for all of them."""
    for n, (x, y, turn) in PLACES.items():
        k = 1.0 if down is None else down.get(n, 0.0)
        if k > 0:
            lay(f, cam, card(n, **how), x, y, turn, k)
