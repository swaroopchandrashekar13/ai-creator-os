"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

The house rules: nothing scratches, sweeps or hits. Space is silent, so an engine is only felt, as if you sat inside, and it stops where
the signal stops. The rest is one quiet chord at a time, and a clock while you decide."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403

HOME, AWAY, OPEN, UP = (43, 50, 55, 58), (39, 51, 55, 58), (46, 53, 58, 62), (48, 55, 60, 63)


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

    def engine(a, b, shape, g, seed=40, hiss=0.28):
        """A rocket engine as you would feel it from inside."""
        L = b - a
        m.add(rumble(L, shape, 30, 180, seed), a, g, wet=0.10)
        m.add(water(L, shape, seed + 1, 200, 1300), a, hiss * g, wet=0.12)

    air(0.0, END, 0.05, 80, 300, 21)  # never quite nothing: complete silence sounds like a fault
    # the first seconds: the chord stops when nobody hears from it again
    bed(0.0, word("o2", "nobody") + 0.2, 0.50, (OPEN, HOME))
    bed(a0("mistake"), a1("cards"), 0.48, (AWAY, HOME, OPEN))
    # evidence 1: the engine, and then the silence behind Mars
    bed(a0("ready"), a1("ready") + 0.4, 0.38, (HOME,))
    a, s, e = a0("braking"), word("d4", "stopped"), word("d2", "engine") - a0("braking")
    engine(a, s, lin([(0, 0), (max(0.1, e - 0.1), 0.0), (e + 0.6, 0.8), (a1("braking") - a, 0.8), (a1("braking") - a + 0.8, 0.30), (s - a - 0.05, 0.30), (s - a, 0)]), 0.27, 42)
    bed(a0("clue"), a1("clue") + 0.2, 0.38, (AWAY, HOME))
    air(a0("never"), a1("never"), 0.16, 90, 340, 5)
    # evidence 2: one wing
    bed(a0("wing"), a1("sunlight") + 0.2, 0.40, (OPEN, HOME, UP))
    bed(a0("wheels"), a1("wheels") + 0.2, 0.30, (HOME,))
    a, b, p = a0("wheels"), a1("wheels"), word("s3", "small") - 0.15
    engine(p, b, lin([(0, 0), (0.25, 0.5), (b - p - 0.3, 0.5), (b - p, 0)]), 0.16, 43)
    a, b = a0("often"), a1("often")
    for j in range(int((b - a) / 0.9)):
        engine(a + 0.9 * j, a + 0.9 * j + 0.7, lin([(0, 0), (0.12, 0.6), (0.40, 0.6), (0.7, 0)]), 0.17, 50 + j % 3)
    bed(a0("drift"), a1("drift") + 0.2, 0.36, (AWAY, HOME))
    # evidence 3 and 4
    bed(a0("number"), a1("apart") + 0.2, 0.36, (HOME, OPEN, AWAY, HOME))
    bed(a0("noticed"), a1("emails") + 0.2, 0.36, (AWAY, HOME, UP))
    bed(a0("sent"), a1("unknown"), 0.36, (OPEN, AWAY))
    # the decision: a clock, and nothing else
    bed(a0("incharge"), a1("choose"), 0.36, (OPEN, AWAY, HOME))
    e = ends("v7") + 0.25
    for j in range(5):
        m.add(tick(True), e + j, 0.30, 0, 0.35)
    # what they did: the engine once more, and then nothing
    bed(a0("talk"), a1("hour") + 0.2, 0.36, (AWAY, HOME))
    s, b = word("w3", "engine") - 0.3, a1("notime")
    engine(s, b, lin([(0, 0), (0.6, 0.8), (b - s - 0.10, 0.85), (b - s, 0)]), 0.27, 44)
    bed(starts("w5") - 0.3, a1("unseen"), 0.38, (AWAY, HOME))
    bed(a0("twodays"), a1("nothing"), 0.38, (HOME, OPEN, AWAY, HOME))
    # India's first try, and what to take home
    bed(a0("india"), a1("firsttry"), 0.46, (OPEN, UP, OPEN))
    bed(a0("ownmistake") + 0.1, word("e2", "what") - 0.2, 0.40, (AWAY,))
    bed(starts("e3") - 0.2, END - 0.6, 0.52, (HOME, OPEN, UP, HOME))
    return 0.70 * m.out(room(1.9, 4200))
