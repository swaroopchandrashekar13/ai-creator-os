"""The sound of Short 2: the hum of a dark room with screens in it, five soft ticks, and nothing at all after the dots are gone."""

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..titanic.score import hum
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import engines, ticks


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    o = word("u1", "one") - 0.12
    hum(m, 0.0, o + 0.2, 0.20, 31)
    bed(m, 0.2, o, 0.22, (HOME, AWAY))
    put(m, word("u1", "two") - 0.1, 10, 0.32, 0.2)
    engines(m, o - 0.1, a1("seat") + 0.1, 0.45, 25)
    for j, t in enumerate((o + 0.12, word("u1", "one", 1) - 0.1, word("u1", "three") - 0.12)):
        put(m, t, 20 + j, 0.32, -0.2 + 0.2 * j)
    hum(m, a0("decide") - 0.1, a1("decide") + 0.1, 0.20, 33)
    put(m, word("u2", "do") - 0.1, 30, 0.34)
    ticks(m, ends("u2") + 0.12, a1("decide") - 0.15, 5)
    c = word("u3", "the", 1) - 0.12
    air(m, a0("warned") - 0.1, c + 0.2, 0.16, 90, 620, 9)
    bed(m, a0("warned") + 0.1, a1("warned") - 0.1, 0.24, (OPEN, HOME, UP))
    put(m, word("u3", "warn") - 0.1, 31, 0.32)
    m.add(paper(), c + 0.02, 0.30, -0.1, 0.2)
    d = word("u4", "disappeared") - 0.05
    hum(m, a0("vanished") - 0.1, d + 0.25, 0.20, 35)
    hum(m, d + 0.15, a1("vanished"), 0.07, 37)  # the room is still there, but quieter
    engines(m, a0("why") - 0.05, END, 0.55, 45, leave=1.2)
    bed(m, a0("why"), END - 0.3, 0.26, (AWAY, OPEN))
    return 0.86 * m.out(room(1.7, 4200))
