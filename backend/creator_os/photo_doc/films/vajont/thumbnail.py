"""The model of the valley and the valley itself: the whole story in two real photographs."""
import cv2
import numpy as np

from ...thumbnail import W, H, grade, halves, photo, shade

SOURCE = "Real photos: the test model, 1961 to 1963, and the valley, October 1963"
WORDS = {"en": (("THE TEST", (32, 14), 150), ("REAL LIFE", (724, 14), 150))}


def picture():
    model = grade(photo("vajont", "model", 470, 330, 1050), 0, 1.35, 8, 0.2)
    # the tower stands far to the left of its photograph, so the picture is moved to the right and mirrored behind the line
    tower = photo("vajont", "tower", 0, 0, W)
    tower = cv2.warpAffine(tower, np.float32([[1.06, 0, 420], [0, 1.06, 118]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return shade(halves(model, grade(tower, 0, 1.15, 0, 0.2), 690, 570), "t", 0.6, 0.42)
