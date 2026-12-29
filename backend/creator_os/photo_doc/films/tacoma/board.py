"""What the film and its Shorts share: the wind tunnel, the two swings, the drive over the bridge, the strip of paper, and the film of 1940.

The tunnel's smoke and the angle of the deck come out of one simulation (scenes/src/tunnel.py and smoke.py). The deck itself was rendered apart, a picture for every
two degrees, and is laid over the smoke at the angle that the simulation says. The swings are worked out here, with the same push in both."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from ... import kit
from ...album import Album, drift  # noqa: F401
from ...scenes import Flight
from ..tricks import panel as p

HERE = Path(__file__).parent
SCENES = HERE / "scenes"
album = Album(HERE)
photo, on = album.photo, album.on
ease = p.ease
REEL = SCENES / "reel.mp4"   # the film of 1940, at its true speed. Not there yet on 29 December 2026: it has to be downloaded with the owner's help
TOO_FAST = 1.5               # Physics Today, November 2015


@lru_cache(12)
def _flight(name: str) -> Flight:
    return Flight(SCENES / f"{name}.mp4")


def clip(name: str, t: float) -> np.ndarray:
    return _flight(name).at(round(max(0.0, t) * 30))


# ---------------------------------------------------------------- the wind tunnel
SHAPE = {"A": "solid", "W": "solid", "B": "slots"}
MIDDLE = {False: (720.0, 540.0, 787.0), True: (540.0, 960.0, 837.0)}   # where the deck is in the picture, and how wide 14 metres are


@lru_cache(1)
def runs() -> dict:
    return json.loads((SCENES / "tunnel.json").read_text(encoding="utf-8"))


def angle(run: str, t: float) -> float:
    """The angle of the deck in degrees, t seconds after it was let go."""
    q = runs()[run]
    return float(np.interp(t + q["before"], np.arange(len(q["angle"])) / 30.0, q["angle"]))


@lru_cache(80)
def _deck(kind: str, n: int, wide: int) -> np.ndarray:
    im = cv2.imread(str(SCENES / kind / f"{n:02d}.webp"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    im[..., :3] *= im[..., 3:] / 255
    return cv2.resize(im, (wide, wide), interpolation=cv2.INTER_AREA if wide < im.shape[1] else cv2.INTER_CUBIC)


@lru_cache(4)
def _air(w: int, h: int) -> np.ndarray:
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.exp(-(((x - w * 0.42) / (w * 0.62)) ** 2 + ((y - h * 0.46) / (h * 0.62)) ** 2))
    return np.float32([30, 21, 14]) * (0.35 + 0.95 * v)[..., None]


def tunnel(run: str, t: float, tall: bool = False, smoke: float = 1.0) -> np.ndarray:
    """The tunnel t seconds after the deck was let go."""
    q = runs()[run]
    g = clip(f"{run}-{'tall' if tall else 'wide'}", t + q["before"]).astype(np.float32)[..., :1] / 255
    h, w = g.shape[:2]
    f = _air(w, h).copy()
    cx, cy, wide = MIDDLE[tall]
    a = angle(run, t)
    n = int(np.clip(round(a / 2) + 18, 0, 36))
    d = _deck(SHAPE[run], n, int(wide))
    m = cv2.getRotationMatrix2D((wide / 2 - 0.5, wide / 2 - 0.5), a - 2 * (n - 18), 1.0)
    d = cv2.warpAffine(d, m, (int(wide), int(wide)), flags=cv2.INTER_LINEAR)
    x0, y0 = int(cx - wide / 2), int(cy - wide / 2)
    s = (slice(max(0, y0), min(h, y0 + int(wide))), slice(max(0, x0), min(w, x0 + int(wide))))
    e = d[s[0].start - y0 : s[0].stop - y0, s[1].start - x0 : s[1].stop - x0]
    f[s] = f[s] * (1 - e[..., 3:] / 255) + e[..., :3]
    k = np.clip(g, 0, 1) ** 1.6 * 0.74 * smoke
    k[s] *= 1 - 0.62 * e[..., 3:] / 255      # the smoke is in the plane of the cut, in front of the road behind it, but the bridge has to be seen
    return np.clip(f * (1 - k) + np.float32([238, 230, 214]) * k, 0, 255).astype(np.uint8)


def pushes(run: str, a: float, b: float) -> list[float]:
    """The moments between a and b at which the air turns the deck hardest one way."""
    q = runs()[run]
    return [t for t in q["pushes"] if a <= t < b]


# ---------------------------------------------------------------- the swings
BEAT = 3.2   # seconds for one swing of ropes of 2.55 metres


@lru_cache(4)
def _swung(times: int) -> np.ndarray:
    """The angle of a swing that is pushed `times` times in every swing, always equally hard, worked out at 600 steps a second.

    The fast pushes begin softly, long before the picture does. Begun at once they would be one big shove first, and the swing would still go up and down from that."""
    w, th, om, dt, out = 2 * math.pi / BEAT, math.radians(4.0 if times == 1 else 0.0), 0.0, 1 / 600, []
    early = 0.0 if times == 1 else 16.0
    for n in range(int((60 + early) / dt)):
        t = n * dt
        beat = BEAT / times
        k = (t % beat) / 0.16
        push = 0.42 * math.sin(math.pi * k) ** 2 / 0.08 if k < 1 and t > 0.4 else 0.0      # a hand for a sixth of a second
        om += dt * (-w * w * math.sin(th) - 0.10 * om + push * (min(1.0, t / 12.0) if early else 1.0))
        th += dt * om
        if n % 20 == 0 and t >= early:
            out.append(math.degrees(th))
    return np.float32(out)


def swung(times: int, t: float) -> float:
    a = _swung(times)
    return float(np.interp(t * 30, np.arange(a.size), a))


def swing(times: int, t: float) -> np.ndarray:
    """One swing in its garden, 960 x 1080."""
    f = _garden().copy()
    a = float(np.clip(swung(times, t), -64, 64))
    n = int(np.clip(round((a + 65) / 2), 0, 65))
    im = _seat(n)
    m = cv2.getRotationMatrix2D(BEAM, a - (2 * n - 65), 1.0)
    im = cv2.warpAffine(im, m, (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR)
    k = im[..., 3:] / 255
    return np.clip(f * (1 - k) + im[..., :3], 0, 255).astype(np.uint8)


BEAM = (480.0, 144.0)


@lru_cache(1)
def _garden() -> np.ndarray:
    return cv2.imread(str(SCENES / "swing" / "back.webp"))


@lru_cache(70)
def _seat(n: int) -> np.ndarray:
    im = cv2.imread(str(SCENES / "swing" / f"{n:02d}.webp"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    im[..., :3] *= im[..., 3:] / 255
    return im


# ---------------------------------------------------------------- the rest
def fan(t: float) -> np.ndarray:
    """The strip of paper; 24 pictures that repeat, a bit less than two flutters a second."""
    im = _paper(int(t * 40) % 24)
    return cv2.resize(im, (kit.W, round(im.shape[0] * kit.W / im.shape[1])), interpolation=cv2.INTER_CUBIC)


@lru_cache(24)
def _paper(n: int) -> np.ndarray:
    return cv2.imread(str(SCENES / "paper" / f"{n:02d}.webp"))


def reel(t: float, speed: float = 1.0) -> np.ndarray | None:
    """The film of 1940 at t seconds of its own time; speed 1.5 is the famous video. None as long as the film is not there."""
    return clip("reel", t * speed) if REEL.exists() else None
