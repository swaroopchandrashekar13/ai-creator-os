"""The North Atlantic on old paper, to show where the ship was going.    python atlantic.py land-50m.json OUT.jpg
The coasts are Natural Earth's (public domain), as the npm package `world-atlas` 2.0.2 carries them. The scale is that of the film's chart:
a degree of longitude is as wide as at the place where the ship sank."""
import json
import sys

import cv2
import numpy as np

W, H, WEST, NORTH, PX, NARROW = 2880, 1620, -76.6, 60.5, 49.5, 0.7457
d = json.load(open(sys.argv[1]))
k, o = np.float64(d["transform"]["scale"]), np.float64(d["transform"]["translate"])
arcs = [np.cumsum(np.float64(a), 0) * k + o for a in d["arcs"]]


def ring(ids):
    return np.concatenate([(arcs[i] if i >= 0 else arcs[~i][::-1])[j > 0 :] for j, i in enumerate(ids)])


rng = np.random.default_rng(4)
n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.3)
big = cv2.resize(rng.standard_normal((9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
paper = np.float32([0.735, 0.835, 0.865]) * (1 + 0.020 * n / n.std() + 0.022 * big)[..., None]
f = np.uint8(np.clip(paper * 255, 0, 255))
g = [x for x in d["objects"]["land"]["geometries"]]
polys = [p for q in g for p in (q["arcs"] if q["type"] == "MultiPolygon" else [q["arcs"]])]
land = np.zeros((H, W), np.uint8)
lines = []
for p in polys:
    for j, r in enumerate(p):
        q = ring(r)
        xy = np.stack([(q[:, 0] - WEST) * NARROW * PX, (NORTH - q[:, 1]) * PX], 1)
        if xy[:, 0].max() < -50 or xy[:, 0].min() > W + 50 or xy[:, 1].max() < -50 or xy[:, 1].min() > H + 50:
            continue
        i = [np.round(np.clip(xy, -4000, 8000) * 16).astype(np.int32)]
        cv2.fillPoly(land, i, 0 if j else 255, cv2.LINE_AA, 4)
        lines.append(i[0])
a = land.astype(np.float32)[..., None] / 255
inner = np.clip(1 - cv2.GaussianBlur(land.astype(np.float32) / 255, (0, 0), 16), 0, 1)[..., None]
f = f * (1 - a) + a * np.float32([112, 146, 160]) * (1 - 0.35 * inner) * (paper / np.float32([0.735, 0.835, 0.865]))
sea = cv2.GaussianBlur(land.astype(np.float32) / 255, (0, 0), 12)[..., None] * (1 - a)
f = np.uint8(np.clip(f * (1 - 0.40 * sea), 0, 255))
for q in lines:
    cv2.polylines(f, [q], True, (44, 58, 66), 2, cv2.LINE_AA, 4)
cv2.imwrite(sys.argv[2], f, [cv2.IMWRITE_JPEG_QUALITY, 90])
