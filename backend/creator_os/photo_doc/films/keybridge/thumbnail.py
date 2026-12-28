"""The real wreck, and the question that the viewer had 76 seconds for. It gives nothing away of the third answer."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, photo, shade

SOURCE = "Real photograph, darkened by us: US National Transportation Safety Board, 2024, public domain"
WORDS = {"en": (("GO", (50, -10), 210), ("OR WAIT?", (44, 172), 210)), "hi": (("जाएँ", (50, 34), 180), ("या रुकें?", (44, 206), 190))}


def picture() -> np.ndarray:
    im = grade(photo("keybridge", "ntsb", 120, 40, 1500), colour=1.22, contrast=1.36, lift=4)
    im = cv2.multiply(im, np.full_like(im, (255, 236, 222)), scale=1.0 / 255)
    return shade(shade(im, "t", 0.60, 0.72), "l", 0.40, 0.45)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
