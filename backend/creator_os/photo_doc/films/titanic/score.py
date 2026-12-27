"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

In the radio room there is the hum of the ship, far below, and telegrams that land on wood. The hum is there from the first look at the desk
until the power goes, and then it is gone. After that there is nothing at all until the last of the numbers has been said."""

import math

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put, tap
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing
from .board import sending
from .shots import MESS, when_lands


def hum(m, a, b, g=0.20, seed=31, leave=0.8):
    """The engines, a long way down in the ship."""
    L = b - a
    m.add(rumble(L, lin([(0, 0), (min(1.2, L / 3), 1), (max(L - leave, L / 2), 1), (L, 0)]), 30, 92, seed), a, g, wet=0.08)


def sea(m, a, b, g=0.07, seed=41, bow=0.0):
    """A flat sea along the side of a ship. `bow`: how much of it the ship itself makes."""
    L = b - a
    swell = [(t, 0.62 + 0.38 * math.sin(t * 0.9 + seed)) for t in np.arange(0.6, max(0.7, L - 0.6), 0.7)]
    m.add(water(L, lin([(0, 0), *swell, (L, 0)]), seed, 150, 1500), a, g, wet=0.2)
    if bow:
        m.add(water(L, lin([(0, 0), (0.8, 1), (max(0.9, L - 0.6), 1), (L, 0)]), seed + 1, 90, 620), a, bow, wet=0.15)


def ticks(m, start, end, g=0.30):
    """One tick a second, and a knock when the time is over."""
    n = round(end - start)
    for j in range(n):
        m.add(tick(True), start + (end - start) * j / n, g, 0, 0.35)
    m.add(at_level(tap(50, 70), 0.6), end, 1, 0, 0.4)


def signals(m, t0, until, g=0.085):
    """What the key sends: a soft tone, and nothing sharp at its ends."""
    for s, e, *_ in sending(t0, until):
        t = T(e - s)
        n = len(t)
        x = np.sin(2 * np.pi * 622 * t) + 0.22 * np.sin(2 * np.pi * 1244 * t)
        k = min(n // 3, len(T(0.012)))
        x[:k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        x[-k:] *= np.sin(np.linspace(np.pi / 2, 0, k)) ** 2
        m.add(x, s, g, 0.1, 0.30)


def fly(m, t, each=0.07, long=0.9, g=0.20):
    for j in range(6):
        put(m, t + each * j + long * 0.92, 60 + j, g, -0.4 + 0.16 * j)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    lit = a0("key")
    # the ship, then the desk
    d = word("o1", "its") - 0.12
    sea(m, 0.0, d + 0.4, 0.13, 41, 0.10)
    hum(m, d - 0.1, a1("real") + 0.3)
    for j in range(len(MESS)):
        put(m, d + 0.25 + 0.15 * j + 0.24, j, 0.26, -0.5 + (j * 0.37) % 1.0)
    bed(m, starts("o2"), word("o2", "add") + 0.4, 0.24, (HOME, OPEN))
    lands = when_lands()
    for j, (_, t) in enumerate(lands.items()):
        put(m, t + 0.24, 20 + j, 0.36, 0.0)
    ticks(m, lands["c"] + 0.24, a1("adding") - 0.05, 0.10)
    bed(m, word("o5", "sixty") - 0.1, a1("total"), 0.26, (UP,))
    for j in range(6):
        put(m, a0("other") + 0.05 * j + 0.28, 30 + j, 0.20, -0.4 + 0.16 * j)
    ticks(m, ends("o6") + 0.3, a1("other") - 0.1, 0.12)
    put(m, a0("ice") + 0.24, 37, 0.45)
    bed(m, word("o8", "it") - 0.3, a1("real") + 0.4, 0.28, (AWAY, HOME))
    # six warnings
    sea(m, a0("six") - 0.1, a1("six") + 0.2, 0.10, 43, 0.05)
    bed(m, a0("six") + 0.2, a1("coming") - 0.5, 0.22, (OPEN, HOME))
    hum(m, a0("coming") - 0.1, a1("coming") + 0.2)
    for n in range(1, 7):
        put(m, a0("coming") + 0.10 * n + 0.28, 40 + n, 0.24, -0.4 + 0.13 * n)
    cut = word("b1", "captain") - 0.30
    for j, (a, b) in enumerate(((a0("one"), cut), (a0("two"), a1("two")), (a0("three"), a1("three")), (a0("four"), a1("four")), (a0("five"), a1("area")))):
        sea(m, a - 0.1, b + 0.2, 0.17, 50 + 3 * j)
        bed(m, a + 0.1, b, 0.25, ((HOME, OPEN), (AWAY, HOME), (OPEN, HOME, AWAY), (HOME, AWAY), (AWAY, OPEN, HOME))[j])
    no, back = word("d2", "no") - 0.30, word("f3", "the", 2) - 0.20
    for a, b in ((cut, a1("one")), (a0("lent"), a1("lent")), (no, a1("telegram")), (a0("whom"), a1("whom")), (a0("aside"), a1("aside")), (a0("call"), a1("bed"))):
        hum(m, a - 0.1, b + 0.2, 0.24)
    for j, t in enumerate((cut + 0.05, a0("lent"), no + 0.05, a0("whom"), back + 0.05, a0("bed"))):
        put(m, t + 0.32, 70 + j, 0.46, -0.2 + 0.08 * j)
    bed(m, a0("telegram") + 0.2, no - 0.2, 0.28, (OPEN,))
    # eleven at night
    air(m, a0("stopped") - 0.1, a1("stopped") + 0.3, 0.17, 90, 520, 11)
    sea(m, a0("stopped"), a1("stopped") + 0.2, 0.05, 71)
    bed(m, word("g2", "shut") + 1.4, a1("bed") - 0.2, 0.22, (HOME, AWAY))
    # the captain, and the night
    sea(m, a0("knew") - 0.1, a1("knew") + 0.2, 0.09, 73, 0.05)
    bed(m, a0("knew") + 0.2, a1("speed") - 0.4, 0.26, (OPEN, HOME, AWAY))
    sea(m, a0("speed") - 0.1, a1("now") + 0.3, 0.07, 75, 0.17)
    air(m, a0("speed"), a1("now") + 0.3, 0.13, 90, 520, 13)
    # the question
    hum(m, a0("which") - 0.1, word("l2", "so") + 0.5, 0.12)
    ticks(m, ends("k2") + 0.25, a1("which") - 0.30, 0.30)
    bed(m, word("l1", "number") - 0.2, word("l2", "so"), 0.26, (UP, OPEN))
    # the map
    fly(m, word("l2", "so"), 0.07, 0.9, 0.22)
    bed(m, a0("pieces"), word("m2", "all") - 0.2, 0.24, (HOME, OPEN))
    for j, w in enumerate(("one", "two", "three", "four")):
        put(m, word("m1", w) + 0.06, 80 + j, 0.34, -0.3 + 0.2 * j)
    put(m, word("m2", "six") - 0.10, 86, 0.34, 0.1)
    bed(m, word("m2", "all") - 0.1, a1("across") + 0.2, 0.40, (AWAY, AWAY, HOME))
    bed(m, a0("left_over") + 0.4, a1("perhaps") - 0.2, 0.22, (OPEN, HOME))
    # that night. The hum of the ship ends with the light, and then there is nothing
    h = word("p1", "it") - 0.15
    sea(m, a0("hit") - 0.2, h + 0.05, 0.08, 77, 0.22)
    air(m, h + 0.4, a1("hit") + 0.2, 0.26, 90, 520, 17)
    out = word("p2", "out")
    hum(m, lit - 0.2, out + 0.25, 0.17, 33, 0.35)
    signals(m, word("p2", "now") - 0.1 + 0.2, out)
    air(m, a0("asleep") - 0.2, a1("asleep") + 0.2, 0.10, 80, 300, 19)
    # the same map, every day
    bed(m, a0("drawn") + 0.2, a1("wreath") + 0.3, 0.27, (HOME, OPEN, UP))
    air(m, a0("wreath"), a1("wreath") + 0.2, 0.14, 90, 620, 21)
    # the lesson
    air(m, a0("price"), END, 0.09, 80, 300, 24)
    y = word("r1", "busy") - 0.35
    for j in range(3):
        put(m, y + 0.22 * j + 0.22, 90 + j, 0.42, 0.0)
    s = word("r2", "and") - 0.15
    for j in range(6):
        put(m, s + 0.10 * j + 0.52, 95 + j, 0.26, -0.4 + 0.16 * j)
    fly(m, word("r3", "six") - 0.35, 0.06, 0.85, 0.22)
    bed(m, word("r2", "take"), END - 0.6, 0.30, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.9, 4200))


__all__ = ["build", "fly", "hum", "sea", "signals", "ticks"]
