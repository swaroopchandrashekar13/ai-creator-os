"""The sound of Short 2: a chain, still water, water that runs, water that hammers, and a tap."""
import numpy as np

from ...kit import ends, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..oroville.score import flow
from ..tricks.score import HOME, OPEN, bed, never_quite_nothing
from .score import clunk_, hammering, howling, links, sand, smooth_water, ticks


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    air(m, 0.0, a1("ask") + 0.1, 0.12, 80, 420, 5)
    links(m, word("q1", "closed") - 0.25, 0.14, 3)
    for j, w in enumerate(("closed", "half", "wide")):
        put(m, word("q1", w) - 0.1, 3 + j, 0.40)
    ticks(m, ends("q1") + 0.1, a1("ask") - 0.05, 1.0, 0.22)
    n = word("q2", "half") - 0.05
    put(m, n, 7, 0.46)
    hammering(m, n + 0.5, a1("answer"), 0.9, 0.44)
    o, h, go = word("q3", "wide") - 0.12, word("q3", "half") - 0.12, word("q3", "stones") + 0.05
    air(m, a0("why"), o, 0.09, 80, 300, 19)
    smooth_water(m, o, h, 0.17)
    hammering(m, h, a1("why"), 0.2, 0.36)
    for j, q in enumerate((0.0, 0.42, 0.55)):
        clunk_(m, go + q, (0.55, 0.85, 0.5)[j], (90, 58, 120)[j], 40 + j)
    m.add(stones(1.2, lambda s: 400 * np.exp(-s / 0.4), 1.5, 21), go + 0.1, 0.40, wet=0.15)
    t = word("q4", "lake")
    sand(m, a0("sinks"), t + 0.3, ((0, 0.4), (t - a0("sinks"), 0.9)), 0.15, 23)
    flow(m, t - 0.1, a1("sinks") + 0.15, ((0, 0), (0.5, 0.8), (a1("sinks") - t, 1.0)), 0.36, 25, 0.9)
    howling(m, a0("howl") + 0.05, a1("howl"), 0.17)
    smooth_water(m, a0("howl"), a1("howl"), 0.08, 33)
    bed(m, a0("more"), END - 0.4, 0.24, (HOME, OPEN))
    put(m, word("q6", "half") - 0.1, 12, 0.36)
    return 0.92 * m.out(room(1.7, 4200))
