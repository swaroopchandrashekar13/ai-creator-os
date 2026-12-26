"""The sound of Short 2: the cabin, the two calls, a clock, and one chord where the facts begin."""

from ...kit import ends, word
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN, UP, bed, cabin, clock, never_quite_nothing, tower


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    cabin(m, 0, a1("ask"), 0.9)
    tower(m, ends("x2"))
    clock(m, word("b2", "one") + 0.4, a1("ask") - word("b2", "one") - 1.2)
    s, e = a0("meeting") + 1.6, word("b3", "into") + 0.12
    m.add(rumble(e - s, lin([(0, 0), (1.0, 0.5), (e - s - 0.04, 0.9), (e - s, 0)]), 30, 180, 44), s, 0.18, wet=0.1)
    bed(m, a0("tape"), a1("tape"), 0.38, (AWAY, HOME))
    bed(m, a0("back"), END - 0.3, 0.46, (OPEN, UP))
    return 0.70 * m.out(room(1.6, 4200))
