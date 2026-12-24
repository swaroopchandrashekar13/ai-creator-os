"""Sound for the vertical Short: the same three rules as the film's. Nothing scratches, sweeps or hits."""

from ...kit import starts, word
from ...sound import *  # noqa: F403
from .score import AWAY, HOME, OPEN


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]

    def bed(a, b, g, chord):
        m.add(warm(chord, b - a + 2.0, 1.8, 2.2), a, g, wet=0.35)

    def air(a, b, g, lo=90, hi=420, seed=3):
        L = b - a
        m.add(water(L, lin([(0, 0), (min(0.5, L / 3), 1), (L - min(0.5, L / 3), 1), (L, 0)]), seed, lo, hi), a, g, wet=0.2)

    bed(0.0, a1("v_puzzle") - 0.6, 0.55, HOME)
    air(a0("v_no"), a1("v_no") + 0.2, 0.26, 90, 620, 7)
    air(a0("v_room"), a1("v_room") + 0.2, 0.18)
    bed(a0("v_reveal"), starts("s7") - 0.6, 0.50, OPEN)
    c = word("s7", "seven")  # and nothing under this sentence
    bed(max(c + 2.0, a0("v_why") - 0.3), a1("v_why"), 0.45, AWAY)
    bed(a0("v_hat"), END, 0.55, HOME)
    return m.out(room(1.6, 4200))
