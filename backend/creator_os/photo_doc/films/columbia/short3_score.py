"""Sound for the third Short. Nothing plays while the hole is on the screen."""

from ...kit import ends, starts
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN
from .short_score import tools


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    bed, _, air = tools(m, P)
    air(0.0, END, 0.09, 7)
    bed(0.0, a1("v_told") - 0.6, 0.48, OPEN)
    bed(a0("v_nobody"), ends("s5") - 1.6, 0.44, AWAY)
    bed(starts("s6") - 0.4, END, 0.52, HOME)
    return 0.78 * m.out(room(1.6, 4200))  # as far under the voice as in the film
