"""Sound for the first Short: one chord while you search, and the engines at the end. The house rules are the film's."""

from ...kit import starts, word
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN


def tools(m, P):
    """What the three Shorts share."""

    def bed(a, b, g, chord):
        m.add(warm(chord, b - a + 2.0, 1.8, 2.2), a, g, wet=0.35)

    def engine(a, b, shape, g, seed=40):
        m.add(rumble(b - a, shape, 30, 180, seed), a, g, wet=0.10)
        m.add(water(b - a, shape, seed + 1, 200, 1300), a, 0.30 * g, wet=0.12)

    def air(a, b, g, seed=5):
        L = b - a
        m.add(water(L, lin([(0, 0), (min(0.6, L / 3), 1), (L - min(0.6, L / 3), 1), (L, 0)]), seed, 90, 340), a, g, wet=0.2)

    return bed, engine, air


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    bed, engine, air = tools(m, P)
    air(0.0, END, 0.06, 21)
    bed(0.0, a1("v_blink"), 0.48, OPEN)
    bed(a0("v_chennai"), a1("v_chennai"), 0.40, AWAY)
    bed(a0("v_divide"), a1("v_dot"), 0.44, HOME)
    a, c = a0("v_why"), word("s6", "that") - 0.3
    engine(a, END, lin([(0, 0), (0.5, 0.8), (c - a, 0.8), (c - a + 1.0, 0.25), (END - a - 0.4, 0.2), (END - a, 0)]), 0.28)
    bed(starts("s6") + 1.5, END, 0.46, OPEN)
    return 0.65 * m.out(room(1.6, 4200))  # as far under the voice as in the film
