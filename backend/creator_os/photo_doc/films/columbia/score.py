"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

The house rules: nothing scratches, sweeps or hits. Sounds come only from things you can see: an engine far away, an office at night, air
around a wing, a clock. Everything sits far below the voice. There are two silences in this film: after "This is what it did", and
under the seven names. Nothing plays there on purpose."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403

HOME, AWAY, OPEN = (45, 52, 57, 61), (42, 54, 57, 61), (50, 57, 62, 66)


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

    def engine(a, b, shape, g, seed=40, hiss=0.35):
        """A rocket, a long way off: mostly felt."""
        L = b - a
        m.add(rumble(L, shape, 30, 190, seed), a, g, wet=0.12)
        m.add(water(L, shape, seed + 1, 200, 1500), a, hiss * g, wet=0.15)

    names0 = ends("p5") + 0.6
    air(0.0, names0, 0.07, 80, 300, 21)  # never quite nothing: complete silence sounds like a fault
    air(names0, END, 0.05, 80, 300, 22)
    # the first seconds: her shuttle, an office at night, a hangar
    bed(0.0, word("o1", "nasa") + 0.6, 0.55, (OPEN,))
    air(word("o1", "nasa") - 0.4, a1("unsent") + 0.2, 0.22, 90, 340, 5)
    bed(a0("lost") + 0.2, a1("cards"), 0.50, (AWAY, HOME, OPEN))
    # evidence 1: the launch
    a, b = a0("crowd"), a1("hit")
    at = lambda q: q - a
    go, slow = ends("c1") + 0.35, word("c2", "here") - 0.1
    engine(a, b + 0.4, lin([(0, 0), (1.2, 0.55), (at(a0("flying")), 0.6), (at(a0("flying")) + 0.8, 1.0), (at(a0("watch")) - 0.3, 0.9), (at(a0("watch")) + 0.6, 0.45), (at(go), 0.6), (at(go) + 0.5, 1.0), (at(a0("again")), 0.6), (at(slow) + 0.4, 0.42), (at(b) - 0.8, 0.40), (at(b) + 0.4, 0)]), 0.30)
    air(a0("blind"), a1("blind") + 0.2, 0.16, seed=6)
    # evidence 2, 3 and 4
    bed(a0("big"), a1("unsure") + 0.2, 0.40, (HOME, OPEN))
    bed(a0("rule") + 0.4, a1("used_to") + 0.2, 0.40, (OPEN, HOME, AWAY))
    bed(a0("missing") + 0.3, a1("circle") - 0.4, 0.42, (AWAY, OPEN))
    # the decision: an office, a clock
    air(a0("day_seven"), a1("day_seven") + 0.2, 0.24, 90, 340, 8)
    bed(a0("weigh"), a1("weigh"), 0.38, (AWAY, HOME))
    e = ends("v6") + 0.25
    for j in range(5):
        m.add(tick(True), e + j, 0.30, 0, 0.35)
    # what he wrote: only the room he sat in, and a chord when he has finished
    air(a0("his_words"), a1("closed") + 0.2, 0.24, 90, 340, 9)
    bed(ends("h3") - 0.2, a0("why") + 1.2, 0.42, (AWAY,))
    m.add(clunk(), word("h5", "closed") - 0.1, 0.10, 0, 0.12)
    bed(a0("somebody_else"), a1("told") - 0.6, 0.40, (HOME, OPEN))
    # the way home: one long sound that grows with the heat, and stops
    a, b = a0("homeward"), names0
    at = lambda q: q - a
    s, n = word("p3", "silent") - 0.3, starts("p4") - 0.1
    engine(a, b, lin([(0, 0), (1.5, 0.16), (at(a0("hot")), 0.24), (at(a1("hot")), 0.70), (at(s), 0.95), (at(s) + 1.0, 0.70), (at(n), 0.55), (at(n) + 2.5, 0.18), (at(b) - 0.6, 0.06), (at(b), 0)]), 0.32, 50, 0.5)
    # the hangar and the test: nothing at all under "this is what it did"
    air(a0("floor"), a0("test") - 0.1, 0.20, seed=14)
    bed(a0("other"), a1("days") + 0.3, 0.42, (OPEN, HOME, AWAY))
    # the one thing to take home
    air(a0("lesson"), a1("lesson"), 0.14, seed=17)
    bed(starts("e1") - 0.4, END - 0.6, 0.55, (HOME, OPEN, AWAY, HOME))
    return 0.78 * m.out(room(1.9, 4200))  # measured in the pauses, this film's sounds came out louder than those of the films before it
