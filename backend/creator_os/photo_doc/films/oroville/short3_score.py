"""The sound of Short 3: water that is let in, and lifts."""

from ...kit import word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, bed, never_quite_nothing
from .score import flow


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    flow(m, 0.0, a1("bang") + 0.2, [(0, 0.45), (0.5, 0.55), (a1("bang") - 0.4, 0.4)], 0.17)
    w = word("w2", "water") - 0.55
    flow(m, a0("nothing"), a1("nothing") + 0.4, [(0, 0), (0.3, 0.25), (w - a0("nothing"), 0.30), (w - a0("nothing") + 0.4, 0.95), (a1("nothing") - a0("nothing"), 0.8)], 0.21, 74)
    s, u = a0("cracks"), word("w4", "pushes") - 0.30
    e = a1("lifted")
    flow(m, s, e + 0.25, [(0, 0), (0.4, 0.40), (u - s - 0.4, 0.50), (u - s + 0.6, 0.85), (e - s - 0.2, 1.1)], 0.25, 78, 0.7)
    put(m, word("w3", "decided") - 0.33, 5, 0.42)
    bed(m, 0.4, a1("cracks"), 0.36, (AWAY, HOME))
    d = word("w6", "sunday") - 0.10
    flow(m, d, word("w6", "danger"), [(0, 0), (0.3, 0.85), (word("w6", "danger") - d - 0.6, 0.75)], 0.27, 90)
    air(m, word("w6", "danger") - 0.4, END, 0.18, 90, 560, 13)
    bed(m, a0("sunday") + 0.1, END - 0.4, 0.40, (HOME, OPEN))
    return 0.78 * m.out(room(1.9, 4200))
