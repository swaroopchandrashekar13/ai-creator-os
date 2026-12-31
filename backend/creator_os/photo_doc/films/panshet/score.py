"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Few sounds, and real ones. The first version made rain, sand and water out of filtered noise, and the owner heard what that is: "audio is worst" (30 December
2026). Now rain, thunder, wind, water and the clock are recordings (`recorded.py`), quiet chords lie under the telling, one low piano note marks a turn, and a
sound comes only from something that is in the picture. After the word "unknown" there is nothing."""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from ...kit import ends, starts, word
from ...recorded import once, real, recording
from ...sound import *  # noqa: F403
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, relay
from . import board as g
from .shots import _alone, _race

STEPS_BACK = 0.60  # how far everything above 240 Hz steps back while he speaks. More than this, and the rain breathes in and out with the sentences


def under(m, x, a, level, shape=None, edge=0.8):
    """A recording laid under the scene, faded at both ends, `level` against the voice."""
    n = len(x)
    t = np.arange(n) / SR
    e = np.clip(np.minimum(t, t[-1] - t) / min(edge, t[-1] / 3), 0, 1)
    if shape:
        e = e * np.interp(t, [p[0] for p in shape], [p[1] for p in shape])
    m.add(at_level(x, level) * (e[:, None] if x.ndim == 2 else e), a, 1, wet=0.06)


def quiet_room(m, END):
    """Complete silence sounds like a fault."""
    under(m, real("winter", END, 60, 260, 2), 0, 0.035)


def air(m, a, b, k, lo=90, hi=560, seed=3):
    if b - a < 0.15:
        return
    under(m, real("winter", b - a, lo, hi, seed), a, 0.8 * k)


def rainfall(m, a, b, k=0.20, seed=3):
    """Rain at night: drops from a roof near by, a wood behind them, and the wind."""
    if b - a < 0.15:
        return
    L = b - a
    under(m, real("night_rain", L, 140, 6500, seed), a, 0.52 * k, edge=0.7)
    under(m, real("rain", L, 160, 4200, seed + 1), a, 0.42 * k, edge=0.7)


def sand(m, a, b, shape, k=0.16, seed=11):
    """Earth that moves is felt more than heard: a low weight, and a little of the grains."""
    if b - a < 0.15:
        return
    L = b - a
    points = [*shape, (L, shape[-1][1])]
    under(m, real("wind", L, 30, 170, seed), a, 1.1 * k, points, 0.4)
    under(m, real("surf", L, 900, 3600, seed + 1), a, 0.20 * k, points, 0.4)


def clunk_(m, t, k=0.40, low=84.0, seed=1, pan=0.0):
    """A stone, or a bag of earth, that comes down: dull, like a fist on wet ground."""
    n = int(0.40 * SR)
    x = np.arange(n) / SR
    q = np.random.default_rng(seed).standard_normal(n)
    y = np.sin(2 * np.pi * 0.8 * low * x * (1 - 0.3 * x)) * np.exp(-x / 0.085) + 0.45 * bp(q, 70, 420) * np.exp(-x / 0.045)
    m.add(at_level(y * np.minimum(1, x / 0.003), 0.75 * k), t, 1, pan, 0.20)


def grit(m, t, k=0.16, seed=1):
    """Small stones after a big one: steps on gravel, one crunch of them."""
    m.add(at_level(once("gravel", 0.55 * (seed % 7), 0.9, 200, 4200, 0.5), k), t, 1, wet=0.15)


def links(m, t, k=0.12, seed=1):
    """Iron and wood that give a little: a pier that creaks."""
    m.add(at_level(once("pier", 0.25 * (seed % 5), 2.2, 120, 3800, 0.6), 0.9 * k), t, 1, wet=0.25)


@lru_cache(maxsize=4)
def _tick(which: int) -> np.ndarray:
    """One beat of an old clock, cut out of the recording."""
    x = bp(recording("clock"), 90, 6000)
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    at, seen = [], e.copy()
    for _ in range(4):
        i = int(np.argmax(seen))
        at.append(i)
        seen[max(0, i - 14000) : i + 14000] = 0
    i = sorted(at)[which % 4]
    y = x[max(0, i - 700) : max(0, i - 700) + int(0.22 * SR)].copy()
    y[-4000:] *= np.linspace(1, 0, 4000)
    y[:200] *= np.linspace(0, 1, 200)
    return y


def ticks(m, a, b, every=1.0, k=0.17, low=True):
    """A clock. When its hands race through the hours, it is only just there."""
    j = 0
    while a + j * every < b:
        m.add(at_level(_tick(j), (1.15 if every > 0.5 else 0.55) * k), a + j * every, 1, 0, 0.25)
        j += 1


def flow(m, a, b, shape, k, seed=70, deep=0.6):
    """Water: the sea on a stony beach, and under it the weight of it."""
    if b - a < 0.15:
        return
    L = b - a
    points = [*shape, (L, shape[-1][1])]
    under(m, real("surf", L, 110, 3000, seed), a, 0.55 * k, points, 0.25)
    if deep:
        under(m, real("wind", L, 28, 150, seed + 1), a, 1.3 * deep * k, points, 0.25)


def torrent(m, a, b, k=0.42):
    """A lake that runs out: the sea at its loudest, its weight, and somewhere in it earth that comes down."""
    if b - a < 0.3:
        return
    flow(m, a, b, ((0, 0.7), (0.25, 1), (b - a - 0.1, 0.9)), k, 3, 1.0)
    flow(m, a, b, ((0, 0.5), (0.3, 1), (b - a - 0.1, 0.9)), 0.5 * k, 91, 0.0)
    t = a + 0.7
    while t < b - 0.4:
        clunk_(m, t, 0.55 * k, 48 + 7 * (int(t * 3) % 3), int(10 * t) % 97, 0.4)
        t += 1.3


def hammering(m, a, b, t0, k=0.42):
    """The water behind the half-open gate: it swells and drops with the pressure on the roof that the simulation found, and its strongest peaks are blows."""
    if b - a < 0.15:
        return
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    _, press, per = g._gate("half")
    i = np.clip(((t0 + t[::240]) * per).astype(int), 0, len(press) - 1)
    q = (press[i] - press.mean()) / (press.std() + 1e-9)
    e = np.interp(t, t[::240], np.clip(0.60 + 0.30 * q, 0.10, 1.5)) * np.clip(np.minimum(t / 0.08, (t[-1] - t) / 0.08), 0, 1)
    m.add(at_level(real("surf", n / SR + 0.01, 90, 1700, 5)[:n], 0.42 * k) * e[:, None], a, 1, wet=0.10)
    m.add(at_level(real("wind", n / SR + 0.01, 28, 150, 6)[:n], 0.9 * k) * e[:, None], a, 1, wet=0.05)
    last = -1.0
    for j in range(1, len(q) - 1):
        s = j * 240 / SR
        if q[j] > 1.0 and q[j] >= q[j - 1] and q[j] > q[j + 1] and s - last > 0.34 and s < b - a - 0.2:
            clunk_(m, a + s, 0.95 * k, 62 + 9 * (j % 3), j)
            last = s


def smooth_water(m, a, b, k=0.15, seed=31, lo=260, hi=2200):
    if b - a < 0.15:
        return
    flow(m, a, b, ((0, 0), (0.06, 1), (b - a - 0.08, 1)), k, seed, 0.25)


def howling(m, a, b, k=0.20):
    """An old tap that is half open: the pipe sings. Kept small, or it is only unpleasant."""
    if b - a < 0.15:
        return
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(8)
    f = 208 * (1 + 0.022 * np.sin(2 * np.pi * 2.1 * t) + 0.010 * np.cumsum(r.standard_normal(n)) / SR**0.5)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(c * np.sin(q * ph + q) for q, c in ((1, 1.0), (2, 0.55), (3, 0.30), (4, 0.12))) * (0.85 + 0.15 * np.sin(2 * np.pi * 11 * t))
    m.add(at_level(y * np.clip(np.minimum(t / 0.12, (t[-1] - t) / 0.06), 0, 1), 0.55 * k), a, 1, 0, 0.35)


def telephone(m, t, k=0.20):
    """Two rings of an old telephone, from the next room."""
    for j in range(2):
        n = int(0.42 * SR)
        x = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f * x) for f in (880, 1175)) * (0.55 + 0.45 * np.sin(2 * np.pi * 21 * x)) * np.minimum(1, x / 0.01) * np.minimum(1, (x[-1] - x) / 0.12)
        m.add(at_level(bp(y, 300, 2200), 0.6 * k), t + 0.62 * j, 1, 0.45, 0.55)


NOTES = (43, 50, 46, 51)  # out of the same chords as `bed`


def put(m, t, j=0, k=0.42, pan=0.0):
    """One soft low note at a turn of the story."""
    m.add(at_level(bp(piano(note(NOTES[j % 4]), 3.2, 0.9), 40, 1500), 0.62 * k), max(0.0, t), 1, pan, 0.40)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    quiet_room(m, END)
    alone, bags = g.RUNS["alone"], g.RUNS["bags"]
    # the dam goes, the flood in the city, and one word
    torrent(m, a0("breaks"), a1("breaks") + 0.12, 0.32)
    m.add(at_level(once("thunder", 0, 5, 25, 420, 2.0), 0.44), 0.02, 1, wet=0.25)
    cut = word("o2", "dead") - 0.35
    flow(m, a0("impact") - 0.1, cut + 0.25, ((0, 0.6), (0.4, 0.8), (cut - a0("impact"), 0.7)), 0.20, 7, 0.5)
    rainfall(m, a0("impact") - 0.1, cut + 0.2, 0.18, 8)
    put(m, word("o2", "unknown") - 0.05, 0, 0.50)               # and nothing else under this word
    rainfall(m, a0("day_before") - 0.1, a1("day_before") + 0.1, 0.20)
    sand(m, a0("day_before"), a1("day_before"), ((0, 0), (0.6, 0.7), (1.6, 0.6)), 0.10, 5)
    bed(m, a0("day_before"), a1("choice") - 0.2, 0.22, (HOME, OPEN))
    rainfall(m, a0("choice") - 0.1, a1("choice") + 0.15, 0.20, 6)
    for j, w in enumerate(("fight", "wake")):
        put(m, word("c1", w) - 0.45, 3 + j, 0.42)
    e = ends("c1") + 0.1
    ticks(m, e, a1("choice") - 0.2)
    # what the record says about A
    put(m, a0("record") + 0.05, 5, 0.32)
    air(m, a0("record") - 0.1, a1("record") + 0.1, 0.10, 90, 420, 6)
    for j, q in enumerate((0.0, 0.55, 0.95)):                   # bags that land, far away
        clunk_(m, word("v1", "bags") + q, 0.20, 74 + 8 * j, 60 + j, -0.3 + 0.3 * j)
    # the dam of grains
    n = word("e1", "out") - 0.25
    sand(m, n, a1("inside"), ((0, 0.6), (1.2, 0.15), (2.0, 0.05)), 0.10, 9)
    t = word("e2", "falls") + 0.30
    clunk_(m, t, 0.72, 70, 2)
    clunk_(m, t + 0.16, 0.30, 110, 3)
    grit(m, t + 0.05, 0.16, 1)
    L = a1("falls") - t
    sand(m, t, a1("falls"), ((0, 0.2), (1.8, 0.55), (4.0, 1.0), (L - 0.4, 1.0)), 0.20, 15)
    put(m, word("g1", "lake") - 0.35, 9, 0.36)
    # three gates
    bed(m, a0("chains"), a1("three") - 0.3, 0.20, (AWAY, OPEN))
    air(m, a0("chains") - 0.1, a1("chains") + 0.1, 0.14, 90, 500, 17)
    links(m, word("h1", "chains") - 0.2, 0.17, 3)
    links(m, a0("chains") + 0.6, 0.07, 4)
    put(m, word("h2", "which") - 0.15, 10, 0.42)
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
    grit(m, go + 0.1, 0.20, 2)
    n, q = word("h5", "half") - 0.12, word("h5", "open", 1) - 0.12
    howling(m, n, q, 0.22)
    smooth_water(m, n, q, 0.08, 33)
    m.add(at_level(relay(4, 500, 3000), 0.22), q - 0.02, 1, 0, 0.2)
    smooth_water(m, q, a1("howl") + 0.05, 0.10, 35)
    # not finished
    links(m, a0("tragic") + 0.3, 0.14, 7)
    air(m, a0("tragic") - 0.1, a1("tragic") + 0.1, 0.13, 90, 480, 21)
    put(m, word("w1", "tragic") - 0.1, 12, 0.42)
    bed(m, a0("unfinished"), a1("cracks") - 0.2, 0.22, (HOME, AWAY, OPEN))
    air(m, a0("unfinished") - 0.1, a1("unfinished") + 0.2, 0.15, 90, 520, 23)
    links(m, a0("unfinished") + 0.5, 0.08, 9)
    rainfall(m, word("u1", "whole") - 0.3, a1("unfinished") + 0.2, 0.16, 25)
    rainfall(m, a0("rained") - 0.1, a1("rained") + 0.2, 0.26, 27)
    put(m, word("u2", "one") + 1.0, 15, 0.38)
    air(m, a0("cracks") - 0.1, a1("cracks") + 0.1, 0.16, 90, 520, 29)
    for j in range(2):
        c = word("k1", "two") - 0.1 + 0.35 * j
        clunk_(m, c, 0.46, 64 + 12 * j, 50 + j, -0.3 + 0.6 * j)
        grit(m, c + 0.05, 0.13, 3 + j)
    # one hour
    w0 = word("m1", "metre") - 0.4
    rainfall(m, a0("fast") - 0.1, a1("held") + 0.1, 0.20, 31)
    L = word("m1", "five") - 0.5 - w0
    under(m, real("wind", L + 0.8, 28, 130, 33), w0, 0.30, ((0, 0), (0.6, 1), (L, 0.9), (L + 0.8, 0)), 0.2)
    bed(m, a0("fast"), a1("bags") - 0.3, 0.22, (AWAY, HOME, UP, HOME))
    sand(m, w0, w0 + L + 0.5, ((0, 0), (0.5, 1), (L, 0.8)), 0.13, 35)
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
    put(m, a0("later") + 0.05, 19, 0.36)
    put(m, word("b2", "look") - 0.2, 21, 0.46)
    n = word("d1", "water") - 0.15
    air(m, a0("over") - 0.1, a1("over"), 0.12, 90, 420, 47)
    flow(m, n, n + 1.65, ((0, 0), (0.6, 0.6), (1.5, 1)), 0.40, 49, 1.0)
    torrent(m, n + 1.5, a1("over") + 0.35, 0.44)
    # morning
    bed(m, a0("thanked") + 0.1, a1("thanked"), 0.25, (HOME, OPEN))
    rainfall(m, a0("right"), a1("right") + 0.1, 0.14, 53)
    put(m, word("d3", "right") - 0.2, 24, 0.40)
    # the radio
    bed(m, a0("asked"), a1("warning") - 0.2, 0.19, (AWAY, OPEN, AWAY))
    n = word("r1", "government") - 0.3
    ticks(m, a0("asked") + 0.3, n, 1.0, 0.12, False)
    put(m, a0("none") + 0.02, 27, 0.36)
    t = word("r3", "ten", 1) + 0.2
    ticks(m, a0("rang") + 0.05, t, 0.125, 0.10, False)
    telephone(m, word("r3", "somebody") - 0.25, 0.17)
    t = word("r4", "half") + 0.2
    ticks(m, a0("warning") + 0.05, t, 0.125, 0.10, False)
    put(m, word("r4", "half") - 0.1, 28, 0.42)
    put(m, word("r4", "six") - 0.15, 29, 0.48)
    # the old wall
    bed(m, a0("wall"), a1("wall"), 0.20, (AWAY, HOME))
    flow(m, a0("wall") - 0.1, a1("broke") + 0.2, ((0, 0), (0.7, 0.8), (a1("wall") - a0("wall"), 0.8), (a1("broke") - a0("wall") - 0.2, 0.9)), 0.26, 55, 0.7)
    t = word("s2", "broke") - 0.05
    m.add(at_level(once("thunder", 0.2, 3.6, 25, 600, 2.0), 0.55), t, 1, wet=0.2)
    n = word("t1", "handbook") - 0.3
    flow(m, a0("unknown") - 0.1, n + 0.1, ((0, 0), (0.6, 0.7), (n - a0("unknown") - 0.3, 0.6)), 0.15, 59, 0.4)
    put(m, n, 30, 0.30)
    # one who was saved
    air(m, a0("saved") - 0.1, a1("saved") + 0.1, 0.12, 120, 900, 61)
    bed(m, a0("saved") + 0.2, a1("saved") - 0.2, 0.26, (AWAY, OPEN, UP))
    # both
    bed(m, a0("both"), word("l1", "radio") - 0.2, 0.20, (HOME, OPEN))
    n = word("l1", "radio") - 0.3
    rainfall(m, a0("both") - 0.1, n + 0.1, 0.16, 63)
    put(m, word("l1", "both") - 0.15, 33, 0.44)
    put(m, word("l1", "whole") - 0.15, 34, 0.40)
    ticks(m, n + 0.2, a1("both") - 0.1, 1.0, 0.13, False)
    rainfall(m, a0("lesson") - 0.1, a1("lesson") + 0.2, 0.13, 65)
    bed(m, a0("lesson"), a1("lesson") - 0.1, 0.24, (AWAY, OPEN))
    bed(m, a0("family") + 0.2, END - 0.6, 0.25, (HOME, OPEN, UP, HOME))
    return 0.69 * m.out(room(1.7, 4200))
