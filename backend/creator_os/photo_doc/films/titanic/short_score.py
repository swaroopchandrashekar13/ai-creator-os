"""The sound of Short 1: telegrams on wood, a watch, and the hum of a ship that has no name yet."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import hum, sea, signals, ticks
from .short_shots import lands


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    hum(m, 0.0, word("u2", "the"), 0.22)
    at = lands()
    for j, t in enumerate(at.values()):
        put(m, t + 0.24, 20 + j, 0.36)
    ticks(m, at["c"] + 0.24, a1("adding") - 0.05, 0.10)
    bed(m, word("o5", "sixty") - 0.1, a1("total"), 0.26, (UP,))
    put(m, a0("other") + 0.2, 31, 0.36)
    ticks(m, ends("o6") + 0.3, a1("other") - 0.1, 0.12)
    put(m, a0("ice") + 0.2, 37, 0.40)
    s = word("u2", "the") - 0.12
    sea(m, s - 0.05, a1("ice") + 0.2, 0.13, 41, 0.08)
    bed(m, s, a1("free"), 0.27, (AWAY, HOME, OPEN))
    hum(m, a0("free") - 0.1, a1("free") + 0.2, 0.20)
    for j in range(6):
        put(m, a0("end") + 0.10 + 0.08 * j + 0.3, 60 + j, 0.22, -0.3 + 0.12 * j)
    bed(m, a0("end") + 0.1, END - 0.4, 0.30, (HOME, OPEN))
    return 0.78 * m.out(room(1.9, 4200))
