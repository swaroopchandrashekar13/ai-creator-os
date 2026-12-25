"""Sound for the second Short: an office at night, and one chord when he has not sent it."""

from ...kit import starts
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN
from .short_score import tools


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    bed, engine, air = tools(m, P)
    air(0.0, a1("v_email") + 0.2, 0.30)
    a, b = a0("v_wing"), a1("v_wing")
    engine(a, b, lin([(0, 0), (0.4, 0.8), ((b - a) / 2, 0.6), (b - a, 0)]), 0.28)
    air(a0("v_words"), a1("v_kept"), 0.30, 9)
    bed(a0("v_words") + 0.2, a1("v_words") - 0.4, 0.36, OPEN)
    bed(a0("v_kept") + 0.6, a1("v_lost"), 0.46, AWAY)
    bed(starts("s8") - 0.4, END, 0.52, HOME)
    return 0.78 * m.out(room(1.6, 4200))  # as far under the voice as in the film
