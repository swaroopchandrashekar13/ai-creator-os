"""The sound of Short 3: water, a clock that runs, two rings of a telephone, paper."""
from ...kit import ends, word
from ...sound import *  # noqa: F403
from .score import put
from .score import flow, torrent
from ..tricks.score import AWAY, HOME, OPEN, bed
from .score import STEPS_BACK, quiet_room, rainfall, telephone, ticks


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    quiet_room(m, END)
    n = word("q1", "when") - 0.12
    f = word("q1", "flood") - 0.25
    torrent(m, 0.0, f + 0.1, 0.40)
    flow(m, f, n + 0.2, ((0, 0.7), (n - f, 0.8)), 0.28, 7, 0.5)
    e = ends("q1") - 0.9
    for j in range(3):
        put(m, e + 0.35 * j, 3 + j, 0.38)
    ticks(m, ends("q1") + 0.2, a1("ask") - 0.05, 1.0, 0.22)
    ticks(m, a0("ten") + 0.05, word("q2", "ten", 1) + 0.2, 0.125, 0.11, False)
    put(m, word("q2", "ten", 1) + 0.1, 8, 0.44)
    telephone(m, a0("rang") - 0.05, 0.19)
    bed(m, a0("rang") + 0.2, a1("none"), 0.24, (HOME, OPEN))
    put(m, word("q3", "somebody") - 0.1, 9, 0.34)
    put(m, a0("none") + 0.02, 10, 0.34)
    ticks(m, a0("late") + 0.05, word("q5", "half") + 0.1, 0.125, 0.11, False)
    put(m, word("q5", "half") - 0.1, 11, 0.42)
    put(m, word("q5", "six") - 0.15, 12, 0.48)
    rainfall(m, a0("more") - 0.1, END - 0.2, 0.18, 61)
    bed(m, a0("more"), END - 0.4, 0.22, (AWAY, OPEN))
    return 0.66 * m.out(room(1.7, 4200))
