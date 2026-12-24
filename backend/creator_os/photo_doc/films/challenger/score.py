"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Three rules, from the review of the first version. Nothing scratches, sweeps or hits. Sounds come only from things you can see: a
fire, a rocket, a button, a clock. And everything sits far below the voice; the only chord is one that you notice when it stops."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403

HOME, AWAY, OPEN = (50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 62, 69)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]

    def bed(a, b, g, chords=(HOME, AWAY, OPEN), step=9.0):
        k = max(1, round((b - a) / step))
        L = (b - a) / k
        for j in range(k):
            m.add(warm(chords[j % len(chords)], L + 3.0, 3.0, 3.2), a + j * L - (1.5 if j else 0), g, wet=0.35)

    def air(a, b, g, lo=90, hi=420, seed=3):
        """The sound of a place in which nothing happens."""
        L = b - a
        m.add(water(L, lin([(0, 0), (min(0.8, L / 3), 1), (L - min(0.8, L / 3), 1), (L, 0)]), seed, lo, hi), a, g, wet=0.2)

    def burning(a, b, shape, g, seed=70):
        L = b - a
        m.add(rumble(L, shape, 40, 190, seed), a, g, wet=0.1)
        m.add(water(L, shape, seed + 1, 200, 1900), a, 0.55 * g, wet=0.15)

    air(0.0, a0("lost") - 0.2, 0.07, 80, 300, 21)  # never quite nothing: complete silence sounds like a fault. Except once
    air(a0("inquiry"), END, 0.07, 80, 300, 22)
    # the first seconds: fire, then the cold morning
    c = word("o1", "engineers") - 0.35
    burning(0.0, c + 0.25, lin([(0, 0.0), (0.12, 1.0), (c - 0.1, 0.9), (c + 0.25, 0)]), 0.42)
    air(c - 0.1, a0("yes") + 0.4, 0.22, 90, 620, 7)
    bed(c, a1("cards"), 0.55)
    # evidence 1
    bed(a0("stack"), a0("gap") + 1.0, 0.42, (HOME, OPEN))
    m.add(thud(66, 0.5), a1("stack") - 0.25, 0.20, wet=0.4)
    l, g, s = word("g1", "lights") - 0.2 - a0("gap"), word("g1", "bends") - a0("gap"), word("g2", "close") - a0("gap")
    L = a1("gap") - a0("gap")
    burning(a0("gap"), a1("gap"), lin([(0, 0), (l, 0), (l + 0.8, 0.8), (g + 0.8, 1.0), (s, 0.9), (s + 0.4, 0.55), (L - 0.2, 0.5), (L, 0.45)]), 0.23)
    q, L = starts("g4") + 0.5 - a0("slow"), a1("slow") - a0("slow")
    burning(a0("slow"), a1("slow"), lin([(0, 0.45), (q, 0.5), (q + 0.8, 1.0), (L - 0.9, 0.9), (L, 0)]), 0.24, 74)
    # evidence 2 and 3
    bed(a0("earlier"), a1("memo") + 0.3, 0.42)
    air(a0("weather"), a1("weather") + 0.3, 0.30, 90, 620, 11)
    air(a0("meeting"), a1("meeting") + 0.2, 0.16)
    air(a0("thermo"), a1("thermo") + 0.2, 0.24, 90, 620, 12)
    air(a0("pushback"), a1("mute"), 0.16, seed=5)
    m.add(clunk(), word("k8", "mute") + 0.05, 0.22, 0, 0.12)
    # the vote: a clock, and nothing else
    e = ends("v7") + 0.25
    for j in range(5):
        m.add(tick(True), e + j, 0.30, 0, 0.35)
    # thirty minutes
    air(a0("half"), a1("argue") + 0.2, 0.16, seed=6)
    air(a0("hat"), a1("hat") + 0.2, 0.16, seed=8)
    m.add(clunk(), starts("f1") + 0.1, 0.18, 0, 0.12)
    bed(a0("fax"), a1("top"), 0.42, (AWAY, OPEN))
    # the launch
    air(a0("cold"), a0("liftoff") + 0.4, 0.36, 90, 620, 13)
    a, b = a0("liftoff"), starts("m7") - 0.25
    at = lambda n: a0(n) - a
    say = ends("m2") - a
    burning(a, b, lin([(0, 0), (0.6, 0.45), (say, 0.55), (say + 0.6, 1.5), (at("puff") - 0.1, 1.3), (at("puff") + 0.6, 0.36), (at("plugged"), 0.36), (word("m4", "stopped") - a, 0.36), (word("m4", "burnt") - a + 0.8, 0.22),
                       (at("held"), 0.28), (ends("m5") - a, 0.32), (at("flame"), 0.42), (ends("m6") - a + 0.4, 0.8), (b - a - 0.7, 0.7), (b - a, 0)]), 0.55, 90)
    # nothing until the seven names have been read; then one chord
    n = word("m7", "with") + 2.6
    bed(n, a1("lost") + 1.4, 0.42, (HOME,), 30)
    # why, what was missing, and the one thing to take home
    bed(a0("inquiry") + 1.0, a1("turned") + 0.6, 0.40)
    bed(a0("reveal"), starts("x5") - 0.4, 0.46, (HOME, OPEN))
    air(a0("sea"), a1("sea") + 0.3, 0.26, 100, 700, 14)
    bed(starts("e1") - 0.4, END - 0.6, 0.56, (HOME, AWAY, OPEN, HOME))
    return m.out(room(1.9, 4200))
