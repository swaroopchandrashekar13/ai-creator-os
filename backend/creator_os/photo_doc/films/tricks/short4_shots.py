"""Short 4, FIX IT, shot by shot. The small needle of the left engine stands at its end from the first picture on, and nothing covers it."""
from __future__ import annotations

import math

import numpy as np

from ...kit import clamp, starts, word
from . import panel, shots, tall
from .panel import BLACK, GREEN, GREY, RED, WHITE, YELLOW, box, desk, dim, ease, film, foot, on, paper, photo, ring, seen, sheet, smoke, write
from .shots import DIAL_L, engines, rattle, room
from .tall import H, TOP, W, camera, choose, outro, say, tag, under

BASED_ON = (panel, shots, tall)
TAIL = 0.5


def shaking(T, a, b, i):
    ids = ("x3", "d2")
    p, f = engines(T, name="enginestall")
    q = word("d2", "so") - 0.1
    dx, dy, turn = rattle(T, 1.0 if T < q else 0.6)
    f, _ = camera(p, f, T, 1.05, dx, dy, turn)
    f = film(smoke(f, T, 0.30 + 0.35 * ease(word("x3", "smoke") - 0.6, word("x3", "smoke") + 0.6, T)), i)
    say(f, T, 0, word("x3", "and") - 0.05, "You’re the pilot.", TOP - 50, 130)
    say(f, T, word("x3", "and") - 0.05, word("x3", "the", 1) - 0.05, "One engine is breaking.", TOP - 50, 100, YELLOW)
    say(f, T, word("x3", "the", 1) - 0.05, word("x3", "and", 1) - 0.05, "Everything shakes.", TOP - 50, 118)
    say(f, T, word("x3", "and", 1) - 0.05, starts("d2") - 0.05, "Smoke.", TOP - 50, 150)
    say(f, T, starts("d2") - 0.05, word("d2", "mostly") - 0.1, "The air in the cabin", TOP - 50, 104)
    say(f, T, word("d2", "mostly") - 0.1, q, "comes from the RIGHT.", TOP - 50, 100, YELLOW)
    if T >= q:
        f = choose(f, T, q, "LEFT", "RIGHT", title=("Which engine", "do you shut down?"), sec=b - q - 0.6)
    tag(f, "Reconstruction", 1404)
    return f


def rightoff(T, a, b, i):
    t = word("d3", "took")
    r = 1 - ease(t, t + 1.8, T)
    p, f = engines(T, r, 0.15 + 0.85 * r, "enginestall")
    dx, dy, turn = rattle(T, 1 - ease(t + 0.4, word("d3", "stops") + 0.1, T))
    f, _ = camera(p, f, T, 1.05, dx, dy, turn, 0.7)
    f = film(smoke(f, T, 0.65 - 0.50 * ease(word("d3", "smoke") - 0.5, b, T)), i)
    say(f, T, starts("d3") - 0.05, word("d3", "shaking") - 0.15, "You took the RIGHT one.", TOP - 50, 98)
    say(f, T, word("d3", "shaking") - 0.15, word("d3", "smoke") - 0.35, "The shaking stops!", TOP - 50, 120, GREEN)
    say(f, T, word("d3", "smoke") - 0.35, word("d3", "so") - 0.05, "The smoke gets thinner.", TOP - 50, 100, GREEN)
    say(f, T, word("d3", "so") - 0.05, 99, "So, were you right?", TOP - 50, 120)
    tag(f, "Reconstruction", 1404)
    return f


def goodone(T, a, b, i):
    p, f = engines(T, 0.0, 0.15, "enginestall")
    f, _ = camera(p, f, T, 1.05, calm=0.7)
    f = dim(film(smoke(f, T, 0.12), i), 0.55)
    say(f, T, starts("d4") - 0.05, word("d4", "youve") - 0.05, "NO.", 930, 320, RED)
    say(f, T, word("d4", "youve") - 0.05, 99, "You shut down", 830, 150)
    say(f, T, word("d4", "youve") - 0.05, 99, "the GOOD one.", 1000, 150, RED)
    tag(f, "Reconstruction", 1404)
    return f


def smallneedle(T, a, b, i):
    ids = ("d5",)
    t1, t2, t3 = word("d5", "and") - 0.25, word("d5", "whole") - 0.15, word("d5", "at") - 0.10
    if T < t1:
        p, f = engines(T, 0.0, 0.2, "enginestall")
        f, m = camera(p, f, T, 1.05, calm=0.7)
        f = film(f, i)
        (x0, y0), (x1, y1) = seen(m, p.middle("n1l")), seen(m, p.middle("n2l"))
        if T > word("d5", "left") - 0.1:
            box(f, min(x0, x1) - 150, y0 - 180, max(x0, x1) + 150, y1 + 150, BLACK, 0.0, 44, RED, 10)
        say(f, T, starts("d5") - 0.05, 99, "It was the LEFT one.", TOP - 50, 112)
        tag(f, "Reconstruction", 1404)
    elif T < t2:
        k = ease(t1, t2 + 0.3, T)
        f = foot(film(photo("cockpit", 598 + 62 * k, 640 - 55 * k, 660 * (250 / 660) ** k, 0.95), i), 560, 0.86)
        say(f, T, t1, 99, "It was on the panel", 1330, 112)
        under(f, "Real photograph: a cockpit of the same type.", 1, 1424, 32, True)
        under(f, "AAIB report 4/90, appendix 2", 1, 1474, 32, True)
    elif T < t3:
        t, k = word("d5", "down") - 0.12, ease(t2, t3 + 0.2, T)
        cx, cy, wide = 700 + 160 * k, 645 + 130 * k, 730 - 250 * k
        f = foot(film(photo("display", cx, cy, wide), i), 560, 0.86)
        ring(f, *on(cx, cy, wide, *DIAL_L), 82 * W / wide, YELLOW, 11, ease(t, t + 0.45, T))
        say(f, T, t2, t, "the whole time.", 1330, 112)
        say(f, T, t, word("d5", "needle") - 0.35, "Down here.", 1330, 140, YELLOW)
        say(f, T, word("d5", "needle") - 0.35, 99, "The left engine’s needle", 1330, 96)
        under(f, "Real photograph of the display.", 1, 1424, 32, True)
        under(f, "AAIB report 4/90, appendix 2, figure 3", 1, 1474, 32, True)
    else:
        p = room("smalltall")
        f = p.lit()
        up = ease(t3 + 0.05, t3 + 0.75, T)
        p.needle(f, "vibl", 210 - 240 * (0.2 + 0.8 * up) + 0.8 * math.sin(T * 41), 400, 22, tail=70)
        p.needle(f, "vibr", 210 - 240 * 0.12, 400, 22, tail=70)
        f, m = camera(p, f, T, 1.0 + 0.05 * (T - t3) / (b - t3), calm=0.6)
        f = film(f, i)
        ring(f, *seen(m, p.middle("vibl")), p.radius("vibl") * m[0, 0] * 1.22, YELLOW, 11, ease(t3 + 0.9, t3 + 1.4, T))
        say(f, T, t3 + 0.02, word("d5", "about") - 0.4, "at its MAXIMUM", TOP + 150, 126)
        say(f, T, word("d5", "about") - 0.4, word("d5", "and", 1) - 0.05, "for about 3 minutes.", TOP + 150, 112)
        say(f, T, word("d5", "and", 1) - 0.05, 99, "Neither pilot", TOP + 100, 130, YELLOW)
        say(f, T, word("d5", "and", 1) - 0.05, 99, "noticed it.", TOP + 240, 130, YELLOW)
        tag(f, "Reconstruction", 1404)
    return f


def blade(T, a, b, i):
    f = film(desk(), i, 0.4)
    z = 1 + 0.03 * T / b
    paper(f, sheet("coveraaib", 470), 330, 700, turn=-3, scale=z)
    write(f, "England,", 800, 560, 110, WHITE, ease(0.05, 0.3, T))
    write(f, "1989", 800, 700, 150, WHITE, ease(word("x4", "nineteen") - 0.3, word("x4", "nineteen"), T))
    k = ease(word("x4", "england") - 0.1, word("x4", "england") + 0.3, T)
    paper(f, sheet("blade", 950, (0.0, 0.235, 1.0, 0.455)), W / 2, 1210 + 30 * (1 - k), turn=1.0, al=k, scale=z)
    say(f, T, word("x4", "just") - 0.05, word("x4", "left") - 0.15, "Just before the runway …", 300, 96)
    say(f, T, word("x4", "left") - 0.15, 99, "the LEFT engine gave up.", 300, 96, YELLOW)
    under(f, "Real photograph: the broken fan blade of the left engine.", k, 1430)
    under(f, "AAIB report 4/90, appendix 1", k, 1476)
    return f


def dead(T, a, b, i):
    f = np.zeros((H, W, 3), np.uint8)
    write(f, "47 people died.", W / 2, 960, 140, WHITE, ease(starts("x5"), starts("x5") + 0.3, T))
    return f


def lesson(T, a, b, i):
    p, f = engines(T, 0.0, 0.15, "enginestall")
    f, _ = camera(p, f, T, 1.08, calm=0.7)
    f = dim(film(f, i), 0.68)
    t = word("d8", "doesnt") - 0.05
    write(f, "“It stopped”", W / 2, 780, 170, WHITE, ease(starts("d8") - 0.05, starts("d8") + 0.1, T))
    write(f, "is not", W / 2, 920, 100, GREY, ease(t, t + 0.15, T))
    write(f, "“I fixed it”.", W / 2, 1110, 170, YELLOW, ease(word("d8", "fixed") - 0.25, word("d8", "fixed") - 0.1, T))
    tag(f, "Reconstruction", 1404)
    return f


SHOTS = [("x3", 0.06, shaking), ("d3", 0.12, rightoff), ("d4", 0.12, goodone), ("d5", 0.20, smallneedle), ("x4", 0.20, blade), ("x5", 0.15, dead), ("d8", 0.25, lesson),
         ("y1", 0.15, outro)]
