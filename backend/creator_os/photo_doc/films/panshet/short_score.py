"""The sound of Short 1: rain, sand that runs, bags that land, and water when a dam is gone."""
import numpy as np

from ...kit import ends, word
from ...recorded import once
from ...sound import *  # noqa: F403
from .score import put
from .score import flow, torrent
from ..tricks.score import HOME, OPEN, at_level, bed
from . import board as g
from .score import STEPS_BACK, quiet_room, clunk_, rainfall, sand, ticks
from .short_shots import _t


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    quiet_room(m, END)
    e, n = word("q1", "flood") - 0.25, word("q1", "day") - 0.25
    torrent(m, 0.0, e + 0.1, 0.40)
    flow(m, e, n + 0.2, ((0, 0.7), (n - e, 0.8)), 0.28, 7, 0.5)
    rainfall(m, n - 0.1, a1("bags") + 0.1, 0.22)
    m.add(at_level(once("thunder", 0, 4, 25, 700, 2.0), 0.30), n, 1, wet=0.2)
    for j, w in enumerate(("yes", "no")):
        put(m, word("q2", w) - 0.1, 5 + j, 0.42)
    ticks(m, ends("q2") + 0.1, a1("bags") - 0.05, 1.0, 0.22)
    x = np.arange(a0("twice"), a1("buys"), 0.02)
    s = np.array([_t(float(v)) for v in x])
    e, f = (float(np.interp(g.RUNS[r]["over"], s, x)) for r in ("alone", "bags"))
    L = f - a0("twice")
    sand(m, a0("twice"), f + 0.2, ((0, 0.3), (L * 0.6, 0.9), (L - 0.1, 0.9)), 0.15, 41)
    for t in np.interp(g.RUNS["bags"]["thrown"], s, x)[::2]:
        if a0("twice") + 0.2 < t < f - 0.1:
            clunk_(m, float(t), 0.18, 78 + 9 * (int(t * 7) % 3), int(t * 100), 0.2)
    flow(m, e, a1("twice") + 0.1, ((0, 0), (0.35, 1), (a1("twice") - e - 0.2, 0.75)), 0.36, 43, 0.8)
    flow(m, f, a1("twice") + 0.1, ((0, 0), (0.3, 1), (a1("twice") - f - 0.1, 0.9)), 0.40, 45, 0.9)
    put(m, a0("buys") + 0.05, 19, 0.36)
    put(m, word("q5", "but") - 0.1, 21, 0.44)
    rainfall(m, a0("held") - 0.1, a1("held") + 0.1, 0.18, 51)
    put(m, word("q6", "twenty") + 0.2, 22, 0.44)
    ticks(m, a0("silent") + 0.4, END - 0.6, 1.0, 0.14, False)
    bed(m, a0("silent"), END - 0.4, 0.20, (HOME, OPEN))
    return 0.27 * m.out(room(1.7, 4200))
