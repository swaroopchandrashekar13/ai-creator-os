"""The sound of Short 3: what the key sends, the hum of the ship, and later only the sea."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..tricks.score import AWAY, HOME, OPEN, UP, bed, never_quite_nothing
from .score import hum, sea, signals, ticks


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    t = word("w1", "thats") - 0.12
    hum(m, 0.0, t + 0.3, 0.24)
    sea(m, t - 0.1, a1("answered") + 0.2, 0.13, 41, 0.08)
    bed(m, t, a1("answered") + 0.3, 0.25, (HOME,))
    q = word("w2", "say") - 0.12
    air(m, a0("stopped"), q + 0.3, 0.24, 90, 520, 11)
    bed(m, a0("stopped") + 0.2, q, 0.22, (AWAY, HOME))
    hum(m, q - 0.1, a1("bed") - 0.4, 0.22)
    signals(m, a0("sending") + 0.3, word("w3", "and") - 0.1, 0.035)
    bed(m, word("g3", "half") - 0.1, a1("bed"), 0.22, (OPEN,))
    sea(m, a0("hit") - 0.1, a1("hit") + 0.3, 0.09, 77, 0.20)
    air(m, a0("came") - 0.1, a1("came") + 0.2, 0.18, 90, 520, 17)
    bed(m, word("w5", "but"), a1("came") + 0.2, 0.22, (HOME, OPEN))
    hum(m, a0("end") - 0.1, END - 0.2, 0.20)
    w = word("w6", "you") - 0.1
    bed(m, a0("end") + 0.3, END - 0.4, 0.26, (AWAY, HOME))
    return 0.78 * m.out(room(1.9, 4200))
