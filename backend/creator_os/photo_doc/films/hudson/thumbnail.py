"""The real picture that everybody knows, and the question that nobody expects under it."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, photo, shade

SOURCE = "Real photograph, darkened by us: Greg Lam Pak Ng, 15 January 2009, CC BY 2.0"
WORDS = {"en": (("WAS HE", (50, -6), 150), ("WRONG?", (44, 122), 236)), "hi": (("क्या वे", (50, 6), 150), ("ग़लत थे?", (44, 142), 214))}


def picture() -> np.ndarray:
    im = grade(photo("hudson", "wings", 40, 18, 1130), colour=1.15, contrast=1.42, lift=8)
    im = cv2.multiply(im, np.full_like(im, (250, 226, 206)), scale=1.04 / 255)  # a cold afternoon
    return shade(shade(im, "t", 0.55, 0.60), "l", 0.35, 0.40)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
