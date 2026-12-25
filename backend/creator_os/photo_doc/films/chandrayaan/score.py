"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

The house rules: nothing scratches, sweeps or hits. Sounds come only from things you can see: engines, a night at home, a clock. The Moon
itself is silent, so an engine is only felt, as if you sat inside. Twice there is almost nothing on purpose: after the signal stops, and
while the real pictures of the landing run."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403

HOME, AWAY, OPEN, UP = (45, 52, 57, 61), (42, 54, 57, 61), (50, 57, 62, 66), (47, 54, 59, 62)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]

    def bed(a, b, g, chords=(HOME, OPEN, AWAY), step=9.0):
        k = max(1, round((b - a) / step))
        L = (b - a) / k
        for j in range(k):
            m.add(warm(chords[j % len(chords)], L + 3.0, 3.0, 3.2), a + j * L - (1.5 if j else 0), g, wet=0.35)

    def air(a, b, g, lo=90, hi=420, seed=3):
        """The sound of a place in which nothing happens."""
        L = b - a
        m.add(water(L, lin([(0, 0), (min(0.8, L / 3), 1), (L - min(0.8, L / 3), 1), (L, 0)]), seed, lo, hi), a, g, wet=0.2)

    def engine(a, b, shape, g, seed=40, hiss=0.30):
        """Rocket engines as you would feel them from inside."""
        L = b - a
        m.add(rumble(L, shape, 30, 180, seed), a, g, wet=0.10)
        m.add(water(L, shape, seed + 1, 200, 1300), a, hiss * g, wet=0.12)

    def burn(name, k0=0.7, k1=1.0, g=0.26, seed=40, start=0.5):
        a, b = a0(name), a1(name)
        engine(a, b, lin([(0, 0), (start, k0), (b - a - 0.4, k1), (b - a, 0)]), g, seed)

    air(0.0, END, 0.05, 80, 300, 21)  # never quite nothing: complete silence sounds like a fault
    # the first seconds
    bed(0.0, a1("chennai"), 0.50, (OPEN, HOME))
    burn("braked", 0.8, 1.0, 0.28, 41, 0.3)
    bed(a0("first") + 0.1, a1("cards"), 0.50, (AWAY, HOME, OPEN))
    # evidence 1: the way down; the engines stop where the signal stops
    bed(a0("ready"), a1("ready") + 0.4, 0.38, (HOME,))
    a, s = a0("parachute"), word("d5", "stopped")
    e = word("d2", "engines") - a
    at = lambda q: q - a
    engine(a, s, lin([(0, 0), (e - 0.6, 0.02), (e + 0.2, 0.75), (at(a0("down")), 0.7), (at(a1("down")), 0.95), (at(s) - 0.05, 0.9), (at(s), 0)]), 0.28, 42)
    # evidence 2: a night with two laptops
    bed(a0("flyover"), a1("flyover") + 0.2, 0.40, (AWAY,))
    air(a0("laptops"), a1("laptops") + 0.2, 0.22, 90, 340, 5)
    bed(a0("compare"), a1("speck") + 0.3, 0.42, (OPEN, HOME, UP, AWAY))
    # evidence 3 and 4
    bed(a0("parliament"), a1("parliament"), 0.38, (AWAY, HOME))
    h = word("b1", "harder") - 0.3 - a0("engines")
    L = a1("engines") - a0("engines")
    engine(a0("engines"), a1("engines"), lin([(0, 0), (0.4, 0.45), (h, 0.5), (h + 0.8, 1.0), (L - 0.4, 0.9), (L, 0)]), 0.30, 43)
    bed(a0("errors"), a1("errors") + 0.2, 0.36, (HOME, AWAY))
    burn("turn", 0.7, 0.9, 0.26, 44)
    bed(a0("target"), a1("target"), 0.36, (AWAY,))
    k, L = word("t3", "sped") - 0.2 - a0("rush"), a1("rush") - a0("rush")
    engine(a0("rush"), a1("rush"), lin([(0, 0), (0.5, 0.6), (k, 0.65), (k + 0.6, 1.0), (L - 0.22, 1.0), (L - 0.04, 0)]), 0.32, 45)
    bed(starts("t5") - 0.3, a1("nothing"), 0.40, (HOME,))
    # the decision: a clock, and nothing else
    bed(a0("incharge"), a1("choose"), 0.36, (OPEN, AWAY, HOME))
    e = ends("v5") + 0.25
    for j in range(5):
        m.add(tick(True), e + j, 0.30, 0, 0.35)
    # what India did
    bed(a0("chose"), a1("stronger") + 0.3, 0.42, (UP, OPEN, HOME, UP))
    # the landing: only the engines, very far down, and then not even they
    a, b = a0("landing"), a1("landing")
    engine(a, b, lin([(0, 0), (1.5, 0.35), (b - a - 3.0, 0.55), (b - a - 1.2, 0.2), (b - a - 0.3, 0)]), 0.20, 46)
    bed(a0("landed") + 0.1, a1("fromabove"), 0.50, (OPEN, UP, HOME, OPEN))
    # the one thing to take home
    bed(starts("e1") - 0.4, END - 0.6, 0.55, (HOME, OPEN, UP, HOME))
    return 0.70 * m.out(room(1.9, 4200))  # turned down after measuring the pauses: about twenty decibels under the voice, like the films before it
