"""The sound of Short 1: water, and nothing at all under the sheriff's message."""

from ...kit import starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, bed, never_quite_nothing
from .score import flow


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    flow(m, 0.0, a1("told") + 0.4, [(0, 0.6), (0.6, 0.85), (a1("told") - 0.6, 0.75)], 0.28)
    air(m, a0("below") - 0.2, a0("hill") + 0.4, 0.17, 90, 620, 5)
    bed(m, a0("drill") + 0.3, a1("below"), 0.40, (AWAY, HOME))
    s, mo, n = a0("hill"), word("h4", "move") - 0.35, word("s2", "but") - 0.05
    flow(m, s, n + 0.6, [(0, 0), (0.4, 0.75), (a0("dig") - s, 0.60), (mo - s, 0.72), (a1("dig") - s, 1.0), (a1("feared") - s, 1.15), (n - s, 0.35)], 0.20, 90, 0.75)
    put(m, word("s2", "geologists") + 0.05, 5, 0.5)
    bed(m, n, END - 0.4, 0.28, (HOME, OPEN))
    put(m, starts("s3") + 0.02, 9, 0.25)
    return 0.78 * m.out(room(1.9, 4200))
