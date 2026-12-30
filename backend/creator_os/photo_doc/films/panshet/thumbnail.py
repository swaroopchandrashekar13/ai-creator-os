"""The dam before dawn, sunk in the middle, and how much of it is left."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, shade
from .board import look, still

SOURCE = "Reconstruction: computer picture by us of the Panshet dam on 11 July 1961"
WORDS = {"en": (("60 CM", (40, -16), 220), ("LEFT", (36, 184), 200)), "hi": (("60 सेमी", (40, 22), 190), ("बाक़ी", (36, 212), 200))}


def picture() -> np.ndarray:
    f = still("wide14").astype(np.float32) / 255
    f = np.clip(f * 1.55, 0, 1) ** 0.86                                 # as if the shutter had been open longer
    near = (255 * f).astype(np.uint8)
    h, w = near.shape[:2]
    im = cv2.resize(look(near, 0.53 * w, 0.52 * h, 0.80 * w), (W, H), interpolation=cv2.INTER_AREA)
    im = grade(im, colour=1.45, contrast=1.22, lift=4)
    return shade(im, "l", 0.35, 0.55)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
