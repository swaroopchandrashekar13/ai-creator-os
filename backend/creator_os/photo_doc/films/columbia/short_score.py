"""Sound for the first Short: an engine far away while the real film runs, and one chord. The house rules are the film's."""

from ...kit import starts
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN


def tools(m, P):
    """What the three Shorts share."""

    def bed(a, b, g, chord):
        m.add(warm(chord, b - a + 2.0, 1.8, 2.2), a, g, wet=0.35)

    def engine(a, b, shape, g, seed=40):
        m.add(rumble(b - a, shape, 30, 190, seed), a, g, wet=0.12)
        m.add(water(b - a, shape, seed + 1, 200, 1500), a, 0.35 * g, wet=0.15)

    def air(a, b, g, seed=5):
        L = b - a
        m.add(water(L, lin([(0, 0), (min(0.6, L / 3), 1), (L - min(0.6, L / 3), 1), (L, 0)]), seed, 90, 340), a, g, wet=0.2)

    return bed, engine, air


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    bed, engine, air = tools(m, P)
    b = a1("v_foam")
    engine(0.0, b, lin([(0, 0.4), (0.3, 0.8), (a1("v_spot"), 1.0), (a0("v_foam"), 0.6), (b - 0.6, 0.4), (b, 0)]), 0.32)
    bed(a0("v_real"), a1("v_asked"), 0.48, AWAY)
    bed(starts("s6") - 0.4, END, 0.52, HOME)
    bed(a0("v_asked") + 1.0, a1("v_asked"), 0.20, OPEN)
    return 0.78 * m.out(room(1.6, 4200))  # as far under the voice as in the film
