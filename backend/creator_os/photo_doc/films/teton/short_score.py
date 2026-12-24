"""Sound for the vertical Short: the same rules as the film's. Water, a room, and one chord."""

from ...kit import starts, word
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]

    def bed(a, b, g, chord):
        m.add(warm(chord, b - a + 2.0, 1.8, 2.2), a, g, wet=0.35)

    def flow(a, b, shape, g, seed=70, deep=0.6):
        m.add(water(b - a, shape, seed, 260, 2600), a, g, wet=0.18)
        m.add(rumble(b - a, shape, 36, 170, seed + 1), a, deep * g, wet=0.1)

    bed(0.0, a1("v_clear") - 0.2, 0.52, HOME)
    bed(a0("v_mud"), word("s3", "where") + 0.6, 0.45, OPEN)
    a, L = a0("v_inside") - 0.1, a1("v_inside") - a0("v_inside")
    flow(a, a + L + 0.3, lin([(0, 0), (0.4, 0.8), (L - 0.3, 1.0), (L + 0.3, 0)]), 0.26, 76, 0.5)
    a, b, n = a0("v_seven"), a1("v_hole"), word("s6", "before") - 0.1
    flow(a, b + 0.3, lin([(0, 0), (0.5, 0.35), (a0("v_hole") - a, 0.45), (n - a - 0.1, 0.8), (n - a + 0.4, 1.35), (b - a - 0.8, 1.1), (b - a + 0.3, 0)]), 0.32, 80)
    bed(a0("v_call"), a1("v_call"), 0.45, AWAY)
    bed(starts("s8") - 0.4, END, 0.52, HOME)
    return m.out(room(1.6, 4200))
