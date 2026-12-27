"""From the captures to the pictures that the film uses: pack.py CAPTURES OUT

Only the cockpit is changed: the numbers and needles on its middle screen are gone, because the film draws its own there, and the place of the
windows goes into a picture of its own. Everything else is a capture, joined or cut."""
import sys

import cv2
import numpy as np

CAP, OUT = sys.argv[1:3]


def join(parts, scale, x0, y0, W, H, feather=14):
    out, wt = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 1), np.float32)
    for name, x, y in parts:
        a = cv2.imread(f"{CAP}/{name}.png").astype(np.float32)
        h, w = a.shape[:2]
        m = np.float32([[1, 0, (x - x0) * scale], [0, 1, (y - y0) * scale]])
        k = np.minimum(np.minimum(np.arange(w) + 1, np.arange(w)[::-1] + 1)[None, :], np.minimum(np.arange(h) + 1, np.arange(h)[::-1] + 1)[:, None]).astype(np.float32)
        k = np.clip(k / feather, 0.01, 1)
        out += cv2.warpAffine(a * k[..., None], m, (W, H))
        wt += cv2.warpAffine(k, m, (W, H))[..., None]
    return np.clip(out / np.maximum(wt, 1e-3), 0, 255).astype(np.uint8)


# the cockpit
s = 1565 / 756
cp = join([(f"cp_{a}{b}", (216, 948)[a], (0, 325, 647)[b]) for a in (0, 1) for b in (0, 1, 2)], s, 216, 0, round(1488 * s), round(992 * s))
H, W = cp.shape[:2]
# where the windows are: bright, and inside two outlines
k = 1 / 0.62
left = np.float32([(0, 0), (165, 0), (420, 27), (720, 60), (846, 84), (862, 552), (640, 552), (335, 568), (318, 576), (150, 600), (0, 622)]) * k
right = np.float32([(1047, 88), (1092, 78), (1400, 38), (1618, 6), (1640, 14), (1745, 150), (1800, 158), (1920, 142), (1920, 632), (1760, 606), (1565, 580), (1552, 572), (1280, 553), (1017, 553)]) * k
inside = np.zeros((H, W), np.uint8)
for q in (left, right):
    cv2.fillPoly(inside, [np.round(q).astype(np.int32)], 255)
inside = cv2.dilate(inside, np.ones((9, 9), np.uint8))
low = cv2.GaussianBlur(cp, (0, 0), 0.9).min(2).astype(np.float32)
m = np.clip((low - 112) / 46, 0, 1) * (inside > 0)
solid = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(solid)
keep = np.isin(lab, [j for j in range(1, n) if st[j, 4] > 40000]).astype(np.uint8)
keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)) * (inside > 0)
m = np.maximum(m * cv2.dilate(keep, np.ones((5, 5), np.uint8)), cv2.erode(keep, np.ones((7, 7), np.uint8)))
cv2.imwrite(f"{OUT}/scenes/windows.png", (m * 255).astype(np.uint8))
# the middle screen without its numbers and needles
black = np.uint8([9, 10, 9])
for x0, y0, x1, y1 in ((1414, 1526, 1462, 1542), (1586, 1526, 1634, 1543), (1452, 1544, 1510, 1568), (1622, 1544, 1680, 1568), (1500, 1498, 1578, 1514), (1690, 1484, 1720, 1518),
                       (1446, 1588, 1458, 1606), (1612, 1588, 1628, 1606), (1440, 1612, 1492, 1630), (1612, 1612, 1664, 1630), (1444, 1650, 1484, 1668), (1614, 1650, 1656, 1668), (1454, 1684, 1488, 1704), (1626, 1684, 1660, 1704)):
    cp[y0:y1, x0:x1] = black
for cx in (1460, 1630):  # the piece of the dial that went with the needle
    cv2.ellipse(cp, (cx, 1537), (36, 36), 0, 168, 194, (150, 160, 150), 1, cv2.LINE_AA)
cv2.imwrite(f"{OUT}/photos/cockpit.jpg", cp, [1, 93])
# New York from space
s = 1330 / 365
ny = join([("ny_n1", 36, 0), ("ny_n2", 300, 0), ("ny_n3", 600, 0), ("ny_a", 300, 130), ("ny_b", 600, 130), ("ny_c", 300, 330), ("ny_d", 600, 330), ("ny_w1", 36, 236), ("ny_w2", 36, 330)], s, 37.2, 0, round(925 * s), round(578 * s))
cv2.imwrite(f"{OUT}/photos/newyork.jpg", ny, [1, 92])
# single captures, as they came
for a, b, box, q in (("alone_wide", "alone", None, 93), ("alone_close", "alone2", None, 93), ("wings_close", "wings", None, 93), ("ferry_close", "ferry", None, 93), ("ferries_wide", "ferries", None, 93), ("geese", "geese", None, 92),
                     ("lax", "n106us", None, 93), ("feather", "feather", None, 92), ("engine", "engine", None, 92), ("ntsb50", "page50", None, 90), ("ntsb50_foot", "notes50", None, 92), ("ntsb89", "page89", None, 90)):
    cv2.imwrite(f"{OUT}/photos/{b}.jpg", cv2.imread(f"{CAP}/{a}.png"), [1, q])
print(cp.shape, ny.shape)
