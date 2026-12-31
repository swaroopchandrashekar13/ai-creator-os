"""The dam at the moment it goes, and the one fact nobody expects: when the warning came."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, shade
from .board import look, torrent

SOURCE = "Reconstruction: computer picture by us of the Panshet dam on 12 July 1961"
WORDS = {"en": (("WARNED", (36, -14), 210), ("6 HOURS LATE", (36, 474), 150)), "hi": (("चेतावनी", (36, 26), 190), ("6 घंटे बाद", (36, 470), 170))}


def picture() -> np.ndarray:
    f = torrent(6.0, "breach_wide")
    h, w = f.shape[:2]
    im = cv2.resize(look(f, 0.49 * w, 0.47 * h, 0.90 * w), (W, H), interpolation=cv2.INTER_AREA)
    im = np.clip((im.astype(np.float32) / 255) ** 0.90 * 1.06 * 255, 0, 255).astype(np.uint8)
    im = grade(im, colour=1.30, contrast=1.16, lift=2)
    return shade(shade(im, "l", 0.40, 0.45), "b", 0.62, 0.42)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
