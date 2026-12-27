"""Short 2 of the Titanic film, shot by shot: one warning after the other goes on the map."""
from __future__ import annotations

from ... import album
from ...kit import starts, word
from ..balloon import tall as upright
from ..tricks import panel as p
from ..tricks.panel import WHITE, YELLOW, ease, write
from . import board as g
from . import tall
from .board import drift, lay, mark, place
from .tall import CHART, JOB, LOW, TOP, W, link, say, still, table, under

BASED_ON = (p, g, tall, upright, album)
TAIL = 1.6
FAR = 0.58
MAP = "Drawn by us from the positions in the British report of 1912"


def edged(f, i, T, top: int = 560, low: int = 700, k: float = 0.90):
    """The chart under the words: its upper and its lower part are dark, so that white and yellow can be read."""
    return tall.shades(p.film(f, i, 0.5), top, low, k)


def six(T, a, b, i):
    ids = ("v1",)
    t = word("v1", "this") - 0.12
    if T < t:
        f = still("ship", drift(T, a, t, (1500, 840, 925), (1420, 800, 860)), i, 560, 640)
        write(f, "6 WARNINGS", W / 2, TOP + 10, 184, YELLOW)
        write(f, "about ice. 1 day.", W / 2, TOP + 160, 130, WHITE)
        under(f, "Real photograph: the Titanic, 10 April 1912")
        return f
    k = ease(t, t + 1.5, T)
    cam = g.dive(k, CHART, g.Cam(1500.0, -900.0, 0.128))
    f = g.chart(cam, labels=False)
    g.way(f, cam, FAR)
    f = edged(f, i, T)
    say(f, T, t, 99, "On 1 map:", TOP + 40, 170, YELLOW)
    under(f, MAP + (". Coasts: Natural Earth" if k < 0.6 else ""))
    return f


TIMES = ((1, "caronia", "9:00 AM"), (2, "baltic", "1:42 PM"), (3, "amerika", "1:45 PM"), (4, "californian", "7:30 PM"))


def four(T, a, b, i):
    ids = ("v2",)
    f = g.chart(CHART, labels=False)
    now = [x for x in TIMES if T >= word("v2", x[1]) - 0.25]
    for n, w, _ in TIMES:
        t = word("v2", w) - 0.15
        mark(f, CHART, n, ease(t, t + 0.45, T), size=44)
    g.way(f, CHART, FAR)
    f = edged(f, i, T)
    if now:
        say(f, T, word("v2", now[-1][1]) - 0.25, 99, now[-1][2], TOP + 60, 190, YELLOW)
    else:
        say(f, T, -1, 99, "The Titanic comes", TOP - 20, 124)
        say(f, T, -1, 99, "from here.", TOP + 110, 124)
    under(f, MAP)
    return f


def stopped(T, a, b, i):
    ids = ("v3",)
    t = word("v3", "californian") - 0.15
    f = g.chart(CHART, labels=False)
    for n in (1, 2, 3, 4):
        mark(f, CHART, n, size=44)
    mark(f, CHART, 6, ease(t, t + 0.4, T), size=44)
    g.way(f, CHART, FAR)
    f = edged(f, i, T)
    say(f, T, -1, 99, "11 PM", TOP - 10, 190, YELLOW)
    say(f, T, word("v3", "ice") - 0.3, 99, "Ice as far as they could see.", TOP + 130, 90)
    under(f, MAP)
    return f


def all_(T, a, b, i):
    ids = ("v4",)
    t = word("v4", "all") - 0.1
    f = g.chart(CHART, labels=False)
    mark(f, CHART, 5, ease(t, t + 1.0, T), size=44)
    for n in (1, 2, 3, 4, 6):
        mark(f, CHART, n, size=44)
    g.way(f, CHART, FAR)
    f = edged(f, i, T)
    say(f, T, -1, t, "9:40 PM", TOP + 60, 190, YELLOW)
    say(f, T, t, 99, "ALL OF THIS.", TOP + 60, 190, YELLOW)
    under(f, MAP)
    return f


def here(T, a, b, i):
    ids = ("v5",)
    h, n, t = word("v5", "here") - 0.1, word("v5", "nobody") - 0.1, word("v5", "two") - 0.1
    f = g.chart(CHART, labels=False)
    gone = 1 - ease(t, t + 0.8, T)
    for m in (5, 3):
        if gone >= 1:
            mark(f, CHART, m, size=44)
        elif gone > 0.01:
            o = f.copy()
            mark(o, CHART, m, size=44)
            f = g.cv2.addWeighted(o, gone, f, 1 - gone, 0)
    for m in (1, 2, 4, 6):
        mark(f, CHART, m, size=44)
    g.way(f, CHART, FAR + (1 - FAR) * ease(-0.2, h + 0.2, T))
    g.cross(f, CHART, g.WRECK, ease(h, h + 0.2, T), "")
    f = edged(f, i, T)
    say(f, T, -1, n, "The iceberg: HERE.", TOP + 60, 136, YELLOW)
    say(f, T, n, t, "Nobody on the bridge", TOP - 10, 112)
    say(f, T, n, t, "had this map.", TOP + 120, 136, YELLOW)
    say(f, T, t, 99, "2 messages", TOP - 10, 140, YELLOW)
    say(f, T, t, 99, "never got there.", TOP + 130, 124)
    under(f, MAP)
    under(f, "The wreck: US Coast Guard", y=1544)
    return f


def end(T, a, b, i):
    ids = ("v6",)
    w = word("v6", "why") - 0.1
    f = table(T, i, JOB, 21 * 60 + 40, lambda f, c: lay(f, c, "mesaba", (1440, 985 + LOW, 0.4), ease(-0.1, 0.25, T)), 500, 760, 0.88)
    say(f, T, -1, w, "The big one was", TOP - 10, 130)
    say(f, T, -1, w, "one of them.", TOP + 130, 150, YELLOW)
    say(f, T, w, 99, "Why did it stay", TOP - 10, 130)
    say(f, T, w, 99, "in the radio room?", TOP + 130, 130, YELLOW)
    link(f, T, w + 0.5, 1360)
    under(f, "Reconstruction. The words are real: British report, 1912", y=600)
    return f


SHOTS = [("v1", 0.08, six), ("v2", 0.12, four), ("v3", 0.12, stopped), ("v4", 0.12, all_), ("v5", 0.15, here), ("v6", 0.12, end)]
