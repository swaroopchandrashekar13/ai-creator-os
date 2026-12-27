"""The cockpit at night, and how long the captain had left. The two numbers of the film are a secret, and so they are not in the picture."""
import cv2
import numpy as np

from ...thumbnail import H, W, grade, shade
from .night import Seat, cockpit

SOURCE = "Real photograph of another Ilyushin 76: Tech. Sgt. Shane A. Cuomo, U.S. Air Force, public domain. Night added by us"
WORDS = {"en": (("HE HAD", (574, 6), 118), ("18 SECONDS", (567, 112), 158)), "hi": (("उनके पास थे", (640, 10), 124), ("18 सेकंड", (634, 118), 214))}


def picture() -> np.ndarray:
    """The two pilots and the city ahead on the left; the dark ceiling on the right belongs to the words."""
    im = cv2.resize(cockpit(6.0, Seat(640, 418, 1210)), (W, H), interpolation=cv2.INTER_AREA)
    im = cv2.convertScaleAbs(im, alpha=1.42, beta=2)
    im = cv2.addWeighted(im, 0.55, grade(im, colour=1.10, contrast=1.10, lift=8, vignette=0.15), 0.45, 0)
    glow = np.zeros((H, W), np.float32)
    cv2.ellipse(glow, (400, 352), (170, 34), 0, 0, 360, 1.0, -1)
    glow = cv2.GaussianBlur(glow, (0, 0), 30)[..., None]
    im = np.clip(im * (1 + glow * np.float32([-0.30, 0.02, 0.34])), 0, 255).astype(np.uint8)  # the lights of Delhi are warm
    return shade(im, "t", 0.30, 0.42)


__all__ = ["H", "SOURCE", "W", "WORDS", "picture"]
