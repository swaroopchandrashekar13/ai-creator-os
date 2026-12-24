"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

The house rules: nothing scratches, sweeps or hits. Sounds come only from things you can see: water, wind over a valley, a telephone, a
clock, a tape machine. Everything sits far below the voice, and the only chord is one that you notice when it stops.

The water is the film's own voice. It is a trickle when it is clear, and it grows with the hole; when the dam breaks nobody speaks over it."""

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

    def flow(a, b, shape, g, seed=70, deep=0.6):
        """Water: a rush, and under it the weight of it."""
        L = b - a
        m.add(water(L, shape, seed, 260, 2600), a, g, wet=0.18)
        if deep:
            m.add(rumble(L, shape, 36, 170, seed + 1), a, deep * g, wet=0.1)

    air(0.0, a0("minutes"), 0.07, 80, 300, 21)  # never quite nothing: complete silence sounds like a fault
    air(a0("minutes"), END, 0.07, 80, 300, 22)
    # the first seconds: the hole, then the dam gone
    c, e = a0("gone"), a1("gone")
    flow(0.0, e + 0.3, lin([(0, 0.0), (0.25, 0.55), (c - 0.4, 0.75), (c + 0.4, 1.15), (e - 0.5, 0.9), (e + 0.3, 0)]), 0.30)
    bed(a0("first"), a1("cards"), 0.55)
    # evidence 1
    air(a0("dam"), a1("dam") + 0.3, 0.26, 90, 620, 7)
    bed(a0("soil"), a1("cement"), 0.40, (HOME, OPEN))
    w, t, L = word("c3", "water") - 0.5 - a0("grain"), word("c3", "takes") - a0("grain"), a1("grain") - a0("grain")
    flow(a0("grain"), a1("grain"), lin([(0, 0), (w, 0), (w + 1.0, 0.35), (t, 0.40), (t + 1.8, 0.9), (L - 0.7, 1.0), (L, 0)]), 0.24, 74, 0.35)
    # evidence 2 and 3
    air(a0("lake"), a1("fill") + 0.3, 0.26, 90, 620, 11)
    air(a0("drain"), a1("drain") + 0.2, 0.18, 70, 340, 5)
    bed(a0("wells"), a1("alarmed"), 0.42, (OPEN, HOME, AWAY))
    air(a0("into"), a1("into") + 0.2, 0.16, seed=6)
    # evidence 4: clear water makes almost no sound, and then nothing is heard but the question
    air(a0("clear"), word("m4", "mud") - 0.4, 0.20, 90, 620, 12)
    L = a1("inside") - a0("inside")
    flow(a0("inside") - 0.1, a1("inside") + 0.2, lin([(0, 0), (0.5, 0.8), (L - 0.5, 1.0), (L + 0.3, 0)]), 0.26, 76, 0.5)
    # the decision: an office, a telephone, a clock
    air(a0("office"), a1("office") + 0.2, 0.18, seed=8)
    bed(a0("below"), a1("weigh"), 0.40, (AWAY, HOME))
    e = ends("v6") + 0.25
    for j in range(5):
        m.add(tick(True), e + j, 0.30, 0, 0.35)
    # what he did
    air(a0("offices"), a1("offices") + 0.2, 0.18, seed=9)
    w, L = word("h4", "roar") - 0.2 - a0("burst"), a1("burst") - a0("burst")
    flow(a0("burst"), a1("burst") + 0.3, lin([(0, 0), (w, 0.1), (w + 0.6, 1.0), (w + 2.2, 0.8), (L - 1.0, 0.5), (L + 0.3, 0)]), 0.30, 78)
    m.add(clunk(), word("h4", "called") + 0.1, 0.16, 0, 0.12)
    air(a0("sheriff"), a0("radio") + 0.4, 0.16, seed=10)
    c = word("h6", "radio") - 0.25
    m.add(clunk(), c + 0.05, 0.14, 0, 0.12)
    air(c, a1("radio") + 0.2, 0.17, 160, 900, 14)
    bed(a0("smaller") - 0.3, a1("smaller") + 0.6, 0.40, (AWAY,))
    # that morning: one long sound that only grows
    a, b = a0("leaking"), a1("broke")
    at = lambda q: q - a
    k = word("p4", "broke") - 0.15
    flow(a, b + 0.8, lin([(0, 0), (1.0, 0.26), (at(starts("p2")), 0.30), (at(word("p2", "slid")), 0.42), (at(a0("climbing")), 0.50), (at(ends("p3")), 0.62), (at(starts("p4")), 0.62), (at(k), 0.72), (at(k + 0.7), 1.65), (at(b - 1.6), 1.5), (at(b + 0.8), 0)]), 0.42, 90)
    air(a0("minutes"), a1("minutes") + 0.3, 0.26, 90, 620, 15)
    # the valley: nothing under the number, then one chord
    bed(ends("a1") + 0.7, a1("out_in_time") + 0.6, 0.42, (HOME, OPEN))
    # the report, and the one thing to take home
    air(a0("again"), a1("again") + 0.2, 0.18, seed=16)
    bed(a0("page") + 0.8, a1("slow_way") + 0.4, 0.42, (AWAY, HOME, OPEN))
    air(a0("lesson"), a1("lesson"), 0.16, seed=17)
    bed(starts("e1") - 0.4, END - 0.6, 0.55, (HOME, OPEN, AWAY, HOME))
    return m.out(room(1.9, 4200))
