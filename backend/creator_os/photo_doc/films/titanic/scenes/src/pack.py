"""Makes the rendered pictures small enough for the repository.    python pack.py FOLDER_WITH_THE_RENDERS SCENES_FOLDER"""
import sys
from pathlib import Path

import cv2
import numpy as np

FROM, TO = Path(sys.argv[1]), Path(sys.argv[2])
desk = cv2.imread(str(FROM / "desk.png")).astype(np.float32)
y, x = np.mgrid[0 : desk.shape[0], 0 : desk.shape[1]].astype(np.float32)
c, s = np.cos(np.radians(7)), np.sin(np.radians(7))
u, v = (x - 2490) * c + (y - 200) * s, -(x - 2490) * s + (y - 200) * c  # the key lies here, turned by seven degrees; its lamp was too bright
m = cv2.GaussianBlur(((abs(u) < 206) & (abs(v) < 100)).astype(np.float32), (0, 0), 3)[..., None]
desk = desk * (1 - m) + m * 255 * (desk / 255) ** 1.55 * np.float32([0.74, 0.90, 1.0])
cv2.imwrite(str(TO / "desk.jpg"), np.clip(desk, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
cv2.imwrite(str(TO / "sea.png"), cv2.imread(str(FROM / "sea.png")), [cv2.IMWRITE_PNG_COMPRESSION, 9])  # dark and smooth: any loss would show
cv2.imwrite(str(TO / "bow.png"), cv2.imread(str(FROM / "sea-m.png"), 0), [cv2.IMWRITE_PNG_COMPRESSION, 9])
b = cv2.imread(str(FROM / "berg.png"), cv2.IMREAD_UNCHANGED)
yy, xx = np.nonzero(b[..., 3] > 40)
b = b[yy.min() : yy.max() + 1, xx.min() : xx.max() + 1]
cv2.imwrite(str(TO / "berg.webp"), b, [cv2.IMWRITE_WEBP_QUALITY, 90])
print(b.shape, sum(f.stat().st_size for f in TO.glob("*.*")) // 1000, "kB")
