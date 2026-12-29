"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Wind, and what the wind does: a push is a dull breath, one for every push that the simulation counted. The bridge is steel under load and groans once a twist. The two rhythms
are the film's argument, so they can be heard as well as seen. While he speaks everything stays about 20 dB under him."""
from __future__ import annotations

import math

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing, relay
from . import board as g
from .shots import FAST, _calm, _sim, _start


def wind(m, a, b, k=0.24, seed=3, low=70, high=520):
    air(m, a, b, k, low, high, seed)


def breath(m, t, g_=0.24, pan=0.0, seed=1):
    """One push of the wind."""
    n = int(0.42 * SR)
    x = np.arange(n) / SR
    y = bp(np.random.default_rng(seed).standard_normal(n), 60, 300) * np.sin(np.pi * np.minimum(1, x / 0.42)) ** 2
    m.add(at_level(y, g_), t - 0.18, 1, pan, 0.10)


def groan(m, t, long=1.6, k=0.16, seed=5, f=61.0):
    """Steel that is bent slowly."""
    n = int(long * SR)
    x = np.arange(n) / SR
    q = np.random.default_rng(seed)
    w = f * (1 + 0.10 * np.sin(2 * np.pi * x / long * 0.5) + 0.02 * np.cumsum(q.standard_normal(n)) / SR**0.5)
    ph = 2 * np.pi * np.cumsum(w) / SR
    grit = 0.6 + 0.4 * np.sign(np.sin(ph * 0.5))
    y = (np.sin(ph) + 0.55 * np.sin(2.02 * ph) + 0.35 * np.sin(3.97 * ph) + 0.18 * np.sin(6.1 * ph)) * grit + 0.35 * bp(q.standard_normal(n), 180, 900)
    m.add(at_level(y * np.sin(np.pi * x / long) ** 1.5, k), t, 1, 0, 0.30)


def ticks(m, a, b, every, k=0.13, low=True):
    for j in range(int((b - a) / every) + 1):
        if a + j * every < b:
            m.add(tick(low), a + j * every, k, 0, 0.3)


def tyres(m, a, b, k=0.12, seed=21):
    """An old car at forty: the engine, the road, and the joints of the deck."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    q = np.random.default_rng(seed)
    ph = 2 * np.pi * np.cumsum(31 + 1.2 * np.sin(2 * np.pi * t / 6.0)) / SR
    x = 0.5 * np.sin(ph) + 0.4 * np.sin(2 * ph + 0.6) + 0.2 * np.sin(3 * ph + 1) + 0.55 * bp(q.standard_normal(n), 80, 700)
    m.add(at_level(x * np.minimum(1, t / 0.5) * np.clip((b - a - t) / 0.5, 0, 1), k), a, 1, 0, 0.05)
    for j in range(int((b - a) / 1.385)):
        m.add(thud(66, 0.12), a + 0.6 + 1.385 * j, k * 0.55, 0, 0.1)


def rough(m, a, b, sim, k=0.13):
    """The air gets rougher with the angle of the deck. sim: how far the tunnel is, s seconds after a."""
    t = np.arange(int((b - a) * SR)) / SR
    q = np.interp(t, t[::2400], [min(1.0, abs(g.angle("A", min(88.0, sim(float(x))))) / 34) for x in t[::2400]])
    m.add(bp(np.random.default_rng(71).standard_normal(t.size), 90, 900) * q**1.2 * np.clip((t[-1] - t) / 0.2, 0, 1), a, k, wet=0.10)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    # what this is, and the question
    wind(m, 0.0, a1("choice") + 0.1, 0.30, 3)
    for j, t in enumerate((0.15, 4.2, 8.6)):
        groan(m, t, 2.0, 0.17, 5 + j)
    put(m, word("o1", "cure") - 0.1, 3, 0.36)
    for w in ("strong", "rhythm", "neither"):
        put(m, word("c1", w) - 0.3, 14, 0.34)
    e = ends("c1") + 0.15
    ticks(m, e, a1("choice") - 0.15, 1.0, 0.17)
    wind(m, a0("book") - 0.1, a1("book") + 0.2, 0.24, 9)
    put(m, starts("v1"), 4, 0.36)
    put(m, word("v1", "resonance") - 0.1, 16, 0.36)
    put(m, word("v1", "lets") - 0.1, 5, 0.34)
    # the experiment
    wind(m, a0("ready") - 0.1, a1("numbers") + 0.15, 0.22, 23)
    for w in ("steady", "gusts", "rhythm"):
        put(m, word("e1", w) - 0.12, 22, 0.28)
    let = word("e2", "let") + 0.1
    m.add(at_level(relay(5, 300, 3000), 0.30), let, 1, 0, 0.2)
    s, last = 0.0, 0.0
    while let + s < a1("alone") - 0.3:         # a groan for every twist, louder as it grows
        z = min(88.0, _sim(s))
        if z - last >= 5.0:
            last += 5.0
            big = max(abs(g.angle("A", z - x)) for x in np.linspace(0, 5, 20))
            groan(m, let + s, 0.7 if s > 5.2 else 1.9, 0.08 + 0.14 * min(1.0, big / 33), 50 + int(last))
        s += 1 / 60
    rough(m, let, a1("alone"), _sim)
    put(m, word("v2", "two") - 0.1, 17, 0.36)
    # number one
    wind(m, a0("famous") - 0.1, word("n2", "professor") - 0.2, 0.20, 13)
    c = ends("n1") + 0.1
    ticks(m, c, c + FAST, 0.5, 0.11)
    put(m, c + FAST, 18, 0.36)
    q = word("n2", "professor") - 0.25
    ticks(m, q + 0.3, word("n2", "five") - 0.1, 0.5, 0.13)
    put(m, word("n2", "five") - 0.1, 19, 0.44)
    wind(m, a0("side_by_side") - 0.1, a1("side_by_side") + 0.2, 0.24, 15)
    for j in range(3):
        groan(m, a0("side_by_side") + 2.5 * j + 0.2, 1.9, 0.15, 21 + j)
    # number two: his words, and the pushes that the simulation counted
    w0 = starts("w1")
    wind(m, a0("whirls") - 0.1, a1("count") + 0.2, 0.22, 17)
    for t in g.pushes("W", 0.0, 60.0):
        s = a0("whirls") + t - 1.0
        if a0("whirls") < s < a1("whirls"):
            breath(m, s, 0.26, 0.15, int(t * 10))
    for j in range(int(a1("count") - a0("count"))):
        breath(m, a0("count") + j, 0.20, 0.2, 40 + j)
    for t in (word("w2", "bridge") - 0.4,):
        groan(m, t, 2.2, 0.16, 31)
    # the swings: a breath for every push, as in the tunnel
    s0 = a0("swings") - 2.0
    for times, a, b, pan in ((1, a0("swings"), a1("swings"), -0.4), (5, starts("s2") - 0.15, a1("swings"), 0.4)):
        beat = g.BEAT / times
        for j in range(int(60 / beat)):
            if a < s0 + j * beat < b - 0.1:
                breath(m, s0 + j * beat + 0.08, 0.24 if times == 1 else 0.16, pan, 300 + j)
    air(m, a0("swings") - 0.1, a1("swings") + 0.1, 0.10, 300, 2600, 19)
    put(m, starts("s3") - 0.1, 20, 0.44)
    # how it works: a groan for every twist, at the speed of the bridge
    wind(m, a0("itself") - 0.1, a1("itself") + 0.15, 0.22, 24)
    for j in range(1 + int((a1("itself") - a0("itself") - 1.5) / 5)):
        groan(m, a0("itself") + 0.4 + 5 * j, 2.0, 0.20, 60 + j)
    rough(m, a0("itself"), a1("itself"), lambda s: 74.0 + s)
    # paper, and the sentence
    fan = int((a1("strip") - a0("strip")) * SR)
    t = np.arange(fan) / SR
    q = np.random.default_rng(73)
    hum = 0.5 * np.sin(2 * np.pi * 98 * t) + 0.25 * np.sin(2 * np.pi * 196 * t + 1) + 0.9 * bp(q.standard_normal(fan), 200, 1500)
    flap = bp(q.standard_normal(fan), 1200, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.667 * 2 * t)) ** 6
    m.add(at_level((hum + 1.6 * flap) * np.minimum(1, t / 0.15) * np.minimum(1, (t[-1] - t) / 0.12), 0.15), a0("strip"), 1, 0, 0.05)
    wind(m, a0("rhythm") - 0.1, a1("rhythm") + 0.2, 0.22, 25)
    put(m, word("e5", "bridge") - 0.3, 26, 0.48)
    groan(m, word("e5", "bridge") - 0.2, 2.4, 0.20, 81, 52)
    # the drive
    d = max(a0("across") + 1.2, _start())
    bed(m, a0("across"), d + 0.4, 0.22, (HOME,))
    tyres(m, d - 0.15, a1("across") + 0.1, 0.15)
    wind(m, d - 0.1, a1("across") + 0.2, 0.15, 7)
    put(m, word("r1", "paid") - 0.1, 5, 0.30, 0.3)
    bed(m, a0("queue"), a1("queue") - 0.2, 0.26, (OPEN, HOME))
    # 7 November
    wind(m, a0("twist") - 0.1, a1("crawled") + 0.2, 0.26, 9)
    n = word("t1", "then")
    for j in range(5):
        if n + 2.5 * j < a1("crawled"):
            groan(m, n + 2.5 * j, 2.0, 0.15, 11 + j, 58 + 3 * (j % 2))
    h = word("t2", "fell") - 0.1
    m.add(rumble(2.6, lin([(0, 0), (0.12, 1), (1.0, 0.45), (2.6, 0)])), h, 0.34, wet=0.2)
    # the same wind
    wind(m, a0("open_sides") - 0.1, a1("stands") + 0.2, 0.22, 27)
    let = ends("f1") + 0.05
    m.add(at_level(relay(6, 300, 3000), 0.30), let, 1, 0, 0.2)
    s, last = 0.0, 0.0
    while let + s < a1("open_sides") - 0.3:
        z = _calm(s)
        if z - last >= 5.0:
            last += 5.0
            groan(m, let + s, 0.55, 0.07 + 0.10 * min(1.0, z / 45), 90 + int(last))
        s += 1 / 60
    bed(m, a0("stands"), a1("stands"), 0.24, (HOME, OPEN))
    wind(m, a0("cure") - 0.1, a1("cure") + 0.2, 0.20, 29)
    put(m, word("f3", "holes") - 0.1, 30, 0.34)
    put(m, word("f3", "five") - 0.15, 31, 0.40)
    # the lesson
    wind(m, a0("survived") - 0.1, a1("number") + 0.2, 0.18, 33)
    bed(m, a0("survived"), a1("number") - 0.2, 0.26, (AWAY, OPEN))
    put(m, word("x2", "fit") - 0.3, 34, 0.44)
    bed(m, a0("look_up") + 0.2, END - 0.6, 0.24, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.7, 4200))
