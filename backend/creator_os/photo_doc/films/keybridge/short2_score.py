"""The sound of Short 2: the hum of a switchboard, a clock, and a ship whose machines run down."""

import numpy as np

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import put
from ..titanic.score import sea, ticks
from ..tricks.score import AWAY, HOME, OPEN, at_level, bed, never_quite_nothing, relay
from .score import button, dies, idle, machines


def board(m, a, b, g=0.055):
    """A switchboard: fifty times a second, and what the ear makes of it."""
    t = T(b - a)
    x = np.sin(2 * np.pi * 100 * t) + 0.45 * np.sin(2 * np.pi * 200 * t + 0.4) + 0.22 * np.sin(2 * np.pi * 300 * t + 1.1)
    m.add(x * np.minimum(1, t / 0.2) * np.clip((b - a - t) / 0.3, 0, 1), a, g, wet=0.08)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    board(m, 0.0, a1("why") + 0.1)
    ticks(m, ends("q1") + 0.1, a1("search") - 0.05, 0.28)
    put(m, word("q2", "its") + 0.35, 12, 0.46, 0.15)
    bed(m, a0("why"), a1("why") - 0.3, 0.22, (HOME, OPEN))
    put(m, word("q3", "sits") - 0.1, 13, 0.36)
    put(m, word("q3", "so") - 0.05, 14, 0.36)
    o = word("q4", "whole") - 0.1
    sea(m, a0("dark") - 0.1, a1("hit") + 0.2, 0.10, 43)
    machines(m, a0("dark") - 0.1, a1("dark") + 0.1, dies(o), 0.62)
    m.add(at_level(relay(5, 300, 3000), 0.36), o, 1, 0, 0.25)
    bed(m, a0("hit"), a1("hit") + 0.2, 0.26, (AWAY,))
    board(m, a0("thousands") - 0.05, a1("thousands") + 0.05, 0.045)
    bed(m, a0("thousands"), a1("thousands") - 0.2, 0.22, (OPEN,))
    button(m, a0("more") - 0.02)
    idle(m, a0("more") - 0.1, END, 0.085, 5, 1.0)
    for j in range(int(a1("more") - a0("more"))):
        m.add(tick(True), a0("more") + 0.5 + j, 0.20, 0, 0.35)
    return 0.92 * m.out(room(1.7, 4200))
