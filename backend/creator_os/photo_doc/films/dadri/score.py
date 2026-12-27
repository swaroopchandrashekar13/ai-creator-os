"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

The voices on the radio are in the voice track (see sound.heard_through); they step back under the narrator, and that is the trick of this film.
Here is only what the cockpit gives: four engines and the air along the windows, thicker inside the cloud. Nothing underlines a height, a number or
the altimeter before the captain's question. After the two dots have met there is nothing at all for a while."""

import numpy as np

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from ..balloon.score import air, put
from ..titanic.score import hum
from ..tricks.score import AWAY, HOME, OPEN, UP, at_level, bed, never_quite_nothing


def engines(m, a, b, g=1.0, seed=5, thick=lambda t: 0.0 * t, leave=0.35):
    """The inside of an old cargo plane at night. `thick`: how much cloud there is around it, 0 to 1."""
    n = int((b - a) * SR)
    if n < SR // 4:
        return
    t = np.arange(n) / SR
    k = np.interp(t, t[::480], thick(t[::480] + a))
    wob = 1 + 0.10 * np.sin(2 * np.pi * 0.43 * t) + 0.06 * np.sin(2 * np.pi * 1.1 * t + 1)
    tone = 0.10 * np.sin(2 * np.pi * 88 * t) * wob + 0.055 * np.sin(2 * np.pi * 91.3 * t + 1) + 0.03 * np.sin(2 * np.pi * 176.4 * t)
    edge = np.minimum(1, t / 0.30) * np.minimum(1, (b - a - t) / leave)
    side = []
    for c in (0, 1):
        q = np.random.default_rng(seed + c).standard_normal(n)
        side.append((bp(q, 45, 420) * 0.92 + bp(q, 420, 1900) * (0.24 + 0.34 * k) + bp(q, 1900, 5200) * 0.16 * k) * 0.5 + tone)
    m.add(np.stack(side, 1) * edge[:, None], a, 0.17 * g, wet=0.05)


def ticks(m, a, b, n, g=0.26):
    """While the viewer decides."""
    for j in range(n):
        m.add(tick(True), a + (b - a) * j / n, g, 0, 0.35)


def beep(m, t, g=0.13):
    """The device on board: two short tones."""
    x = T(0.34)
    for j, f in enumerate((880, 1174)):
        y = np.sin(2 * np.pi * f * x) * np.minimum(1, x / 0.008) * np.minimum(1, (0.34 - x) / 0.05)
        m.add(at_level(y, g), t + 0.40 * j, 1, 0, 0.12)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    # the test
    c = starts("n4") - 0.1
    engines(m, 0.0, a1("question") + 0.2, 0.95, 5, lambda t: np.clip((t - c) / 1.4, 0, 1), 0.9)
    bed(m, 0.4, starts("k1") - 0.1, 0.18, (HOME, OPEN))
    bed(m, ends("n4") - 0.2, starts("p1") - 0.1, 0.22, (AWAY,))
    ticks(m, ends("d1") + 0.15, a1("question") - 0.1, 6)
    # the answer
    put(m, word("r1", "that") - 0.1, 10, 0.30, 0.2)
    bed(m, a0("hers"), word("r2", "the") - 0.2, 0.26, (OPEN, UP))
    put(m, word("r2", "one") - 0.1, 11, 0.34, -0.2)
    put(m, word("r2", "twice") - 0.15, 12, 0.32, -0.3)
    put(m, word("r2", "both") - 0.05, 13, 0.32, 0.2)
    m.add(paper(), a0("words") + 0.02, 0.30, -0.1, 0.2)
    n = word("r3", "and") - 0.15
    bed(m, a0("words") + 0.3, n + 0.3, 0.22, (HOME,))
    engines(m, n, a1("words") + 0.1, 0.62, 15)
    bed(m, a0("five") + 0.1, a1("five") - 0.3, 0.24, (OPEN, HOME))
    put(m, word("r4", "only") - 0.1, 14, 0.36, 0.5)
    # two planes on one route
    air(m, a0("place") - 0.1, word("h1", "the") + 0.1, 0.16, 90, 620, 7)
    bed(m, a0("place") + 0.2, a1("numbers"), 0.22, (HOME, AWAY, OPEN, UP))
    air(m, word("h1", "the") - 0.1, a1("boeing") + 0.1, 0.13, 90, 700, 8)
    engines(m, a0("route"), a1("numbers") + 0.1, 0.42, 25)
    for j, t in enumerate((word("h4", "one") - 0.1, word("h4", "one", 1) - 0.1)):
        put(m, t, 20 + j, 0.30, -0.2 + 0.4 * j)
    # the controller
    s = word("c1", "and") - 0.15
    air(m, a0("radar") - 0.1, s + 0.2, 0.16, 90, 620, 9)
    hum(m, s, a1("did") + 0.1, 0.17, 31)
    bed(m, s + 0.3, a0("warn") + 1.0, 0.20, (AWAY, HOME))
    for j, t in enumerate((word("c2", "one") - 0.1, word("c2", "and") - 0.1)):
        put(m, t, 30 + j, 0.30, -0.1 + 0.2 * j)
    ticks(m, ends("c3") + 0.15, a1("warn") - 0.1, 5)
    put(m, word("a1", "did") - 0.1, 32, 0.34)
    # what he meant, and what they understood
    engines(m, a0("right"), a1("understood") + 0.1, 0.42, 35)
    bed(m, a0("right") + 0.2, a1("right") - 0.2, 0.24, (OPEN, HOME))
    put(m, word("a2", "thats") - 0.1, 33, 0.32, 0.3)
    bed(m, a0("understood"), a1("understood") + 0.4, 0.26, (AWAY,))
    # the last seconds
    engines(m, a0("down"), a0("asked") + 0.1, 0.80, 45)
    engines(m, a0("asked"), ends("q4") + 0.5, 0.90, 55, lambda t: np.ones_like(t), 1.3)
    hum(m, ends("q4") + 0.35, a0("gone") + 0.4, 0.13, 33)
    hum(m, a0("gone") + 0.3, a1("gone") + 0.2, 0.08, 35)
    bed(m, a0("never") + 0.1, a1("never") - 0.2, 0.24, (AWAY, HOME))
    # what the court said
    m.add(paper(), a0("court") + 0.02, 0.30, 0.0, 0.2)
    bed(m, a0("court") + 0.3, a1("court") - 0.3, 0.22, (HOME, OPEN))
    for j, t in enumerate((word("w1", "the", 3) - 0.1, word("w1", "and", 1) - 0.1)):
        put(m, t, 40 + j, 0.32, -0.3)
    d = word("w2", "and") - 0.15
    bed(m, a0("changed") + 0.2, a1("changed"), 0.22, (OPEN, UP, HOME))
    put(m, word("w2", "split") - 0.15, 42, 0.32)
    beep(m, d + 2.35)
    # the lesson
    engines(m, a0("late"), a1("you") + 0.1, 0.60, 65)
    bed(m, a0("late") + 0.2, a1("you") - 0.3, 0.20, (AWAY, HOME))
    for j, t in enumerate((word("x3", "dont") - 0.1, word("x3", "yes") - 0.15, word("x3", "ask", 1) - 0.1, word("x3", "say", 1) - 0.1)):
        put(m, t, 50 + j, 0.32, (-0.4, 0.5, -0.4, 0.5)[j])
    bed(m, word("x3", "ask", 1) - 0.4, a1("back") + 0.6, 0.30, (UP, HOME))
    engines(m, a0("end") - 0.05, END, 0.55, 75, leave=2.5)
    bed(m, a0("end") + 0.6, END - 0.6, 0.22, (HOME, OPEN, UP, HOME))
    return 0.78 * m.out(room(1.7, 4200))


__all__ = ["beep", "build", "engines", "ticks"]
