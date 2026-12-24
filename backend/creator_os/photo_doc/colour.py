"""Colour photographs for the drawing kit: the same cameras and the same grain, but the picture keeps its own colour.

Kept apart from kit.py because every shot's fingerprint covers all of kit.py: a change there redraws every film."""
from __future__ import annotations

import math
from pathlib import Path

import cv2
import numpy as np

from . import kit

_v: dict[tuple[int, int], np.ndarray] = {}


class ColourPhoto:
    """A colour photograph with a little less colour than the scan, so that it reads as film and not as a poster."""

    def __init__(self, file: Path, sat: float = 0.80, con: float = 1.06, lift: float = -6, sharpen: float = 0.35):
        f = cv2.imread(str(file))
        if f is None:
            raise FileNotFoundError(file)
        grey = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        f = cv2.addWeighted(f, sat, grey, 1 - sat, 0)
        f = cv2.addWeighted(f, 1 + sharpen, cv2.GaussianBlur(f, (0, 0), 1.6), -sharpen, 0)
        f = np.clip(f.astype(np.float32) * con + 128 * (1 - con) + lift, 0, 255).astype(np.uint8)
        self.m, self.h, self.w = [f], f.shape[0], f.shape[1]
        while self.m[-1].shape[1] > 700:
            self.m.append(cv2.pyrDown(self.m[-1]))

    def at(self, cx: float, cy: float, w: float, rot: float = 0.0) -> np.ndarray:
        """What a camera sees when it looks at (cx, cy) and the frame is w photograph pixels wide."""
        k = 0
        while k + 1 < len(self.m) and w / 2**k / kit.W > 1.7:
            k += 1
        s = kit.W / w * 2**k
        c, d = math.cos(rot) * s, math.sin(rot) * s
        x, y = (cx + 0.5) / 2**k - 0.5, (cy + 0.5) / 2**k - 0.5
        return cv2.warpAffine(
            self.m[k],
            np.float32([[c, d, kit.W / 2 - c * x - d * y], [-d, c, kit.H / 2 + d * x - c * y]]),
            (kit.W, kit.H),
            flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT,
        )


def _curve(blue: float, green: float, red: float) -> np.ndarray:
    x = np.arange(256) / 255.0
    return np.clip(np.stack([255 * x * blue, 255 * x * green, 255 * x * red], 1), 0, 255).astype(np.uint8)[None]


DAY = _curve(0.965, 0.99, 1.0)
NIGHT = _curve(0.92, 0.70, 0.52)


def develop_colour(f: np.ndarray, i: int, tone: np.ndarray = DAY, dark: float = 1.0, grain: bool = True) -> np.ndarray:
    """A camera's view to a finished frame: vignette, print tone, moving grain."""
    size = (kit.W, kit.H)
    if size not in _v:
        _v[size] = cv2.merge([kit.VIG] * 3)
    f = cv2.LUT(cv2.multiply(f, _v[size], scale=dark / 255.0), tone)
    if grain:
        p, n = kit.GRAIN[(i // 2 * 5) % 7]
        f = cv2.subtract(cv2.add(f, p), n)
    return f
