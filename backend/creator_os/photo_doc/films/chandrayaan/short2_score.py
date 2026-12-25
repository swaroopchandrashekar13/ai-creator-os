"""Sound for the second Short: engines, and quiet after the crash."""

from ...kit import word
from ...sound import *  # noqa: F403
from .score import HOME, OPEN
from .short_score import tools


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    bed, engine, air = tools(m, P)
    air(0.0, END, 0.06, 21)
    h, k, z = word("s2", "harder") - 0.3, word("s4", "sped") - 0.3, a1("v_rush")
    engine(0.0, z, lin([(0, 0.5), (0.4, 0.8), (a0("v_engines"), 0.55), (h, 0.55), (h + 0.8, 1.0), (a0("v_turn"), 0.7), (a0("v_rush"), 0.7), (k, 0.7), (k + 0.6, 1.0), (z - 0.22, 1.0), (z - 0.04, 0)]), 0.30)
    bed(a0("v_told") + 0.3, a1("v_told") + 0.4, 0.44, HOME)
    bed(a0("v_next"), END, 0.50, OPEN)
    return 0.65 * m.out(room(1.6, 4200))  # as far under the voice as in the film
