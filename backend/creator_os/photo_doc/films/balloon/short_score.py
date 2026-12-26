"""The sound of Short 1: a burner, cards on wood, five ticks, and cards that are turned over."""

from ...kit import starts, word
from ...sound import *  # noqa: F403
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing
from . import short_shots as film
from .score import air, blast, over, put, tap


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    for i, at, long in film.BLASTS:
        blast(m, starts(i) + at, long, 0.34, 70)
    air(m, 0.0, a1("yours") + 0.3, 0.20)
    q = a0("evidence_")
    live, ice, note, five = starts("p3") + 0.35, word("p3", "freeze") - 0.55, starts("p4") + 0.15, word("p5", "five") - 0.05
    for j, t in enumerate((q + 0.38, live + 0.24, ice + 0.24, note + 0.24, note + 1.14)):
        put(m, t, j)
    bed(m, 0.4, five, 0.40, (OPEN, HOME, AWAY))
    end = a1("evidence_") - 0.30
    for j in range(5):
        m.add(tick(True), end - 5 + j, 0.32, 0, 0.35)
    m.add(at_level(tap(50, 70), 0.6), end, 1, 0, 0.4)
    seven, teacher = word("p7", "same", 1) - 0.1, word("p7", "school") - 0.35
    for j, t in enumerate((word("p6", "balloon") + 0.05, seven - 0.25, teacher - 0.1, teacher + 0.35, teacher + 0.55, teacher + 0.75)):
        over(m, t, j)
    bed(m, word("p6", "balloon") + 0.4, END - 0.3, 0.42, (AWAY, HOME, OPEN))
    return 0.78 * m.out(room(1.9, 4200))
