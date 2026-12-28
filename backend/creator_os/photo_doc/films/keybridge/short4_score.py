"""The sound of Short 4: machines that run down, telephones, and a clock that does not stop."""

import numpy as np

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..titanic.score import sea, ticks
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing, relay
from .score import button, dies, idle, machines


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    sea(m, 0.0, a1("ask") + 0.2, 0.10, 41)
    machines(m, 0.0, a1("lost"), dies(0.75), 0.75)
    m.add(at_level(relay(5, 300, 3000), 0.38), 0.75, 1, 0, 0.25)
    button(m, word("p2", "close") - 0.12)
    bed(m, a0("ask"), ends("p2") - 0.3, 0.22, (AWAY, HOME))
    for j, w in enumerate(("ten", "minute", "or")):
        put(m, word("p2", w) - (0.35 if w == "minute" else 0.12), 10 + j, 0.30, -0.3)
    ticks(m, ends("p2") + 0.1, a1("ask") - 0.1, 0.26)
    put(m, word("p3", "hundred") - 0.3, 14, 0.50)
    first = word("p3", "pilot") - 0.1
    for t in np.arange(first, word("p3", "police", 1) + 0.9, 0.5):
        m.add(tick(True), t, 0.14, 0, 0.3)
    for j, (w, n) in enumerate((("pilot", 0), ("office", 1), ("police", 1))):
        button(m, word("p3", w, n) - 0.1, j, 0.12)
        put(m, word("p3", w, n) + 0.9, 20 + j, 0.36, -0.3 + 0.3 * j)
    bed(m, a0("quick"), a1("quick"), 0.24, (OPEN,))
    c = word("p5", "closed") - 0.1
    air(m, a0("closed") - 0.1, a1("eight") + 0.2, 0.15, 110, 900, 7)
    put(m, c, 30, 0.46)
    bed(m, word("p5", "that", 1) - 0.1, a1("closed"), 0.28, (UP,))
    bed(m, a0("eight"), a1("eight") - 0.2, 0.26, (AWAY,))
    n = word("p6", "and") - 0.1
    for t in np.arange(n, END - 0.5, 1.0):
        m.add(tick(True), t, 0.20, 0, 0.35)
    button(m, a0("yours") - 0.02)
    idle(m, a0("yours") - 0.1, END, 0.085, 5, 1.0)
    return 0.92 * m.out(room(1.7, 4200))
