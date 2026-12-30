"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Rain is always there when we stand on the dam, and it is gone when we stand in front of the radio. The gate hammers in the rhythm that the simulation found, and every bag
lands when the simulation throws it. While she speaks everything stays about 20 dB under her. After the word "unknown" there is nothing."""
from __future__ import annotations

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..oroville.score import flow
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing, relay
from . import board as g
from .shots import _alone, _race


def rainfall(m, a, b, k=0.20, seed=3):
    """Rain on wet earth, with single drops near by."""
    L = b - a
    s = lin([(0, 0), (min(0.7, L / 3), 1), (L - min(0.7, L / 3), 1), (L, 0)])
    m.add(water(L, s, seed, 1300, 7200), a, k, wet=0.12)
    m.add(stones(L, lambda t: 26 * s(t) + 1, 0.55, seed + 1), a, 0.55 * k, wet=0.15)


def sand(m, a, b, shape, k=0.16, seed=11):
    """Grains that run: a hiss, and the small knocks of the bigger ones."""
    L = b - a
    m.add(water(L, lin([*shape, (L, 0)]), seed, 1500, 6800), a, k, wet=0.05)
    m.add(stones(L, lambda t: 1 + 130 * lin([*shape, (L, 0)])(t), 0.7, seed + 1), a, 0.8 * k, wet=0.08)


def clunk_(m, t, k=0.40, low=84.0, seed=1, pan=0.0):
    """A stone, or a bag of earth, that comes down."""
    n = int(0.34 * SR)
    x = np.arange(n) / SR
    q = np.random.default_rng(seed).standard_normal(n)
    y = np.sin(2 * np.pi * low * x * (1 - 0.25 * x)) * np.exp(-x / 0.075) + 0.8 * bp(q, 90, 900) * np.exp(-x / 0.05)
    m.add(at_level(y, k), t, 1, pan, 0.18)


def links(m, t, k=0.12, seed=1):
    """A chain that moves: a few links against each other."""
    r = np.random.default_rng(seed)
    for j in range(5):
        n = int(0.25 * SR)
        x = np.arange(n) / SR
        f = r.uniform(1500, 2900)
        y = sum(np.sin(2 * np.pi * f * q * x) * np.exp(-x / d) for q, d in ((1.0, 0.05), (1.47, 0.03), (2.09, 0.022), (2.9, 0.015)))
        m.add(at_level(y, k * r.uniform(0.5, 1)), t + 0.09 * j + r.uniform(0, 0.05), 1, r.uniform(-0.3, 0.3), 0.35)


def ticks(m, a, b, every=1.0, k=0.17, low=True):
    j = 0
    while a + j * every < b:
        m.add(tick(low), a + j * every, k, 0, 0.3)
        j += 1


def hammering(m, a, b, t0, k=0.42):
    """The water behind the half-open gate: its rush swells and drops with the pressure on the roof, and every peak is a blow."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    _, press, per = g._gate("half")
    i = np.clip(((t0 + t[::240]) * per).astype(int), 0, len(press) - 1)
    q = (press[i] - press.mean()) / (press.std() + 1e-9)
    e = np.interp(t, t[::240], np.clip(0.55 + 0.35 * q, 0.05, 1.8))
    fade = np.clip(np.minimum(t / 0.05, (t[-1] - t) / 0.05), 0, 1)
    r = np.random.default_rng(5)
    m.add(at_level(bp(r.standard_normal(n), 220, 2600) * e * fade, 0.16), a, 1, 0, 0.10)
    m.add(at_level(bp(r.standard_normal(n), 40, 190) * e**2 * fade, k), a, 1, 0, 0.16)
    last = -1.0
    for j in range(1, len(q) - 1):
        s = j * 240 / SR
        if q[j] > 0.9 and q[j] >= q[j - 1] and q[j] > q[j + 1] and s - last > 0.16 and s < b - a - 0.2:
            clunk_(m, a + s, 0.9 * k, 62 + 9 * (j % 3), j)
            last = s


def smooth_water(m, a, b, k=0.15, seed=31, lo=260, hi=2200):
    flow(m, a, b, ((0, 0), (0.06, 1), (b - a - 0.08, 1)), k, seed, 0.35)


def howling(m, a, b, k=0.20):
    """An old tap that is half open: a washer that flutters makes the whole pipe sing."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(8)
    f = 196 * (1 + 0.035 * np.sin(2 * np.pi * 1.7 * t) + 0.02 * np.cumsum(r.standard_normal(n)) / SR**0.5)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(c * np.sin(q * ph + q) for q, c in ((1, 0.8), (2, 1.0), (3, 0.75), (4, 0.5), (5, 0.42), (7, 0.2)))
    y = y * (0.65 + 0.35 * np.sign(np.sin(2 * np.pi * 23 * t))) + 1.1 * bp(r.standard_normal(n), 700, 5200) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    m.add(at_level(np.tanh(1.2 * y) * np.clip(np.minimum(t / 0.04, (t[-1] - t) / 0.03), 0, 1), k), a, 1, 0, 0.22)


def set_on_shelf(m, a, b, k=0.05):
    """The radio is on and says nothing useful: a hum, and the air between two stations."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    fade = np.clip(np.minimum(t / 0.3, (t[-1] - t) / 0.3), 0, 1)
    r = np.random.default_rng(12)
    x = 0.5 * np.sin(2 * np.pi * 100 * t) + 0.25 * np.sin(2 * np.pi * 200 * t + 1) + 0.9 * bp(r.standard_normal(n), 400, 2600) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.23 * t))
    m.add(at_level(x * fade, k), a, 1, -0.15, 0.25)


def telephone(m, t, k=0.20):
    """Two rings of an old telephone, from the next room."""
    for j in range(2):
        n = int(0.42 * SR)
        x = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f * x) for f in (1030, 1380, 2210)) * (0.35 + 0.65 * (np.sin(2 * np.pi * 21 * x) > 0)) * np.minimum(1, x / 0.004) * np.minimum(1, (x[-1] - x) / 0.09)
        m.add(at_level(bp(y, 300, 3000), k), t + 0.62 * j, 1, 0.45, 0.45)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    alone, bags = g.RUNS["alone"], g.RUNS["bags"]
    # on the dam
    cut = word("o1", "and") - 0.12
    rainfall(m, 0.0, cut + 0.1, 0.24)
    m.add(rumble(3.4, lin([(0, 0.3), (0.5, 1), (2.0, 0.5), (3.4, 0)]), 26, 90, 4), 0.0, 0.30, wet=0.1)
    sand(m, 0.3, cut, ((0, 0), (0.6, 0.7), (cut - 0.6, 0.5)), 0.09, 5)
    air(m, cut - 0.1, a1("sinking") + 0.15, 0.16, 80, 420, 5)
    rainfall(m, a0("choice") - 0.1, a1("choice") + 0.15, 0.20, 6)
    for j, w in enumerate(("fight", "wake")):
        put(m, word("c1", w) - 0.45, 3 + j, 0.42)
    e = ends("c1") + 0.1
    ticks(m, e, a1("choice") - 0.2)
    # the dam of grains
    put(m, word("e1", "inside") - 0.2, 5, 0.34)
    n = word("e1", "out") - 0.25
    sand(m, n, a1("inside"), ((0, 0.6), (1.2, 0.15), (2.0, 0.05)), 0.10, 9)
    put(m, word("e1", "tunnel") - 0.2, 7, 0.36)
    t = word("e2", "falls") + 0.30
    clunk_(m, t, 0.72, 70, 2)
    clunk_(m, t + 0.16, 0.30, 110, 3)
    m.add(stones(1.0, lambda s: 300 * np.exp(-s / 0.25), 1.3, 14), t, 0.35, wet=0.2)
    L = a1("falls") - t
    sand(m, t, a1("falls"), ((0, 0.2), (1.8, 0.55), (4.0, 1.0), (L - 0.4, 1.0)), 0.20, 15)
    put(m, word("g1", "lake") - 0.35, 9, 0.36)
    # three gates
    air(m, a0("chains") - 0.1, a1("chains") + 0.1, 0.14, 90, 500, 17)
    links(m, word("h1", "chains") - 0.2, 0.17, 3)
    links(m, a0("chains") + 0.6, 0.07, 4)
    for j, w in enumerate(("closed", "half", "wide")):
        put(m, word("h2", w) - 0.15, 10 + j, 0.42)
    ticks(m, ends("h2") + 0.1, a1("three") - 0.2)
    hammering(m, a0("half"), a1("half"), 0.4, 0.44)
    links(m, a0("half") + 0.4, 0.10, 6)
    o, h = word("h4", "wide") - 0.15, word("h4", "half") - 0.15
    air(m, a0("why"), o, 0.09, 80, 300, 19)
    smooth_water(m, o, h, 0.16)
    hammering(m, h, a1("why"), 0.2, 0.34)
    go = word("h4", "stones") + 0.05
    for j, q in enumerate((0.0, 0.42, 0.55)):
        clunk_(m, go + q, (0.55, 0.85, 0.5)[j], (90, 58, 120)[j], 40 + j)
    m.add(stones(1.3, lambda s: 400 * np.exp(-s / 0.4), 1.5, 21), go + 0.1, 0.40, wet=0.15)
    n, q = word("h5", "half") - 0.12, word("h5", "open", 1) - 0.12
    howling(m, n, q, 0.22)
    smooth_water(m, n, q, 0.08, 33)
    m.add(at_level(relay(4, 500, 3000), 0.22), q - 0.02, 1, 0, 0.2)
    smooth_water(m, q, a1("howl") + 0.05, 0.10, 35)
    # not finished
    air(m, a0("unfinished") - 0.1, a1("unfinished") + 0.2, 0.15, 90, 520, 23)
    links(m, a0("unfinished") + 0.5, 0.08, 9)
    put(m, word("u1", "half") - 0.2, 14, 0.36)
    rainfall(m, word("u1", "whole") - 0.3, a1("unfinished") + 0.2, 0.16, 25)
    rainfall(m, a0("rained") - 0.1, a1("rained") + 0.2, 0.26, 27)
    put(m, word("u2", "one") + 1.0, 15, 0.38)
    air(m, a0("cracks") - 0.1, a1("cracks") + 0.1, 0.16, 90, 520, 29)
    for j in range(2):
        c = word("k1", "two") - 0.1 + 0.35 * j
        clunk_(m, c, 0.46, 64 + 12 * j, 50 + j, -0.3 + 0.6 * j)
        m.add(stones(0.9, lambda s: 260 * np.exp(-s / 0.22), 1.1, 51 + j), c, 0.26, wet=0.2)
    put(m, word("k1", "almost") - 0.25, 16, 0.36)
    # one hour
    w0 = word("m1", "metre") - 0.4
    rainfall(m, a0("fast") - 0.1, a1("held") + 0.1, 0.20, 31)
    L = word("m1", "five") - 0.5 - w0
    m.add(rumble(L + 0.8, lin([(0, 0), (0.6, 1), (L, 0.9), (L + 0.8, 0)]), 28, 120, 33), w0, 0.36, wet=0.1)
    sand(m, w0, w0 + L + 0.5, ((0, 0), (0.5, 1), (L, 0.8)), 0.13, 35)
    put(m, word("m1", "sixty") - 0.2, 17, 0.38)
    put(m, word("m2", "one") - 0.15, 18, 0.48)
    r = np.random.default_rng(6)
    t = a0("held") + 0.5
    while t < a1("bags") - 0.4:                       # bags that land, all day and all night
        clunk_(m, t, r.uniform(0.10, 0.20), r.uniform(66, 96), int(t * 10), r.uniform(-0.5, 0.5))
        t += r.uniform(0.28, 0.62)
    rainfall(m, a0("bags") - 0.1, a1("bags") + 0.2, 0.18, 37)
    # the same dam, twice
    x = np.arange(a0("race"), a1("later"), 0.02)
    s = np.array([_race(float(v)) for v in x])
    e = float(np.interp(alone["over"], s, x))
    f = float(np.interp(bags["over"], s, x))
    L = f - a0("race")
    sand(m, a0("race"), f + 0.2, ((0, 0.3), (L * 0.6, 0.9), (L - 0.1, 0.9)), 0.13, 41)
    for t in np.interp(bags["thrown"], s, x)[:: 2]:
        if a0("race") + 0.2 < t < f - 0.1:
            clunk_(m, float(t), 0.17, 78 + 9 * (int(t * 7) % 3), int(t * 100), 0.5)
    flow(m, e, a1("race") + 0.1, ((0, 0), (0.35, 1), (a1("race") - e - 0.2, 0.75)), 0.34, 43, 0.8)
    flow(m, f, a1("race") + 0.1, ((0, 0), (0.35, 1), (a1("race") - f - 0.2, 0.9)), 0.40, 45, 0.9)
    for j in range(2):
        put(m, a0("later") + 0.05 + 0.25 * j, 19 + j, 0.36)
    put(m, word("b2", "look") - 0.2, 21, 0.46)
    n = word("d1", "water") - 0.15
    air(m, a0("over") - 0.1, a1("over"), 0.12, 90, 420, 47)
    flow(m, n, a1("over") + 0.35, ((0, 0), (0.6, 0.6), (1.6, 1), (a1("over") - n - 0.1, 0.8)), 0.44, 49, 1.0)
    # morning
    bed(m, a0("thanked") + 0.1, a1("thanked"), 0.25, (HOME, OPEN))
    put(m, word("d2", "city") - 0.4, 22, 0.30)
    put(m, word("d2", "had") - 0.2, 23, 0.30)
    rainfall(m, a0("right"), a1("right") + 0.1, 0.14, 53)
    put(m, word("d3", "right") - 0.2, 24, 0.40)
    put(m, word("d3", "wasn") - 0.1, 25, 0.34)
    # the radio
    n = word("r1", "government") - 0.3
    set_on_shelf(m, a0("asked"), n + 0.1, 0.07)
    ticks(m, a0("asked") + 0.3, n, 1.0, 0.12, False)
    put(m, n + 0.02, 26, 0.34)
    put(m, a0("none") + 0.02, 27, 0.36)
    set_on_shelf(m, a0("rang"), a1("warning"), 0.055)
    t = word("r3", "ten", 1) + 0.2
    ticks(m, a0("rang") + 0.05, t, 0.125, 0.10, False)
    telephone(m, word("r3", "somebody") - 0.25, 0.17)
    t = word("r4", "half") + 0.2
    ticks(m, a0("warning") + 0.05, t, 0.125, 0.10, False)
    put(m, word("r4", "half") - 0.1, 28, 0.42)
    put(m, word("r4", "six") - 0.15, 29, 0.48)
    # the old wall
    flow(m, a0("wall") - 0.1, a1("broke") + 0.2, ((0, 0), (0.7, 0.8), (a1("wall") - a0("wall"), 0.8), (a1("broke") - a0("wall") - 0.2, 0.9)), 0.26, 55, 0.7)
    t = word("s2", "broke") - 0.05
    m.add(rumble(2.4, lin([(0, 0), (0.12, 1), (1.0, 0.5), (2.4, 0)]), 26, 130, 57), t, 0.55, wet=0.15)
    n = word("t1", "handbook") - 0.3
    flow(m, a0("unknown") - 0.1, n + 0.1, ((0, 0), (0.6, 0.7), (n - a0("unknown") - 0.3, 0.6)), 0.15, 59, 0.4)
    put(m, n, 30, 0.30)
    put(m, word("t1", "column") + 0.1, 31, 0.30)
    # one who was saved
    air(m, a0("saved") - 0.1, a1("saved") + 0.1, 0.12, 120, 900, 61)
    bed(m, a0("saved") + 0.2, a1("saved") - 0.2, 0.26, (AWAY, OPEN, UP))
    for w in ("somebody", "sub", "came"):
        put(m, word("p1", w) - 0.2, 32, 0.24)
    # both
    n = word("l1", "radio") - 0.3
    rainfall(m, a0("both") - 0.1, n + 0.1, 0.16, 63)
    put(m, word("l1", "both") - 0.15, 33, 0.44)
    put(m, word("l1", "whole") - 0.15, 34, 0.40)
    set_on_shelf(m, n, a1("both"), 0.075)
    ticks(m, n + 0.2, a1("both") - 0.1, 1.0, 0.13, False)
    rainfall(m, a0("lesson") - 0.1, a1("lesson") + 0.2, 0.13, 65)
    bed(m, a0("lesson"), a1("lesson") - 0.1, 0.24, (AWAY, OPEN))
    bed(m, a0("family") + 0.2, END - 0.6, 0.25, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.7, 4200))
