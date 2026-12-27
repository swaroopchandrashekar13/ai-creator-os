"""The sound of Short 2: a radio that somebody presses the button of, and a plane without engines."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import switch, waves
from .short2_shots import CAPTAIN, offers, talk


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    waves(m, 0.0, a1("hudson") + 0.2, 0.15, 41)
    switch(m, 0.02, 1, 0.16)
    switch(m, word("v1", "say") - 0.2, 2, 0.14)
    n, c = word("v2", "and") - 0.12, word("v2", "the") - 0.12
    air(m, a0("geese") - 0.1, n + 0.2, 0.20, 120, 1100, 13)
    waves(m, n - 0.1, c + 0.2, 0.12, 45)
    air(m, c - 0.1, a1("last") + 0.2, 0.17, 90, 620, 7)
    bed(m, c, ends("v5") + 0.8, 0.22, (HOME, AWAY, OPEN))
    for j, (t, who, *_) in enumerate(talk()):
        switch(m, t - 0.05, j, 0.16 if who == CAPTAIN else 0.12)
    for j, o in enumerate(offers()):
        put(m, o.no + 0.12, 50 + j, 0.30, -0.3 + 0.2 * j)
    d, e = word("v6", "about") - 0.12, word("v6", "and") - 0.12
    air(m, a0("silence") - 0.1, d + 0.2, 0.13, 90, 500, 9)
    waves(m, d - 0.1, a1("silence") + 0.2, 0.15, 47)
    bed(m, e - 0.1, a1("silence") + 0.3, 0.32, (UP,))
    air(m, a0("why") - 0.1, END, 0.13, 90, 620, 11)
    bed(m, starts("v7"), END - 0.4, 0.28, (HOME, OPEN))
    return 1.0 * m.out(room(1.7, 4200))
