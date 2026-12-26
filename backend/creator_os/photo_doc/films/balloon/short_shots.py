"""Short 1 of the balloon film, shot by shot: the decision on its own, on one table."""
from __future__ import annotations

import math

import numpy as np

from ...kit import ends, starts, word
from ..tricks import panel
from ..tricks.panel import GREEN, GREY, RED, WHITE, YELLOW, box, ease, film, ring, view, write
from . import evidence, tall
from .evidence import COLD, card, lay, scene, travel, turned, wood
from .tall import H, TOP, W, link, say, shades, under

BASED_ON = (panel, evidence, tall)
TAIL = 1.4
STORY = "Made-up story, computer animation"
BLASTS = (("p1", -0.12, 2.6),)
X, Y = 594, 1750  # the middle of the cards on the table
GRID = {"flights": (X - 199, Y - 330, -1.6), "seals": (X + 199, Y - 334, 1.2), "teacher": (X - 201, Y + 2, 1.4), "cold": (X + 199, Y - 2, -1.2), "note": (X - 197, Y + 334, -1.0), "delays": (X + 201, Y + 330, 1.6)}
FAR = (X, Y + 150, 1.0)


def yours(T, a, b, i):
    s = scene("fieldtall", 0.50)
    f, _ = view(s.lit(burner=evidence.fire(T, BLASTS)), s.w / 2, s.h * 0.505, 1.0 + 0.008 * T)
    f = film(f, i, 0.5)
    t, u = word("p1", "twenty") - 0.10, word("p1", "everybody") - 0.05
    say(f, T, -1, t, "Would YOU fly?", TOP - 10, 170, YELLOW)
    if T >= t:
        n = round(24 * ease(t, t + 0.75, T))
        write(f, f"{n} flights", W / 2, TOP - 10, 190, YELLOW)
        write(f, "Everybody came home.", W / 2, TOP + 110, 96, GREEN, ease(u, u + 0.2, T))
    under(f, STORY, y=1500)
    return f


def _cards(f, cam, down, real=None, words=1.0) -> None:
    for n, (x, y, r) in GRID.items():
        k = down.get(n, 0.0)
        if k > 0:
            q = (real or {}).get(n, 0.0)
            lay(f, cam, turned(card(n, words=words), card(n, True), q) if q > 0 else card(n, words=words), x, y, r, k)


def evidence_(T, a, b, i):
    """Card after card, and then all of them together, with the question."""
    ids = ("p2", "p3", "p4", "p5")
    G = GRID
    live, on, ice, note, ask, five = starts("p3") + 0.35, word("p3", "school") - 0.1, word("p3", "freeze") - 0.55, starts("p4") + 0.15, starts("p5") - 0.10, word("p5", "five") - 0.05
    second, off = word("p2", "second") - 0.05, note + 0.9
    near = 2.05
    cam = travel(T, [(0, 1, G["flights"][0] + 190, G["flights"][1] + 40, 1.75), (0.15, 0.8, G["seals"][0], G["seals"][1] + 60, near), (live - 0.45, 0.8, G["teacher"][0], G["teacher"][1] + 60, near), (ice - 0.35, 0.7, G["cold"][0], G["cold"][1] + 60, near),
                     (note - 0.40, 0.8, G["note"][0], G["note"][1] + 60, near), (ask - 0.55, 0.9, *FAR)])
    f = wood(cam)
    down = {"flights": 1.0, "seals": ease(0.15, 0.45, T), "teacher": ease(live, live + 0.3, T), "cold": ease(ice, ice + 0.3, T), "note": ease(note, note + 0.3, T), "delays": ease(off, off + 0.3, T)}
    _cards(f, cam, down)
    f = shades(film(f, i, 0.5))
    for t, u, s, col in ((starts("p2") - 0.05, second, "On 7 of them …", WHITE), (second, live - 0.35, "The 2nd seal always held.", GREEN), (live - 0.35, on, "Tomorrow: live on TV", WHITE), (on, ice - 0.35, "A school teacher on board", WHITE),
                         (ice - 0.35, note - 0.35, "And it’s going to FREEZE.", COLD), (note - 0.35, word("p4", "but") - 0.05, "He wants to wait.", WHITE), (word("p4", "but") - 0.05, ask, "But he can’t prove it.", YELLOW)):
        say(f, T, t, u, s, TOP - 60, 96, col)
    if T >= ask:
        k = ease(ask, ask + 0.2, T)
        write(f, "Fly, or wait?", W / 2, 205, 136, YELLOW, k)
        for s, q in (("FLY", -232), ("WAIT", 232)):
            box(f, W / 2 + q - 212, 1382 - 84, W / 2 + q + 212, 1382 + 84, (0.07, 0.065, 0.06), 0.92 * k, 26, tuple(c * k for c in WHITE), 7)
            write(f, s, W / 2 + q, 1382 + 46, 132, WHITE, k, shadow=0)
        end = b - 0.30
        left = float(np.clip((end - T) / (end - five), 0, 1))
        box(f, 96, 1494, 984, 1510, (0.30, 0.30, 0.30), 0.8 * k, 8)
        if left > 0.02:
            box(f, 96, 1494, 96 + 888 * left, 1510, YELLOW, k, 8)
    if T < ask:
        under(f, "Made-up story, real numbers", y=1500)
    return f


def turn_(T, a, b, i):
    """The cards are turned over. The numbers stay."""
    ids = ("p6", "p7", "p8")
    t, same, seven, teacher = word("p6", "wasnt") - 0.15, word("p7", "same") - 0.1, word("p7", "same", 1) - 0.1, word("p7", "school") - 0.35
    proof, heard, catch = starts("p8") - 0.05, word("p8", "already") - 0.3, word("p8", "did") - 0.05
    G = GRID
    cam = travel(T, [(0, 1, *FAR), (t - 0.35, 0.8, G["flights"][0], G["flights"][1] + 50, 2.05), (starts("p7") + 1.3, 0.9, *FAR)])
    f = wood(cam)
    at = {"flights": word("p6", "balloon") + 0.05, "seals": seven - 0.25, "teacher": teacher - 0.1, "cold": teacher + 0.35, "note": teacher + 0.55, "delays": teacher + 0.75}
    _cards(f, cam, dict.fromkeys(G, 1.0), {n: ease(q, q + 0.5, T) for n, q in at.items()}, words=1.0 if T < starts("p6") else 0.0)
    f = shades(film(f, i, 0.5))
    for s, u, n in ((same, seven, "flights"), (seven, teacher, "seals"), (teacher, proof, "teacher"), (heard, 99, "flights"), (heard + 0.35, 99, "seals")):
        if s <= T < u:
            x, y = cam.at(*G[n][:2])
            ring(f, x, y, 232, YELLOW, 12, ease(s, s + 0.4, T))
    for s, u, words, col in ((starts("p6") - 0.05, word("p6", "so") - 0.05, "If you said FLY …", WHITE), (word("p6", "so") - 0.05, t, "… so did they.", WHITE), (t, starts("p7") - 0.05, "It wasn’t a balloon.", YELLOW),
                             (starts("p7") - 0.05, same, "Challenger, 1986", YELLOW), (same, seven, "The same 24 flights", WHITE), (seven, teacher, "The same 7 burnt seals", WHITE), (teacher, proof, "And a school teacher", WHITE),
                             (proof, heard, "The proof was right there.", WHITE), (heard, catch, "You’ve already heard it.", WHITE), (catch, 99, "Did you catch it?", YELLOW)):
        say(f, T, s, u, words, TOP - 90, 104, col)
    under(f, "Real photographs: NASA. Numbers and drawing: the report", y=1500, size=28)
    return f


def last(T, a, b, i):
    ids = ("p9",)
    cam = travel(T, [(0, 1, *FAR), (0, 2.4, X, Y + 36, 1.20)])
    f = wood(cam)
    _cards(f, cam, dict.fromkeys(("flights", "seals", "teacher", "cold"), 1.0), dict.fromkeys(GRID, 1.0))
    f = shades(film(f, i, 0.5), 430, 760, 0.93)
    for n in ("flights", "seals"):
        x, y = cam.at(*GRID[n][:2])
        ring(f, x, y, 262, YELLOW, 12, 1)
    write(f, "What was the proof?", W / 2, 196, 118, YELLOW)
    link(f, T, 0.1)
    under(f, "Real photographs: NASA", y=1640, size=26)
    return f


SHOTS = [("p1", 0.08, yours), ("p2", 0.15, evidence_), ("p6", 0.15, turn_), ("p9", 0.15, last)]
