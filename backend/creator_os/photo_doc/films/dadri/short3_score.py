"""The sound of Short 3: the engines inside the cloud, and silence where the film is silent, too."""

import numpy as np

from ...kit import word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, bed, never_quite_nothing
from .score import engines


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    engines(m, 0.0, a1("asked") + 0.2, 0.90, 5, lambda t: np.ones_like(t) * 0.8, 0.6)
    bed(m, 1.4, a1("asked"), 0.22, (AWAY, HOME))
    put(m, word("v1", "eighteen") - 0.12, 10, 0.34)
    n = word("v2", "that") - 0.12
    air(m, a0("coming") - 0.1, n + 0.2, 0.16, 90, 700, 8)
    engines(m, n - 0.1, a1("coming") + 0.1, 0.42, 25)
    bed(m, a0("coming") + 0.1, a1("coming"), 0.22, (OPEN, HOME))
    put(m, word("v2", "three") - 0.15, 20, 0.32, 0.2)
    engines(m, a0("knew") - 0.1, a1("knew") + 0.2, 0.90, 55, lambda t: np.ones_like(t) * 0.8, 0.5)
    q = word("v4", "three") - 0.15
    engines(m, a0("late") - 0.1, q, 0.42, 35, leave=0.9)
    engines(m, a0("why") - 0.05, END, 0.55, 45, leave=1.2)
    bed(m, a0("why"), END - 0.3, 0.26, (AWAY, OPEN))
    return 0.86 * m.out(room(1.7, 4200))
