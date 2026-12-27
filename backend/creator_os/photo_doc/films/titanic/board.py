"""What the film and its Shorts share: the photographs, the desk with its telegrams, the chart, and the night over the bow.

Lengths on the desk are in the pixels of `scenes/desk.jpg`, 1,920 to a metre. On the chart 500 pixels are one degree of latitude, and a degree
of longitude is narrower by the cosine of the place, as it is on the sea. Every mark is where the message said the ice was."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from ... import kit
from ...album import Album, drift
from ..balloon.evidence import HAND, MARKER, TYPED, Cam, travel
from ..tricks import panel as p

HERE = Path(__file__).parent
OLD = ("ship", "cobh", "caronia", "baltic", "amerika", "telegram", "californian", "mesaba", "operator", "iceberg", "lifeboat")
album = Album(HERE, OLD)
photo, on = album.photo, album.on
ease = p.ease
INK, RUST, NAVY, PENCIL = (0.13, 0.10, 0.09), (0.12, 0.17, 0.80), (0.42, 0.22, 0.10), (0.62, 0.24, 0.10)  # blue, green, red


# ---------------------------------------------------------------- the desk
FINE = 2.0  # the telegrams are drawn this much larger than they lie on the desk
SW, SH = 860, 470
SLOTS = {1: (534, 742, -1.2), 2: (1440, 750, 0.8), 3: (2346, 740, -0.7), 4: (532, 1262, 0.9), 5: (1442, 1256, -0.8), 6: (2348, 1264, 1.1)}
ALL = (1440.0, 812.0, 0.667)  # the camera when it sees the whole desk
SIX = (1440.0, 812.0, 0.688)  # the same, a little closer, for the question
JOB = (1440.0, 985.0, 1.42)  # and where the telegrams are added up
PILE = {"a": (1432, 990, -2.6), "b": (1452, 978, 1.9), "c": (1436, 1000, -0.8), "mesaba": (1446, 986, 1.2), "e": (1430, 980, -1.9), "f": (1450, 996, 2.4)}
WATCH, FACE = (1440.0, 213.6), 134.0
PAID = {"a": (("Arriving Wednesday.", "All well. Love, Kate"), 12), "b": (("Happy birthday, Father!", "The sea is like glass. Tom"), 14), "c": (("Sold the house.", "Please tell Mother. Harry"), 9),
        "e": (("Meet us at the pier", "with the car. Rose"), 16), "f": (("Best food of my life.", "I miss you all. Will"), 15)}
REAL = ("In latitude 42 N to 41.25 N,", "longitude 49 W to 50.30 W, saw", "much heavy pack ice and great", "number large icebergs.", "Also field ice.", "Weather good, clear.")
ORDER = ("a", "b", "c", "mesaba", "e", "f")
ICE = {  # number: who, when, what, where (two lines), what became of it
    1: ("CARONIA", "9:00 AM", "Icebergs and field ice", "42° N", "49° to 51° W", "The captain answers: got it"),
    2: ("BALTIC", "1:42 PM", "Icebergs, a lot of field ice", "41°51' N", "49°52' W", "Back on the bridge at 7:15 PM"),
    3: ("AMERIKA", "1:45 PM", "2 large icebergs", "41°27' N", "50°8' W", "Only passed on"),
    4: ("CALIFORNIAN", "7:30 PM", "3 large icebergs", "42°3' N", "49°9' W", "To the bridge. But to whom?"),
    5: ("MESABA", "9:40 PM", "Pack ice, many large icebergs", "42° to 41°25' N", "49° to 50°30' W", "Put aside for later"),
    6: ("CALIFORNIAN", "11:00 PM", "“We are stopped and", "surrounded by ice.”", "No position given", "“Shut up, I am busy.”"),
}


def room(cam: Cam, bright: float = 1.0) -> np.ndarray:
    """The desk under the camera."""
    f = album.view("desk", cam.x, cam.y, kit.W / cam.z, cv2.BORDER_REFLECT)
    return f if bright == 1.0 else cv2.convertScaleAbs(f, alpha=bright)


def _sheet(w: int, h: int, seed: int) -> np.ndarray:
    r = np.random.default_rng(seed)
    n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 1.6)
    big = cv2.resize(r.standard_normal((4, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    v = np.float32([0.77, 0.875, 0.905]) * (1 + 0.012 * n / n.std() + 0.018 * big)[..., None]
    return np.uint8(np.clip(v * 255, 0, 255))


@lru_cache(20)
def slip(key: str | int, note: bool = True) -> np.ndarray:
    """A telegram. A letter is one of ours with a price, "mesaba" the real one that has none, a number one of the six warnings."""
    s, (w, h) = FINE, (round(SW * FINE), round(SH * FINE))
    f = _sheet(w, h, 3 + (key if isinstance(key, int) else ORDER.index(key) + 20))
    put = lambda t, x, y, size, col, an="l", face=p.HEAD: p.write(f, t, x * s, y * s, size * s, col, 1, an, face=face, shadow=0)
    grey, rule = (0.42, 0.45, 0.47), (0.52, 0.60, 0.64)
    if isinstance(key, int):
        who, when, what, lat, lon, became = ICE[key]
        p.disc(f, 66 * s, 66 * s, 45 * s, RUST)
        put(str(key), 66, 95, 80, p.WHITE, "m")
        put(who, 132, 94, 82, INK)
        put(when, SW - 34, 90, 52, INK, "r", TYPED)
        p.line(f, [(28 * s, 122 * s), ((SW - 28) * s, 122 * s)], rule, 2 * s)
        if key == 6:
            put(what, 34, 198, 66, INK, face=TYPED)
            put(lat, 34, 268, 66, INK, face=TYPED)
            put(lon, 34, 360, 66, grey)
        else:
            put(what, 34, 172, 48, INK, face=TYPED)
            z = min(1.0, (SW - 70) / max(p.width(lat, 112), p.width(lon, 112)))
            put(lat, 34, 282, 112 * z, NAVY)
            put(lon, 34, 382, 112 * z, NAVY)
        if note:
            put(became, 36, 450, 58, PENCIL, face=HAND)
        return f
    put("RADIO TELEGRAM", 34, 56, 38, grey)
    p.line(f, [(28 * s, 78 * s), ((SW - 28) * s, 78 * s)], rule, 2 * s)
    p.box(f, (SW - 262) * s, 292 * s, (SW - 30) * s, (SH - 24) * s, (0.70, 0.81, 0.845), 1, 8 * s, rule, 3 * s)
    put("PRICE", SW - 146, 324, 28, grey, "m")
    if key == "mesaba":
        for j, t in enumerate(REAL):
            put(t, 34, 134 + 57 * j, 45, INK, face=TYPED)
        return f
    words, price = PAID[key]
    put("EXAMPLE", SW - 34, 56, 30, (0.60, 0.66, 0.69), "r")
    z = min(62.0, 62.0 * (SW - 96) / max(p.width(t, 62, TYPED) for t in words))
    for j, t in enumerate(words):
        put(t, 34, 158 + 76 * j, z, INK, face=TYPED)
    put(str(price), SW - 146, 406, 104, RUST, "m")
    put("shillings", SW - 146, 435, 34, RUST, "m")
    return f


PAD = 64  # room for the shadow around a paper


def _shaded(im: np.ndarray, half: bool) -> tuple[np.ndarray, np.ndarray]:
    """A paper with its shadow: its colours, already multiplied, and how much of what is below it covers."""
    h, w = im.shape[:2]
    a = np.zeros((h + 2 * PAD, w + 2 * PAD), np.uint8)
    a[PAD:-PAD, PAD:-PAD] = 255
    low = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 8], [0, 1, 17]]), (a.shape[1], a.shape[0])), (0, 0), 19)
    rgb, al = cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=(0, 0, 0)), cv2.max(a, cv2.convertScaleAbs(low, alpha=0.62))
    if half:
        rgb, al = (cv2.resize(q, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) for q in (rgb, al))
    return rgb, al


@lru_cache(40)
def _ready(key: str | int, note: bool, half: bool) -> tuple[np.ndarray, np.ndarray]:
    return _shaded(slip(key, note), half)


def drop(f: np.ndarray, ready: tuple[np.ndarray, np.ndarray], x: float, y: float, turn: float, scale: float, al: float = 1.0) -> None:
    """A shaded paper onto the frame, its middle at (x, y)."""
    rgb, a = ready
    h, w = a.shape
    c, s = math.cos(math.radians(turn)) * scale, math.sin(math.radians(turn)) * scale
    ew, eh = abs(c) * w + abs(s) * h, abs(s) * w + abs(c) * h
    X0, Y0, X1, Y1 = max(0, int(x - ew / 2) - 1), max(0, int(y - eh / 2) - 1), min(f.shape[1], int(x + ew / 2) + 2), min(f.shape[0], int(y + eh / 2) + 2)
    if X1 <= X0 or Y1 <= Y0 or al <= 0.004:
        return
    m = np.float32([[c, -s, x - X0 - c * w / 2 + s * h / 2], [s, c, y - Y0 - s * w / 2 - c * h / 2]])
    size, how = (X1 - X0, Y1 - Y0), cv2.INTER_LINEAR
    rgb, a = cv2.warpAffine(rgb, m, size, flags=how), cv2.warpAffine(a, m, size, flags=how)
    if al < 0.996:
        rgb, a = cv2.convertScaleAbs(rgb, alpha=al), cv2.convertScaleAbs(a, alpha=al)
    q = f[Y0:Y1, X0:X1]
    q[:] = cv2.add(cv2.multiply(q, cv2.merge([255 - a] * 3), scale=1 / 255), rgb)


def lay(f: np.ndarray, cam: Cam, key: str | int, at: tuple[float, float, float], down: float = 1.0, al: float = 1.0, lift: float = 1.0, note: float = 1.0) -> None:
    """A telegram on the desk. `down`: 0 is still in the hand, 1 has come to rest. `note`: how far somebody has written what became of it."""
    if down <= 0 or al <= 0:
        return
    q = 1 - down
    x, y = cam.at(at[0], at[1] - 40 * q)
    if abs(x - kit.W / 2) < kit.W and abs(y - kit.H / 2) < kit.H:
        scale = lift * cam.z / FINE * (1 + 0.13 * q)
        half = scale < 0.42
        drop(f, _ready(key, note >= 1, half) if note <= 0 or note >= 1 else _shaded(noted(key, note), half), x, y, at[2] + 5 * q, scale * (2 if half else 1), min(1.0, down * 2.2) * al)


def noted(n: int, k: float) -> np.ndarray:
    """A warning on which somebody is just writing what became of it."""
    im = slip(n, False).copy()
    y, x = round((SH - 72) * FINE), round((30 + (SW - 60) * k) * FINE)
    im[y:, :x] = slip(n, True)[y:, :x]
    return im


def pile(f: np.ndarray, cam: Cam, keys, down=None) -> None:
    """The telegrams of the job, one on top of the other."""
    for key in keys:
        lay(f, cam, key, PILE[key], (down or {}).get(key, 1.0))


@lru_cache(1)
def _dial() -> tuple[np.ndarray, np.ndarray]:
    n = round(FACE * 2 * FINE)
    f = np.full((n, n, 3), 255, np.uint8)
    c, r = n / 2, n / 2
    for k in range(60):
        q, long = math.radians(6 * k), 0.10 if k % 5 == 0 else 0.045
        p.line(f, [(c + r * 0.93 * math.sin(q), c - r * 0.93 * math.cos(q)), (c + r * (0.93 - long) * math.sin(q), c - r * (0.93 - long) * math.cos(q))], INK, 5 if k % 5 == 0 else 2)
    for k in range(1, 13):
        q = math.radians(30 * k)
        p.write(f, str(k), c + r * 0.67 * math.sin(q), c - r * 0.67 * math.cos(q) + r * 0.093, r * 0.27, INK, face=p.HEAD, shadow=0)
    a = 1 - f[..., :1].astype(np.float32) / 255
    return a * np.float32(INK), a


def watch(f: np.ndarray, cam: Cam, minutes: float) -> None:
    """The figures and the hands of the watch, for so many minutes after midnight."""
    x, y = cam.at(*WATCH)
    R = FACE * cam.z
    if x < -R or x > kit.W + R or y < -R or y > kit.H + R:
        return
    rgb, a = _dial()
    n = max(8, round(2 * R))
    p.stamp(f, cv2.resize(rgb, (n, n), interpolation=cv2.INTER_AREA), cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA)[..., None], x - n / 2, y - n / 2)
    for q, long, wide in ((minutes / 720, 0.50, 0.070), (minutes / 60, 0.80, 0.045)):
        q = 2 * math.pi * q
        tip, back = (x + R * long * math.sin(q), y - R * long * math.cos(q)), (x - R * 0.12 * math.sin(q), y + R * 0.12 * math.cos(q))
        d = 0.03 * R
        p.line(f, [(back[0] + d, back[1] + d * 1.6), (tip[0] + d, tip[1] + d * 1.6)], (0.30, 0.34, 0.36), wide * R, 0.45)
        p.line(f, [back, tip], INK, wide * R)
    p.disc(f, x, y, 0.065 * R, INK)


# ---------------------------------------------------------------- the chart
PX, NARROW, WEST, NORTH = 500.0, 0.7457, 49.72, 41.76  # pixels to a degree of latitude; how much less a degree of longitude has; the middle
CORNER, WRECK, SENT = (42.0, 47.0), (41.7257, 49.947), (41.0 + 46 / 60, 50.0 + 14 / 60)  # where the liners turned; where it lies; the position that was sent out
BOX = ((42.0, 49.0), (41.0 + 25 / 60, 50.5))
ROUTE = [(50.9, 1.4), (50.2, 1.6), (49.65, 1.7), (50.1, 5.7), (51.8, 8.25), (51.35, 9.6), (51.2, 15.0), (50.7, 21.0), (49.7, 27.0), (48.2, 33.0), (45.9, 39.5), (43.6, 44.4), CORNER, (41.84, 50.0), (41.45, 60.0), (40.5, 73.8)]
SPOT = {1: (42.0, 51.0), 2: (41.85, 49.0 + 52 / 60), 3: (41.45, 50.0 + 8 / 60), 4: (41.0 + 58 / 60, 49.15), 5: (41.4167, 49.0), 6: (42.0 + 5 / 60, 50.0 + 7 / 60)}
HERE_ = Cam(0.0, 0.0, 1.55)  # the camera over the six warnings
OCEAN = Cam(4523.0, -1188.0, 0.0665)  # and over the whole Atlantic


def place(lat: float, west: float) -> tuple[float, float]:
    return (WEST - west) * NARROW * PX, (NORTH - lat) * PX


@lru_cache(2)
def _blank(W: int, H: int) -> np.ndarray:
    r = np.random.default_rng(4)
    n = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 1.3)
    big = cv2.resize(r.standard_normal((9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return np.uint8(np.clip(np.float32([0.735, 0.835, 0.865]) * (1 + 0.016 * n / n.std() + 0.014 * big)[..., None] * 255, 0, 255))


def chart(cam: Cam, labels: bool = True) -> np.ndarray:
    """The empty chart. From far away it is the whole Atlantic."""
    far = 1 - ease(0.28, 0.62, cam.z)
    f = _blank(kit.W, kit.H).copy()
    if far > 0:
        k = PX / 49.5
        x, y = cam.x / k + (76.6 - WEST) * NARROW * 49.5, cam.y / k + (60.5 - NORTH) * 49.5
        g = album.view("atlantic", x, y, kit.W / cam.z / k)
        f = g if far >= 1 else cv2.addWeighted(g, far, f, 1 - far, 0)
    near = ease(0.35, 0.9, cam.z)
    if near > 0:
        for tenths in range(-240, 241, 10):  # every ten minutes a thin line, every degree a strong one
            strong = tenths % 60 == 0
            col, wide = ((0.60, 0.66, 0.68), 3) if strong else ((0.665, 0.745, 0.77), 1)
            x, y = cam.at(*place(42.0 + tenths / 60, 50.0 + tenths / 60))
            if -5 < x < kit.W + 5:
                p.line(f, [(x, 0), (x, kit.H)], col, wide, near)
            if -5 < y < kit.H + 5:
                p.line(f, [(0, y), (kit.W, y)], col, wide, near)
        if labels:
            for v in (48, 49, 50, 51, 52):
                x, _ = cam.at(*place(42.0, v))
                if 90 < x < kit.W - 90:
                    p.write(f, f"{v}° W", x + 10, 46, 40, (0.40, 0.45, 0.47), near, "l", shadow=0)
            for v in (41, 42, 43):
                _, y = cam.at(*place(v, 50.0))
                if 90 < y < kit.H - 60:
                    p.write(f, f"{v}° N", 22, y - 12, 40, (0.40, 0.45, 0.47), near, "l", shadow=0)
    return f


def dive(k: float, to: Cam = HERE_, start: Cam = OCEAN) -> Cam:
    """From high above down to a place. The place moves evenly on the screen while everything grows, so it never leaves the picture."""
    z = start.z * (to.z / start.z) ** k
    return Cam(to.x - (to.x - start.x) * start.z * (1 - k) / z, to.y - (to.y - start.y) * start.z * (1 - k) / z, z)


def dashed(f: np.ndarray, pts, col, wide: float, al: float = 1.0, dash: float = 26) -> None:
    pts = np.float32(pts)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    for a in np.arange(0, d[-1], 2 * dash):
        t = np.linspace(a, min(a + dash, d[-1]), 4)
        p.line(f, np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1), col, wide, al)


def ship(f: np.ndarray, x: float, y: float, to: tuple[float, float], size: float = 74, col=NAVY, al: float = 1.0) -> None:
    """A ship from above, its bow towards `to`."""
    q = math.atan2(to[1] - y, to[0] - x)
    hull = [(0.62, 0.0), (0.34, 0.13), (-0.40, 0.14), (-0.50, 0.08), (-0.50, -0.08), (-0.40, -0.14), (0.34, -0.13)]
    pts = np.float32([(x + size * (a * math.cos(q) - b * math.sin(q)), y + size * (a * math.sin(q) + b * math.cos(q))) for a, b in hull])
    o = f.copy() if al < 0.99 else f
    i = [np.round(pts * 16).astype(np.int32)]
    cv2.fillPoly(o, i, tuple(255 * c for c in col), cv2.LINE_AA, 4)
    cv2.polylines(o, i, True, (245, 248, 250), 3, cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


def way(f: np.ndarray, cam: Cam, k: float = 1.0, al: float = 1.0, on_board: bool = True) -> None:
    """The way of the ship: from the corner to the place where it lies, and dashed where it wanted to go."""
    a, b = np.float32(cam.at(*place(*CORNER))), np.float32(cam.at(*place(*WRECK)))
    if cam.z < 0.5:
        pts = [cam.at(*place(*q)) for q in ROUTE]
        dashed(f, pts, NAVY, 5, al * (1 - ease(0.3, 0.5, cam.z)), 15)
    if cam.z > 0.3:
        t = al * ease(0.3, 0.5, cam.z)
        far = np.float32(cam.at(*place(43.6, 44.4)))
        c = a + (b - a) * k
        p.line(f, [far, a, c], NAVY, 9, t)
        dashed(f, [c, c + (b - a) * 1.6], NAVY, 6, 0.55 * t)
        if on_board:
            ship(f, *c, tuple(c + (b - a)), al=t)


def berg(f: np.ndarray, x: float, y: float, s: float, al: float = 1.0) -> None:
    """A small iceberg, as a sign on the chart."""
    if al <= 0.01 or s < 2:
        return
    pts = np.float32([(-0.55, 0.30), (-0.38, -0.08), (-0.20, -0.02), (0.02, -0.52), (0.24, -0.14), (0.36, -0.22), (0.56, 0.30)]) * s + (x, y)
    o = f.copy() if al < 0.99 else f
    i = [np.round(pts * 16).astype(np.int32)]
    cv2.fillPoly(o, i, (252, 250, 246), cv2.LINE_AA, 4)
    cv2.polylines(o, i, True, tuple(255 * c for c in RUST), max(3, round(s * 0.07)), cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


def _hatch(f: np.ndarray, x0: float, y0: float, x1: float, y1: float, al: float, edge: bool = True) -> None:
    X0, Y0, X1, Y1 = max(0, round(x0)), max(0, round(y0)), min(kit.W, round(x1)), min(kit.H, round(y1))
    if X1 <= X0 or Y1 <= Y0 or al <= 0.01:
        return
    q = f[Y0:Y1, X0:X1]
    o = q.copy()
    o[:] = (o * 0.72 + np.float32([36, 52, 225]) * 0.28).astype(np.uint8)
    for c in range(-(Y1 - Y0) - 40, X1 - X0 + 40, 34):
        cv2.line(o, (c, Y1 - Y0), (c + Y1 - Y0, 0), (60, 74, 214), 3, cv2.LINE_AA)
    cv2.addWeighted(o, al, q, 1 - al, 0, q)
    if edge:
        p.line(f, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], RUST, 6, al, True)


def number(f: np.ndarray, x: float, y: float, n: int, k: float = 1.0, r: float = 34) -> None:
    if k > 0.01:
        p.disc(f, x + 2, y + 4, r + 1, (0.2, 0.2, 0.2), 0.35 * k)
        p.disc(f, x, y, r, RUST, k)
        p.write(f, str(n), x, y + r * 0.64, r * 1.8, p.WHITE, k, shadow=0)


def mark(f: np.ndarray, cam: Cam, n: int, k: float = 1.0, words: bool = True, size: float = 50) -> None:
    """One of the six warnings on the chart, as far as it is drawn."""
    if k <= 0.01:
        return
    x, y = cam.at(*place(*SPOT[n]))
    z = cam.z / 1.55
    who = {1: "Caronia", 2: "Baltic", 3: "Amerika", 4: "Californian", 5: "Mesaba", 6: "Californian, stopped"}[n]
    say = lambda X, Y, an="l": p.write(f, who, X, Y, size, INK, k, an, shadow=0) if words else None
    pop = 0.7 + 0.3 * k
    if n == 1:
        x0, x1 = cam.at(*place(42.0, 51.0))[0], cam.at(*place(42.0, 49.0))[0]
        p.line(f, [(x1, y), (x1 + (x0 - x1) * k, y)], RUST, 17 * z, 0.62)
        for j in range(7):
            q = x1 + (x0 - x1) * (j + 0.5) / 7
            berg(f, q, y - 3, 44 * z * pop, ease(j / 8, j / 8 + 0.2, k))
        number(f, max(46.0, x0), y, n, ease(0.7, 1.0, k))
        if words:
            p.write(f, who, max(46.0, x0) + 48, y - 36, size, INK, ease(0.7, 1.0, k), "l", shadow=0)
    elif n == 2:
        for dx, dy, s in ((-34, 6, 50), (30, -8, 58), (8, 34, 44)):
            berg(f, x + dx * z, y + dy * z, s * z * pop, k)
        number(f, x + 82 * z, y - 2, n, k)
        say(x + 82 * z + 46, y + 14)
    elif n == 3:
        for dx, dy, s in ((-26, 0, 66), (32, 8, 54)):
            berg(f, x + dx * z, y + dy * z, s * z * pop, k)
        number(f, x + 98 * z, y, n, k)
        say(x + 98 * z + 46, y + 16)
    elif n == 4:
        for dx, dy, s in ((-46, 4, 54), (4, -6, 62), (50, 8, 50)):
            berg(f, x + dx * z, y + dy * z, s * z * pop, k)
        number(f, x + 14 * z, y - 80 * z, n, k)
        say(x + 14 * z + 46, y - 80 * z + 16)
    elif n == 5:
        (x0, y0), (x1, y1) = cam.at(*place(BOX[0][0], BOX[1][1])), cam.at(*place(BOX[1][0], BOX[0][1]))
        c = (x0 + x1) / 2
        _hatch(f, c + (x0 - c) * k, y0, c + (x1 - c) * k, y1, 0.9 * min(1.0, 1.5 * k))
        number(f, x1 - 56, y1 - 54, n, ease(0.6, 1.0, k), 40)
        if words:
            p.write(f, who, x1 - 112, y1 - 34, size * 1.2, INK, ease(0.6, 1.0, k), "r", shadow=0)
    else:
        ship(f, x, y, (x - 100, y - 4), 66 * z, (0.25, 0.22, 0.20), k)
        for s in (-1, 1):
            p.arrow(f, (x, y + s * 24 * z), (x, y + s * 82 * z), RUST, 7, k, 0.0, 22, k)
        number(f, x + 76 * z, y - 36 * z, n, k)
        say(x + 76 * z + 46, y - 36 * z + 16)


def cross(f: np.ndarray, cam: Cam, at: tuple[float, float], k: float, words: str, dy: float = 58, size: float = 44, col=INK, an: str = "m") -> None:
    x, y = cam.at(*place(*at))
    if k > 0.01:
        for s in (-1, 1):
            p.line(f, [(x - 20, y - 20 * s), (x + 20, y + 20 * s)], p.WHITE, 15, k)
        for s in (-1, 1):
            p.line(f, [(x - 20, y - 20 * s), (x + 20, y + 20 * s)], col, 9, k)
        p.write(f, words, x, y + dy, size, col, k, an, shadow=0)


# ---------------------------------------------------------------- the night
SKY, FOCAL, EYE = 418, 1600.0, 23.7  # the horizon's row, and the camera: its focal length in pixels, its height over the water in metres


@lru_cache(1)
def _night() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    sea, bow = cv2.imread(str(HERE / "scenes" / "sea.png")), cv2.imread(str(HERE / "scenes" / "bow.png"), 0)
    a = np.clip((bow.astype(np.float32) - 150) / 90, 0, 1)[..., None]
    lit = np.clip(sea.astype(np.float32) * (1 + 1.6 * a) + a * np.float32([5, 4, 4]), 0, 255).astype(np.uint8)  # a phone shows nothing of such a dark deck
    return lit, a, cv2.imread(str(HERE / "scenes" / "berg.webp"), cv2.IMREAD_UNCHANGED)


@lru_cache(1)
def _stars() -> list[np.ndarray]:
    r, out = np.random.default_rng(1912), []
    for j in range(4):
        f = np.zeros((SKY + 2, 1920, 3), np.float32)
        for _ in range(330):
            x, y, v = r.uniform(0, 1919), (SKY - 6) * r.uniform(0, 1) ** 0.9, 0.10 + 0.90 * r.uniform(0, 1) ** 5
            s, tint = 0.62 + 0.75 * v, np.float32([1.0, 0.97, 0.93]) if r.uniform() < 0.7 else np.float32([0.86, 0.95, 1.0])
            v *= 1 - 0.75 * max(0.0, (y - SKY * 0.62) / (SKY * 0.38))  # the air near the water dims them
            X, Y = int(x), int(y)
            g = np.mgrid[max(0, Y - 5) : min(SKY + 2, Y + 6), max(0, X - 5) : min(1920, X + 6)].astype(np.float32)
            f[max(0, Y - 5) : min(SKY + 2, Y + 6), max(0, X - 5) : min(1920, X + 6)] += (255 * v * np.exp(-((g[0] - y) ** 2 + (g[1] - x) ** 2) / (2 * s * s)))[..., None] * tint
        out.append(np.clip(f, 0, 255).astype(np.uint8))
    return out


@lru_cache(1)
def _rows() -> tuple[np.ndarray, np.ndarray]:
    return np.meshgrid(np.arange(1920, dtype=np.float32), np.arange(SKY, 1080, dtype=np.float32))


def night(T: float, far: float | None = None, x: float = 1130, light: float = 1.0) -> np.ndarray:
    """The view over the bow, 1,920 by 1,080. `far`: how many metres away the iceberg is."""
    sea, bow, ice = _night()
    f = sea.copy()
    sky = f[:SKY]
    for j, s in enumerate(_stars()):
        cv2.addWeighted(sky, 1.0, s[:SKY], 0.80 + 0.20 * math.sin(T * (1.3 + 0.5 * j) + 2 * j), 0, sky)
    u, v = _rows()
    deep = (v - SKY) / 662
    du = (0.8 + 7 * deep) * np.sin(v * (0.16 - 0.10 * deep) + T * 1.3) + 3 * deep * np.sin(v * 0.05 - T * 0.8 + u * 0.003)
    g = cv2.remap(_glow(), u + du, (v - SKY) * 0.63, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f[SKY:] = cv2.add(f[SKY:], cv2.convertScaleAbs(g, alpha=0.55))
    if far:
        k = FOCAL / far / 12.8
        h, w = ice.shape[:2]
        W_, H_ = max(6, round(w * k)), max(4, round(h * k))
        im = cv2.resize(ice, (W_, H_), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR).astype(np.float32)
        a, haze = im[..., 3:] / 255, min(0.55, far / 2600)
        im = im[..., :3] * (1 - haze) * 1.15 + np.float32([52, 38, 30]) * haze
        y = SKY + EYE * FOCAL / far
        low = cv2.GaussianBlur(cv2.flip(a, 0), (0, 0), sigmaX=2 + 5 * k, sigmaY=2 + 3 * k)[..., None]  # what the water shows of it: a place without stars
        x0, y0 = round(x - W_ / 2), round(y) - 2
        X0, X1, Y1 = max(0, x0), min(1920, x0 + W_), min(1080, y0 + round(H_ * 0.9))
        if X1 > X0 and Y1 > y0:
            q = (slice(0, Y1 - y0), slice(X0 - x0, X1 - x0))
            fade = np.linspace(0.85, 0.35, Y1 - y0, dtype=np.float32)[:, None, None]
            part = f[y0:Y1, X0:X1]
            part[:] = (part * (1 - low[q] * fade) + np.float32([16, 11, 9]) * low[q] * fade).astype(np.uint8)
        p.stamp(f, im / 255 * a, a, x0, y - H_)
    f = (f * (1 - bow) + sea * bow).astype(np.uint8)
    return f if light == 1.0 else cv2.convertScaleAbs(f, alpha=light)


@lru_cache(1)
def _glow() -> np.ndarray:
    s = sum((x.astype(np.uint16) for x in _stars()), np.zeros((SKY + 2, 1920, 3), np.uint16)).clip(0, 255).astype(np.uint8)
    return cv2.GaussianBlur(cv2.flip(s, 0), (0, 0), sigmaX=1.6, sigmaY=15)


def in_frame(f: np.ndarray, cx: float, cy: float, wide: float) -> np.ndarray:
    """A part of the night view, filling the frame of the film or of a Short."""
    k = kit.W / wide
    m = np.float32([[k, 0, kit.W / 2 - k * cx], [0, k, kit.H / 2 - k * cy]])
    return cv2.warpAffine(f, m, (kit.W, kit.H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def back(f: np.ndarray, cam: Cam, at: tuple[float, float, float], down: float = 1.0, words: str = "") -> None:
    """A telegram on its face."""
    if down <= 0:
        return
    q, (x, y) = 1 - down, cam.at(at[0], at[1] - 40 * (1 - down))
    scale = cam.z / FINE * (1 + 0.13 * q)
    half = scale < 0.42
    drop(f, _ready_back(half), x, y, at[2] + 5 * q, scale * (2 if half else 1), min(1.0, 2.2 * down))
    if words:
        p.write(f, words, x, y + 118 * cam.z, 330 * cam.z, (0.50, 0.58, 0.62), min(1.0, 2.2 * down), shadow=0)


@lru_cache(2)
def _ready_back(half: bool) -> tuple[np.ndarray, np.ndarray]:
    f = cv2.convertScaleAbs(_sheet(round(SW * FINE), round(SH * FINE), 77), alpha=0.93)
    return _shaded(f, half)


def stroke(f: np.ndarray, x: float, y: float, w: float, h: float, k: float) -> None:
    """A yellow marker over words on paper."""
    X0, Y0, X1, Y1 = max(0, round(x)), max(0, round(y)), min(f.shape[1], round(x + w * min(1.0, k))), min(f.shape[0], round(y + h))
    if k > 0.01 and X1 > X0 and Y1 > Y0:
        q = f[Y0:Y1, X0:X1]
        q[:] = (q * np.float32([0.40, 0.92, 1.0])).astype(np.uint8)


# ---------------------------------------------------------------- what the key sends
DIT = 0.085  # seconds
CQD = ("-.-.", "--.-", "-..")  # the call for help that the first messages began with


def sending(t0: float, until: float) -> list[tuple[float, float, int, int, int]]:
    """When the key is down, from t0 on, again and again: (start, end, which time, which letter, which sign)."""
    out, t, again = [], t0, 0
    while t < until:
        for j, letter in enumerate(CQD):
            for k, sign in enumerate(letter):
                long = DIT * (3 if sign == "-" else 1)
                if t < until:
                    out.append((t, min(until, t + long), again, j, k))
                t += long + DIT
            t += 2 * DIT
        t += 4 * DIT
        again += 1
    return out


def morse(f: np.ndarray, T: float, signals, x: float, y: float, size: float = 26, al: float = 1.0) -> None:
    """The three letters as dots and dashes. A sign lights up when it is sent."""
    now = [s for s in signals if s[0] <= T]
    if not now:
        return
    turn = now[-1][2]
    lit = {(s[3], s[4]) for s in now if s[2] == turn}
    for j, letter in enumerate(CQD):
        for k, sign in enumerate(letter):
            wide = size * (3 if sign == "-" else 1)
            on_ = (j, k) in lit
            p.box(f, x, y - size / 2, x + wide, y + size / 2, p.YELLOW if on_ else (0.36, 0.36, 0.36), al * (1.0 if on_ else 0.55), size * 0.42)
            x += wide + size * 0.9
        x += size * 1.6
