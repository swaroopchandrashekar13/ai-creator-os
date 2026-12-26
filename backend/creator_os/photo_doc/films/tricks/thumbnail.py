"""The first trick in one picture: an arrow to the light, and the thing that nobody looks at has already arrived at nought."""
import cv2
import numpy as np

from ... import kit
from . import panel

SOURCE = "Computer animation: our own simplified panel"
WORDS = {"en": (("WATCH", (560, 440), 150), ("THIS LIGHT", (560, 582), 112)), "hi": (("इस बत्ती", (556, 430), 148), ("को देखिए", (556, 552), 134))}


def picture() -> np.ndarray:
    kit.configure(1920, 1080)
    p = panel.Panel("gear", 1.95)
    f = p.lit(nose=1.0)
    p.altimeter(f, 0)
    p.needle(f, "clock", 200, 420, 7, (0.20, 0.45, 0.95), 110)
    light, alt = p.middle("nose"), p.middle("alt")
    c = (light + alt) / 2
    f, m = panel.view(f, c[0] - 20, c[1] + 10, 1.52)
    panel.ring(f, *panel.seen(m, alt), p.radius("alt") * m[0, 0] * 1.12, panel.RED, 20)
    x, y = panel.seen(m, light)
    panel.arrow(f, (x - 6, y + 395), (x - 6, y + 182), panel.YELLOW, 23, bend=0.0, head=64)
    return cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA)
