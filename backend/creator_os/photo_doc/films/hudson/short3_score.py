"""The sound of Short 3: the river, a simulator, a judge who gets a few seconds, and the paper that was missing."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import engines, falling, ticks, waves
from .short3_shots import waiting


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    n, q = word("x1", "but") - 0.12, word("x1", "so") - 0.12
    waves(m, 0.0, n + 0.2, 0.15, 41)
    air(m, n - 0.1, a1("both") + 0.2, 0.15, 90, 620, 7)
    put(m, q - 0.5, 10, 0.24)
    bed(m, n, a1("both") + 0.2, 0.26, (OPEN, AWAY))
    r = word("x2", "he") - 0.12
    air(m, a0("geese") - 0.1, r + 0.2, 0.20, 120, 1100, 13)
    waves(m, r - 0.1, a1("geese") + 0.2, 0.14, 43)
    bed(m, word("x2", "everybody") - 0.2, a1("geese") + 0.2, 0.30, (UP,))
    s, e = word("x3", "same") - 0.12, word("x3", "eight") - 0.12
    engines(m, a0("runs") - 0.05, s + 0.2, falling(a0("runs") + 0.4), 0.60, 15)
    air(m, s - 0.1, a1("runs") + 0.2, 0.14, 90, 620, 9)
    gap = (e - s - 1.6) / 14
    for j in range(15):
        put(m, s + 0.4 + 1.4 + gap * j, 20 + j, 0.14, -0.3 + 0.04 * j)
    bed(m, e, a1("runs") + 0.2, 0.28, (UP,))
    waves(m, a0("judge") - 0.1, a1("judge") + 0.1, 0.07, 45)
    ticks(m, ends("x4") + 0.1, a1("judge") - 0.2, 4, 0.26, 0.60)
    put(m, a0("knew") + 0.08, 50, 0.36, -0.1)
    put(m, word("x5", "the") - 0.05, 51, 0.36, 0.1)
    bed(m, word("x5", "the"), a1("knew") + 0.2, 0.24, (OPEN,))
    w, c, down = waiting()
    air(m, a0("wait") - 0.1, a1("wait") + 0.1, 0.17, 90, 620, 11)
    ticks(m, w, c + 1.2, 6, 0.13, 0)
    put(m, down + 0.5, 52, 0.42)
    bed(m, down, a1("wait") + 0.3, 0.26, (AWAY,))
    engines(m, a0("yours") - 0.05, END, lambda t: np.full_like(t, 0.16), 0.70, 25, 1.5)
    bed(m, starts("x7"), END - 0.4, 0.28, (HOME, OPEN))
    return 0.92 * m.out(room(1.7, 4200))
