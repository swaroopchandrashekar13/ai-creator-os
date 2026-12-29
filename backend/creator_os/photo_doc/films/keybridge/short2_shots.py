"""Short 2 of the Key Bridge film: one of these wires is wrong. The viewer has six seconds to find it, and the answer needs no words."""
from __future__ import annotations

import cv2

from ... import album
from ...kit import ends, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from . import board as g
from . import tall
from .tall import GREEN, NIGHT, RED, SEAT, TOP, WHITE, WIRE, YELLOW, H, W, banded, bar, big, car, ease, film, first, mix, night, shades, smooth, under, write

BASED_ON = (p, g, tall, upright, before, album)
TAIL = 1.4
WRONG = (0.671, 0.575)  # where the wrong one is on the wall, as shares of the picture


def wall(cam, i: int, top: int = 560, low: int = 420):
    f, m = p.view(g.wires("wall"), cam[0] * g.wires("wall").shape[1], cam[1] * g.wires("wall").shape[0], cam[2])
    return shades(p.film(f, i, 0.35), top, low, 0.90), m


def search(T, a, b, i):
    ids = ("q1",)
    n = word("q1", "shut") - 0.1
    if T < n:
        f = first("ntsb", mix((1000, 560, 620), (960, 560, 540), smooth(a - 0.5, n + 0.3, T)), i, "Real photograph: NTSB, Baltimore, 2024")
        write(f, "ONE OF THE WIRES", W / 2, TOP - 50, 126, WHITE)
        write(f, "ON THIS SHIP ...", W / 2, TOP + 85, 132, YELLOW)
        return f
    f, _ = wall((0.5, 0.52, 1.0 + 0.03 * T / b), i, 620)
    write(f, "ONE OF THESE WIRES", W / 2, TOP - 50, 122, WHITE)
    write(f, "SHUT DOWN A SHIP", W / 2, TOP + 80, 132, YELLOW)
    big(f, T, word("q1", "can") - 0.1, "FIND IT.", 1560, 170, YELLOW)
    bar(f, T, ends("q1") + 0.1, b - 0.05, 1610, 440)
    under(f, WIRE, y=1690)
    return f


def this(T, a, b, i):
    ids = ("q2",)
    k = smooth(a + 0.5, a + 1.5, T)
    f, m = wall(mix((0.5, 0.52, 1.03), (*WRONG, 2.1), k), i, 520)
    h, w = g.wires("wall").shape[:2]
    x, y = p.seen(m, (WRONG[0] * w, WRONG[1] * h))
    p.ring(f, x, y, 118 + 90 * k, YELLOW, 14, ease(word("q2", "its") - 0.1, word("q2", "its") + 0.45, T))
    big(f, T, -9, "THIS ONE.", TOP + 40, 200, YELLOW)
    under(f, WIRE, y=1690)
    return f


def why(T, a, b, i):
    ids = ("q3",)
    n, s = word("q3", "here") - 0.1, word("q3", "so") - 0.1
    if T < s:
        im = g.wires("row")
        h, w = im.shape[:2]
        k = smooth(n - 0.3, n + 0.7, T)
        f, m = p.view(im, (0.40 + 0.262 * k) * w, 0.5 * h, 1.0 + 0.25 * k)
        f = shades(p.film(f, i, 0.35), 560, 300, 0.85)
        if T < n:
            big(f, T, -9, "All the others:", TOP - 20, 116)
            big(f, T, word("q3", "blue") - 0.15, "BLUE COLLAR", TOP + 130, 170, (1.0, 0.50, 0.18))
        else:
            big(f, T, n, "Here: the label", TOP - 20, 116)
            big(f, T, word("q3", "sits") - 0.1, "COVERS IT", TOP + 130, 170, YELLOW)
    else:
        im = g.wires("cut")
        h, w = im.shape[:2]
        f = shades(p.film(g.close_up(cut(im), 0.5, 0.5, 1.0 + 0.07 * smooth(s, b, T)), i, 0.35), 760, 620, 0.97)
        big(f, T, s, "So it never went", TOP - 20, 116)
        big(f, T, s + 0.1, "ALL THE WAY IN", TOP + 120, 160, YELLOW)
        write(f, "RIGHT", 270, 1560, 120, GREEN, ease(s, s + 0.2, T))
        write(f, "WRONG", 810, 1560, 120, RED, ease(s + 0.2, s + 0.4, T))
    under(f, WIRE, y=1690)
    return f


def cut(im):
    """The two opened blocks, moved together so that both fit into an upright picture."""
    h, w = im.shape[:2]
    k = H / h
    half = round(W / 2 / k)
    one, two = round(CUT[0] * w), round(CUT[1] * w)
    f = cv2.hconcat([im[:, one - half // 2 : one - half // 2 + half], im[:, two - half // 2 : two - half // 2 + half]])
    return cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)


CUT = (0.373, 0.628)


def dark(T, a, b, i):
    ids = ("q4",)
    o = word("q4", "whole") - 0.1
    f, _ = night("bow", mix((0.63, 0.55, 1.0), (0.63, 0.56, 1.12), smooth(a, b, T)), i, g.lights_out(T, o))
    big(f, T, -9, "26 MARCH 2024", TOP - 10, 130)
    big(f, T, o, "THE WHOLE SHIP", TOP + 130, 140, YELLOW)
    big(f, T, o + 0.1, "GOES DARK", TOP + 270, 150, YELLOW)
    under(f, NIGHT, y=1560)
    return f


def hit(T, a, b, i):
    ids = ("q5",)
    f = banded("ntsb", *mix((900, 560, 1500), (980, 540, 1250), smooth(a, b, T)), i)
    big(f, T, -9, "4 minutes later:", TOP + 10, 120)
    big(f, T, word("q5", "key") - 0.1, "the Key Bridge, Baltimore", TOP + 140, 96, YELLOW)
    big(f, T, word("q5", "six") - 0.1, "Six people died.", 1540, 110)
    under(f, "Real photograph: NTSB, 2024", y=1440)
    return f


def thousands(T, a, b, i):
    ids = ("q6",)
    f, _ = wall((0.5, 0.52, 1.5 - 0.5 * smooth(a, b, T)), i, 560)
    big(f, T, -9, "THOUSANDS OF WIRES.", TOP - 20, 118)
    big(f, T, word("q6", "nobody") - 0.1, "NOBODY NOTICED", TOP + 120, 146, YELLOW)
    big(f, T, word("q6", "one") - 0.1, "THIS ONE.", TOP + 270, 146, YELLOW)
    under(f, WIRE, y=1690)
    return f


def more(T, a, b, i):
    ids = ("q7",)
    m_ = word("q7", "youll") - 0.1
    f, _ = car(20 + (T - a), i, mix((0.60, 0.50, 1.0), (0.66, 0.50, 1.05), smooth(a, b, T)), T, blink=1.0, lit=0.0, card=0.0)
    big(f, T, -9, "There’s something else", TOP - 10, 100)
    big(f, T, a + 0.1, "about that night.", TOP + 105, 100)
    big(f, T, m_, "WILL YOU MISS IT?", TOP + 260, 136, YELLOW)
    film(f, T, word("q7", "full") - 0.4)
    under(f, SEAT, y=1560)
    return f


SHOTS = [("q1", 0.05, search), ("q2", 0.10, this), ("q3", 0.12, why), ("q4", 0.20, dark), ("q5", 0.12, hit), ("q6", 0.20, thousands), ("q7", 0.12, more)]
