"""Short 2, LISTEN, shot by shot. It leans on the film: the same recording, the same words, the same two aeroplanes."""
from __future__ import annotations

import math

import numpy as np

from ...kit import clamp, ends, starts, word
from . import panel, shots, tall
from .panel import GREEN, GREY, IVORY, LABEL, RED, WHITE, YELLOW, dark, dim, ease, film, line, ring, seen, sky, width, write
from .shots import CHUNKS, aeroplane, on_air, room
from .tall import H, TOP, W, camera, choose, outro, say, tag, under

BASED_ON = (panel, shots, tall)
TAIL = 0.5
AMBER = (0.10, 0.62, 1.0)


def listen(T, a, b, i):
    ids = ("x1", "x2")
    p, s = room("radiotall"), on_air(T, "x2")
    n = next((c for c in CHUNKS if c[1] <= s < c[2]), None)
    f = p.lit(call=1.0 if s >= 0 else 0.0)
    p.display(f, "freq", "DELHI", AMBER)
    p.display(f, "sel", "? ? ?", (0.60, 0.95, 0.60), 0.66, 0.55 + 0.25 * math.sin(T * 3))
    k = ease(ends("x2") - 0.4, ends("x2") + 0.5, T)
    f, m = camera(p, f, T, 1.0 + 0.08 * k, 0, -0.03 * p.h * k)
    f = film(f, i)
    say(f, T, 0, word("x1", "you") - 0.05, "JUST LISTEN.", TOP - 40, 150, YELLOW)
    say(f, T, word("x1", "you") - 0.05, starts("x2") - 0.05, "Remember 1 number.", TOP - 40, 118)
    say(f, T, starts("x2") - 0.05, word("x2", "its") - 0.05, "You’re flying to Delhi.", TOP - 40, 104)
    say(f, T, word("x2", "its") - 0.05, word("x2", "and") - 0.05, "It’s dark.", TOP - 40, 118)
    say(f, T, word("x2", "and") - 0.05, ends("x2") + 0.25, "The controller calls.", TOP - 40, 104)
    if n:
        size = min(118, 118 * 960 / width(n[0], 118))
        write(f, n[0], W / 2, TOP - 40, size, IVORY, ease(n[1], n[1] + 0.10, s))
        x, y = seen(m, p.middle("call"))
        for j in range(3):
            r = 40 + ((T * 1.6 + j / 3) % 1) * 150
            ring(f, x, y, r, AMBER, 5, 1.0, 0.5 * (1 - (r - 40) / 150), 3 + j)
    tag(f, "Reconstruction", 1298)
    return f


def ask(T, a, b, i):
    p = room("radiotall")
    f = p.lit()
    p.display(f, "freq", "DELHI", AMBER)
    p.display(f, "sel", "? ? ?", (0.60, 0.95, 0.60), 0.66)
    f, _ = camera(p, f, T)
    f = film(f, i)
    t = word("b2", "one") - 0.05
    if T < t:
        f = dim(f, 0.40)
        say(f, T, starts("b2") - 0.05, word("b2", "how") - 0.05, "QUICK!", 900, 230, YELLOW)
        say(f, T, word("b2", "how") - 0.05, t, "How high", 840, 170)
        say(f, T, word("b2", "how") - 0.05, t, "should you fly?", 1000, 150)
    else:
        f = choose(f, T, t, "150", "140", title=("How high", "should you fly?"), sec=b - t - 0.6)
    tag(f, "Reconstruction", 1298)
    return f


def meeting(T, a, b, i):
    ids = ("b3",)
    t, u, v = word("b3", "one", 1) - 0.15, word("b3", "and") + 0.1, word("b3", "into") + 0.12
    if T < t:
        p = room("radiotall")
        f = p.lit()
        p.display(f, "sel", "15 000", (0.45, 0.95, 0.50), 0.62)
        f, _ = camera(p, f, T)
        f = choose(film(f, i), T, -1, "150", "140", 0, starts("b3") + 0.1, title=("How high", "should you fly?"))
        tag(f, "Reconstruction", 1298)
        return f
    if T >= v:
        return np.zeros((H, W, 3), np.uint8)
    f = film(sky(), i, 0.4)
    hi, lo = 760, 1130
    for y, s, n, x, yy, an in ((hi, "150", "15,000 feet", W - 50, hi - 20, "r"), (lo, "140", "14,000 feet", 50, lo + 140, "l")):
        line(f, [(50, y + 42), (W - 50, y + 42)], (0.36, 0.32, 0.28), 3)
        write(f, s, x - (240 if an == "r" else 0), yy, 92, WHITE, an=an)
        write(f, n, x + (0 if an == "r" else 165), yy - 6, 36, GREY, an=an, face=LABEL)
    q, k = clamp((T - t) / (v - t)), ease(u, v, T)
    aeroplane(f, W - 160 - 300 * q, lo, 330, 0, (0.55, 0.62, 0.98), left=True)
    write(f, "the other plane", W - 50, lo + 130, 54, (0.60, 0.68, 1.0), an="r")
    y = hi + (lo - hi) * k**1.3
    aeroplane(f, 215 + 150 * q, y, 330, -9 * math.sin(math.pi * clamp(k * 1.05)), WHITE)
    write(f, "you", 215 + 150 * q, y - 74, 66, YELLOW)
    say(f, T, starts("b3") - 0.05, word("b3", "and") - 0.05, "140 was the other plane.", 430, 96)
    say(f, T, word("b3", "and") - 0.05, 99, "You’ve flown into it.", 430, 110, YELLOW)
    return f


SAID = ("Maintain 150.", "Identified traffic 12 o’clock,", "reciprocal, Saudia Boeing 747,", "14 miles. Report in sight.", "Traffic in 13 miles,", "level 140.")


def tape(T, a, b, i):
    f = film(dark(), i, 0.4)
    write(f, "The words on the real tape", W / 2, 250, 74, WHITE, ease(0, 0.2, T))
    write(f, "Delhi, 12 November 1996", W / 2, 340, 58, YELLOW, ease(word("b4", "twelfth") - 0.4, word("b4", "twelfth") - 0.1, T))
    at = {}
    for j, s in enumerate(SAID):
        y = 480 + 86 * j + (30 if j > 3 else 0)
        write(f, s, 100, y, 68, IVORY, ease(0.1 + 0.1 * j, 0.3 + 0.1 * j, T), "l")
        for n in ("150", "140"):
            if n in s:
                at[n] = (100 + width(s[: s.index(n)], 68) + width(n, 68) / 2, y - 24)
    t0, t1, t2 = word("b4", "crew"), word("b4", "and"), word("b4", "down")
    ring(f, *at["150"], 70, GREEN, 8, ease(t0 + 0.7, t0 + 1.2, T))
    ring(f, *at["140"], 70, RED, 8, ease(word("b4", "one", 1) - 0.1, word("b4", "one", 1) + 0.4, T))
    x0, x1, y0, y1 = 250, 980, 1190, 1380
    g = ease(t0 - 0.5, t0, T)
    for y, s in ((y0, "150"), (y1, "140")):
        line(f, [(x0, y), (x1, y)], (0.40, 0.40, 0.40), 2, g)
        write(f, s, x0 - 24, y + 22, 62, WHITE, g, "r")
    q = max(0.0, 0.50 * ease(t0, t0 + 1.7, T) + 0.18 * ease(t0 + 1.7, t1 + 0.2, T) + 0.32 * ease(t2 - 0.2, t2 + 1.2, T))
    p = np.float32([(x0 + 10, y0 - 120), (x0 + 220, y0 - 20), (x0 + 300, y0), (x0 + 460, y0), (x0 + 520, y0 + 20), (x0 + 690, y1)])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] / np.sum(np.hypot(*np.diff(p, axis=0).T))
    if q > 0.01:
        c = np.stack([np.interp(np.linspace(0, q, 60), d, p[:, j]) for j in (0, 1)], 1)
        line(f, c, YELLOW, 8)
        aeroplane(f, *c[-1], 150, -12 if q < 0.45 or q > 0.72 else 0, WHITE)
    under(f, "As released the next day (UPI). The height is a sketch", y=1490, size=30)
    return f


def dadri(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    write(f, "349", W / 2, 860, 330, WHITE, ease(starts("b5"), starts("b5") + 0.5, T))
    k = ease(word("b5", "people"), word("b5", "people") + 0.4, T)
    write(f, "people died near Charkhi Dadri,", W / 2, 990, 74, WHITE, k)
    write(f, "west of Delhi.", W / 2, 1076, 74, WHITE, k)
    return f


def back(T, a, b, i):
    p, t = room("radiotall"), word("b8", "say") - 0.05
    f = p.lit(call=1.0 if T > t else 0.0)
    p.display(f, "freq", "DELHI", AMBER)
    p.display(f, "sel", "15 000", (0.45, 0.95, 0.50), 0.62, ease(t, t + 0.3, T))
    f, _ = camera(p, f, T, 1.03)
    f = dim(film(f, i), 0.40)
    say(f, T, starts("b8") - 0.05, t, "Before you act", 840, 140)
    say(f, T, starts("b8") - 0.05, t, "on a number,", 990, 140)
    say(f, T, t, 99, "SAY IT BACK.", 940, 180, YELLOW)
    tag(f, "Reconstruction", 1298)
    return f


SHOTS = [("x1", 0.06, listen), ("b2", 0.10, ask), ("b3", 0.12, meeting), ("b4", 0.20, tape), ("b5", 0.15, dadri), ("b8", 0.20, back), ("y1", 0.15, outro)]
