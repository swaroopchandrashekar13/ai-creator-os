"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

The engines tell the story: their sound is there from the first look out of the window, falls when the birds hit, and does not come back. What is left
is air. The blow, the rumble after it and the single chimes are on the real recording, and they come here at the seconds that its transcript gives.
There is no tick before the question. A viewer must not get the idea that somebody is counting."""

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put, tap
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing, relay, shudder
from . import script
from .board import tries
from .seat import CHIMES


def hit() -> float:
    return ends("o3") + script.THUD


def falling(t0, low=0.16, long=2.3):
    """The power of the engines as a function of the film's time: full, and after t0 next to nothing."""
    return lambda t: np.where(t < t0 + 0.4, 1.0, low + (1 - low) * np.exp(-np.maximum(0, t - t0 - 0.4) / long))


def engines(m, a, b, power=lambda t: np.ones_like(t), g=1.0, seed=5, leave=0.3):
    """The inside of a cockpit: air along the windows, and two engines whose tone falls when they do."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    k = np.interp(t, t[::480], power(t[::480] + a))
    ph = 2 * np.pi * np.cumsum(56 + 74 * k) / SR
    tone = (0.11 * np.sin(ph) + 0.055 * np.sin(2.01 * ph) + 0.03 * np.sin(3.02 * ph)) * k**1.6
    edge = np.minimum(1, t / 0.25) * np.minimum(1, (b - a - t) / leave)
    side = []
    for c in (0, 1):
        q = np.random.default_rng(seed + c).standard_normal(n)
        side.append((bp(q, 40, 420) * (0.34 + 0.66 * k) + 0.30 * bp(q, 420, 2200) * (0.62 + 0.38 * k)) * 0.5 + tone)
    m.add(np.stack(side, 1) * edge[:, None], a, 0.17 * g, wet=0.05)


def blow(m, t, g=1.0):
    """Several heavy birds, dull and close together."""
    for dt, f, q in ((0.0, 64, 1.0), (0.10, 82, 0.62), (0.24, 57, 0.70), (0.43, 74, 0.34)):
        m.add(at_level(thud(f, 0.5), 1.25 * q * g), t + dt, 1, (-0.25, 0.3, 0.1, -0.1)[int(dt * 10) % 4], 0.12)


def chime(m, t, g=0.20):
    """The cockpit's single chime: one round tone."""
    x = T(1.1)
    y = (np.sin(2 * np.pi * 587 * x) + 0.28 * np.sin(2 * np.pi * 1174 * x) + 0.10 * np.sin(2 * np.pi * 1762 * x)) * np.exp(-x / 0.30) * np.minimum(1, x / 0.006)
    m.add(at_level(y, g), t, 1, 0.1, 0.20)


def ticks(m, a, b, n, g=0.30, knock=0.6):
    """While the viewer decides."""
    for j in range(n):
        m.add(tick(True), a + (b - a) * j / n, g, 0, 0.35)
    if knock:
        m.add(at_level(tap(50, 70), knock), b, 1, 0, 0.4)


def waves(m, a, b, g=0.10, seed=41):
    """A wide river without much wind."""
    L = b - a
    swell = [(t, 0.6 + 0.4 * float(np.sin(t * 1.1 + seed))) for t in np.arange(0.6, max(0.7, L - 0.6), 0.6)]
    m.add(water(L, lin([(0, 0), *swell, (L, 0)]), seed, 170, 1700), a, g, wet=0.2)


def switch(m, t, j=0, g=0.14):
    """Somebody presses the button of a radio."""
    m.add(at_level(relay(40 + j, 600, 2600), g), t, 1, 0, 0.05)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    B = hit()
    # in his seat, until the time is up
    air(m, 0.0, word("o1", "its") + 0.2, 0.22, 90, 900, 3)
    engines(m, word("o1", "its") - 0.15, a1("over") + 0.3, lambda t: falling(B)(t) * np.where(t > a0("over"), 0.75, 1.0), 0.95, 5, 1.2)
    bed(m, starts("o2"), starts("o3") + 0.6, 0.20, (OPEN, HOME))
    blow(m, B, 0.62)
    # the shaking: strong at first, and then the rumble that is on the recording
    shudder(m, B, a0("over") + 0.2, lin([(0, 0.62), (0.7, 0.46), (1.9, 0.20), (12, 0.17), (a0("over") + 0.1 - B, 0.16), (a0("over") + 0.2 - B, 0)]))
    for j, c in enumerate(CHIMES):
        chime(m, B + c, 0.16 if j < 3 else 0.12)
    ticks(m, ends("d1") + 0.15, a0("over"), 6, 0.22, 0.75)
    # on the radio
    air(m, a0("back") - 0.1, a1("silence") + 0.3, 0.16, 90, 620, 7)
    bed(m, a0("back") + 0.3, word("a4", "there") - 0.2, 0.24, (HOME, AWAY, OPEN))
    said = [word("a1", "offered") - 0.1, word("a1", "were") - 0.15, starts("a2"), word("a2", "unable") - 0.12, word("a2", "then") - 0.12, word("a2", "im") - 0.12, starts("a3"), word("a3", "we") - 0.12, word("a3", "which") - 0.12,
            word("a3", "were") - 0.12, starts("a4") - 0.05]
    for j, t in enumerate(said):
        switch(m, t - 0.05, j)
    # the river
    photo = word("t1", "this") - 0.15
    air(m, a0("down") - 0.1, photo + 0.2, 0.17, 90, 620, 9)
    waves(m, photo - 0.1, a1("names") + 0.2, 0.15, 41)
    bed(m, a0("wings"), word("t4", "all") - 0.4, 0.22, (AWAY, HOME))
    bed(m, word("t4", "all") - 0.15, a1("names"), 0.36, (UP, HOME))
    # the simulator
    waves(m, a0("ask") - 0.1, word("s1", "but") + 1.6, 0.11, 43)
    bed(m, word("s1", "did") - 0.2, a0("simulator") + 1.0, 0.26, (AWAY,))
    n = word("s2", "and", 1) - 0.12
    engines(m, a0("simulator") - 0.05, n + 0.2, g=0.62, seed=15)
    for j in range(3):
        put(m, word("s2", "same", j) - 0.05, 10 + j, 0.20, -0.2)
    bed(m, n, a1("attempts"), 0.20, (OPEN, HOME))
    each = (starts("s4") - 0.35 - 1.5 - 0.55 - a0("attempts")) / 14
    for j, (_, ok, _) in enumerate(tries()):
        put(m, a0("attempts") + 0.55 + each * j + 1.5, 20 + j, 0.16 if ok else 0.10, -0.3 + 0.04 * j)
    bed(m, starts("s4") - 0.1, a1("eight") - 0.3, 0.30, (UP,))
    # the judge
    waves(m, a0("judge") - 0.1, a1("judge") + 0.1, 0.07, 45)
    ticks(m, ends("u1") + 0.2, a1("judge") - 0.35, 6, 0.30)
    # what the simulator left out
    put(m, a0("briefed") + 0.12, 50, 0.42, -0.1)
    bed(m, a0("briefed") + 0.4, a1("knew") - 0.5, 0.24, (OPEN, AWAY))
    put(m, a0("knew") + 0.05, 51, 0.34, 0.1)
    again = word("v3", "first") - 1.0
    engines(m, a0("real") - 0.05, a1("real") + 0.2, falling(again), 0.80, 25)
    blow(m, again, 0.55)
    shudder(m, again, a1("real") + 0.1, lin([(0, 0.7), (0.7, 0.5), (1.9, 0.18), (a1("real") - again, 0.12), (a1("real") + 0.1 - again, 0)]))
    air(m, a0("delay") - 0.1, a1("delay") + 0.1, 0.16, 90, 620, 11)
    ticks(m, word("v4", "wait") - 0.35, ends("v4") + 0.2, 7, 0.13, 0)
    put(m, a0("failed") + 0.04, 52, 0.40, 0.0)
    bed(m, word("v5", "didnt") - 0.1, a1("failed") + 0.2, 0.28, (AWAY,))
    # the viewer's 35 seconds
    h, up = word("w2", "hit"), word("w2", "times") - 0.05
    engines(m, a0("feels") - 0.05, a1("replay"), falling(h, long=0.8), 0.72, 35, 0.15)
    blow(m, h, 0.42)
    ticks(m, h + 0.5, up, 9, 0.11, 0.75)
    put(m, word("w3", "the") - 0.15, 60, 0.40)
    bed(m, word("w3", "the"), a1("exactly") - 0.2, 0.26, (UP,))
    engines(m, a0("late") - 0.05, a1("late") + 0.1, lambda t: np.full_like(t, 0.16), 0.8, 45)
    x = word("w4", "too") - 0.2
    put(m, x, 61, 0.40, -0.4)
    put(m, x + 0.25, 62, 0.40, 0.0)
    bed(m, x + 0.5, a1("late") - 0.2, 0.22, (OPEN, HOME))
    put(m, a0("verdict") + 0.10, 63, 0.40)
    bed(m, word("w5", "river") - 0.3, a1("verdict") + 0.4, 0.32, (UP, HOME))
    # the lesson
    g_, e = word("x1", "we", 2) - 0.12, word("x1", "and") - 0.12
    engines(m, a0("looking") - 0.05, g_ + 0.1, g=0.62, seed=55)
    air(m, g_, e + 0.2, 0.18, 120, 1100, 13)
    waves(m, e, word("x2", "start") - 0.35, 0.13, 47)
    bed(m, e, word("x2", "start") - 0.5, 0.22, (OPEN, HOME))
    s = word("x2", "start") - 0.05 + 0.25
    for j in range(int(a1("give") - s) + 1):
        m.add(tick(True), s + j, 0.24, 0, 0.35)
    bed(m, word("x3", "thirty") - 0.3, a1("give") + 0.5, 0.30, (UP,))
    engines(m, a0("end") - 0.05, END, g=0.55, seed=65, leave=2.5)
    bed(m, a0("end") + 0.6, END - 0.6, 0.22, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.7, 4200))


__all__ = ["blow", "build", "chime", "engines", "falling", "hit", "switch", "ticks", "waves"]
