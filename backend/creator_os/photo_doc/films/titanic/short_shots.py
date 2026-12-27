"""Short 1 of the Titanic film, shot by shot: add up the prices. The name of the ship is not on the screen before he says it."""
from __future__ import annotations

from ... import album
from ...kit import ends, starts, word
from ..balloon import tall as upright
from ..tricks import panel as p
from ..tricks.panel import GREY, WHITE, YELLOW, dim, ease, ring, write
from . import board as g
from . import tall
from .board import ORDER, PILE, drift, lay
from .tall import CLOCK, JOB, LOW, TOP, W, link, say, still, table, under

BASED_ON = (p, g, tall, upright, album)
TAIL = 1.6
SLIP = 2.45
OURS = "Reconstruction. Telegrams with a price: examples, written by us"
EVENING = 20 * 60 + 12


def low(key: str) -> tuple[float, float, float]:
    x, y, turn = PILE[key]
    return x, y + LOW, turn


def task(T, a, b, i):
    ids = ("u1",)
    cam = g.travel(T, [(0, 1, 1440, 1165, 1.10), (0, b, *JOB)])
    f = table(T, i, cam, EVENING, lambda f, c: lay(f, c, "f", low("f"), 1 - ease(b - 0.3, b - 0.05, T)))
    x, y = cam.at(PILE["f"][0] + 284, low("f")[1] + 145)
    ring(f, x, y, 165, YELLOW, 12, ease(0.25, 0.75, T) * (T < b - 0.3))
    write(f, "ADD UP", W / 2, TOP + 20, 200, YELLOW)
    write(f, "THE PRICES", W / 2, TOP + 200, 200, YELLOW)
    say(f, T, word("u1", "it") - 0.1, 99, "15 seconds. Go.", 1420, 120)
    under(f, OURS)
    return f


def lands() -> dict[str, float]:
    one, two = word("o3", "twelve") - 0.30, word("o3", "plus") - 0.10
    three = ends("o3") + 0.05
    return {"a": one, "b": two, "c": three, "mesaba": three + SLIP, "e": three + 2 * SLIP, "f": three + 3 * SLIP}


def adding(T, a, b, i):
    ids = ("o3",)
    t = lands()
    f = table(T, i, JOB, EVENING, lambda f, c: [lay(f, c, k, low(k), ease(v, v + 0.26, T)) for k, v in t.items()])
    n = sum(T >= v for v in t.values())
    write(f, "Add up the prices", W / 2, TOP + 60, 124, WHITE)
    for j in range(6):
        p.disc(f, W / 2 + (j - 2.5) * 62, TOP + 130, 13, YELLOW if j < n else (0.45, 0.45, 0.45))
    if T < t["c"]:
        write(f, "12" if T < t["b"] else "12 + 14", W / 2, 1400, 150, YELLOW)
    under(f, OURS)
    return f


def total(T, a, b, i):
    ids = ("o4", "o5")
    s = starts("o5") - 0.05
    f = table(T, i, JOB, EVENING, lambda f, c: [lay(f, c, k, low(k)) for k in ORDER])
    f = dim(f, 0.30 + 0.45 * ease(word("o4", "what") - 0.2, word("o4", "what") + 0.15, T))
    say(f, T, word("o4", "what") - 0.1, s, "What did you get?", 940, 146)
    think = ends("o4") + 0.1
    if think < T < s:  # the time to answer in, or a picture that stands still for three seconds
        half = 360 * (s - T) / (s - think)
        p.line(f, [(W / 2 - half, 1040), (W / 2 + half, 1040)], YELLOW, 12)
    if T >= s:
        write(f, "12 + 14 + 9 + 16 + 15", W / 2, 760, 118, GREY, ease(s, s + 0.16, T))
        write(f, "= 66", W / 2, 1000, 300, YELLOW, ease(s, s + 0.16, T), scale=1 + 0.03 * (T - s))  # it stays for three seconds: never quite still
        write(f, "shillings", W / 2, 1120, 120, YELLOW, ease(s, s + 0.16, T))
    under(f, OURS)
    return f


def other(T, a, b, i):
    """The five prices again, and the sixth telegram on its face."""
    ids = ("o6",)
    five, w = word("o6", "only") - 0.1, word("o6", "what") - 0.1
    f = table(T, i, JOB, EVENING, lambda f, c: g.back(f, c, (1440, 985 + LOW, 0.8), ease(-0.1, 0.25, T)))
    write(f, "?", W / 2, 1070, 420, YELLOW, ease(w, w + 0.15, T), shadow=1.0)
    say(f, T, -1, five, "6 telegrams.", TOP + 60, 150)
    say(f, T, five, w, "Only 5 had a price.", TOP + 60, 134)
    say(f, T, w, 99, "What did", TOP, 150, YELLOW)
    say(f, T, w, 99, "the other one say?", TOP + 150, 138, YELLOW)
    under(f, OURS)
    return f


def ice(T, a, b, i):
    ids = ("u2",)
    n, r, s = word("u2", "ice") - 0.35, word("u2", "and") - 0.1, word("u2", "the") - 0.12
    if T < s:
        cam = JOB
        f = table(T, i, cam, EVENING, lambda f, c: lay(f, c, "mesaba", (1440, 985 + LOW, 0.4), ease(-0.1, 0.25, T)))
        x, y = cam.at(1440 - 402, 985 + LOW - 235)
        g.stroke(f, x, y + 212 * cam.z, 700 * cam.z, 54 * cam.z, ease(n, n + 0.4, T))
        g.stroke(f, x, y + 269 * cam.z, 512 * cam.z, 54 * cam.z, ease(n + 0.35, n + 0.7, T))
        say(f, T, -1, r, "A warning about ICE.", TOP + 60, 126, YELLOW)
        say(f, T, r, 99, "And it’s REAL.", TOP + 60, 150, YELLOW)
        under(f, "Reconstruction. The words are real: British report, 1912")
        return f
    f = still("ship", drift(T, s, b, (1450, 830, 925), (1380, 800, 850)), i, 520, 700)
    write(f, "The ship was", W / 2, TOP, 130, WHITE)
    write(f, "the TITANIC.", W / 2, TOP + 160, 176, YELLOW, scale=0.94 + 0.06 * ease(s, s + 0.15, T))
    under(f, "Real photograph: Southampton, 10 April 1912")
    return f


def free(T, a, b, i):
    ids = ("u3",)
    p_, n, l = word("u3", "the", 1) - 0.1, word("u3", "and") - 0.1, word("u3", "it", 1) - 0.1
    if T < p_:
        cam = CLOCK
        k = ease(0.1, p_ - 0.2, T)
        f = table(T, i, cam, 21 * 60 + 40 + 120 * k, lambda f, c: lay(f, c, "mesaba", (1440, 1020, -0.8)), 90)
        say(f, T, -1, 99, "2 hours before", 610, 150)
        say(f, T, -1, 99, "the iceberg", 760, 150)
        under(f, "Reconstruction. The words are real: British report, 1912", y=1560)
        return f
    if T < n:
        f = still("operator", drift(T, p_, n, (330, 420, 428), (300, 430, 400)), i, 520, 700)
        say(f, T, p_, 99, "A pile of paid", TOP - 20, 140)
        say(f, T, p_, 99, "telegrams …", TOP + 130, 140)
        under(f, "Real photograph: a radio man on another ship. Library of Congress")
        return f
    cam = JOB
    f = table(T, i, cam, 21 * 60 + 40, lambda f, c: lay(f, c, "mesaba", (1440, 985 + LOW, 0.4)))
    x, y = cam.at(1440 + 284, 985 + LOW + 145)
    ring(f, x, y, 165, p.RED, 12, ease(n + 0.1, n + 0.5, T))
    say(f, T, n, l, "… and this one was FREE.", TOP + 60, 106, YELLOW)
    say(f, T, l, 99, "It never left", TOP - 10, 140, YELLOW)
    say(f, T, l, 99, "his room.", TOP + 140, 140, YELLOW)
    under(f, "Reconstruction. The words are real: British report, 1912")
    return f


def end(T, a, b, i):
    ids = ("u4",)
    w = word("u4", "what") - 0.1
    cam = tall.CHART
    f = g.chart(cam, labels=False)
    for j, n in enumerate((5, 1, 2, 3, 4, 6)):
        g.mark(f, cam, n, ease(0.1 + 0.08 * j, 0.5 + 0.08 * j, T), words=False)
    g.way(f, cam, 1.0, on_board=False)
    f = tall.shades(p.film(f, i, 0.5), 700, 860, 0.92)
    write(f, "1 of 6 warnings.", W / 2, TOP + 40, 146, YELLOW)
    link(f, T, w, 1330)
    under(f, "Drawn by us from the British report of 1912", y=560)
    return f


SHOTS = [("u1", 0.08, task), ("o3", 0.10, adding), ("o4", 0.10, total), ("o6", 0.15, other), ("u2", 0.12, ice), ("u3", 0.12, free), ("u4", 0.15, end)]
