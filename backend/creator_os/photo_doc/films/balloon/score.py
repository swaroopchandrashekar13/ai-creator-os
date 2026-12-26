"""The sound of the balloon film. The burner is the only loud thing in the story, and the engines are the only loud thing in the record. Between them:
paper on wood, a clock while the viewer decides, one quiet chord at a time, and nothing at all while the names stand there."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, clock, never_quite_nothing
from . import shots as film


def burning(m, a, b, shape, g, seed=70):
    """Fire that roars: a deep part and a rushing part."""
    L = b - a
    m.add(rumble(L, shape, 40, 190, seed), a, g, wet=0.1)
    m.add(water(L, shape, seed + 1, 200, 2100), a, 0.60 * g, wet=0.15)


def blast(m, at, long, g, seed):
    """One stroke of the burner, where film.fire() lights it."""
    a = max(0.0, at)
    L = at + long + 1.2 - a
    burning(m, a, a + L, lin([(0, 0.6 if at < 0 else 0.0), (0.07, 1.0), (max(0.1, L - 1.2), 0.92), (L - 0.8, 0.28), (L, 0)]), g, seed)


def air(m, a, b, g, lo=90, hi=560, seed=3):
    """A cold morning in which nothing happens."""
    L = b - a
    m.add(water(L, lin([(0, 0), (min(0.8, L / 3), 1), (L - min(0.8, L / 3), 1), (L, 0)]), seed, lo, hi), a, g, wet=0.2)


def tap(seed=1, low=110.0):
    """A card that comes down on wood."""
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    q = np.random.default_rng(seed).standard_normal(n)
    return np.sin(2 * np.pi * low * t) * np.exp(-t / 0.030) + 0.55 * bp(q, 260, 2600) * np.exp(-t / 0.012)


def bead(j):
    """A dot that falls on the line: small, hard and always a little different."""
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    f = 620 + 28 * ((j * 7) % 5)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.011) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.005)


def put(m, t, j=0, g=0.42, pan=0.0):
    m.add(at_level(tap(j, 96 + 9 * (j % 4)), g), t, 1, pan, 0.22)


def over(m, t, j=0, pan=0.0):
    """A card is picked up, and lies down on its other side."""
    put(m, t + 0.02, 30 + j, 0.16, pan)
    put(m, t + 0.42, 40 + j, 0.46, pan)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    # the story
    for j, (i, at, long) in enumerate(film.BLASTS):
        blast(m, starts(i) + at, long, (0.30, 0.30, 0.38)[j], 70 + 3 * j)
    air(m, 0.0, a1("opening") + 0.3, 0.20)
    air(m, a0("yours") - 0.2, a1("yours") + 0.2, 0.20, seed=5)
    bed(m, 0.0, a1("seven") + 0.5, 0.42, (OPEN, HOME, UP, AWAY))
    for j in range(6):
        put(m, a0("jobs") + 0.10 + 0.10 * j, j, 0.26, -0.5 + 0.2 * j)
    s = word("a3", "joint") - 0.55
    m.add(water(a1("seven") - s, lin([(0, 0), (0.3, 1), (a1("seven") - s - 0.3, 1), (a1("seven") - s, 0)]), 31, 700, 4600), s, 0.085, wet=0.15)
    # the evidence
    b = a0("cards")
    put(m, b + 0.24, 1)
    put(m, b + 0.46, 2)
    tv, off, four, ice, note = word("b1", "television") - 0.45, starts("b2") - 0.05, word("b2", "four") - 0.45, starts("b3") + 0.15, word("c1", "he") - 0.25
    for j, t in enumerate((tv + 0.18, off + 0.24, ice + 0.24, note + 0.24)):
        put(m, t, 5 + j)
    for j in range(4):
        put(m, four + 0.16 * j, 12 + j, 0.15)
    put(m, word("c2", "shows") - 0.45 + 0.32, 20, 0.52)
    bed(m, a0("cards"), a1("proof") + 0.4, 0.40, (HOME, AWAY, OPEN))
    # the decision: a clock, and nothing else
    end = a1("vote") - 0.35
    for j in range(10):
        m.add(tick(True), end - 10 + j, 0.32, 0, 0.35)
    m.add(at_level(tap(50, 70), 0.6), end, 1, 0, 0.4)
    bed(m, a0("answers"), a1("only") - 0.8, 0.34, (HOME, OPEN))
    # what it was
    t = word("f1", "balloon") + 0.10
    over(m, t, 0)
    ringt, man, she = word("f2", "rubber") - 0.15, word("f2", "engineer") - 0.40, starts("f3") + 0.10
    for j, x in enumerate((ringt, man, she, a1("turning") - 1.00, a1("turning") - 0.75)):
        over(m, x, 1 + j)
    bed(m, t + 0.4, a1("evening"), 0.44, (AWAY, HOME, AWAY))
    # the launch stops where the picture stops
    a, z = a0("takeoff") + 0.2, word("f6", "lost") + 0.55
    burning(m, a, z, lin([(0, 0), (1.6, 0.55), (3.6, 1.0), (z - a - 0.9, 0.75), (z - a, 0)]), 0.34, 91)
    # what was missing
    air(m, a0("again"), END, 0.05, 80, 300, 22)
    bed(m, a0("again") + 0.4, starts("g3") - 0.4, 0.34, (HOME, OPEN))
    seven_ = word("g2", "seven") - 0.05
    for j in range(7):
        put(m, seven_ + 0.09 * j, 60 + j, 0.15, -0.5 + 0.15 * j)
    put(m, starts("g3") - 0.05, 70, 0.6)
    t0 = word("g5", "put") - 0.05
    for j in range(len(film.GOOD)):
        x = -0.1 + 0.6 * j / 16
        m.add(at_level(bead(j), 0.30), t0 + 0.085 * j + 0.30, 1, x, 0.25)
        m.add(at_level(bead(j), 0.09), t0 + 0.085 * j + 0.50, 1, x, 0.25)
    bed(m, starts("g6") - 0.3, a0("tomorrow") - 0.2, 0.36, (HOME, OPEN))
    put(m, word("g8", "over") - 0.55 + 0.42, 80, 0.7, -0.3)
    bed(m, starts("g9") - 0.2, a1("easy"), 0.38, (AWAY, HOME, OPEN))
    put(m, starts("i2") + 0.12, 90, 0.4)
    bed(m, a0("poster"), a1("ask") + 0.6, 0.40, (OPEN, UP, HOME, OPEN))
    put(m, word("i4", "ask") - 0.05, 95, 0.5)
    bed(m, a0("honest") + 0.6, END - 0.6, 0.38, (HOME, OPEN, UP))
    return 0.78 * m.out(room(1.9, 4200))
