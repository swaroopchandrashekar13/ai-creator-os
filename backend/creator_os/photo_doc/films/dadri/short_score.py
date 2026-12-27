"""The sound of Short 1: the air of a big platform, three notes before an announcement, and a train that rolls in. The announcements themselves are in
the voice track; the narrator talks over the first one, and that is the trick."""

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..titanic.score import hum
from ..tricks.score import AWAY, HOME, OPEN, at_level, bed, never_quite_nothing
from .score import engines, ticks


def gong(m, t, g=0.13):
    """Three soft notes from the loudspeakers: somebody is about to speak."""
    x = T(0.9)
    for j, f in enumerate((659, 523, 587)):
        y = (np.sin(2 * np.pi * f * x) + 0.22 * np.sin(2 * np.pi * 2 * f * x)) * np.exp(-x / 0.26) * np.minimum(1, x / 0.008)
        m.add(at_level(y, g), t + 0.21 * j, 1, 0.1 * (j - 1), 0.30)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    air(m, 0.0, a1("which") + 0.2, 0.26, 180, 1500, 21)
    air(m, 0.0, a1("which") + 0.2, 0.16, 70, 260, 23)
    bed(m, 0.2, starts("s1") + 5.0, 0.22, (HOME, OPEN))
    gong(m, starts("t1") - 0.66)
    put(m, word("s2", "bag") - 0.1, 11, 0.28, -0.3)
    t = starts("s3") - 0.2
    hum(m, t, a1("which") + 0.2, 0.34, 27, 1.2)  # the train
    ticks(m, ends("s3") + 0.12, a1("which") - 0.15, 4)
    h = word("s4", "you", 4) - 0.12
    air(m, a0("boards") - 0.1, h + 0.1, 0.16, 180, 1200, 25)
    for j, q in enumerate((word("s4", "mumbai") - 0.3, word("s4", "your", 2) + 0.2)):
        put(m, q, 20 + j, 0.34, -0.2 + 0.4 * j)
    bed(m, a0("boards") + 0.1, a1("boards") - 0.1, 0.24, (OPEN, HOME, AWAY))
    n = word("s5", "in") - 0.12
    air(m, a0("there") - 0.1, n + 0.1, 0.16, 180, 1200, 29)
    engines(m, n - 0.05, END, 0.55, 45, leave=1.2)
    bed(m, n, END - 0.3, 0.26, (AWAY, OPEN))
    return 0.86 * m.out(room(1.7, 4200))
