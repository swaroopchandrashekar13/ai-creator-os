"""Short 3, TRUST, shot by shot."""
from __future__ import annotations

import cv2

from ...kit import clamp, starts, word
from . import panel, shots, tall
from .panel import GREEN, GREY, LABEL, RED, WHITE, YELLOW, box, dark, desk, ease, film, foot, line, paper, photo, ring, seen, sheet, write
from .shots import HOT, plant, pressing, room
from .tall import H, TOP, W, camera, choose, outro, say, strips, tag, under

BASED_ON = (panel, shots, tall)
TAIL = 0.5
TALL = {"vessel": (560, 900, 1000, 1330), "pipe": [(800, 900), (800, 500), (500, 500), (500, 640)], "valve": (660, 500), "board": (70, 480, 370, 1000), "fall": 300, "note": (-25, -62)}


def trust(T, a, b, i):
    ids = ("c1", "c2")
    t, q = pressing(), word("c2", "is") - 0.05
    p = room("pressedtall" if t <= T < t + 0.42 else "valvetall")
    on_ = clamp(1 - (T - t - 0.10) / 0.16)
    f = room("valvetall").lit(valve=on_) if p.name == "valvetall" else p.lit()
    if p.name == "pressedtall" and on_ > 0:
        f = cv2.addWeighted(f, 1 - on_, cv2.resize(room("valvetall").lit(valve=1.0), (f.shape[1], f.shape[0])), on_, 0)
    f, m = camera(p, f, T, 1.0 + 0.07 * T / b, calm=0.0)
    f = film(f, i)
    say(f, T, 0, word("c1", "the") - 0.05, "This one is easy.", TOP, 124, YELLOW)
    say(f, T, word("c1", "the") - 0.05, word("c1", "because") - 0.05, "The light is ON,", TOP, 124)
    say(f, T, word("c1", "because") - 0.05, word("c1", "press") - 0.40, "because a valve is OPEN.", TOP, 98)
    say(f, T, word("c1", "press") - 0.40, starts("c2") - 0.05, "I press CLOSE.", TOP, 124)
    say(f, T, starts("c2") - 0.05, q, "The light goes OFF.", TOP, 118)
    ring(f, *seen(m, p.middle("close")), 122, YELLOW, 9, ease(word("c1", "press") - 0.4, word("c1", "press") + 0.1, T), 1 - ease(t + 0.5, t + 0.8, T))
    if T >= q:
        f = choose(f, T, q, "OPEN", "CLOSED", title=("Is the valve …",), sec=b - q - 0.6)
    tag(f, "Reconstruction", 1484)
    return f


def controlroom(T, a, b, i):
    t = word("c3", "thats") - 0.2
    k = ease(0, b + 0.3, T)
    f = foot(film(photo("controlroom", 1640 - 560 * k, 1000 - 130 * k, 640 + 330 * k, 0.93), i), 560, 0.86)
    say(f, T, starts("c3") - 0.05, word("c3", "youre") - 0.05, "You said “closed”?", 1330, 112)
    say(f, T, word("c3", "youre") - 0.05, t, "You’re in good company.", 1330, 100)
    say(f, T, t, 99, "So did they.", 1330, 124, YELLOW)
    under(f, "Real photograph: the control room of Three Mile Island 2,", 1, 1424, 32, True)
    under(f, "with an inspector. U.S. National Archives", 1, 1474, 32, True)
    return f


def nowire(T, a, b, i):
    t = word("c4", "it") - 0.15
    if T < t:
        f = film(dark(), i, 0.4)
        plant(f, T, missing=ease(word("c4", "knew"), word("c4", "valve") + 0.2, T), al=ease(0, 0.25, T), at=TALL)
        say(f, T, starts("c4") - 0.05, 99, "The light never knew.", 270, 112, YELLOW)
    else:
        f = film(desk(), i, 0.4)
        k = ease(t, t + 0.2, T)
        say(f, T, t, 99, "It showed the ORDER.", 420, 116, YELLOW)
        say(f, T, word("c4", "sent") - 0.3, 99, "Not the valve.", 560, 116)
        strips(f, T, "page28", ((342, 205, 704, 243, t + 0.15), (708, 205, 1104, 243, t + 0.55), (20, 236, 500, 274, t + 1.0), (498, 236, 782, 274, t + 1.5)), 760, 2.05)
        under(f, "Real page: the President’s Commission on the", k, 1240)
        under(f, "Accident at Three Mile Island, 1979, page 28", k, 1286)
    return f


def core(T, a, b, i):
    f = film(dark(), i, 0.4)
    w = ease(word("c5", "for"), word("c5", "melted") - 0.2, T)
    plant(f, T, level=0.78 * w, melt=ease(word("c5", "half"), word("c5", "melted") + 0.5, T), flow=ease(word("c5", "stuck") - 0.2, word("c5", "stuck") + 0.3, T), at=TALL)
    write(f, "STUCK OPEN", 660, 612, 58, RED, ease(word("c5", "stuck") - 0.1, word("c5", "stuck") + 0.2, T))
    say(f, T, starts("c5") - 0.05, word("c5", "more"), "The valve was stuck.", 270, 112)
    say(f, T, word("c5", "more"), word("c5", "half") - 0.1, "more than 2 hours", 270, 112)
    say(f, T, word("c5", "half") - 0.1, 99, "Half of the core melted.", 270, 104, HOT)
    under(f, "Simplified drawing")
    return f


def island(T, a, b, i):
    f = film(desk(), i, 0.4)
    k = ease(0, b, T)
    paper(f, sheet("covertmi", 760), W / 2, 960, turn=-1.5, scale=0.97 + 0.05 * k)
    say(f, T, starts("c6") - 0.05, word("c6", "nobody") - 0.05, "28 March 1979", 330, 120)
    say(f, T, word("c6", "nobody") - 0.05, word("c6", "no", 1) - 0.05, "Nobody was killed.", 330, 116, GREEN)
    say(f, T, word("c6", "no", 1) - 0.05, 99, "The worst accident", 280, 92)
    say(f, T, word("c6", "no", 1) - 0.05, 99, "in a U.S. nuclear plant", 380, 92)
    under(f, "Real page: the cover of the Commission’s report", y=1510)
    return f


def phone(T, a, b, i):
    f = film(dark(), i, 0.4)
    k, s, d = ease(starts("c7"), starts("c7") + 0.25, T), word("c7", "sent") - 0.1, word("c7", "and") - 0.1
    if T < d:
        box(f, 120, 640, 960, 860, (0.45, 0.30, 0.14), k, 50)
        write(f, "Please close the valve.", W / 2, 778, 88, WHITE, k, shadow=0)
        write(f, "Sent", 930, 950, 68, GREEN, ease(s, s + 0.2, T), "r")
        write(f, "Read", 720, 950, 68, (0.42, 0.42, 0.42), ease(word("c7", "doesnt"), word("c7", "doesnt") + 0.2, T), "r")
        x = ease(word("c7", "read") - 0.15, word("c7", "read") + 0.15, T)
        if x > 0:
            line(f, [(585, 928), (585 + 145 * x, 928)], RED, 10)
        say(f, T, s, 99, "Sent isn’t read.", 1180, 136, YELLOW)
    else:
        q = ease(d, d + 0.2, T)
        box(f, 130, 690, 270, 830, (0.09, 0.09, 0.09), q, 24, GREEN, 9)
        write(f, "Close the valve", 320, 795, 112, WHITE, q, "l")
        c = ease(word("c7", "pressed") - 0.2, word("c7", "pressed") + 0.1, T)
        if c > 0:
            line(f, [(160, 762), (192, 796), (192 + 52 * c, 796 - 78 * c)], GREEN, 16)
        say(f, T, d, 99, "Somebody pressed “done”.", 1080, 94, YELLOW)
    return f


SHOTS = [("c1", 0.06, trust), ("c3", 0.15, controlroom), ("c4", 0.20, nowire), ("c5", 0.25, core), ("c6", 0.15, island), ("c7", 0.20, phone), ("y1", 0.15, outro)]
