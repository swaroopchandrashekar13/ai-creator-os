"""The sound of Short 2: water on both sides of the choice, and five ticks."""

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import air
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import flow, ticks


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    flow(m, 0.0, a1("wall") + 0.3, [(0, 0.6), (0.6, 0.85), (a1("wall") - 0.5, 0.75)], 0.28)
    r = word("v2", "ramp") - 0.35
    air(m, a0("one_way"), a1("broken") + 0.2, 0.20, 90, 620, 7)
    flow(m, r, a1("one_way") + 0.3, [(0, 0), (0.3, 0.9), (a1("one_way") - r - 0.1, 0.8)], 0.24, 74)
    bed(m, a0("one_way") + 0.2, ends("v4"), 0.38, (AWAY, HOME, AWAY))
    flow(m, a0("vote"), a1("vote"), [(0, 0), (0.6, 0.55), (a1("vote") - a0("vote") - 0.5, 0.55)], 0.10, 76, 0.4)
    ticks(m, ends("v4") + 0.15, a1("vote") - 0.30)
    s = a0("opened")
    flow(m, s - 0.05, a1("opened") + 0.6, [(0, 0), (0.25, 1.05), (a1("opened") - s, 0.85)], 0.32, 96, 0.75)
    air(m, a1("opened"), END, 0.16, 90, 560, 13)
    bed(m, a0("standing") + 0.1, END - 0.4, 0.42, (HOME, OPEN, UP))
    return 0.78 * m.out(room(1.9, 4200))
