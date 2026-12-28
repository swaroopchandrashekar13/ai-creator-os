"""What the film and its Shorts share: the night at the bridge, the police car with its phone, the whole bridge from the side, the wires, the model.

The night comes out of Blender in light, one picture for each kind of lamp, and they are added up here. So the ship goes dark because its picture is left
out, and its light leaves the water, too. In the car the ship moves as it did: 76 seconds before the blow it is 255 metres away. Metres along the
bridge count from its middle to the north; the ship comes from +y (scenes/src/bridge.py)."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from ... import kit
from ...album import Album, drift
from ...scenes import Flight
from ..tricks import panel as p

HERE = Path(__file__).parent
album = Album(HERE)
photo, on = album.photo, album.on
ease = p.ease
CARD, NIGHTBLUE = (0.93, 0.95, 0.96), (0.20, 0.13, 0.07)
HIT, FAR = 76.0, 255.0  # seconds from the order to the blow, and how far away the ship is when the order comes
EV = {"car": 3.05, "behind": 3.45, "close": 3.3, "bow": 2.85, "side": 2.5}  # brighter than a real night: most people watch on a telephone, many of them in daylight


# ---------------------------------------------------------------- light
@lru_cache(24)
def light_of(name: str, wide: int = 0) -> np.ndarray:
    """One packed picture back as light, with the glow around its lamps."""
    im = cv2.imread(str(HERE / "scenes" / f"{name}.webp"))
    if im is None:
        raise FileNotFoundError(name)
    x = p._UNPACK[im]
    if wide and wide != x.shape[1]:
        x = cv2.resize(x, (wide, round(x.shape[0] * wide / x.shape[1])), interpolation=cv2.INTER_AREA)
    return x + p.bloom(x)


@lru_cache(8)
def _night(view: str, ship: int, wide: int) -> np.ndarray:
    """The night with the ship's lights at `ship` fiftieths."""
    x = light_of(f"{view}-night", wide)
    return p.tone(x + light_of(f"{view}-ship", wide) * (ship / 50), EV[view]) if ship else p.tone(x, EV[view])


def night(view: str, cam: tuple[float, float, float], ship: float = 1.0, wide: int = 2304) -> tuple[np.ndarray, np.ndarray]:
    """The bridge at night: cam is where the camera looks, as shares of the picture, and how close. The lights of the ship can go out."""
    f = _night(view, round(50 * min(max(ship, 0.0), 1.0)), wide)
    return p.view(f, cam[0] * f.shape[1], cam[1] * f.shape[0], cam[2])


def lights_out(T: float, t: float) -> float:
    """A blackout: a flicker, and then nothing."""
    if T < t:
        return 1.0
    k = T - t
    return 0.30 if k < 0.07 else 0.85 if k < 0.13 else 0.12 if k < 0.19 else 0.0


def lights_back(T: float, t: float) -> float:
    return 0.0 if T < t else 0.4 if T < t + 0.08 else 0.1 if T < t + 0.16 else 1.0


# ---------------------------------------------------------------- the police car
WIDE = 2112  # how many pixels the car's pictures have here
_EYE, _DIR = np.array([1040.0, 440.0, 9.0]), math.radians(200.5)


def _seen(x: float, y: float, z: float) -> tuple[float, float, float]:
    """Where a point of the world is in the picture from the car, and how far away it is."""
    f = np.array([math.cos(_DIR), math.sin(_DIR), 29.0 / 1000])
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = np.array([x, y, z]) - _EYE
    k = 44 / 36 * WIDE / float(d @ f)
    return WIDE / 2 + float(d @ r) * k, WIDE * 9 / 32 - float(d @ u) * k, float(d @ f)


def bow(t: float) -> tuple[float, float]:
    """Where the bow of the ship is, t seconds after the order: it drifts towards the pillar and loses a little speed."""
    s = min(max(t, -200.0), HIT) / HIT
    left = 1 - (s * 1.06 - 0.06 * s * s)
    return -168.0 + 48.0 * left, 8.0 + FAR * left


@lru_cache(1)
def _ship_alone() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The ship cut out: its own lights with their streaks on the water, the hull in the light of the town, and where it stands."""
    m = np.clip(light_of("car-mask", WIDE)[..., :1] * 1.02, 0, 1)
    ys, xs = np.nonzero(m[..., 0] > 0.5)
    w = cv2.dilate(m[..., 0], np.ones((61, 61), np.uint8))
    w[ys.max() - 6 :, max(0, xs.min() - 40) :] = 1  # its lamps shine on the bridge, too, and that must not move with it: only the ship and the water below it do
    return light_of("car-ship", WIDE) * cv2.GaussianBlur(w, (0, 0), 12)[..., None], light_of("car-night", WIDE) * m, m


@lru_cache(4)
def _inside() -> dict[str, np.ndarray]:
    a = cv2.resize(cv2.imread(str(HERE / "scenes" / "cabin-alpha.png"), 0), (WIDE, WIDE * 9 // 16), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    out = {n: cv2.resize(p._UNPACK[cv2.imread(str(HERE / "scenes" / f"cabin-{n}.webp"))], (WIDE, WIDE * 9 // 16), interpolation=cv2.INTER_AREA) for n in ("in", "blue", "red", "phone")}
    return {"a": a, **out}


@lru_cache(3)
def _still_car(lit: int) -> tuple[np.ndarray, np.ndarray]:
    """What never changes in the picture from the car: the world through the glass, and the inside."""
    c = _inside()
    return light_of("car-empty", WIDE) * (1 - c["a"]), c["in"] + c["phone"] * (0.42 * lit / 50)


def car(t: float, i: int, cam: tuple[float, float, float] = (0.5, 0.5, 1.0), blink: float = 0.0, lit: float = 1.0, ship: float = 1.0, card: float = 1.0, T: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """The view from the seat, t seconds after the order. `blink`: how strong the police lights are. They swing slowly: nobody should get ill from them."""
    out, inside = _still_car(round(50 * lit))
    c = _inside()
    x0, y0, d0 = _seen(-120.0, 130.0, 6.0)
    x1, y1, d1 = _seen(*bow(t), 6.0)
    k = d0 / d1
    m = np.float32([[k, 0, x1 - k * x0], [0, k, y1 - k * y0]])
    glow, hull, mask = _ship_alone()
    size = (WIDE, out.shape[0])
    a = cv2.warpAffine(mask, m, size, flags=cv2.INTER_LINEAR)[..., None]
    x = out * (1 - a) + cv2.warpAffine(hull, m, size, flags=cv2.INTER_LINEAR) * (1 - c["a"])
    if ship > 0.01:
        x += cv2.warpAffine(glow, m, size, flags=cv2.INTER_LINEAR) * ((1 - c["a"]) * ship)
    x += inside
    if blink > 0.01:
        s = (t if T is None else T) * 2 * math.pi / 1.7
        for n, w in (("blue", max(0.0, math.sin(s)) ** 1.6), ("red", max(0.0, -math.sin(s)) ** 1.6)):
            if w > 0.01:
                x += (light_of(f"car-{n}", WIDE) * (1 - c["a"]) + c[n]) * (0.62 * w * blink)
    f = p.tone(x, EV["car"])
    f, m = p.view(f, cam[0] * WIDE, cam[1] * out.shape[0], cam[2])
    if card > 0:
        phone(f, m, card * (0.30 + 0.70 * lit), int(27 + (53 + t) // 60))  # the order comes at 1:27:53
    return f, m


@lru_cache(4)
def contact(minute: int) -> np.ndarray:
    """What stands on the phone: the inspector's number. No digits, because it was a real one."""
    w, h = 540, 1140
    f = np.zeros((h, w, 3), np.uint8)
    f[:] = (30, 24, 20)
    p.write(f, f"1:{minute}", w / 2, 74, 54, (0.86, 0.86, 0.86), 1, face=p.LABEL, shadow=0)
    p.disc(f, w / 2, 330, 128, (0.62, 0.46, 0.26))
    p.disc(f, w / 2, 372, 62, (0.80, 0.86, 0.92))  # a head and a helmet: nobody in particular
    q = np.linspace(math.pi, 2 * math.pi, 40)
    cv2.fillPoly(f, [np.int32(np.stack([w / 2 + 78 * np.cos(q), 352 + 78 * np.sin(q)], 1))], (40, 196, 246), cv2.LINE_AA)
    p.box(f, w / 2 - 96, 340, w / 2 + 96, 364, (0.16, 0.77, 0.96), 1, 10)
    p.write(f, "BRIDGE", w / 2, 610, 150, (0.98, 0.98, 0.98), 1, shadow=0)
    p.write(f, "INSPECTOR", w / 2, 742, 118, (0.98, 0.98, 0.98), 1, shadow=0)
    p.disc(f, w / 2, 934, 98, (0.36, 0.74, 0.20))
    a = np.linspace(-0.62, 0.62, 30)  # a receiver
    r = np.stack([w / 2 + 72 * np.sin(a) * 1.05, 934 - 96 + 92 + 56 - 72 * np.cos(a) * 0.9], 1)
    cv2.polylines(f, [np.int32(r)], False, (250, 250, 250), 26, cv2.LINE_AA)
    for e in (r[0], r[-1]):
        cv2.circle(f, (int(e[0]), int(e[1] + 4)), 22, (250, 250, 250), -1, cv2.LINE_AA)
    return f


@lru_cache(1)
def corners() -> np.ndarray:
    q = np.float32(json.loads((HERE / "scenes" / "places.json").read_text(encoding="utf-8"))["phone"])
    return q * (WIDE, WIDE * 9 / 16)


def phone(f: np.ndarray, m: np.ndarray, al: float = 1.0, minute: int = 28) -> None:
    """The phone's screen, drawn sharp however close the camera is."""
    q = cv2.perspectiveTransform(corners()[None], np.vstack([m, (0, 0, 1)]).astype(np.float64))[0]
    im = contact(minute)
    h, w = im.shape[:2]
    x0, y0 = np.floor(q.min(0)).astype(int) - 2
    x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(f.shape[1], x1), min(f.shape[0], y1)
    if X1 <= X0 or Y1 <= Y0:
        return
    k = w / max(8.0, float(np.linalg.norm(q[1] - q[0])))
    if k > 1.4:
        im = cv2.GaussianBlur(im, (0, 0), k * 0.33)
    t = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(q - (X0, Y0)))
    size = (int(X1 - X0), int(Y1 - Y0))
    a = cv2.warpPerspective(np.full((h, w), 255, np.uint8), t, size, flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    s = cv2.warpPerspective(im, t, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    r = f[Y0:Y1, X0:X1]
    r[:] = np.clip(r * (1 - a) + s * a * al, 0, 255).astype(np.uint8)


def middle_of_phone(m: np.ndarray) -> tuple[float, float]:
    return p.seen(m, corners().mean(0))


# ---------------------------------------------------------------- the whole bridge from the side
PX = 3840 / 1760.0
SKY = 540  # rows of sky and of water that are added above and below: the render is a strip


def at(x: float, z: float) -> tuple[float, float]:
    """A place on the bridge in the wide picture: metres from its middle, metres above the water."""
    return 1920 + (x - 250) * PX, SKY + 540 - (z - 44) * PX


def road(x: float) -> float:
    x = abs(x)
    return 58.5 - 10.0 * (x / 403) ** 2 if x < 403 else 48.5 - 0.0445 * (x - 403)


def side(cx: float, cz: float, zoom: float, gone: float = 0.0, dark: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """The bridge from the side, north on the right. Zoom 1 is all of it. `gone`: the part that fell goes dark; `dark`: everything does."""
    x, y = at(cx, cz)
    f, m = p.view(_side(round(20 * gone)), x, y, zoom)
    return (p.dim(f, dark) if dark > 0 else f), m


_c = np.linspace(0, 1, 256)[:, None] ** (1.34, 1.45, 1.57) * (1.80, 1.86, 1.90)  # from so far away the night is grey: more contrast, and cooler
GRADE = (np.clip(_c, 0, 1) * 255 + 0.5).astype(np.uint8)[:, None, :]


@lru_cache(5)
def _side(gone: int) -> np.ndarray:
    s = _strip("night") if gone == 0 else _strip("gone") if gone == 20 else cv2.addWeighted(_strip("night"), 1 - gone / 20, _strip("gone"), gone / 20, 0)
    up, low = (cv2.GaussianBlur(np.repeat(s[r : r + 12].astype(np.float32).mean(0)[None], 9, 0), (0, 0), 400) for r in (0, s.shape[0] - 12))
    q = np.linspace(0, 1, SKY, dtype=np.float32)[:, None, None]
    return np.concatenate([up[:1] * (0.25 + 0.75 * q), s, low[:1] * (1 - 0.8 * q)]).astype(np.uint8)


@lru_cache(2)
def _strip(name: str) -> np.ndarray:
    """`gone` is the same night without what fell: the three spans of the truss and the nearest ones north of it."""
    return cv2.LUT(p.tone(light_of(f"side-{name}", 3840), EV["side"]), GRADE)


@lru_cache(1)
def _ship_side() -> tuple[np.ndarray, np.ndarray, tuple[int, int]]:
    """The ship as the side view has it at the pillar: its lights with what they do on the water, and its outline."""
    x0, x1, y0, y1 = (int(q) for q in (at(BERTH - 75, 0)[0], at(BERTH + 75, 0)[0], at(0, 76)[1] - SKY, at(0, -46)[1] - SKY))
    w = (slice(y0, y1), slice(x0, x1))
    m = np.clip(light_of("side-mask", 3840)[w][..., :1] * 1.02, 0, 1)
    lit = p.tone(light_of("side-ship", 3840)[w] + np.float32((0.010, 0.006, 0.004)) * m, EV["side"] - 0.3)
    e = np.ones(lit.shape[:2], np.float32)
    e = np.minimum(e, np.minimum(*np.meshgrid(np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 40, np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]) / 40)))
    y = np.arange(y0, y1) + SKY
    e = e * np.where(y > at(0, 0)[1], 0.42, 1.0)[:, None].astype(np.float32)  # its lights on the water, less than the renderer gives them
    return (lit * e[..., None].astype(np.float32)).astype(np.uint8), (m[..., 0] * 255).astype(np.uint8), (x0, y0 + SKY)


BERTH = -168.0  # where along the bridge the ship is in that picture


def ship_side(f: np.ndarray, m: np.ndarray, t: float, k: float = 1.0) -> tuple[float, float]:
    """The ship, t seconds after the order, in a picture that `side` made. Gives the place above it."""
    lit, mask, (x0, y0) = _ship_side()
    x, y = bow(t)
    s = 5200 / (5200 + max(0.0, y))
    foot_ = at(x, 0)
    n = np.vstack([m, (0, 0, 1)]) @ np.float32([[s, 0, foot_[0] + s * (x0 - at(BERTH, 0)[0])], [0, s, foot_[1] + s * (y0 - at(0, 0)[1])], [0, 0, 1]])
    size = (f.shape[1], f.shape[0])
    a = cv2.warpAffine(mask, n[:2], size, flags=cv2.INTER_AREA)
    c = cv2.warpAffine(lit, n[:2], size, flags=cv2.INTER_LINEAR)
    w = cv2.boundingRect(cv2.findNonZero(c.max(2))) if c.any() else None
    if w:
        q = (slice(w[1], w[1] + w[3]), slice(w[0], w[0] + w[2]))
        al = a[q].astype(np.float32)[..., None] / 255 * k
        f[q] = np.minimum(255, f[q] * (1 - al) + c[q] * k).astype(np.uint8)
    return p.seen(m, at(x, 74))


def glow(f: np.ndarray, x: float, y: float, r: float, col: p.Colour, k: float = 1.0) -> None:
    """A small lamp with its glow, added to the picture."""
    if k <= 0.01:
        return
    n = max(4, round(r * 5))
    s = _lamp(n)
    x0, y0 = int(round(x)) - n, int(round(y)) - n
    a, b, c, d = max(0, -x0), max(0, -y0), min(2 * n + 1, f.shape[1] - x0), min(2 * n + 1, f.shape[0] - y0)
    if c <= a or d <= b:
        return
    q = f[y0 + b : y0 + d, x0 + a : x0 + c]
    q[:] = np.minimum(255, q + s[b:d, a:c, None] * np.float32(col) * 255 * k).astype(np.uint8)


@lru_cache(32)
def _lamp(n: int) -> np.ndarray:
    y, x = np.mgrid[-n : n + 1, -n : n + 1].astype(np.float32)
    d = np.hypot(x, y) / (n / 5)
    return np.clip(1.25 - d, 0, 1) + 0.42 * np.exp(-((d / 1.9) ** 2)) * np.clip(1 - d / 5, 0, 1)


# ---------------------------------------------------------------- wires and model
@lru_cache(4)
def wires(name: str) -> np.ndarray:
    return p.tone(light_of(f"wire-{name}"), 1.25 if name == "wall" else 0.75)


_films: dict[str, Flight] = {}
START = {"small": 2.4, "big": 2.4}  # seconds until the ship meets the pillar


def model(name: str, t: float) -> np.ndarray:
    """The model, t seconds after the start of that experiment; before and after it stands still."""
    if name not in _films:
        _films[name] = Flight(HERE / "scenes" / f"model-{name}.mp4")
    q = _films[name]
    return q.at(int(min(max(t, 0.0) * 30, q.n - 1))).copy()


def close_up(f: np.ndarray, cx: float, cy: float, zoom: float) -> np.ndarray:
    return p.view(f, cx * f.shape[1], cy * f.shape[0], zoom)[0]


__all__ = ["Album", "HIT", "WIDE", "album", "at", "bow", "car", "close_up", "drift", "ease", "lights_back", "lights_out", "middle_of_phone", "glow", "model", "night", "on", "phone", "photo", "road", "ship_side", "side", "wires"]
