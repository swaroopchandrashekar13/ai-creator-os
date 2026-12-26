"""Short 5, THE ALARM, shot by shot. The alarm is the first thing that is heard, before anybody speaks."""
from __future__ import annotations

import math

import numpy as np

from ...kit import ends, starts, word
from . import panel, shots, tall
from .panel import GREEN, GREY, RED, WHITE, YELLOW, box, desk, dim, ease, film, ring, seen, sky, write
from .shots import air_over, pushing, rattle, stallroom, stick
from .tall import H, TOP, W, camera, choose, outro, say, strips, tag, under

BASED_ON = (panel, shots, tall)
TAIL = 0.5


def lever(f, k, al=1.0) -> None:
    box(f, 60, 800, 330, 1110, (0.05, 0.05, 0.05), 0.80 * al, 24)
    stick(f, 195, 975, k, 0.62, al)


def shouting(T, a, b, i):
    ids = ("e1", "e2", "e3")
    k, q = pushing(T), starts("e3") + 0.5
    quiet = ease(word("e2", "back"), word("e2", "back") + 0.12, T) * (1 - ease(ends("e2") + 0.45, ends("e2") + 0.6, T))
    p, f = stallroom(T, 1 - quiet, 14 - 9 * k, 3 * math.sin(T * 0.9), 37500 - 260 * T, 78 + 22 * k, "stalltall")
    dx, dy, turn = rattle(T, 0.22 * (1 - quiet))
    f, _ = camera(p, f, T, 1.05, dx, dy + 0.02 * p.h, turn)
    f = film(f, i)
    if T < q:
        show = ease(starts("e2") - 0.3, starts("e2"), T)
        if show > 0:
            lever(f, k, show)
        say(f, T, 0.10, starts("e2") - 0.05, "Make it stop.", TOP - 60, 140, YELLOW)
        say(f, T, starts("e2") - 0.05, word("e2", "you", 1) - 0.05, "PUSH: it goes on.", TOP - 60, 118)
        say(f, T, word("e2", "you", 1) - 0.05, starts("e3") - 0.1, "PULL: it stops.", TOP - 60, 118, GREEN)
        say(f, T, starts("e3") - 0.1, q, "What do you do?", TOP - 60, 118)
    else:
        f = choose(f, T, q, "PUSH", "PULL", title=("What do you do?",), sec=b - q - 0.6)
    tag(f, "Reconstruction", 1410)
    return f


def falling(T, a, b, i):
    ids = ("e4", "e5")
    k = ease(starts("e5") - 0.6, b, T)
    high = 36000 - 33500 * k
    p, f = stallroom(T, 0.0, 15 + 2 * math.sin(T), 9 * math.sin(T * 0.8), high, 48, "stalltall")
    z = ease(starts("e5") - 0.3, starts("e5") + 0.6, T)
    n = p.middle("alt")
    f, m = camera(p, f, T, 1.05 + 0.85 * z, (n[0] - p.w / 2) * z, 0.02 * p.h * (1 - z) + (n[1] - p.h / 2 - 90) * z)
    f = film(f, i)
    ring(f, *seen(m, n), p.radius("alt") * m[0, 0] * 1.14, YELLOW, 12, ease(starts("e5") + 0.1, starts("e5") + 0.6, T))
    say(f, T, starts("e4") - 0.05, word("e4", "everybody") - 0.05, "You PULL, of course.", TOP - 60, 112)
    say(f, T, word("e4", "everybody") - 0.05, starts("e5") - 0.05, "Everybody wants it to stop.", TOP - 60, 88)
    if T >= starts("e5") - 0.05:
        c = WHITE if high > 9000 else RED
        write(f, f"{round(high / 100) * 100:,}", W / 2, 420, 260, c)
        write(f, "feet, and falling", W / 2, 540, 92, c)
    tag(f, "Reconstruction", 1404 if z < 0.5 else 958, 1 - 4 * z * (1 - z))
    return f


def wings(T, a, b, i):
    f = film(sky(), i, 0.4)
    t = word("e6", "pushing") - 0.15
    air_over(f, T, ease(t, t + 1.3, T), W / 2, 900, 760)
    say(f, T, starts("e6") - 0.05, word("e6", "wings") - 0.1, "The alarm means:", 380, 112)
    say(f, T, word("e6", "wings") - 0.1, t, "the wings don’t carry it.", 380, 98)
    say(f, T, t, 99, "PUSHING is the way out.", 380, 98, GREEN)
    under(f, "Simplified drawing")
    return f


def quiet(T, a, b, i):
    ids = ("e7",)
    slow, q1, q2 = word("e7", "slowly") - 0.4, word("e7", "goes") - 0.1, word("e7", "each") - 0.1
    again = word("e7", "starts") - 0.1
    push = ease(q2, q2 + 0.5, T)
    speed = 92 - 50 * ease(slow, slow + 1.2, T) + 38 * ease(q2 + 0.3, again, T)
    loud = 1.0 - ease(q1, q1 + 0.12, T) + ease(again, again + 0.12, T)
    p, f = stallroom(T, loud, 15 - 9 * push, 4 * math.sin(T * 0.8), 30000 - 900 * T, speed, "stalltall")
    f, m = camera(p, f, T, 1.05, 0, 0.02 * p.h)
    f = film(f, i)
    ring(f, *seen(m, p.middle("air")), p.radius("air") * m[0, 0] * 1.13, YELLOW, 10, ease(slow, slow + 0.5, T), 1 - ease(q1 + 0.5, q1 + 0.9, T))
    lever(f, push)
    say(f, T, starts("e7") - 0.05, word("e7", "now") + 0.2, "But you’re so slow now", TOP - 60, 100)
    say(f, T, word("e7", "now") + 0.2, q1, "that it doubts its sensors.", TOP - 60, 90)
    say(f, T, q1, q2, "So it goes QUIET.", TOP - 60, 126, YELLOW)
    say(f, T, q2, again, "Do the right thing,", TOP - 60, 112)
    say(f, T, again, 99, "and it SHOUTS again.", TOP - 60, 108, RED)
    tag(f, "Reconstruction", 1410)
    return f


def report(T, a, b, i):
    ids = ("x6",)
    f = film(desk(), i, 0.4)
    say(f, T, 0, 99, "Air France 447, 2009", 330, 108)
    t, u = word("x6", "after") - 0.1, word("x6", "and", 1) - 0.1
    k = ease(t - 0.4, t - 0.1, T)
    strips(f, T, "page23", ((797, 37, 1104, 72, t + 0.1), (310, 75, 710, 110, word("x6", "fifty") - 0.1)), 520, 2.35, 112)
    say(f, T, word("x6", "the", 0) - 0.05, 99, "The alarm goes silent.", 800, 100, YELLOW)
    strips(f, T, "page23", ((762, 396, 1104, 431, u + 0.05), (212, 472, 660, 507, u + 0.45)), 960, 2.15, 112)
    say(f, T, u + 0.8, 99, "The plane kept falling.", 1240, 100)
    under(f, "Real page: BEA, final report on flight AF 447,", k, 1380)
    under(f, "July 2012, page 23. The yellow marks are ours", k, 1426)
    return f


def dead(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    write(f, "228 people died.", W / 2, 960, 134, WHITE, ease(starts("x7"), starts("x7") + 0.3, T))
    return f


def lesson(T, a, b, i):
    p, f = stallroom(T, 0.0, 4, 0, 30000, 160, "stalltall")
    f, _ = camera(p, f, T, 1.08)
    f = dim(film(f, i), 0.66)
    t = word("e10", "isnt") - 0.05
    write(f, "Silence", W / 2, 780, 220, WHITE, ease(starts("e10") - 0.05, starts("e10") + 0.1, T))
    write(f, "isn’t", W / 2, 920, 104, GREY, ease(t, t + 0.15, T))
    write(f, "safety.", W / 2, 1130, 220, YELLOW, ease(word("e10", "safety") - 0.05, word("e10", "safety") + 0.1, T))
    tag(f, "Reconstruction", 1410)
    return f


SHOTS = [("e1", 0.55, shouting), ("e4", 0.12, falling), ("e6", 0.20, wings), ("e7", 0.12, quiet), ("x6", 0.20, report), ("x7", 0.15, dead), ("e10", 0.25, lesson), ("y1", 0.15, outro)]
