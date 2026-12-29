"""Short 1 of the Key Bridge film: one pillar goes. How much of the bridge falls? The viewer guesses, and then the model shows it."""
from __future__ import annotations

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from . import board as g
from . import tall
from .tall import GREEN, MODEL, RED, SEAT, SLOW, TOP, WHITE, YELLOW, H, W, banded, bar, big, box, car, choices, ease, film, first, mix, model, smooth, under, write

BASED_ON = (p, g, tall, upright, before, album)
TAIL = 1.4
ROWS = ("the part next to it", "half of the bridge", "ALL of it")
AGAIN, SLOWER = 2.95, 0.75  # the second time we see it from the moment when the pillar is gone
NEAR, FAR = (1000, 560, 640), (940, 560, 560)
STANDS = 1.9  # the ship waits here, so many seconds into the model's film, until the viewer has decided


def guess(T, a, b, i):
    ids = ("m1",)
    o, n = [word("m1", w) - 0.12 for w in ("only", "half", "all")], word("m1", "one") - 0.1
    if T < n:
        f = first("oak", mix(NEAR, FAR, smooth(a - 0.5, n + 0.3, T)), i, "Real photograph: the bridge from the bow of a warship, US Navy, 2014")
        write(f, "A SHIP IS ABOUT TO", W / 2, TOP - 40, 122, WHITE)
        write(f, "KNOCK OUT A PILLAR", W / 2, TOP + 95, 122, YELLOW)
        return f
    k = smooth(n + 0.2, n + 1.8, T)
    f = model("tall-big", STANDS * (1 - (1 - min(1.0, (T - n) / 2.4)) ** 2), i, 1.0 + 0.06 * smooth(0, b, T), (0.5, 0.45), 620)
    write(f, "ONE PILLAR GOES.", W / 2, TOP - 40, 130, WHITE)
    write(f, "HOW MUCH FALLS?", W / 2, TOP + 110, 150, YELLOW)
    x, y = 0.605 * W, 0.555 * H
    p.arrow(f, (x + 210, y - 250), (x + 34, y - 60), RED, 13, k, -0.12, 44, k)
    choices(f, T, o, ROWS, 1206, 112, x0=40, x1=690, size=68)
    bar(f, T, ends("m1") + 0.1, b - 0.1, 1618, 325, 365)
    under(f, MODEL, y=1712)
    return f


def small(T, a, b, i):
    ids = ("m2",)
    h, n = word("m2", "happened"), word("m2", "hardly") - 0.1
    f = model("tall-small", 2.4 + (T - h), i)
    big(f, T, -9, "1980: A SMALL SHIP", TOP - 30, 118)
    big(f, T, n, "HARDLY ANY DAMAGE", TOP + 105, 124, GREEN)
    under(f, MODEL, y=1712)
    return f


def fall(T, a, b, i):
    """Ten times as much, and then no words at all."""
    ids = ("m3",)
    h = ends("m3") + 0.75
    f = model("tall-big", max(0.0, 2.4 + (T - h)), i, 1.0, (0.5, 0.5), 620 if T < h + 0.4 else 260)
    al = 1 - ease(h + 0.2, h + 0.5, T)
    if al > 0:
        write(f, "THIS ONE IS", W / 2, TOP - 60, 110, WHITE, al)
        write(f, "10 × AS BIG", W / 2, TOP + 80, 170, YELLOW, al)
        for j, (s, t) in enumerate((("WEIGHT", word("m3", "weight") - 0.1), ("ENERGY", word("m3", "energy") - 0.1))):
            y, k = TOP + 150 + 72 * j, smooth(t - 0.4, t + 0.4, T)
            q = al * ease(t - 0.5, t - 0.3, T)
            write(f, s, 70, y + 24, 66, WHITE, q, "l")
            box(f, 300, y - 24, 366, y - 2, GREEN, 0.95 * q, 6)
            box(f, 300, y + 6, 366 + 594 * k, y + 30, RED, 0.95 * q, 6)
    under(f, MODEL, y=1712)
    return f


def answer(T, a, b, i):
    ids = ("m4",)
    o, t = word("m4", "one") - 0.1, word("m4", "take") - 0.1
    if T < o:
        f = model("tall-big", 9.5, i, 1.05)
        big(f, T, -9, "C: ALL OF IT", TOP + 60, 210, YELLOW)
    elif T < t:
        f = model("tall-big", 0.6, i, 1.0 + 0.05 * smooth(o, t, T))
        big(f, T, o, "ONE SINGLE PIECE", TOP - 10, 140)
        big(f, T, o + 0.1, "OF STEEL", TOP + 140, 160, YELLOW)
    else:
        f = model("tall-big", AGAIN + (T - t) * SLOWER, i, 1.05)
        big(f, T, t, "Take one pillar away,", TOP - 10, 104)
        big(f, T, word("m4", "others") - 0.2, "the rest can’t hold it.", TOP + 110, 104, YELLOW)
    if T < t:
        under(f, MODEL, y=1712)
    else:
        under(f, SLOW, y=1712)
    return f


def real(T, a, b, i):
    ids = ("m5",)
    n = word("m5", "and") - 0.1
    if T < n:
        f = banded("ntsb", *mix((900, 560, 1450), (960, 540, 1250), smooth(a, n, T)), i)
        big(f, T, -9, "THE REAL ONE:", TOP - 10, 116)
        big(f, T, word("m5", "key") - 0.1, "KEY BRIDGE,", TOP + 120, 140, YELLOW)
        big(f, T, word("m5", "key") - 0.05, "BALTIMORE", TOP + 250, 140, YELLOW)
        under(f, "Real photograph: NTSB, 2024", y=1440)
        return f
    f, _ = car(20 + (T - n), i, mix((0.60, 0.50, 1.0), (0.66, 0.50, 1.05), smooth(n, b, T)), T, blink=1.0, lit=0.0, card=0.0)
    s = word("m5", "seventy") - 0.1
    big(f, T, n, "YOU GET", TOP - 60, 120)
    big(f, T, s, "76 SECONDS", TOP + 100, 200, YELLOW)
    big(f, T, word("m5", "clear") - 0.1, "TO CLEAR IT", TOP + 230, 120)
    film(f, T, n + 0.5)
    under(f, SEAT, y=1560)
    return f


SHOTS = [("m1", 0.05, guess), ("m2", 0.12, small), ("m3", 0.12, fall), ("m4", 0.20, answer), ("m5", 0.12, real)]
__all__ = ["SHOTS", "TAIL", "starts"]
