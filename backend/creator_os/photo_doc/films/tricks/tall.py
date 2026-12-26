"""What Shorts 2 to 5 of this film share: the same rooms, upright, and words where YouTube leaves room for them (nothing important below
1,500 pixels, where the title of the Short stands, or at the right edge below 900, where its buttons are)."""
from __future__ import annotations

import cv2
import numpy as np

from ...kit import clamp, starts, word
from .panel import GREEN, GREY, LABEL, PAGE, WHITE, YELLOW, arrow, box, dim, ease, film, paper, ring, seen, sheet, sway, view, width, write
from .shots import room

W, H = 1080, 1920
TOP, LOW = 300, 1392  # where words stand


def say(f, T, a, b, s, y=TOP, size=104, col=WHITE) -> None:
    """Words from a to b, in the middle, with a small push."""
    if a <= T < b:
        k = ease(a, a + 0.13, T)
        write(f, s, W / 2, y, size, col, min(1.0, 0.25 + k), scale=0.95 + 0.05 * k)


def under(f, s, al=1.0, y=1470, size=32, plate=False) -> None:
    """Where a picture comes from. On a busy photograph it needs something dark behind it."""
    if plate:
        w = width(s, size, LABEL) / 2 + 22
        box(f, W / 2 - w, y - size - 4, W / 2 + w, y + 15, (0.03, 0.03, 0.03), 0.62 * al, 12)
    write(f, s, W / 2, y, size, GREY, 0.92 * al, face=LABEL, shadow=0.85)


def tag(f, s, y, al=1.0) -> None:
    """What the picture is, small, on a place of the panel where nothing else stands."""
    write(f, s, W / 2, y, 28, GREY, 0.75 * al, face=LABEL, shadow=0.85)


def camera(p, f, T, zoom=1.0, dx=0.0, dy=0.0, turn=0.0, calm=1.0):
    sx, sy = sway(T, calm)
    return view(f, p.w / 2 + dx + sx, p.h / 2 + dy + sy, zoom, turn)


def strips(f, T, page, pieces, y, scale=2.2, gap=104) -> None:
    """Words cut out of a printed page, one piece under the other: (left, top, right, bottom, when), in pixels of the photograph."""
    h, w = PAGE[page]
    for j, (x0, y0, x1, y1, t) in enumerate(pieces):
        k = ease(t, t + 0.18, T)
        if k > 0:
            im = sheet(page, round((x1 - x0) * scale), (x0 / w, y0 / h, x1 / w, y1 / h))
            paper(f, im, W / 2, y + j * gap + 16 * (1 - k), [(8, 6, im.shape[1] - 8, im.shape[0] - 6, ease(t + 0.15, t + 0.55, T))], (-0.9, 0.7, -0.4, 0.8)[j % 4], k)


def choose(f, T, t0, left, right, answer=None, at=1e9, sec=3.0, y=960, title=("",)) -> np.ndarray:
    """Two answers, one above the other, and a line that gets shorter while the viewer decides."""
    k = ease(t0, t0 + 0.25, T)
    f = dim(f, 0.62 * k)
    for j, s in enumerate(title):
        write(f, s, W / 2, y - 330 + 118 * (j - len(title) + 1), 108, WHITE, k)
    for j, s in enumerate((left, right)):
        good, done = answer == j, T >= at
        col = GREEN if done and good else (0.42, 0.42, 0.42) if done else WHITE
        yy = y - 120 + 270 * j
        box(f, 220, yy - 112, 860, yy + 112, (0.07, 0.065, 0.06), 0.88 * k, 30, tuple(q * k for q in col), 7)
        write(f, s, W / 2, yy + 52, 156, col, k, shadow=0)
    left_ = clamp(1 - (T - t0 - 0.3) / sec)
    if T < at and k > 0.5:
        box(f, 220, y + 320, 860, y + 334, (0.30, 0.30, 0.30), 0.8 * k, 7)
        if left_ > 0.02:
            box(f, 220, y + 320, 220 + 640 * left_, y + 334, YELLOW, k, 7)
    return f


def outro(T, a, b, i):
    """The six lamps: this was one of them."""
    ids = ("y1",)
    p, t = room("scoretall"), word("y1", "how") - 0.05
    f = p.lit(**{f"s{j + 1}": 0.62 * (ease(0.10 + 0.13 * j, 0.20 + 0.13 * j, T) if j < 5 else 1.0) for j in range(6)})
    f, m = camera(p, f, T, 1.0 + 0.03 * T / b)
    f = film(f, i)
    tag(f, "Reconstruction", 1206)
    say(f, T, starts("y1") - 0.05, t, "The full video has 6 of these.", TOP - 60, 86)
    say(f, T, t, 99, "How many will get you?", TOP - 60, 104, YELLOW)
    x, y = seen(m, p.middle("s6"))
    ring(f, x, y, 118, YELLOW, 10, ease(t + 0.3, t + 0.8, T))
    write(f, "Full video:", W / 2, 1318, 92, WHITE, ease(0.4, 0.7, T))
    write(f, "tap the link below", W / 2, 1414, 92, WHITE, ease(0.4, 0.7, T))
    arrow(f, (W / 2, 1448), (W / 2, 1548 + 8 * np.sin(T * 5)), YELLOW, 11, ease(0.7, 1.0, T), 0.0, 34)
    return f
