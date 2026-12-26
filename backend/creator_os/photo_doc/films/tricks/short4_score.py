"""The sound of Short 4: a shaking aeroplane that stops shaking, and a clock."""

from ...kit import word
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN, UP, bed, cabin, clock, never_quite_nothing, shudder


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    e, q = word("d3", "stops") + 0.1, word("d2", "so")
    cabin(m, 0, a1("goodone"), 1.0)
    shudder(m, 0, e, lin([(0, 0.6), (0.2, 0.9), (q, 0.9), (q + 0.4, 0.6), (a1("shaking"), 0.6), (word("d3", "took") + 0.4, 0.8), (e, 0)]))
    clock(m, q + 0.2, a1("shaking") - q - 1.0)
    bed(m, a0("smallneedle"), a1("blade") - 0.2, 0.42, (AWAY, HOME, OPEN))
    bed(m, a0("lesson"), END - 0.3, 0.46, (OPEN, UP))
    return 0.70 * m.out(room(1.6, 4200))
