"""The ship, and in front of it the telegram that nobody carried up to the bridge. Its words are the real ones; the paper is ours."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, photo, shade
from ..tricks import panel as p
from . import board as g

SOURCE = "Real photo, darkened by us: Southampton, 10 April 1912. The words on the paper are real, the paper is ours"
WORDS = {"en": (("YOU’D", (50, 282), 150), ("SKIP IT", (46, 424), 192)), "hi": (("आप इसे", (48, 262), 160), ("छोड़ देते", (44, 408), 200))}


def telegram() -> np.ndarray:
    """Five of its words, large enough for a phone, and the empty place for the price."""
    f = g._sheet(1160, 760, 9)
    grey, rule = (0.42, 0.45, 0.47), (0.52, 0.60, 0.64)
    p.write(f, "TITANIC, 9:40 PM", 52, 104, 80, grey, 1, "l", shadow=0)
    p.line(f, [(44, 142), (1116, 142)], rule, 4)
    for j, t in enumerate(("“great number", "large icebergs”")):
        p.write(f, t, 52, 290 + 146 * j, 138, g.INK, 1, "l", face=g.TYPED, shadow=0)
    p.box(f, 700, 500, 1112, 718, (0.70, 0.81, 0.845), 1, 14, g.RUST, 9)
    p.write(f, "PRICE", 906, 562, 54, grey, 1, "m", shadow=0)
    return f


def picture() -> np.ndarray:
    im = grade(photo("titanic", "ship", 60, 130, 2560), colour=0.0, contrast=1.20)
    im = cv2.multiply(im, np.full_like(im, (236, 206, 178)), scale=0.80 / 255)  # towards evening
    im = shade(shade(im, "b", 0.75, 0.62), "t", 0.35, 0.4)
    g.drop(im, g._shaded(telegram(), False), 884, 402, -5.5, 0.635)
    return im


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
