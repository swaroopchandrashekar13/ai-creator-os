"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Everything that sounds is there: the car, the radio, the ship's machines until they stop, the water, and one tick for each of the 76 seconds. At the blow
all of it is gone. When the model breaks, each crack is one of its bars, at the moment in which the simulation broke it."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..titanic.score import sea
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing, relay
from .board import HIT
from .shots import AGAIN, SLOWER

BEGINS = 1.95  # seconds into the model's film at which the simulation starts
MEETS = 2.4
_made = json.loads((Path(__file__).parent / "scenes" / "places.json").read_text(encoding="utf-8"))


def idle(m, a, b, g=0.085, seed=3, leave=0.6):
    """A big car that stands with its engine on."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    q = np.random.default_rng(seed)
    turn = 13.4 + 0.25 * np.interp(t, np.arange(0, b - a + 1, 0.5), q.standard_normal(int((b - a + 1) * 2) + 2)[: len(np.arange(0, b - a + 1, 0.5))])
    ph = 2 * np.pi * np.cumsum(turn) / SR
    x = sum(k * np.sin(h * ph + s) for h, k, s in ((2, 0.30, 0.0), (4, 0.42, 0.7), (6, 0.16, 1.9), (8, 0.12, 0.3)))
    x = x * (1 + 0.10 * np.sin(ph)) + 0.20 * bp(q.standard_normal(n), 60, 420)
    m.add(x * np.minimum(1, t / 0.4) * np.clip((b - a - t) / leave, 0, 1), a, g, wet=0.05)


def machines(m, a, b, power, g=0.30, seed=7):
    """What keeps a ship alive: a low hum, and the fans above it. `power` is a function of the film's time."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    k = np.interp(t, t[::480], np.clip(power(t[::480] + a), 0, 1))
    ph = 2 * np.pi * np.cumsum(20 + 39 * k**0.5) / SR
    q = np.random.default_rng(seed).standard_normal(n)
    x = (0.5 * np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.10 * np.sin(3.01 * ph)) + 0.55 * bp(q, 180, 900) * (0.4 + 0.6 * k)
    edge = np.minimum(1, t / 0.4) * np.minimum(1, (b - a - t) / 0.35)
    m.add(x * k**1.3 * edge, a, g * 0.34, wet=0.10)


def dies(t0, long=0.85):
    """The power is gone, and what was turning runs down."""
    return lambda t: np.where(t < t0, 1.0, np.exp(-np.maximum(0, t - t0) / long))


def clock(m, t0, first, last, g=0.12):
    """One tick for each second, a little clearer towards the end."""
    for s in range(math.ceil(first), math.floor(last) + 1):
        left = HIT - s
        m.add(tick(True), t0 + s, g * (1 + 0.9 * max(0.0, 1 - left / 12) + 0.35 * max(0.0, 1 - left / 76)), 0, 0.30)


def button(m, t, j=0, g=0.15):
    m.add(at_level(relay(60 + j, 600, 2600), g), t, 1, 0, 0.05)


def crack(seed: int, big: float) -> np.ndarray:
    """A stick of wood that breaks: hard, dry, and a little of its own tone."""
    q = np.random.default_rng(seed)
    n = int(0.11 * SR)
    t = np.arange(n) / SR
    f = q.uniform(520, 1150) / (0.8 + 0.4 * big)
    x = 0.8 * bp(q.standard_normal(n), 700, 6200) * np.exp(-t / 0.0065) + 0.55 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.018) + 0.35 * np.sin(2 * np.pi * 2.31 * f * t) * np.exp(-t / 0.010)
    late = int(q.uniform(0.004, 0.016) * SR)
    x[late:] += 0.5 * x[:-late].copy()
    return x


def knock(m, t, g=0.5, pan=0.1):
    """Wood against stone."""
    x = T(0.35)
    q = np.random.default_rng(4).standard_normal(len(x))
    m.add(at_level(np.sin(2 * np.pi * 92 * x) * np.exp(-x / 0.055) + 0.6 * np.sin(2 * np.pi * 236 * x) * np.exp(-x / 0.028) + 0.4 * bp(q, 300, 2400) * np.exp(-x / 0.012), g), t, 1, pan, 0.22)


def falls(m, t, until, slow=1.0, g=1.0, since=None):
    """The model comes down: t is when the ship meets the pillar, `slow` how fast it is shown. `since`: the film shows it only from here on."""
    if since is None:
        knock(m, t, 0.55 * g)
        since = t
    near = {}
    for j, (at, pan) in enumerate(_made["snaps"]):
        w = t + (at + BEGINS - MEETS) / slow
        k = near.get(round(w, 2), 0)  # many at once are not many times as loud
        near[round(w, 2)] = k + 1
        if since <= w < until - 0.05:
            m.add(at_level(crack(j, 1.0), (0.42 - 0.05 * min(k, 5)) * g), w + 0.007 * k, 1, 0.75 * pan, 0.20)
    wet = [w for at, _ in _made["splashes"] if (w := t + (at + BEGINS - MEETS) / slow) >= since]
    if wet and wet[0] < until:
        L = until - wet[0]
        shape = lambda s: 0.12 + min(1.0, 0.16 * sum(math.exp(-(wet[0] + s - w) / 0.45) for w in wet if w <= wet[0] + s))  # noqa: E731
        m.add(water(L, lin([(q, shape(q) * min(1, (L - q) / 0.5)) for q in np.arange(0, L, 0.06)] + [(L, 0)]), 77, 260, 3600), wet[0], 0.30 * g, wet=0.25)


def glides(m, a, b, g=0.10, seed=61):
    """The toy ship on its way through the water of the table."""
    L = b - a
    m.add(water(L, lin([(0, 0), (min(0.5, L / 3), 1), (max(L - 0.25, L / 2), 1), (L, 0)]), seed, 380, 2600), a, g, wet=0.15)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    # what this is
    y = word("o1", "and") - 0.10
    machines(m, 0.0, y + 0.1, lambda t: np.ones_like(t), 0.42)
    sea(m, 0.0, y + 0.2, 0.09, 41)
    r, c = word("o2", "youll") - 0.10, word("o2", "and") - 0.10
    idle(m, y - 0.1, a1("fall") + 0.1)
    air(m, a0("real") - 0.1, r + 0.1, 0.14, 90, 620, 5)
    idle(m, r - 0.1, a1("real") + 0.1)
    button(m, r - 0.02)
    clock(m, c - 3 + 0.1, 3, 3 + math.floor(a1("real") - c), 0.17)
    glides(m, a0("teaser") - 0.05, a0("teaser") + MEETS - 1.75, 0.09)
    falls(m, a0("teaser") + MEETS - 1.75, a1("teaser"), 1.0, 0.72)
    # the bridge at night
    air(m, a0("north") - 0.2, a1("eight") + 0.2, 0.15, 110, 900, 7)
    bed(m, a0("north"), a1("eight") - 0.5, 0.22, (HOME, OPEN))
    idle(m, a0("number") - 0.1, a1("number") + 0.1, 0.075, 5)
    put(m, word("h3", "gave") - 0.05, 3, 0.16, 0.3)
    air(m, a0("rest") - 0.1, a1("rest") + 0.2, 0.17, 110, 900, 9)
    bed(m, a0("rest") + 0.2, a1("rest") - 0.4, 0.20, (AWAY,))
    # the ship, and what it sounds like when everything goes out
    o, b_, d = word("s2", "all") - 0.05, word("s3", "back") - 0.1, word("s3", "dark") - 0.08
    sea(m, a0("dali") - 0.1, a1("drifting") + 0.3, 0.075, 43)
    machines(m, a0("dali") - 0.1, a1("out"), dies(o), 0.55)
    machines(m, b_ - 0.05, a1("again"), lambda t: np.minimum(1, np.maximum(0, t - b_) / 0.7) * dies(d)(t), 0.45, 9)
    for t, q in ((o, 0.34), (b_, 0.26), (d, 0.34)):
        m.add(at_level(relay(int(q * 100), 300, 3000), q), t, 1, 0, 0.25)
    bed(m, a0("drifting"), a1("drifting") - 0.4, 0.26, (AWAY,))
    # the calls
    for j, t in enumerate((word("w1", "phones"), word("w2", "phones"), word("w3", "call"))):
        put(m, t + (1.1 if j == 0 else 1.0), 10 + j, 0.34, -0.4 + 0.4 * j)
        button(m, t, j, 0.12)
    k0, k1 = word("w1", "phones"), word("w4", "gone") - 0.9
    for j in range(int((k1 - k0) / 0.5)):
        m.add(tick(True), k0 + 0.5 * j, 0.10, 0, 0.3)
    put(m, k1, 14, 0.5)
    idle(m, a0("begin") - 0.1, a1("begin") + 0.1, 0.075, 6)
    # 76 seconds
    K = starts("k1")
    hit = K + HIT
    clock(m, K, 0, HIT - 1, 0.13)
    idle(m, a0("order") - 0.05, hit, 0.075, 8, 0.02)
    sea(m, word("n5", "nobody") - 0.2, hit, 0.05, 47)
    n = int((hit - ends("n5")) * SR)  # the ship comes nearer: only water, pushed aside
    t = np.arange(n) / SR
    m.add(bp(np.random.default_rng(12).standard_normal(n), 60, 340) * (t / t[-1]) ** 1.6 * np.minimum(1, (t[-1] - t) / 0.02), ends("n5"), 0.22, wet=0.05)
    # nothing, and then the morning
    sea(m, a0("wreck") + 0.2, a1("six") + 0.3, 0.09, 49)
    bed(m, word("z2", "one"), a1("six"), 0.24, (AWAY,))
    # the third choice
    idle(m, a0("three") - 0.1, a1("true") + 0.1, 0.060, 10)
    put(m, word("t1", "three") - 0.1, 20, 0.40)
    put(m, a0("phone") + 0.75, 21, 0.44, 0.3)
    bed(m, a0("phone") + 0.8, a1("true") - 0.4, 0.26, (OPEN, HOME))
    air(m, a0("blame") - 0.1, a1("lives") + 0.2, 0.13, 100, 800, 13)
    bed(m, a0("drive"), a1("lives") - 0.2, 0.28, (HOME, UP))
    # why it went dark
    dark = word("b1", "dark") - 0.1
    sea(m, a0("search") - 0.1, word("b1", "the", 1), 0.075, 51)
    machines(m, a0("search") - 0.1, word("b1", "the", 1), dies(dark), 0.5, 11)
    m.add(at_level(relay(5, 300, 3000), 0.32), dark, 1, 0, 0.25)
    bed(m, word("b1", "the", 1) + 0.2, a1("loose") - 0.4, 0.24, (OPEN, AWAY))
    put(m, word("b2", "one") - 0.05, 30, 0.42, 0.1)
    put(m, word("b2", "all") - 0.1, 31, 0.30, 0.2)
    gone = word("b3", "gone") - 0.25
    sea(m, a0("breaker") - 0.1, word("b3", "there"), 0.075, 53)
    machines(m, a0("breaker") - 0.1, word("b3", "there"), dies(gone), 0.5, 13)
    m.add(at_level(relay(6, 300, 3000), 0.36), word("b3", "breaker") - 0.02, 1, 0, 0.25)
    # the experiment
    s, b2 = word("c2", "hit"), ends("c3") + 0.75
    bed(m, a0("ready") + 0.1, a0("small"), 0.22, (UP,))
    glides(m, s - MEETS, s, 0.13)
    knock(m, s, 0.42)
    glides(m, b2 - MEETS, b2, 0.17, 63)
    for w in ("weight", "energy"):
        put(m, word("c3", w) + 0.3, 40, 0.34, -0.3)
    falls(m, b2, a1("big") + 0.1, 1.0, 1.0)
    for j in range(4):
        put(m, word("c4", "four") - 0.3 + 0.16 * j, 44 + j, 0.24, -0.4 + 0.3 * j)
    tk = word("c4", "take") - 0.1
    falls(m, tk - (AGAIN - MEETS) / SLOWER, a1("pillars"), SLOWER, 0.55, tk)
    air(m, a0("risk") - 0.1, a1("risk") + 0.2, 0.17, 110, 900, 15)
    bed(m, a0("risk"), a1("risk") - 0.3, 0.24, (AWAY,))
    # the lesson
    idle(m, a0("fast") - 0.1, END, 0.060, 14, 3.0)
    bed(m, word("x2", "take"), a1("what") + 0.3, 0.30, (OPEN, UP))
    put(m, word("x2", "third") - 0.1, 50, 0.38)
    bed(m, a0("end") + 0.6, END - 0.6, 0.22, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.7, 4200))


__all__ = ["build", "button", "clock", "crack", "dies", "falls", "glides", "idle", "knock", "machines"]
