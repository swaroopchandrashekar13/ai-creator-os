"""The sound of Short 2: the sea, and one knock for each warning."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import hum, sea, signals, ticks


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    t = word("v1", "this") - 0.12
    sea(m, 0.0, t + 0.6, 0.15, 41, 0.10)
    bed(m, 0.4, starts("v2") + 0.5, 0.24, (OPEN, HOME))
    bed(m, starts("v2") + 0.4, a1("stopped"), 0.24, (HOME, AWAY, OPEN))
    for j, w in enumerate(("caronia", "baltic", "amerika", "californian")):
        put(m, word("v2", w) + 0.06, 80 + j, 0.36, -0.3 + 0.2 * j)
    put(m, word("v3", "californian") + 0.06, 86, 0.36, 0.1)
    bed(m, word("v4", "all") - 0.1, a1("here"), 0.34, (AWAY, HOME, OPEN))
    put(m, word("v5", "here") - 0.02, 88, 0.45)
    hum(m, a0("end") - 0.1, END - 0.2, 0.20)
    put(m, a0("end") + 0.2, 37, 0.40)
    bed(m, a0("end") + 0.3, END - 0.4, 0.26, (HOME, OPEN))
    return 0.78 * m.out(room(1.9, 4200))
