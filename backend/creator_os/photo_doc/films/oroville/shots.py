"""The Oroville film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

Four numbered cards come to the table. From the vote to the question "how many did I give you?" there are only three, and their numbers and the
gap between them can be read the whole time. Nothing on the screen or in the voice says so, and nothing says that all four are there."""
from __future__ import annotations

import math

from ... import kit
from ...kit import ends, starts, word
from ..balloon import evidence as e
from ..tricks import panel as p
from ..tricks.panel import GREEN, GREY, RED, WHITE, YELLOW, arrow, box, cap, dark, dim, ease, film, foot, label, line, ring, tag, write
from . import board as g
from .board import ALL, PHONE, SLAB, SLOTS, cut, drift, lay, number, on, photo, photo_in, room, said, travel

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, e, g)
DWR = "California Department of Water Resources"
ASKED = (1, 3, 4)  # what lies on the table when the viewer decides
VOTE = (1440.0, 1006.0, 0.70)  # the camera then: room for the two answers


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.96 + 0.04 * min(1.0, k))


def up(T, t, long=0.16) -> float:
    return ease(t, t + long, T)


# ---------------------------------------------------------------- what was lost
def opening(T, a, b, i):
    ids = ("o1",)
    t, u = word("o1", "told") - 0.10, word("o1", "right") - 0.06
    f = film(photo("sunday", *drift(T, a, b, (1130, 560, 1500), (1010, 640, 1240))), i, 0.6)
    f = foot(f, 460, 0.82)
    left(f, "188,000 people", 800, 190, YELLOW)
    left(f, "had to leave their homes.", 912, 104, WHITE, up(T, t))
    left(f, "RIGHT NOW.", 912, 104, RED, up(T, u), 104 + p.width("had to leave their homes.  ", 104))
    label(f, f"Real photograph: Oroville Dam, that Sunday. {DWR}", x=104, an="l", y=1008, size=27)
    return f


def drill(T, a, b, i):
    ids = ("o2",)
    f = dim(film(photo("spray", *drift(T, a, b, (820, 560, 1300), (860, 500, 1180))), i, 0.8), 0.62)
    t = word("o2", "three") - 0.10
    for j in range(3):
        left(f, "This is NOT A Drill.", 400 + 168 * j, 158, WHITE if j < 2 else YELLOW, up(T, t + 0.34 * j, 0.12), 250)
    left(f, "The sheriff’s message:", 262, 84, GREY, up(T, 0.15), 250)
    label(f, "Butte County Sheriff on Facebook, 12 February 2017", x=250, an="l", y=850, size=34, al=up(T, t))
    label(f, f"Behind it, real photograph: the broken ramp, 11 February 2017. {DWR}", x=104, an="l", y=1008, size=27)
    return f


def below(T, a, b, i):
    ids = ("o3",)
    cam = drift(T, a, b, (1500, 800, 2700), (1240, 780, 1980))
    f = foot(film(photo("wide", *cam), i, 0.6), 420, 0.80)
    d, w, o = word("o3", "tallest") - 0.10, word("o3", "wall") - 0.10, word("o3", "expected") - 0.05
    if d <= T < w:
        x, y = on("wide", cam, 1880, 790)
        line(f, [on("wide", cam, 1230, 690), on("wide", cam, 2640, 700)], YELLOW, 9, up(T, d, 0.3))
        write(f, "The tallest dam in America", x, y + 10, 92, YELLOW, up(T, d))
    x, y = on("wide", cam, 800, 700)
    ring(f, x, y, 0.105 * W, RED, 10, ease(w, w + 0.4, T))
    cap(f, T, w, o, "This wall next to it …", 920, 112)
    cap(f, T, o, 99, "… was expected to break within the hour.", 920, 112, RED)
    label(f, f"Real photograph: 15 February 2017. {DWR}", y=1008, size=27)
    return f


def nobody(T, a, b, i):
    ids = ("o4",)
    n = word("o4", "nobody") - 0.08
    cam = travel(T, [(0, 1, PHONE[0], PHONE[1] + 60, 1.60), (0, b + 1.0, PHONE[0], PHONE[1] + 50, 1.76)])
    f = foot(film(room(cam), i, 0.8), 420, 0.85)
    cap(f, T, starts("o4") - 0.05, n, "2 days earlier: a meeting.", 930, 116)
    cap(f, T, n, 99, "Nobody in the room disagreed.", 930, 124, YELLOW)
    tag(f, "Reconstruction, computer animation", y=1024)
    return f


def yours(T, a, b, i):
    ids = ("o5",)
    y, better = word("o5", "all") - 0.35, word("o5", "better") - 0.55
    f = room(cam := travel(T, [(0, 1, PHONE[0], PHONE[1] + 50, 1.76), (0.0, 1.3, *ALL)]))
    for n in SLOTS:
        lay(f, cam, n, ease(y + 0.16 * n, y + 0.16 * n + 0.32, T), back=True)
    f = foot(film(f, i, 0.6), 300, 0.88)
    cap(f, T, starts("o5"), y, "Now YOU sit in that meeting.", 985, 112)
    cap(f, T, y, better, "You get all the evidence.", 985, 112)
    cap(f, T, better, 99, "Can you do any better?", 985, 112, YELLOW)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


# ---------------------------------------------------------------- the place
def place(T, a, b, i):
    ids = ("a1",)
    cam = drift(T, a, b, (1390, 700, 2100), (1420, 560, 1760))
    f = film(photo("wide", *cam), i, 0.6)
    k = up(T, word("a1", "oroville") - 0.1)
    f = foot(f, 460, 0.80)
    left(f, "Oroville, California", 850, 132, WHITE, k)
    left(f, "February 2017", 950, 92, YELLOW, up(T, word("a1", "february") - 0.05))
    t = word("a1", "lake") - 0.05
    x, y = on("wide", cam, 1560, 500)
    write(f, "The lake is almost full.", x, y, 96, WHITE, up(T, t))
    label(f, f"Real photograph: 15 February 2017. {DWR}", x=104, an="l", y=1014, size=27)
    return f


def way1(T, a, b, i):
    ids = ("a2",)
    t, u = word("a2", "ramp") - 0.35, word("a2", "gates") - 0.05
    f = film(photo("ramp", 640, 250 + 1100 * ease(t - 0.1, max(u - 0.25, t + 0.6), T) - 1100 * ease(u - 0.2, u + 0.9, T), 1266 - 420 * ease(u - 0.2, u + 0.9, T)), i, 0.6)
    f = foot(f, 330, 0.75)
    if T >= u + 0.5:
        x, y = on("ramp", (640, 250, 846), 790, 262)
        ring(f, x, y, 118, YELLOW, 10, ease(u + 0.5, u + 0.9, T))
    left(f, "Way out 1:", 862, 80, GREY, up(T, starts("a2") - 0.05))
    label(f, "Not counted: the power plant, which lets out much less", x=104, an="l", y=1026, size=27)
    left(f, "THE RAMP", 985, 132, WHITE, up(T, t))
    left(f, "with gates at the top", 985, 84, YELLOW, up(T, u), 104 + p.width("THE RAMP   ", 132))
    label(f, f"Real photograph: 7 February 2017. {DWR}", x=W - 100, an="r", y=1060, size=27)
    return f


def way2(T, a, b, i):
    ids = ("a3",)
    t, o, d, n = word("a3", "wall") - 0.35, word("a3", "runs") - 0.10, word("a3", "down") - 0.05, word("a3", "almost") - 0.05
    cam = drift(T, a, b, (1080, 470, 1500), (860, 430, 1290))
    f = film(photo("gates", *cam), i, 0.6)
    f = foot(f, 330, 0.75)
    pts = [on("gates", cam, x, y) for x, y in ((20, 312), (420, 338), (800, 356), (1262, 368))]
    k = ease(t, t + 0.6, T)
    if k > 0:
        n_ = max(2, round(k * 4))
        line(f, pts[:n_], YELLOW, 11, 1.0)
    x, y = on("gates", cam, 1010, 330)
    arrow(f, (x, y - 40), (x - 60, y + 330), (0.95, 0.75, 0.30), 15, 1.0, -0.12, 52, ease(o, d + 0.35, T))
    left(f, "Way out 2:", 862, 80, GREY, up(T, starts("a3") - 0.05))
    left(f, "THE WALL", 985, 132, WHITE, up(T, t))
    left(f, "never needed in almost 50 years", 985, 84, YELLOW, up(T, n), 104 + p.width("THE WALL   ", 132))
    label(f, f"Real photograph: 7 February 2017. {DWR}", x=W - 100, an="r", y=1040, size=27)
    return f


# ---------------------------------------------------------------- the evidence
def onto(f, T, t, n, i):
    """At the end of a chapter its card falls on the table, next to those that are there already."""
    if T < t:
        return f
    cam = travel(T, [(t, 1, SLOTS[n][0], SLOTS[n][1] - 60, 1.12), (t + 0.10, 0.75, *ALL)])
    f = room(cam)
    for m in range(1, n + 1):
        lay(f, cam, m, ease(t, t + 0.28, T) if m == n else 1.0)
    f = film(f, i, 0.6)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


def bang(T, a, b, i):
    ids = ("b1",)
    m, h = word("b1", "bang") - 0.02, word("b1", "hole") - 0.10
    if T < m:
        f = photo("ramp", 730 + 10 * T / m, 330 + 70 * T / m, 900 - 60 * T / m)
    else:
        f = photo("hole", *drift(T, m, b, (1420, 640, 1500), (1420, 650, 1180)))
    f = foot(film(f, i, 0.6), 300, 0.75)
    f[:230] = (f[:230] * 0.62).astype(f.dtype)
    number(f, 1, "THE RAMP IS BROKEN", up(T, starts("b1") + 0.1))
    cap(f, T, word("b1", "tuesday") - 0.05, m, "Tuesday morning, 2 workers hear …", 950, 100)
    cap(f, T, m, h, "… a bang.", 950, 132, YELLOW)
    cap(f, T, h, 99, "A hole in the middle of the ramp", 950, 108)
    label(f, f"Real photograph: that day, 7 February 2017. {DWR}", y=1022, size=27)
    return f


def lifted(T, a, b, i):
    """How the water got under the concrete."""
    ids = ("b2",)
    c, u, l = word("b2", "cracks") - 0.10, word("b2", "under") - 0.05, word("b2", "lifted") - 0.25
    k = 0.6 * ease(c, u + 0.3, T) + 7.4 * ease(l, b + 0.1, T)
    z = 1.10 + 0.22 * ease(c - 0.3, l, T)
    f, at = cut(T, i, min(k, 8.0), 0.34 + 0.02 * ease(c, l, T), 0.46, z, SLAB)
    f = foot(f, 300, 0.80)
    x, y = at["crack"]
    ring(f, x, y - 8, 62, YELLOW, 10, ease(c, c + 0.35, T), 1 - ease(l, l + 0.2, T))
    if T >= u:
        arrow(f, (x + 30, y + 190), (x + 150, y + 62), YELLOW, 13, ease(u, u + 0.2, T), 0.10, 44)
    cap(f, T, starts("b2") - 0.05, c, "Fast water …", 950, 108)
    cap(f, T, c, u, "… through the cracks …", 950, 108)
    cap(f, T, u, l, "… and under the concrete.", 950, 108)
    cap(f, T, l, 99, "It pushed the floor up.", 950, 118, YELLOW)
    tag(f, "Reconstruction, simplified: our own shapes and sizes", y=1030)
    return f


def stopped(T, a, b, i):
    ids = ("b3",)
    t, u, s = word("b3", "hole") - 0.1, word("b3", "friday") - 0.35, word("b3", "stopped") - 0.55
    if T < u:
        f = photo("next", *drift(T, a, u, (590, 420, 1180), (570, 430, 900)))
        f = foot(film(f, i, 0.6), 300, 0.75)
        cap(f, T, starts("b3") - 0.05, t, "They still need the ramp.", 950, 108)
        cap(f, T, t, 99, "So the hole keeps growing.", 950, 108)
        label(f, f"Real photograph: 8 February 2017. {DWR}", y=1022, size=27)
    else:
        f = dim(film(photo("next", 570, 430, 900), i, 0.6), 0.62)
        said(f, "stable", [(0, 0, 3)], 112, W / 2, 520, T, s, 0.8, -1.2, up(T, u, 0.25))
        write(f, "Friday, 9 in the morning", W / 2, 300, 92, WHITE, up(T, u))
        label(f, "Real page: notes of 10 February 2017, in the report of the Independent Forensic Team, page L-7", y=1022, size=27)
    number(f, 1, "THE RAMP IS BROKEN")
    return onto(f, T, ends("b3") + 0.12, 1, i)


def hill(T, a, b, i):
    ids = ("c1",)
    s, n, h = word("c1", "solid") - 0.15, word("c1", "no") - 0.05, word("c1", "hill") - 0.10
    k = ease(s + 0.4, h, T)
    f, at = cut(T, i, "dry", 0.36 + 0.10 * k, 0.40 + 0.06 * k, 1.16 - 0.04 * k)
    f = foot(f, 300, 0.80)
    number(f, 2, "THE WALL", up(T, starts("c1") + 0.1))
    x, y = at["wall"]
    write(f, "solid", x - 6, y + 20, 74, GREEN, ease(s, s + 0.2, T))
    x, y = at["crest"]
    cap(f, T, n, h, "But below it: no concrete.", 950, 108)
    cap(f, T, h, 99, "Just the hill.", 950, 124, YELLOW)
    if T >= h:
        u, v = at["weak"]
        arrow(f, (u + 420, v - 330), (u + 250, v - 130), YELLOW, 12, ease(h, h + 0.2, T), 0.12, 46)
    tag(f, "Reconstruction, simplified: our own shapes and sizes", y=1030)
    return f


def flaw(T, a, b, i):
    ids = ("c2",)
    t, n = word("c2", "fatal") - 0.55, word("c2", "thats") - 0.05
    f = dim(film(photo("gates", *drift(T, a, b, (900, 420, 1300), (980, 420, 1120))), i, 0.6), 0.60)
    number(f, 2, "THE WALL")
    write(f, "Wednesday. The geologists ask:", W / 2, 280, 92, WHITE, up(T, starts("c2")))
    said(f, "flaw", [(1, 2, 6, 234), (1, 7, 10)], 112, W / 2, 575, T, t, 0.95, -1.0, up(T, t - 0.35, 0.25))
    cap(f, T, n, 99, "“Emergency spillway”: the engineers’ name for this wall", 885, 76, YELLOW)
    label(f, "Real page: notes of 8 February 2017, in the report of the Independent Forensic Team, page L-4", y=984, size=27)
    label(f, f"Behind it, real photograph: 7 February 2017. {DWR}", y=1026, size=25)
    return f


def kind(T, a, b, i):
    ids = ("c3",)
    s = word("c3", "same") - 0.10
    f, at = cut(T, i, "dry", 0.44, 0.52, 1.24)
    f = foot(f, 300, 0.80)
    x, y = at["weak"]
    ring(f, x, y + 6, 150, RED, 11, ease(word("c3", "rock") - 0.1, word("c3", "rock") + 0.35, T))
    cap(f, T, starts("c3") - 0.05, s, "Some of the rock down there …", 950, 104)
    cap(f, T, s, 99, "… is like the rock under the ramp that washed away.", 950, 92, YELLOW)
    number(f, 2, "THE WALL")
    tag(f, "Reconstruction, simplified: our own shapes and sizes", y=1030)
    return onto(f, T, ends("c3") + 0.12, 2, i)


def plant(T, a, b, i):
    ids = ("d1",)
    r, q, l = word("d1", "ramp") - 0.35, word("d1", "backing") - 0.45, word("d1", "less") - 0.15
    if r <= T < q:
        f = photo("rubble", *drift(T, r, q, (560, 450, 1130), (600, 520, 900)))
        said_ = f"Real photograph: 27 February 2017, when the water had gone. {DWR}"
    else:
        cam = drift(T, a, b, (1760, 1010, 1500), (1900, 1050, 980))
        f = photo("wide", *cam)
        said_ = f"Real photograph: 15 February 2017. {DWR}"
    f = foot(film(f, i, 0.6), 330, 0.78)
    f[:230] = (f[:230] * 0.70).astype(f.dtype)
    number(f, 3, "THE POWER PLANT", up(T, starts("d1") + 0.1))
    if not r <= T < q:
        x, y = on("wide", cam, 2030, 1035)
        t = word("d1", "foot") - 0.15
        ring(f, x, y, 118, YELLOW, 10, ease(t, t + 0.4, T))
        cap(f, T, t, r, "at the foot of the dam", 950, 104)
    cap(f, T, r, q, "The ramp’s own rock is blocking the river.", 950, 100)
    cap(f, T, q, l, "The water is backing up.", 950, 104)
    cap(f, T, l, 99, "This morning: less than 60 cm to go.", 950, 104, RED)
    label(f, said_, y=1022, size=27)
    return onto(f, T, ends("d1") + 0.12, 3, i)


def tank(f, x0, x1, top, level, k, words, big, T, t) -> None:
    """The lake against the wall, once for each choice. One centimetre is seven pixels."""
    y = 930 - (930 - (top + level * 7)) * k
    part = f[round(y) : 930, x0:x1]
    if part.size:
        part[:] = photo("sunday", 1560, 760, 640)[60 : 60 + part.shape[0], 700 : 700 + x1 - x0]
        line(f, [(x0, y), (x1, y)], (0.95, 0.90, 0.80), 6)
    line(f, [(x0 - 4, top), (x0 - 4, 934), (x1 + 4, 934), (x1 + 4, top)], (0.62, 0.62, 0.62), 8)
    write(f, words, (x0 + x1) / 2, 1010, 74, WHITE, up(T, t))
    if k > 0.98:
        m = (x0 + x1) / 2
        if level > 20:
            arrow(f, (x0 + 74, top + 30), (x0 + 74, y - 14), YELLOW, 9, 1, 0.0, 30)
            write(f, big, m + 30, top + level * 3.5 + 52, 170, YELLOW, up(T, t + 1.2))
        else:
            write(f, big, m, y + 170, 170, YELLOW, up(T, t + 1.2))


def forecast(T, a, b, i):
    ids = ("e1", "e2")
    t, u = word("e1", "leave") - 0.25, word("e2", "turn") - 0.25
    f = film(dark(), i, 0.4)
    top = 300
    number(f, 4, "THE FORECAST", up(T, starts("e1") + 0.1))
    write(f, "Where will the lake stop?", W - 100, 165, 74, GREY, up(T, starts("e1") + 0.5), "r")
    tank(f, 150, 890, top, 46, ease(t, t + 1.2, T), "Gates as they are", "46 cm", T, t)
    tank(f, 1030, 1770, top, 9, ease(u, u + 1.2, T), "Gates turned down", "9 cm", T, u)
    line(f, [(90, top), (W - 90, top)], RED, 10)
    write(f, "TOP OF THE WALL", W / 2, top - 22, 66, RED)
    tag(f, "Drawing. Numbers: notes of 10 February 2017, report of the Independent Forensic Team, page L-7", y=1052)
    return onto(f, T, ends("e2") + 0.12, 4, i)


# ---------------------------------------------------------------- the decision
def evening(T, a, b, i):
    """Friday evening. The camera goes over what is on the table."""
    ids = ("f1",)
    r, q, s = word("f1", "ramp") - 0.55, word("f1", "river") - 0.35, word("f1", "forecast") - 0.40
    e_ = word("f1", "either") - 0.05
    over = lambda n: (SLOTS[n][0], SLOTS[n][1] + 105, 1.22)
    cam = travel(T, [(0, 1, PHONE[0], PHONE[1] + 110, 2.0), (r - 0.40, 0.8, *over(1)), (q - 0.35, 0.9, *over(3)), (s - 0.35, 0.8, *over(4)), (b - 0.95, 1.1, *VOTE)])
    f = room(cam)
    for n in ASKED:
        lay(f, cam, n)
    f = foot(film(f, i, 0.6), 330, 0.88)
    cap(f, T, starts("f1") - 0.05, r - 0.3, "Friday, 7:05 in the evening", 940, 124, YELLOW)
    cap(f, T, r + 0.35, q - 0.1, "The hole has stopped growing.", 985, 104)
    cap(f, T, q - 0.1, s - 0.1, "The river is very close to the plant.", 985, 104)
    cap(f, T, s - 0.1, e_, "The lake won’t reach the top of the wall.", 985, 104)
    cap(f, T, e_, 99, "Either way.", 985, 104)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


def choices(f, k=1.0, one=WHITE, two=WHITE, y=925) -> None:
    if k < 0.4:  # a frame that is still dark looks like a mistake
        return
    for s, col, x0, x1 in (("LEAVE THEM", one, 290, 850), ("TURN THEM DOWN", two, 910, 1700)):
        box(f, x0, y - 72, x1, y + 66, (0.07, 0.065, 0.06), 0.92 * k, 24, tuple(c * k for c in col), 6)
        write(f, s, (x0 + x1) / 2, y + 36, 108, col, k, shadow=0)


def vote(T, a, b, i):
    ids = ("f2",)
    d, five = word("f2", "turn") - 0.20, word("f2", "five") - 0.10
    f = room(cam := travel(T, [(0, 1, *VOTE)]))
    for n in ASKED:
        lay(f, cam, n)
    f = foot(film(f, i, 0.6), 340, 0.88)
    left_, end = up(T, starts("f2")), b - 0.35
    write(f, "The gates of the broken ramp:", 995, 832, 62, GREY, left_, shadow=0.9)
    choices(f, left_, YELLOW if starts("f2") <= T < d else WHITE, YELLOW if d <= T < five else WHITE)
    start = ends("f2") + 0.35
    if T >= five:
        q = min(1.0, max(0.0, (end - T) / (end - start)))
        box(f, 290, 1012, 1700, 1026, (0.30, 0.30, 0.30), 0.8, 7)
        if q > 0.01:
            box(f, 290, 1012, 290 + 1410 * q, 1026, YELLOW, 1, 7)
        if T < end:
            n = min(5, math.ceil((end - T) * 5 / (end - start)))
            write(f, str(n), 1805, 978, 170, YELLOW)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1058)
    return f


def same(T, a, b, i):
    ids = ("g1",)
    f = room(cam := travel(T, [(0, 1, *VOTE)]))
    for n in ASKED:
        lay(f, cam, n)
    f = foot(film(f, i, 0.6), 340, 0.88)
    t = word("g1", "so") - 0.05
    choices(f, 1.0, (0.45, 0.45, 0.45), YELLOW)
    write(f, "So did they.", 995, 832, 80, YELLOW, up(T, t))
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1058)
    return f


def folks(T, a, b, i):
    ids = ("g2",)
    t = word("g2", "folks") - 0.10
    f = room(travel(T, [(0, 1, PHONE[0], PHONE[1] + 190, 1.6), (0, b + 1, PHONE[0], PHONE[1] + 170, 1.72)]))
    f = dim(film(f, i, 0.7), 0.45)
    said(f, "folks", [(1, 0, 4), (1, 5, 6)], 150, W / 2, 560, T, t, 0.85, -1.3, up(T, t - 0.4, 0.25))
    write(f, "The last sentence of the notes:", W / 2, 215, 88, WHITE, up(T, word("g2", "end") - 0.1))
    label(f, "Real page: notes of 10 February 2017, 7:05 pm, in the report of the Independent Forensic Team, page L-8", y=960, size=28)
    tag(f, "Behind it: reconstruction", y=1040)
    return f


# ---------------------------------------------------------------- what happened
def over(T, a, b, i):
    ids = ("h1",)
    t = word("h1", "first") - 0.15
    cam = drift(T, a, b, (480, 330, 960), (620, 250, 640))
    f = foot(film(photo("first", *cam), i, 0.6), 340, 0.80)
    cap(f, T, starts("h1") - 0.05, t, "Saturday morning: over the wall.", 940, 116)
    cap(f, T, t, 99, "For the first time ever.", 940, 124, YELLOW)
    label(f, f"Real photograph: 11 February 2017. {DWR}", y=1020, size=27)
    return f


def three(T, a, b, i):
    ids = ("h2",)
    t = word("h2", "three") - 0.10
    f = foot(film(photo("sunday", *drift(T, a, b, (1240, 640, 1200), (1330, 520, 1020))), i, 0.6), 480, 0.84)
    left(f, "It wasn’t even much:", 760, 96, WHITE, up(T, starts("h2")))
    k = up(T, t)
    left(f, "3 %", 950, 220, YELLOW, k)
    left(f, "of what the wall was built for", 942, 100, WHITE, up(T, t + 0.35), 104 + p.width("3 % ", 220))
    label(f, f"Real photograph: 12 February 2017. {DWR}", x=104, an="l", y=1020, size=27)
    return f


def dig(T, a, b, i):
    """The hole begins far down the hill and walks back to the wall."""
    ids = ("h3", "h4")
    d, h, m, w = word("h3", "dig") - 0.45, word("h4", "hole") - 0.1, word("h4", "move") - 0.35, word("h4", "wall") - 0.10
    k = 2.0 * ease(d, h + 0.6, T) + 9.0 * ease(m, b + 0.2, T)
    q = ease(m, b, T)
    f, at = cut(T, i, k, 0.60 - 0.14 * q, 0.56 - 0.06 * q, 1.12 + 0.06 * q)
    f = foot(f, 300, 0.80)
    x, y = at["head"]
    if T >= m:
        arrow(f, (x + 130, y - 150), (x - 170, y - 230), YELLOW, 14, ease(m, m + 0.25, T), -0.10, 52)
    cap(f, T, starts("h3") - 0.05, d, "But below the wall, there was just the hill.", 950, 96)
    cap(f, T, d, h, "The water started to dig.", 950, 108)
    cap(f, T, h, m, "It dug a hole.", 950, 108)
    cap(f, T, m, w, "And the hole moved backwards …", 950, 108)
    cap(f, T, w, 99, "… towards the wall.", 950, 118, RED)
    tag(f, "Reconstruction, simplified: our own shapes and sizes", y=1030)
    return f


def clock(T, a, b, i):
    ids = ("k1",)
    t = word("k1", "could") - 0.10
    f = dim(film(photo("dug", *drift(T, a, b, (640, 400, 1280), (560, 420, 1120))), i, 0.6), 0.58)
    write(f, "Sunday, 3:25 in the afternoon", W / 2, 200, 104, YELLOW, up(T, word("k1", "sunday") - 0.05))
    said(f, "start", [(0, 0, 4), (0, 5, 7), (0, 8, 12)], 92, W / 2, 510, T, t, 0.8, -1.0, up(T, starts("k1") + 0.9, 0.25), marks=(2,))
    cap(f, T, word("k1", "two") - 0.1, 99, "2 to 4 hours, and it is under the wall.", 890, 100)
    label(f, "Real page: notes of 12 February 2017, in the report of the Independent Forensic Team, page L-8", y=984, size=27)
    label(f, f"Behind it, real photograph: one of the holes, a day later. {DWR}", y=1026, size=25)
    return f


def feared(T, a, b, i):
    ids = ("k2",)
    n = word("k2", "nothing") - 0.10
    k = 14.5 + 3.4 * ease(0.0, b, T)
    f, at = cut(T, i, k, 0.32, 0.44, 1.34 + 0.04 * ease(0, b, T))
    f = foot(f, 300, 0.80)
    x, y = at["foot"]
    ring(f, x - 30, y - 60, 170, RED, 12, ease(0.35, 0.8, T))
    cap(f, T, starts("k2") - 0.05, n, "Without that wall …", 950, 112)
    cap(f, T, n, 99, "… nothing holds back the top of the lake.", 950, 104, RED)
    tag(f, "Reconstruction of what they were afraid of. It did not happen.", y=1030, size=30)
    return f


def start(T, a, b, i):
    ids = ("k3",)
    t = word("k3", "start") - 0.12
    f = film(dark(), i, 0.4)
    write(f, "19 minutes later", W / 2, 300, 96, GREY, up(T, starts("k3")))
    said(f, "start", [(2, 0, 2)], 138, W / 2, 560, T, t, 0.6, -1.0, up(T, t - 0.3, 0.2))
    label(f, "Real page: notes of 12 February 2017, 15:44, in the report of the Independent Forensic Team, page L-8", y=984, size=27)
    return f


def opened(T, a, b, i):
    ids = ("k4",)
    o, w = word("k4", "opened") - 0.15, word("k4", "almost") - 0.10
    cam = drift(T, a, b, (1000, 860, 1500), (850, 960, 1020))
    f = foot(film(photo("wide", *cam), i, 0.6), 360, 0.82)
    cap(f, T, starts("k4") - 0.05, o, "What they had been afraid of on Friday:", 940, 100)
    cap(f, T, o, w, "They opened the gates.", 940, 128, YELLOW)
    cap(f, T, w, 99, "Almost twice as much water", 940, 116)
    label(f, f"Real photograph: the ramp at 100,000 cubic feet (2,800 m³) a second, 15 February 2017. {DWR}", y=1022, size=27)
    return f


def held(T, a, b, i):
    ids = ("k5",)
    l, s, pw = word("k5", "eight") - 0.25, word("k5", "standing") - 0.55, word("k5", "even", 1) - 0.05
    if T < l:
        f = foot(film(photo("fork", *drift(T, a, l, (600, 440, 1200), (560, 420, 1000))), i, 0.6), 340, 0.80)
        cap(f, T, starts("k5") - 0.05, 99, "The ramp could take it.", 940, 124, GREEN)
        label(f, f"Real photograph: 20 February 2017. {DWR}", y=1022, size=27)
    elif T < pw:
        cam = drift(T, l, pw, (1050, 720, 2000), (820, 640, 1560))
        f = foot(film(photo("crews", *cam), i, 0.6), 340, 0.80)
        cap(f, T, l, s, "8 pm: the lake is below the top again.", 940, 104)
        cap(f, T, s, 99, "And the wall is still standing.", 940, 116, GREEN)
        label(f, f"Real photograph: three days later, filling the holes below the wall. {DWR}", y=1022, size=27)
    else:
        cam = drift(T, pw, b, (1960, 1060, 1200), (1990, 1050, 900))
        f = foot(film(photo("wide", *cam), i, 0.6), 340, 0.80)
        cap(f, T, pw, 99, "The power plant? Dry, behind sandbags.", 940, 104, GREEN)
        label(f, f"Real photograph: the river at the plant, 15 February 2017. {DWR}", y=1022, size=27)
    return f


def home(T, a, b, i):
    ids = ("k6",)
    f = foot(film(photo("dry", *drift(T, a, b, (640, 420, 1200), (680, 380, 1040))), i, 0.6), 340, 0.80)
    cap(f, T, starts("k6") - 0.05, 99, "2 days later, people could go home.", 940, 112)
    label(f, f"Real photograph: the wall on Monday, 13 February 2017. {DWR}", y=1022, size=27)
    return f


# ---------------------------------------------------------------- what was missing
def again(T, a, b, i):
    """The table as it was when the viewer decided."""
    ids = ("m1", "m2")
    q = word("m2", "how") - 0.05
    f = room(cam := travel(T, [(0, 1, 1440, 860, 0.80), (0, 1.6, *ALL)]))
    for n in ASKED:
        lay(f, cam, n)
    f = foot(film(f, i, 0.6), 320, 0.88)
    cap(f, T, word("m1", "look") - 0.05, q, "This is what was on the table.", 985, 104)
    cap(f, T, q, 99, "How many did I give you?", 985, 124, YELLOW)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


def four(T, a, b, i):
    """The four cards as the viewer got them, then those that were there at the vote."""
    ids = ("m3",)
    n_ = word("m3", "how") - 0.12
    cam = travel(T, [(0, 1, *ALL)])
    f = room(cam)
    for n in SLOTS if T < n_ else ASKED:
        lay(f, cam, n)
    f = foot(film(f, i, 0.6), 320, 0.88)
    if T < n_:
        for n, (x, y, _) in SLOTS.items():
            X, Y = cam.at(x, y)
            write(f, str(n), X, Y - 150, 230, YELLOW, up(T, 0.10 + 0.13 * n, 0.1))
        cap(f, T, starts("m3") - 0.05, n_, "4.", 1000, 150, YELLOW)
    else:
        cap(f, T, n_, 99, "How many when you decided?", 985, 112)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


def gone(T, a, b, i):
    ids = ("m4",)
    t, w, q, s = word("m4", "two") - 0.25, word("m4", "wall") - 0.45, word("m4", "took") - 0.25, word("m4", "say") - 0.35
    x, y, _ = SLOTS[2]
    cam = travel(T, [(0, 1, *ALL), (w - 0.5, 0.9, x, y + 40, 1.30), (q - 0.1, 1.2, *ALL)])
    f = room(cam)
    for n in ASKED:
        lay(f, cam, n)
    lay(f, cam, 2, ease(w - 0.2, w + 0.1, T))
    f = foot(film(f, i, 0.6), 320, 0.88)
    X, Y = cam.at(x, y)
    if T < w - 0.2:
        if T >= t:
            box(f, X - 200, Y - 218, X + 200, Y + 218, (0, 0, 0), 0.0, 22, RED, 10)
        write(f, "2", X, Y + 90, 260, RED, up(T, t))
    cap(f, T, starts("m4") - 0.05, t, "3.", 1000, 150, YELLOW)
    cap(f, T, t, w - 0.2, "Number 2 was gone.", 985, 124, RED)
    cap(f, T, q, s, "I took it away before you voted.", 985, 112)
    cap(f, T, s, 99, "And I didn’t say a word.", 985, 112, YELLOW)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


def absent(T, a, b, i):
    ids = ("n1",)
    t = word("n1", "werent") - 0.45
    f = dim(film(photo("after", *drift(T, a, b, (980, 560, 1900), (1050, 600, 1600))), i, 0.6), 0.62)
    write(f, "The real meeting", W / 2, 190, 104, YELLOW, up(T, word("n1", "real") - 0.15))
    k = up(T, word("n1", "people") - 0.2, 0.25)
    said(f, "silence", [(8, 4, 7), (8, 8, 11), ((8, 12, 15), (9, 0, 0))], 112, W / 2, 570, T, t - 0.5, 0.65, -1.0, k)
    label(f, "Real page: report of the Independent Forensic Team, pages L-10 and L-11", y=970, size=30)
    label(f, f"Behind it, real photograph: 27 February 2017. {DWR}", y=1022, size=25)
    return f


def silence(T, a, b, i):
    ids = ("n2",)
    s, w, q = word("n2", "silence") - 0.45, word("n2", "strange") - 0.20, word("n2", "purpose") - 0.75
    f = room(travel(T, [(0, 1, PHONE[0], PHONE[1] + 190, 1.55), (0, b + 1, PHONE[0], PHONE[1] + 170, 1.70)]))
    f = dim(film(f, i, 0.7), 0.50)
    if T < w:
        said(f, "silence", [(3, 10, 12), (3, 13, 15), (8, 0, 2)], 108, W / 2, 470, T, s, 0.6, -1.0, up(T, word("n2", "investigators") - 0.1, 0.25))
        cap(f, T, s, 99, "Not a yes. Silence.", 890, 112, YELLOW)
        label(f, "Real page: report of the Independent Forensic Team, pages L-10 and L-11", y=984, size=28)
    else:
        said(f, "silence", [(2, 12, 12), ((2, 13, 14), (3, 0, 4)), (3, 5, 9)], 100, W / 2, 520, T, q - 0.2, 0.7, 0.8, 1.0, marks=(2,))
        label(f, "Real page: report of the Independent Forensic Team, page L-10", y=984, size=28)
    tag(f, "Behind it: reconstruction", y=1044)
    return f


def river(T, a, b, i):
    """The report's own chart of the river at the power plant, in a window of its own, so that its words and ours don't mix."""
    ids = ("n3",)
    d, fl, s = word("n3", "decided") - 0.20, word("n3", "falling") - 0.45, word("n3", "some") - 0.05
    x0, y0, w, h = 250, 40, 1420, 800
    k = ease(0.7, 2.0, T)
    wide, cx, cy = 940 - 330 * k, 470 + 35 * k, 285 - 78 * k  # at the end the peak, the decision and its name are in the window
    z = w / wide
    f = film(dark(), i, 0.4)
    im = photo_in("river", cx, cy, z, w, h)
    f[y0 : y0 + h, x0 : x0 + w] = im
    number(f, 3, "", 1.0)
    at = lambda u, v: (x0 + w / 2 + (u - cx) * z, y0 + h / 2 + (v - cy) * z)
    red = (0.10, 0.12, 0.80)
    if T >= d:
        X, Y = at(499, 186)
        ring(f, X, Y, 46, red, 10, ease(d, d + 0.35, T))
        write(f, "you decide", X + 62, Y + 6, 84, red, up(T, d), "l", shadow=0)
    if T >= fl:
        arrow(f, at(452, 128), at(493, 154), red, 13, 1.0, 0.0, 44, ease(fl, fl + 0.5, T))
    cap(f, T, starts("n3") - 0.05, fl, "And number 3 was old news.", 960, 108)
    cap(f, T, fl, s, "The river had been falling for 11 hours.", 960, 104, YELLOW)
    cap(f, T, s, 99, "Some only heard it from the investigators.", 960, 100)
    label(f, "Real chart: the river at the power plant. Report of the Independent Forensic Team, page 58", y=1030, size=27)
    return f


def instead(T, a, b, i):
    ids = ("p1",)
    t = word("p1", "probably") - 0.35
    f = dim(film(photo("dry", *drift(T, a, b, (640, 420, 1200), (560, 460, 1040))), i, 0.6), 0.60)
    write(f, "With the geologists’ advice", W / 2, 200, 100, YELLOW, up(T, starts("p1") + 0.1))
    said(f, "hindsight", [(6, 0, 2), (6, 3, 7), (6, 8, 13), (7, 0, 4)], 96, W / 2, 570, T, t, 0.55, -0.8, up(T, word("p1", "investigators") - 0.3, 0.25))
    label(f, "Real page: report of the Independent Forensic Team, page L-10. They add: “in hindsight”", y=984, size=28)
    label(f, f"Behind it, real photograph: 13 February 2017. {DWR}", y=1026, size=25)
    return f


def blame(T, a, b, i):
    ids = ("p2",)
    t = word("p2", "nobody") - 0.10
    f = foot(film(photo("after", *drift(T, a, b, (980, 620, 1900), (900, 640, 1640))), i, 0.6), 340, 0.80)
    cap(f, T, starts("p2") - 0.05, t, "They didn’t blame one person.", 940, 108)
    cap(f, T, t, 99, "Nobody in that room wanted this.", 940, 108)
    label(f, f"Real photograph: the ramp, 27 February 2017. {DWR}", y=1022, size=27)
    return f


# ---------------------------------------------------------------- the lesson
def quiet(T, a, b, i):
    ids = ("q1",)
    d, g_, n = word("q1", "does") - 0.10, word("q1", "goes") - 0.25, word("q1", "that") - 0.12
    cam = travel(T, [(0, 1, PHONE[0], PHONE[1] + 150, 1.9), (0, b + 1, PHONE[0], PHONE[1] + 120, 2.1)])
    f = foot(film(room(cam), i, 0.8), 460, 0.88)
    cap(f, T, d, g_, "“Does anyone disagree?”", 900, 132)
    cap(f, T, g_, n, "…", 880, 170, GREY)
    cap(f, T, n, 99, "That isn’t a yes.", 900, 140, YELLOW)
    tag(f, "Reconstruction, computer animation", y=1024)
    return f


def who(T, a, b, i):
    ids = ("q2",)
    t = word("q2", "who") - 0.10
    f = room(cam := travel(T, [(0, 1, 1440, 880, 0.74), (0, b + 1.5, 1300, 900, 0.86)]))
    for n in ASKED:
        lay(f, cam, n)
    f = dim(film(f, i, 0.8), 0.25)
    x, y, _ = SLOTS[2]
    X, Y = cam.at(x, y)
    z = cam.z / 0.70
    if T >= t:
        box(f, X - 206 * z, Y - 224 * z, X + 206 * z, Y + 224 * z, (0, 0, 0), 0.0, 22, YELLOW, 9)
    f = foot(f, 330, 0.88)
    cap(f, T, starts("q2") - 0.05, t, "Ask one more question:", 985, 104)
    cap(f, T, t, 99, "WHO ISN’T HERE?", 985, 150, YELLOW)
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


def honest(T, a, b, i):
    """The last picture leaves room for YouTube's end screen on the right."""
    ids = ("r1",)
    n, c, x = word("r1", "notice") - 0.15, word("r1", "tell") - 0.05, word("r1", "next") - 0.10
    f = room(cam := travel(T, [(0, 1, *ALL)]))
    for m in SLOTS:
        lay(f, cam, m)
    f = dim(film(f, i, 0.8), 0.25 + 0.62 * ease(x, x + 0.7, T))
    if T < x:
        f = foot(f, 330, 0.88)
        cap(f, T, starts("r1") - 0.05, n, "Be honest:", 985, 116)
        cap(f, T, n, c, "Did you notice?", 985, 132, YELLOW)
        cap(f, T, c, x, "Tell me in the comments.", 985, 112)
    else:
        left(f, "Didn’t notice?", 400, 120, WHITE, up(T, x, 0.3))
        left(f, "6 more tricks", 545, 160, YELLOW, up(T, x + 0.4))
        left(f, "in the next film.", 660, 104, WHITE, up(T, x + 0.4))
    tag(f, "Reconstruction. The cards show real photographs and numbers", y=1050)
    return f


SHOTS = [
    ("o1", 0.10, opening), ("o2", 0.20, drill), ("o3", 0.20, below), ("o4", 0.30, nobody), ("o5", 0.20, yours),
    ("a1", 0.35, place), ("a2", 0.15, way1), ("a3", 0.15, way2),
    ("b1", 0.35, bang), ("b2", 0.15, lifted), ("b3", 0.15, stopped), ("c1", 0.20, hill), ("c2", 0.15, flaw), ("c3", 0.15, kind),
    ("d1", 0.20, plant), ("e1", 0.20, forecast),
    ("f1", 0.20, evening), ("f2", 0.20, vote), ("g1", 0.15, same), ("g2", 0.15, folks),
    ("h1", 0.95, over), ("h2", 0.20, three), ("h3", 0.20, dig), ("k1", 0.30, clock), ("k2", 0.15, feared), ("k3", 0.25, start),
    ("k4", 0.35, opened), ("k5", 0.20, held), ("k6", 0.15, home),
    ("m1", 0.35, again), ("m3", 0.15, four), ("m4", 0.15, gone), ("n1", 0.35, absent), ("n2", 0.20, silence), ("n3", 0.30, river),
    ("p1", 0.35, instead), ("p2", 0.15, blame), ("q1", 0.35, quiet), ("q2", 0.20, who), ("r1", 0.40, honest),
]
