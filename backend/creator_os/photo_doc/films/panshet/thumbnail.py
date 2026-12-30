"""The dam before dawn, sunk in the middle, and how much of it is left."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, shade
from .board import look, still

SOURCE = "Reconstruction: computer picture by us of the Panshet dam on 11 July 1961"
WORDS = {"en": (("60 CM", (50, -14), 230), ("LEFT", (46, 196), 210)), "hi": (("60 सेमी", (50, 26), 200), ("बाक़ी", (46, 226), 210))}


def picture() -> np.ndarray:
    f = still("thumb14")
    im = grade(cv2.resize(look(f, f.shape[1] * 0.53, f.shape[0] * 0.55, f.shape[1] * 0.92), (W, H), interpolation=cv2.INTER_AREA), colour=1.25, contrast=1.30, lift=22)
    return shade(im, "l", 0.45, 0.50)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
