"""Sound for the third Short: a clock while you decide, and next to nothing under the real landing."""

from ...kit import ends
from ...sound import *  # noqa: F403
from .score import AWAY, OPEN, UP
from .short_score import tools


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    bed, engine, air = tools(m, P)
    air(0.0, END, 0.06, 21)
    t = ends("s3") + 0.1
    bed(0.0, t, 0.42, AWAY)
    for j in range(3):
        m.add(tick(True), t + 0.1 + j, 0.30, 0, 0.35)
    bed(a0("v_chose"), a1("v_chose"), 0.44, UP)
    a, b = a0("v_real"), a1("v_real")
    engine(a, b, lin([(0, 0), (1.0, 0.4), (b - a - 2.0, 0.6), (b - a - 0.8, 0.2), (b - a, 0)]), 0.20)
    bed(a0("v_landed"), END, 0.52, OPEN)
    return m.out(room(1.6, 4200))
