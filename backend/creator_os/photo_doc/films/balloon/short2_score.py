"""The sound of Short 2: a poster, a chart, seventeen dots, and one chord more when the others light up."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing
from .evidence import GOOD
from .score import bead, burning, put


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    put(m, 0.16, 1, 0.4)
    t = ends("r1")
    for j in range(int(starts("r2") - 0.2 - t)):
        m.add(tick(True), t + 0.3 + j, 0.32, 0, 0.35)
    bed(m, 0.2, a1("missing_"), 0.36, (HOME, OPEN))
    put(m, word("r3", "now") - 0.35 + 0.32, 20, 0.5)
    bed(m, a0("look") + 0.4, a1("look"), 0.38, (HOME, AWAY))
    t0 = word("r5", "flights") - 0.05
    for j in range(len(GOOD)):
        m.add(at_level(bead(j), 0.30), t0 + 0.085 * j + 0.30, 1, -0.1 + 0.6 * j / 16, 0.25)
    put(m, word("r6", "going") - 0.35 + 0.42, 80, 0.7, -0.3)
    bed(m, starts("r6") - 0.2, a1("rest") - 0.3, 0.34, (HOME, OPEN))
    a, z = a0("was"), word("r7", "and") - 0.05
    burning(m, a, z, lin([(0, 0.2), (0.5, 0.8), (z - a - 0.6, 0.8), (z - a, 0)]), 0.26, 91)
    bed(m, z - 0.3, a0("best") + 0.4, 0.36, (AWAY, HOME))
    bed(m, word("r8", "ask") - 0.3, END - 0.3, 0.50, (UP, OPEN))
    return 0.78 * m.out(room(1.9, 4200))
