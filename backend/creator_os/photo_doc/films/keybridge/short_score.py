"""The sound of Short 1: a toy ship on water, one knock, and a bridge of wood that breaks bar by bar."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import put
from ..titanic.score import ticks
from ..tricks.score import HOME, OPEN, UP, bed, never_quite_nothing
from .score import MEETS, button, falls, glides, idle, knock
from .short_shots import AGAIN, SLOWER


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    glides(m, 0.0, 2.6, 0.17)
    bed(m, 1.8, ends("m1"), 0.20, (HOME, OPEN))
    for j, w in enumerate(("only", "half", "all")):
        put(m, word("m1", w) - 0.12, 10 + j, 0.30, -0.3)
    ticks(m, ends("m1") + 0.1, a1("guess") - 0.1, 0.26)
    h = word("m2", "happened")
    glides(m, h - MEETS, h, 0.15)
    knock(m, h, 0.46)
    b = ends("m3") + 0.75
    glides(m, b - MEETS, b, 0.18, 63)
    for w in ("weight", "energy"):
        put(m, word("m3", w) + 0.3, 40, 0.34, -0.3)
    falls(m, b, a1("fall") + 0.1, 1.0, 1.0)
    put(m, starts("m4") - 0.02, 21, 0.50)
    t = word("m4", "take") - 0.1
    bed(m, word("m4", "one"), t, 0.22, (UP,))
    falls(m, t - (AGAIN - MEETS) / SLOWER, a1("answer"), SLOWER, 0.50, t)
    n = word("m5", "and") - 0.1
    bed(m, a0("real"), n + 0.5, 0.22, (HOME,))
    button(m, n - 0.02)
    idle(m, n - 0.1, END, 0.085, 5, 1.0)
    for j in range(int(a1("real") - word("m5", "seventy")) + 1):
        m.add(tick(True), word("m5", "seventy") + j, 0.24, 0, 0.35)
    return 0.92 * m.out(room(1.7, 4200))
