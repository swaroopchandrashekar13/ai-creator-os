"""The sound of Short 1: two engines that run down, five seconds, and then only air and water."""

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing, shudder
from .score import chime, engines, falling, ticks, waves
from .seat import CHIMES
from .short_shots import START


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    engines(m, 0.0, a1("where") + 0.3, falling(-0.4), 0.95, 5, 1.0)
    shudder(m, 0.0, a1("where"), lin([(0, 0.55), (0.8, 0.40), (2.0, 0.18), (a1("where") - 0.4, 0.14), (a1("where"), 0)]))
    chime(m, CHIMES[0] - START, 0.12)
    ticks(m, ends("w2") + 0.1, a1("where") - 0.15, 5, 0.26, 0.60)
    n = word("w3", "but") - 0.12
    air(m, a0("took") - 0.1, a1("took") + 0.2, 0.18, 90, 620, 7)
    bed(m, n, a1("took") + 0.2, 0.26, (AWAY,))
    waves(m, a0("alive") - 0.1, a1("alive") + 0.2, 0.15, 41)
    bed(m, word("w4", "and") - 0.15, a1("alive") + 0.2, 0.32, (UP,))
    s = word("w5", "so") - 0.12
    air(m, a0("wrong") - 0.1, s + 0.2, 0.15, 90, 620, 9)
    for j in range(15):
        put(m, a0("wrong") + 1.9 + 0.10 * j, 20 + j, 0.13, -0.3 + 0.04 * j)
    bed(m, word("w5", "in", 1) - 0.1, s, 0.26, (OPEN,))
    waves(m, s - 0.1, END, 0.13, 43)
    bed(m, s, END - 0.4, 0.28, (HOME, OPEN))
    return 0.92 * m.out(room(1.7, 4200))
