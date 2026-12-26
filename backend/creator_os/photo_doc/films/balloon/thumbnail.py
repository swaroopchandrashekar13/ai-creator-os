"""The balloon with its flame on, and the question. The print in the corner is the reason why it is hard to say no."""
import cv2
import numpy as np

from ... import kit
from ..tricks import panel
from . import evidence

SOURCE = "Computer animation"
WORDS = {"en": (("WOULD", (62, 34), 168), ("YOU FLY?", (62, 214), 158)), "hi": (("क्या आप", (60, 14), 168), ("उड़ेंगे?", (60, 160), 190))}


def picture() -> np.ndarray:
    kit.configure(1920, 1080)
    s = evidence.scene("field", 0.55)
    f, _ = panel.view(s.lit(burner=0.80), s.w * 0.475, s.h * 0.505, 1.04)
    evidence.lay(f, evidence.Cam(960, 540, 1.0), evidence.card("seals"), 372, 806, -5, 1.0, fine=1.78)
    return cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA)
