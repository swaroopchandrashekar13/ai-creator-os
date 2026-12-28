"""Short 3 of the Key Bridge film: twenty Indian sailors on a ship on which a bridge is blown up. Why does nobody let them off?"""
from __future__ import annotations

from ... import album
from ...kit import ends, word
from ..balloon import tall as upright
from ..titanic import tall as before
from ..tricks import panel as p
from . import board as g
from . import tall
from .tall import NIGHT, SEAT, TOP, WHITE, YELLOW, H, W, banded, bar, big, car, choices, ease, film, mix, night, shades, smooth, under, write

BASED_ON = (p, g, tall, upright, before, album)
TAIL = 1.4
STEEL = "Real photograph: Baltimore County, 10 April 2024"
ROWS = ("It’s safer on board", "They may not go ashore", "The ship needs them")


def full(name: str, cam, i: int, top: int = 600, low: int = 520):
    return shades(p.film(g.photo(name, *cam), i, 0.4), top, low, 0.86)


def steel(T, a, b, i):
    ids = ("r1",)
    n = word("r1", "and") - 0.1
    f = full("bow", mix((1130, 560, 700), (1080, 600, 640), smooth(a, b, T)), i)
    if T < n:
        write(f, "THEY’RE ABOUT TO", W / 2, TOP - 50, 124, WHITE)
        write(f, "BLOW UP THIS STEEL", W / 2, TOP + 80, 124, YELLOW)
    else:
        big(f, T, n, "20 INDIAN SAILORS", TOP - 50, 128, YELLOW)
        big(f, T, word("r1", "still") - 0.1, "ARE STILL ON BOARD", TOP + 80, 118)
    under(f, STEEL, y=1620)
    return f


def ask(T, a, b, i):
    ids = ("r2",)
    o = [word("r2", w, n) - 0.15 for w, n in (("its", 0), ("theyre", 0), ("ship", 0))]
    f = full("bow", mix((1080, 600, 640), (1060, 620, 600), smooth(a, b, T)), i, 620, 900)
    write(f, "WHY DOESN’T", W / 2, TOP - 50, 134, WHITE)
    write(f, "ANYBODY LET THEM OFF?", W / 2, TOP + 80, 104, YELLOW)
    choices(f, T, o, ROWS, 1010, 128, size=80)
    bar(f, T, ends("r2") + 0.1, b - 0.1, 1500, 460)
    under(f, STEEL, y=1620)
    return f


def both(T, a, b, i):
    ids = ("r3",)
    s, h, d = word("r3", "seven") - 0.1, word("r3", "hit") - 0.2, word("r3", "six") - 0.1
    if T < s:
        f = full("bow", (1060, 620, 600), i, 620, 900)
        write(f, "B AND C.", W / 2, TOP + 40, 220, YELLOW)
        choices(f, T, (-9, -9, -9), ROWS, 1010, 128, size=80)
        f[1005:1145] = (f[1005:1145] * 0.35).astype(f.dtype)
        under(f, STEEL, y=1620)
    elif T < h:
        f, _ = night("close", mix((0.58, 0.55, 1.0), (0.54, 0.55, 1.10), smooth(s, h, T)), i, g.lights_out(T, word("r3", "lost") - 0.1))
        big(f, T, s, "SEVEN WEEKS EARLIER", TOP - 10, 118)
        big(f, T, word("r3", "lost") - 0.1, "NO POWER", TOP + 150, 190, YELLOW)
        under(f, NIGHT, y=1560)
    else:
        f = banded("ntsb", *mix((900, 560, 1500), (980, 540, 1200), smooth(h, b, T)), i)
        big(f, T, h, "26 March 2024, Baltimore", TOP + 20, 96)
        big(f, T, d, "Six road workers died.", TOP + 140, 108)
        under(f, "Real photograph: NTSB, 2024", y=1440)
    return f


def home(T, a, b, i):
    ids = ("r4",)
    n, t, k = word("r4", "they") - 0.1, word("r4", "there") - 0.1, word("r4", "somebody") - 0.1
    f = full("wheel", mix((1190, 700, 640), (1330, 700, 600), smooth(a, b, T)), i, 760, 520)
    big(f, T, -9, "THE CREW CAN’T GO HOME", TOP - 60, 104, YELLOW)
    big(f, T, n, "No passes to go ashore", TOP + 70, 92)
    big(f, T, t, "Two investigations", TOP + 180, 92)
    big(f, T, k, "Somebody runs the ship", TOP + 290, 92)
    under(f, "Real photograph: investigators on the Dali. NTSB, 2024", y=1620)
    return f


def below(T, a, b, i):
    ids = ("r5",)
    e = word("r5", "while") - 0.1
    f = full("steel", mix((1130, 560, 700), (1130, 600, 560), smooth(a, b, T)), i)
    big(f, T, -9, "13 MAY 2024", TOP - 40, 140)
    big(f, T, a + 0.2, "They wait below deck,", TOP + 90, 104, YELLOW)
    big(f, T, e, "and the steel is blown up", TOP + 205, 96)
    big(f, T, e + 0.1, "on the bow above them.", TOP + 310, 96)
    under(f, STEEL, y=1620)
    return f


def label(T, a, b, i):
    ids = ("r6",)
    s, t = word("r6", "it") - 0.1, word("r6", "the", 1) - 0.1
    if T < s:
        f, _ = night("behind", mix((0.70, 0.62, 1.05), (0.70, 0.64, 1.2), smooth(a, s, T)), i, g.lights_out(T, word("r6", "lost") - 0.1))
        big(f, T, -9, "WHY DID THE SHIP", TOP - 10, 124)
        big(f, T, a + 0.1, "LOSE ITS POWER?", TOP + 130, 134, YELLOW)
        under(f, NIGHT, y=1560)
    elif T < t:
        im = g.wires("row")
        h, w = im.shape[:2]
        k = smooth(s, s + 1.2, T)
        f, m = p.view(im, (0.5 + 0.162 * k) * w, 0.5 * h, 1.0 + 0.25 * k)
        f = shades(p.film(f, i, 0.35), 560, 300, 0.85)
        p.ring(f, *p.seen(m, (0.662 * w, 0.60 * h)), 235, YELLOW, 14, ease(s + 0.8, s + 1.4, T))
        big(f, T, s, "ONE SMALL LABEL", TOP - 10, 132)
        big(f, T, word("r6", "one", 1) - 0.1, "ON ONE WIRE", TOP + 135, 150, YELLOW)
        under(f, tall.WIRE, y=1620)
    else:
        f, _ = car(20 + (T - t), i, mix((0.60, 0.50, 1.0), (0.66, 0.50, 1.05), smooth(t, b, T)), T, blink=1.0, lit=0.0, card=0.0)
        big(f, T, word("r6", "youll") - 0.1, "AND YOU", TOP - 10, 130)
        big(f, T, word("r6", "youll"), "HAVE TO DECIDE", TOP + 135, 150, YELLOW)
        film(f, T, t + 0.3)
        under(f, SEAT, y=1560)
    return f


SHOTS = [("r1", 0.05, steel), ("r2", 0.12, ask), ("r3", 0.12, both), ("r4", 0.15, home), ("r5", 0.20, below), ("r6", 0.20, label)]
__all__ = ["H", "SHOTS", "TAIL"]
