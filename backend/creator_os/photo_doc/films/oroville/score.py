"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Two sounds carry it: water, wherever there is water on the screen, and cards that land on wood. When the second card is gone, nothing marks it.
In the meeting itself there is only the room, because what was missing there made no sound either."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, over, put, tap
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing


def flow(m, a, b, shape, g, seed=70, deep=0.6):
    """Water: a rush, and under it the weight of it. The shape is in seconds after a."""
    L = b - a
    m.add(water(L, lin([*shape, (L, 0)]), seed, 240, 2600), a, g, wet=0.18)
    if deep:
        m.add(rumble(L, lin([*shape, (L, 0)]), 36, 170, seed + 1), a, deep * g, wet=0.1)


def ticks(m, start, end):
    """The five seconds, one tick for each, and a knock when they are over."""
    for j in range(5):
        m.add(tick(True), start + (end - start) * j / 5, 0.32, 0, 0.35)
    m.add(at_level(tap(50, 70), 0.6), end, 1, 0, 0.4)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    lands = lambda line: ends(line) + 0.12 + 0.24  # a card is on the table
    # that Sunday
    flow(m, 0.0, a1("opening") + 0.4, [(0, 0.55), (0.6, 0.85), (a1("opening") - 0.6, 0.75)], 0.27)
    air(m, a0("below") - 0.2, a1("below") + 0.3, 0.22, 90, 620, 5)
    flow(m, a0("below") - 0.2, a1("below") + 0.3, [(0, 0), (0.8, 0.5), (a1("below") - a0("below") - 0.5, 0.5)], 0.07, 73)
    bed(m, a0("drill") + 0.2, a1("yours") + 0.4, 0.34, (AWAY, HOME, OPEN))
    y = word("o5", "all") - 0.35
    for j in range(4):
        put(m, y + 0.16 * (j + 1) + 0.26, j, 0.34, -0.45 + 0.3 * j)
    # the place
    air(m, a0("place"), a1("way2") + 0.3, 0.16, 90, 620, 7)
    bed(m, a0("place") + 0.6, a1("way2") - 0.4, 0.26, (OPEN, HOME))
    # 1: the ramp. The water is there when the hole is there
    k = word("b1", "bang") - 0.02
    flow(m, a0("bang"), k + 0.05, [(0, 0), (0.6, 0.30), (k - a0("bang") - 0.1, 0.34)], 0.20, 74, 0.35)
    flow(m, k, a1("bang") + 0.2, [(0, 0.2), (0.05, 1.0), (0.9, 0.62), (a1("bang") - k - 0.3, 0.55)], 0.32, 76)
    s, u = a0("lifted"), word("b2", "lifted") - 0.25
    flow(m, s, a1("lifted") + 0.2, [(0, 0), (0.25, 0.60), (u - s, 0.60), (u - s + 1.0, 1.0), (a1("lifted") - s - 0.1, 0.9)], 0.28, 78)
    u = word("b3", "friday") - 0.35
    flow(m, a0("stopped"), u + 0.4, [(0, 0), (0.3, 0.7), (u - a0("stopped") - 0.3, 0.6)], 0.24, 80, 0.45)
    bed(m, u - 0.3, lands("b3") + 0.9, 0.36, (HOME,))
    # 2: the wall and the question
    air(m, a0("hill"), a1("kind"), 0.20, 90, 520, 9)
    bed(m, a0("hill") + 0.3, a1("kind") - 0.4, 0.36, (OPEN, AWAY, HOME))
    # 3 and 4: the plant and the forecast
    r, q = word("d1", "ramp") - 0.35, word("d1", "backing") - 0.45
    air(m, a0("plant"), ends("d1") + 0.3, 0.22, 90, 560, 11)
    flow(m, r - 0.2, q + 0.8, [(0, 0), (0.6, 0.5), (q - r, 0.45)], 0.14, 82, 0.4)
    for line, word_ in (("e1", "leave"), ("e2", "turn")):  # a tank fills
        t = word(line, word_) - 0.25
        flow(m, t, t + 1.7, [(0, 0), (0.2, 0.8), (1.1, 0.7)], 0.13, 84, 0)
    bed(m, a0("forecast") + 0.2, ends("e2") + 0.4, 0.29, (HOME, OPEN))
    for j, line in enumerate(("b3", "c3", "d1", "e2")):
        put(m, lands(line), 5 + j, 0.42, -0.3 + 0.2 * j)
    # the meeting: a room, and a clock
    air(m, a0("evening"), a1("folks") + 0.2, 0.10, 80, 300, 22)
    bed(m, a0("evening") + 0.2, starts("f2") - 0.1, 0.26, (AWAY, HOME))
    ticks(m, ends("f2") + 0.35, a1("vote") - 0.35)
    bed(m, word("g1", "so") - 0.2, word("g2", "folks") - 0.3, 0.20, (OPEN,))
    # over the wall, and down the hill
    s, d, mo = a0("over"), word("h3", "dig") - 0.45, word("h4", "move") - 0.35
    e = a1("dig")
    flow(m, s, e + 0.5, [(0, 0), (0.35, 0.72), (a0("three") - s, 0.66), (a0("dig") - s, 0.55), (d - s, 0.55), (mo - s, 0.72), (e - s - 0.3, 1.0)], 0.30, 90)
    bed(m, a0("clock") + 0.2, a1("clock") + 0.3, 0.40, (AWAY,))
    s = a0("feared")
    flow(m, s - 0.1, a1("feared") + 0.15, [(0, 0), (0.25, 0.9), (a1("feared") - s - 0.1, 1.15)], 0.32, 94, 0.8)
    put(m, word("k3", "start") - 0.02, 30, 0.50)
    # the gates open
    s, o = a0("opened"), word("k4", "opened") - 0.15
    e = word("k5", "eight") - 0.25
    flow(m, s, e + 1.2, [(0, 0), (0.6, 0.30), (o - s, 0.34), (o - s + 1.2, 1.05), (a1("opened") - s, 1.0), (e - s - 0.2, 0.8)], 0.31, 96, 0.75)
    air(m, e, a1("home") + 0.3, 0.15, 90, 620, 13)
    bed(m, e + 0.4, a1("home") + 0.3, 0.30, (HOME, OPEN))
    # the table again
    air(m, a0("again"), a1("gone") + 0.2, 0.10, 80, 300, 23)
    for j in range(4):
        put(m, a0("four") + 0.10 + 0.13 * (j + 1), 40 + j, 0.22, -0.45 + 0.3 * j)
    put(m, word("m4", "two") - 0.20, 46, 0.55, -0.15)
    put(m, word("m4", "wall") - 0.45 + 0.06, 47, 0.52, -0.15)
    bed(m, word("m4", "took") - 0.3, a1("gone") + 0.2, 0.30, (AWAY,))
    # what the report says. Where it says silence, there is none of it
    bed(m, a0("absent") + 0.2, word("n2", "silence") - 0.5, 0.40, (HOME, AWAY))
    bed(m, word("n2", "strange") - 0.3, a1("river") + 0.2, 0.36, (OPEN, HOME))
    bed(m, a0("instead") + 0.2, a1("blame") + 0.3, 0.32, (AWAY, OPEN))
    air(m, a0("quiet"), END, 0.09, 80, 300, 24)
    bed(m, word("q2", "who") - 0.1, END - 0.6, 0.33, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.9, 4200))


__all__ = ["build", "flow", "over", "ticks"]
