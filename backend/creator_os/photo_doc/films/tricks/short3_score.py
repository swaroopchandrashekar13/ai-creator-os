"""The sound of Short 3: a button, a lamp, a clock and running water."""

from ...kit import word
from ...sound import *  # noqa: F403
from . import shots as film
from .score import AWAY, HOME, OPEN, UP, at_level, bed, board, clock, never_quite_nothing, relay


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    board(m, 0, a1("trust"))
    p = film.pressing()
    m.add(at_level(clunk(), 0.75), p, 1, 0.15, 0.25)
    m.add(at_level(relay(50, 700, 4200), 0.6), p + 0.12, 1, 0, 0.3)
    clock(m, word("c2", "is") + 0.2, a1("trust") - word("c2", "is") - 1.0)
    bed(m, a0("controlroom"), a1("nowire"), 0.42, (OPEN, AWAY))
    s, e = word("c5", "stuck") - 0.2, a1("core")
    m.add(water(e - s, lin([(0, 0), (0.5, 0.8), (e - s - 0.5, 0.8), (e - s, 0)]), 9, 250, 1900), s, 0.20, wet=0.2)
    bed(m, a0("core"), END - 0.3, 0.44, (AWAY, HOME, OPEN, UP))
    return 0.70 * m.out(room(1.6, 4200))
