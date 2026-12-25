"""Captured pictures to the film's photos folder: halves joined, black edges cut off, saved once. Nothing in them is added or removed."""
import os

import cv2
import numpy as np

WORK = os.path.join(os.environ.get("SCENES_WORK", os.getcwd()), "")  # the captured pages and pictures, as they came
C, O = WORK + "cap/", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/photos/"
r = lambda n: cv2.imread(C + n + ".jpg")


def put(name, f, q=92):
    cv2.imwrite(O + name + ".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, q])
    print(name, f.shape[1], f.shape[0], os.path.getsize(O + name + ".jpg") // 1024, "KB")


def up(f, k):
    """Enlarged once, carefully, so that the film does not have to do it for every frame."""
    g = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(g, 1.3, cv2.GaussianBlur(g, (0, 0), 2.0), -0.3, 0)


put("spintest", np.vstack([r("o1722a"), r("o1722b")])[:, 20:1372])
put("arrival", np.vstack([r("o1085a"), r("o1085b")])[:, 144:1249])
put("launch", np.vstack([r("launch_a"), r("launch_b")])[:, 79:1313])
put("limb", np.vstack([r("limb_a"), r("limb_b")])[:, 4:1460])
put("workroom", up(r("o1351")[2:, 4:], 1.3))
put("antenna", up(r("dsn")[:, 4:1232], 1.3))
put("onlypicture", up(r("marci")[200:584, 208:592], 2.0))
put("pslv", up(r("pslv"), 1.3))
put("firstpicture", r("mom")[4:1090, 4:1090])
put("mars", np.vstack([np.hstack([r("m00"), r("m10")]), np.hstack([r("m01"), r("m11")])]), 93)
for a, b in (("p13a", "concerns"), ("p13b", "signal"), ("p14", "fiftyseven"), ("p16", "pounds"), ("p19", "correction"), ("p21", "email"), ("weiler", "weiler")):
    put(b, r(a), 95)
