"""The real picture of the twisted road with the car on it, and the claim that makes people look twice."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, photo, shade

SOURCE = "Real picture of the film of 7 November 1940, darkened by us: F. B. Farquharson, University of Washington; Historic American Engineering Record, public domain"
WORDS = {"en": (("WRONG IN", (50, 8), 170), ("YOUR BOOK", (46, 158), 190)), "hi": (("किताब में", (50, 34), 150), ("ग़लत है", (44, 186), 190))}


def picture() -> np.ndarray:
    im = grade(photo("tacoma", "left", 130, 230, 1060), colour=1.0, contrast=1.30, lift=2)
    im = cv2.multiply(im, np.full_like(im, (255, 246, 232)), scale=1.0 / 255)
    return shade(im, "t", 0.52, 0.80)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
