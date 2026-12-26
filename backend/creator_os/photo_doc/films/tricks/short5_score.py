"""The sound of Short 5: the alarm, and what it is like when it stops."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN, UP, at_level, bed, cabin, clock, cricket, never_quite_nothing


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    cabin(m, 0, a1("falling"), 0.9)
    back, again = word("e2", "back"), ends("e2") + 0.45
    m.add(at_level(cricket(back), 0.62), 0, 1, 0, 0.12)
    m.add(at_level(cricket(a1("shouting") - again), 0.62), again, 1, 0, 0.12)
    clock(m, starts("e3") + 0.6, a1("shouting") - starts("e3") - 1.5)
    s, e = starts("e5") - 0.6, a1("falling")
    m.add(water(e - s, lin([(0, 0), (e - s - 0.05, 1), (e - s, 0)]), 12, 160, 900), s, 0.30, wet=0.1)
    bed(m, a0("wings"), a1("wings"), 0.38, (HOME,))
    s, q1, q2 = a0("quiet"), word("e7", "goes") - 0.1, word("e7", "starts") - 0.1
    cabin(m, s, a1("quiet"), 0.8)
    m.add(at_level(cricket(q1 - s), 0.45), s, 1, 0, 0.12)
    m.add(at_level(cricket(a1("quiet") - q2), 0.45), q2, 1, 0, 0.12)
    bed(m, a0("report"), a1("report") - 0.2, 0.40, (AWAY, HOME))
    bed(m, a0("lesson"), END - 0.3, 0.46, (OPEN, UP))
    return 0.70 * m.out(room(1.6, 4200))
