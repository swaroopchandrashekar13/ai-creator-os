"""The leak in the morning and the same dam some hours later. Both are the government's own photographs."""
import cv2
import numpy as np

from ...thumbnail import W, H, halves, photo, shade

SOURCE = "Real photos: Teton Dam, 5 June 1976. US Bureau of Reclamation"
WORDS = {"en": (("LEAK", (36, 14), 165), ("GONE", (880, 14), 165)), "hi": (("रिसाव", (34, 6), 210), ("ढह गया", (752, 6), 200))}


def old_film(im: np.ndarray, contrast: float) -> np.ndarray:
    """The two slides aged differently, and one has turned yellow. Half of that cast is taken out of each, so that they look like one day."""
    im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 2), -0.5, 0).astype(np.float32) / 255
    im = np.clip((im - 0.5) * 1.24 + 0.49, 0, 1)
    im = np.clip(im.mean(2, keepdims=True) * -0.10 + im * 1.10, 0, 1)
    mean = im.reshape(-1, 3).mean(0)
    im = np.clip((im * (1 + (mean.mean() / mean - 1) * 0.55) - 0.5) * contrast + 0.45, 0, 1)
    im = np.clip(im.mean(2, keepdims=True) * -0.12 + im * 1.12, 0, 1)
    yy, xx = np.mgrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
    return np.clip(im * (1 - 0.38 * np.clip(xx**2 * 0.7 + yy**2 * 0.6 - 0.25, 0, 1))[..., None] * 255, 0, 255).astype(np.uint8)


def picture():
    leak = old_film(photo("teton", "hole2", 1455 - 505, 560 - 505 * H / W, 1010), 1.45)
    gone = old_film(photo("teton", "breach", 760 - 565, 560 - 565 * H / W, 1130), 1.35)
    gone = cv2.warpAffine(gone, np.float32([[1, 0, 150], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return shade(halves(leak, gone, 690, 560), "t", 0.4, 0.5)
