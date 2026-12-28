"""The sound of Short 3: a harbour, a clock while the viewer decides, and quiet where people died."""

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..titanic.score import hum, sea, ticks
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing, relay
from .score import button, dies, idle, machines


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    s, h = word("r3", "seven") - 0.1, word("r3", "hit") - 0.2
    sea(m, 0.0, s + 0.1, 0.13, 41)
    air(m, 0.0, s + 0.1, 0.13, 110, 900, 3)
    bed(m, 0.3, ends("r2") - 0.3, 0.22, (AWAY, HOME))
    for j, (w, n) in enumerate((("its", 0), ("theyre", 0), ("ship", 0))):
        put(m, word("r2", w, n) - 0.15, 10 + j, 0.30, -0.2)
    ticks(m, ends("r2") + 0.1, a1("ask") - 0.1, 0.26)
    lost = word("r3", "lost") - 0.1
    sea(m, s, a1("both") + 0.2, 0.10, 43)
    machines(m, s, h, dies(lost), 0.60)
    m.add(at_level(relay(5, 300, 3000), 0.34), lost, 1, 0, 0.25)
    bed(m, h, a1("both") - 0.2, 0.26, (AWAY,))
    hum(m, a0("home") - 0.1, a1("below") + 0.2, 0.22, 33)
    for j, (w, n) in enumerate((("they", 0), ("there", 0), ("somebody", 0))):
        put(m, word("r4", w, n) - 0.1, 20 + j, 0.28, -0.2)
    bed(m, a0("below"), a1("below"), 0.30, (AWAY, OPEN))
    e, w_, t = word("r6", "lost") - 0.1, word("r6", "it") - 0.1, word("r6", "the", 1) - 0.1
    sea(m, a0("label") - 0.1, w_, 0.10, 45)
    machines(m, a0("label") - 0.1, w_, dies(e), 0.60, 11)
    m.add(at_level(relay(6, 300, 3000), 0.34), e, 1, 0, 0.25)
    put(m, w_ + 1.2, 30, 0.44, 0.1)
    bed(m, w_, t, 0.24, (UP,))
    button(m, t - 0.02)
    idle(m, t - 0.1, END, 0.085, 5, 1.0)
    return 0.92 * m.out(room(1.7, 4200))
