"""The balloon film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

The first half is a made-up story, and every picture of it says so. The second half shows the same things with their real names. Nothing on the
table is taken away in between: the cards are turned over, and the chart gets its own words back."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ... import kit
from ...kit import ends, starts, word
from ..tricks import panel as p
from ..tricks.panel import GREEN, GREY, HEAD, LABEL, RED, WHITE, YELLOW, box, cap, dark, dim, disc, ease, film, foot, label, line, paper, ring, stamp, tag, view, write
from . import evidence as e
from .evidence import ALL, ALONE, BAD, CHART, COLD, GOOD, HAND, INK, MARKER, PLACES, TYPED, WARM, Cam, back, board, card, chart, lay, lay_chart, on_chart, photo, scene, travel, turned, wood

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, e)
STORY = "Made-up story, computer animation"

# ---------------------------------------------------------------- the meadow
BLASTS = (("o1", -0.12, 2.5), ("a1", 0.10, 1.9), ("a2", 0.05, 2.0))  # when the burner is lit: the line, how long after it, for how long. The sound uses this, too


def field(T, i, cx=0.5, cy=0.5, zoom=1.0) -> np.ndarray:
    s = scene("field", 0.50)
    f, _ = view(s.lit(burner=e.fire(T, BLASTS)), s.w * cx, s.h * cy, zoom)
    return film(f, i, 0.45)


def two(f, T, t0, t1, first, second, y=360, size=124, x=110) -> None:
    """Two lines of words on the free side of the sky."""
    for j, (s, col, t) in enumerate(((first, WHITE, t0), (second, YELLOW, t1))):
        if s and T >= t:
            k = ease(t, t + 0.14, T) if t > 0 else 1.0
            write(f, s, x, y + j * size * 1.18, size, col, k, "l", 0.96 + 0.04 * k)


def opening(T, a, b, i):
    ids = ("o1", "o2")
    f = field(T, i, 0.462 + 0.004 * T, 0.5 - 0.002 * T, 1.0 + 0.012 * T)
    t = starts("o2") - 0.05
    if T < t:
        two(f, T, -1, word("o1", "going") - 0.05, "IN 2 MINUTES,", "YOU DECIDE.", 380, 156)
    else:
        two(f, T, t, word("o2", "but") - 0.05, "The story is made up.", "The numbers are real.", 380, 100)
    tag(f, STORY)
    return f


def jobs(T, a, b, i):
    """Six cards that nobody has turned over yet."""
    cam = travel(T, [(0, 1, 2150, 470, 1.22), (0, b + 1.5, 2020, 440, 1.36)])
    f = wood(cam)
    for j, (n, (x, y, turn)) in enumerate(PLACES.items()):
        lay(f, cam, back(), x, y, turn, ease(-0.1 + 0.10 * j, 0.25 + 0.10 * j, T))
    f = foot(film(f, i, 0.5), 380, 0.88)
    t = word("o3", "were") - 0.05
    cap(f, T, starts("o3"), t, "The people who really had to decide it", 940, 92)
    cap(f, T, t, 99, "were very good at their jobs.", 940, 104, YELLOW)
    tag(f, STORY)
    return f


def yours(T, a, b, i):
    f = field(T, i, 0.475, 0.49, 1.035 + 0.006 * T)
    t, u = word("a1", "twenty") - 0.10, word("a1", "everybody") - 0.05
    cap(f, T, starts("a1") - 0.05, t, "This is YOUR balloon.", 420, 104, x=110, an="l")
    if T >= t:
        n = round(24 * ease(t, t + 0.75, T))
        write(f, str(n), 110, 470, 330, YELLOW, 1, "l")
        write(f, "flights", 118 + p.width("24", 330), 470, 118, WHITE, ease(t + 0.1, t + 0.3, T), "l")
        write(f, "Everybody came home.", 114, 610, 92, GREEN, ease(u, u + 0.2, T), "l")
    tag(f, STORY)
    return f


# ---------------------------------------------------------------- the joint
def cut(T, i, burnt: float, zoom: float) -> tuple[np.ndarray, dict]:
    """The joint in the gas line, sawn open. The gas flickers behind the seals."""
    k = 0.42 + 0.05 * math.sin(T * 13) + 0.04 * math.sin(T * 29 + 2)
    f = scene("joint", 0.65).lit(gas=k) if burnt < 1 else None
    if burnt > 0:
        g = scene("burnt", 0.65).lit(gas=k)
        f = g if f is None else cv2.addWeighted(g, burnt, f, 1 - burnt, 0)
    e.gas(f, T)
    h, w = f.shape[:2]
    f, m = view(f, w * 0.515, h * (0.5 - 0.06 * (zoom - 1)), zoom)
    return film(f, i, 0.6), {n: p.seen(m, (x * w, y * h)) for n, (x, y) in e.places().items()}


def little(T, a, b, i):
    ids = ("a2", "a3")
    t, r, q = word("a3", "joint") - 0.55, word("a3", "rubber") - 0.05, word("a3", "burnt") - 0.45
    if T < t:
        s = scene("up", 0.05)
        f, _ = view(s.lit(burner=0.20 * e.fire(T, BLASTS)), s.w / 2, s.h / 2, 1.02 + 0.02 * T, -3 + 0.8 * T)
        f = film(f, i, 0.5)
        cap(f, T, starts("a2"), starts("a3") - 0.05, "There’s just one little thing.", 930, 112)
        cap(f, T, starts("a3") - 0.05, 99, "The gas for the flame …", 930, 104)
    else:
        f, m = cut(T, i, ease(q, q + 0.7, T), 1.0 + 0.012 * (T - t))
        x, y = m["first"]
        hot = T >= q
        ring(f, x, y, 66, RED if hot else YELLOW, 10, ease(r, r + 0.35, T))
        cap(f, T, t, r, "… goes through a joint.", 950, 104)
        cap(f, T, r, word("a3", "sometimes") - 0.05, "A rubber seal keeps it in.", 950, 104)
        cap(f, T, word("a3", "sometimes") - 0.05, q + 0.2, "Sometimes, after a flight,", 950, 104)
        cap(f, T, q + 0.2, 99, "that seal is burnt.", 950, 118, RED)
    tag(f, STORY)
    return f


def seven(T, a, b, i):
    ids = ("a4",)
    f, m = cut(T + 5, i, 1.0, 1.05 + 0.012 * T)
    s, n = word("a4", "second") - 0.05, word("a4", "nothing") - 0.05
    x, y = m["first"]
    ring(f, x, y, 68, RED, 10, 1)
    x, y = m["second"]
    ring(f, x, y, 68, GREEN, 10, ease(s, s + 0.35, T))
    cap(f, T, starts("a4") - 0.05, s, "7 of 24 flights", 950, 124, YELLOW)
    cap(f, T, s, n, "But there is a 2nd seal …", 950, 104)
    cap(f, T, n, 99, "… and that one always held.", 950, 104, GREEN)
    tag(f, STORY)
    return f


# ---------------------------------------------------------------- the evidence comes to the table
def cards(T, a, b, i):
    """From the biggest flight to the technician: one card after the other, and the camera goes to each."""
    ids = ("b1", "b2", "b3", "c1")
    tv, on, off, four = word("b1", "television") - 0.45, word("b1", "school") - 0.10, starts("b2") - 0.05, word("b2", "four") - 0.45
    ice, minus, twelve, note = starts("b3") + 0.15, word("b3", "minus") - 0.15, word("b3", "colder") - 0.10, word("c1", "he") - 0.25
    P = PLACES
    cam = travel(T, [(0, 1, 1790, 300, 1.55), (tv - 0.45, 0.9, P["teacher"][0] + 130, P["teacher"][1] + 60, 1.95), (off - 0.1, 0.9, P["delays"][0] - 40, P["delays"][1] + 60, 1.95),
                     (ice - 0.35, 0.9, P["cold"][0] + 20, P["cold"][1] + 60, 1.95), (note - 0.45, 0.9, P["note"][0], P["note"][1] + 60, 1.95), (b - 0.65, 1.2, *ALL)])
    f = wood(cam)
    down = {"flights": ease(0.0, 0.30, T), "seals": ease(0.22, 0.52, T), "teacher": ease(tv - 0.05, tv + 0.25, T), "delays": ease(off, off + 0.3, T), "cold": ease(ice, ice + 0.3, T), "note": ease(note, note + 0.3, T)}
    for n, (x, y, turn) in P.items():
        how = {"teacher": {"stage": 9 if T >= on else 1}, "delays": {"crosses": int(np.clip((T - four) / 0.16 + 1, 0, 4))}, "cold": {"stage": 0 if T < minus else 1 if T < twelve else 9}}.get(n, {})
        lay(f, cam, card(n, **how), x, y, turn, down[n])
    f = foot(film(f, i, 0.5), 340, 0.85)
    for t, u, s, col in ((starts("b1"), tv - 0.3, "Tomorrow: your biggest flight ever.", WHITE), (tv - 0.3, on, "It’ll be on television.", WHITE), (on, off - 0.05, "And her whole class will watch.", WHITE),
                         (off - 0.05, ice - 0.1, "You’ve put it off 4 times already.", WHITE), (ice - 0.1, minus, "And tonight, it’s freezing.", COLD), (minus, twelve, "−2 degrees by the morning.", COLD),
                         (twelve, note - 0.05, "You’ve never flown below 12.", COLD), (note - 0.05, b - 0.5, "He wants to wait.", YELLOW)):
        cap(f, T, t, u, s, 965, 96, col)
    tag(f, "Made-up story", y=1040)
    return f


def dots(f, cam, place, which, col, k, r=30, wide=9) -> None:
    for j in which:
        x, y = on_chart(cam, place, *BAD[j])
        ring(f, x, y, r, col, wide, k, seed=3 + j)


def proof(T, a, b, i):
    """The chart. It is the Commission's own figure; only its words are missing."""
    ids = ("c2", "c3", "c4", "c5")
    show, worst, one, these = word("c2", "shows") - 0.45, word("c3", "worst") - 0.05, word("c4", "this") - 0.05, word("c4", "these") - 0.10
    cold, warm, he = starts("c5") - 0.05, word("c5", "warm") - 0.70, word("c5", "he") - 0.05
    cam = travel(T, [(0, 1, *ALL), (show - 0.1, 1.1, CHART[0], CHART[1] + 34, 2.28)])
    f = wood(cam)
    if cam.z < 2.2:
        board(f, cam)
    lay_chart(f, cam, CHART, chart(), ease(show, show + 0.4, T))
    f = foot(film(f, i, 0.35), 250, 0.80)
    dots(f, cam, CHART, (0,), COLD[::1], ease(worst, worst + 0.35, T))
    dots(f, cam, CHART, (6,), WARM, ease(one, one + 0.35, T))
    dots(f, cam, CHART, (4,), WARM, ease(these, these + 0.35, T), 36)
    for t, u, s, col in ((starts("c2"), show, "“Can you prove it?”", WHITE), (starts("c3") - 0.05, worst, "Every dot: a flight with a burnt seal.", WHITE), (worst, one, "The worst one: a cold day.", COLD), (one, these, "But this one: a warm day.", WARM),
                         (these, cold, "And these two.", WARM), (cold, warm, "It happens in the cold …", COLD), (warm, he, "… and it happens in the warm.", WARM), (he, 99, "He can’t prove it.", YELLOW)):
        cap(f, T, t, u, s, 985, 88, col)
    tag(f, "Made-up story, real chart", y=1050)
    return f


# ---------------------------------------------------------------- the decision
def boxes(f, k=1.0, fly=WHITE, wait=WHITE, y=890, fill=0.90, x=W / 2) -> None:
    for s, col, q in (("FLY", fly, -205), ("WAIT", wait, 205)):
        box(f, x + q - 180, y - 78, x + q + 180, y + 78, (0.07, 0.065, 0.06), fill * k, 24, tuple(c * k for c in col), 6)
        write(f, s, x + q, y + 44, 124, col, k, shadow=0)


def vote(T, a, b, i):
    ids = ("d1", "d2")
    fly, ten = starts("d2") - 0.05, word("d2", "say") + 0.55
    cam = travel(T, [(0, 1, 2210, 560, 1.12), (0, fly + 0.6, *ALL)])
    f = wood(cam)
    board(f, cam)
    lay_chart(f, cam, CHART, chart())
    f = foot(film(f, i, 0.5), 330, 0.90)
    for t, u, n in ((word("d1", "twenty") - 0.05, word("d1", "teacher") - 0.1, "flights"), (word("d1", "teacher") - 0.1, fly, "teacher")):
        if t <= T < u:
            x, y, _ = PLACES[n]
            x, y = cam.at(x, y)
            ring(f, x, y, 215, YELLOW, 10, ease(t, t + 0.4, T))
    if T < fly:
        for t, u, s in ((word("d1", "twenty") - 0.05, word("d1", "everybody") - 0.05, "24 flights."), (word("d1", "everybody") - 0.05, word("d1", "teacher") - 0.1, "Everybody has always come home."),
                        (word("d1", "teacher") - 0.1, word("d1", "cameras") - 0.1, "The teacher has packed her bag."), (word("d1", "cameras") - 0.1, fly, "The cameras are ready.")):
            cap(f, T, t, u, s, 960, 100)
    else:
        k = ease(fly, fly + 0.2, T)
        boxes(f, k)
        end = b - 0.35
        left = np.clip((end - T) / (end - ten), 0, 1)
        box(f, W / 2 - 385, 996, W / 2 + 385, 1010, (0.30, 0.30, 0.30), 0.8 * k, 7)
        if left > 0.01:
            box(f, W / 2 - 385, 996, W / 2 - 385 + 770 * left, 1010, YELLOW, k, 7)
        if T >= ten and T < end:
            n = math.ceil(end - T)
            z = (end - T) % 1
            write(f, str(min(10, n)), W / 2 + 560, 950, 170, YELLOW, 1, "m", 1 + 0.10 * max(0.0, z - 0.8) / 0.2)
    tag(f, "Made-up story, real numbers", y=1040)
    return f


def answers(T, a, b, i):
    ids = ("e1", "e2")
    t, q, he = starts("e2") - 0.05, word("e2", "but") - 0.05, word("e2", "because") - 0.05
    cam = travel(T, [(0, 1, *ALL), (0, b + 2, 2300, 575, 1.05)])
    f = wood(cam)
    board(f, cam)
    lay_chart(f, cam, CHART, chart())
    f = foot(film(f, i, 0.5), 330, 0.90)
    boxes(f, 1.0, YELLOW if T < t else (0.45, 0.45, 0.45), YELLOW if T >= t else (0.45, 0.45, 0.45), 850)
    near = word("e1", "nearly") - 0.05
    for s, u, words, col in ((starts("e1"), near, "I get it.", WHITE), (near, t, "Nearly everything here says: it’ll be fine.", WHITE), (t, q, "Good.", WHITE), (q, he, "But could you have PROVED it?", WHITE), (he, 99, "He couldn’t.", YELLOW)):
        cap(f, T, s, u, words, 1010, 80, col)
    tag(f, "Made-up story, real numbers", y=1054)
    return f


def only(T, a, b, i):
    """The words go, and the numbers stay."""
    ids = ("e3",)
    t = word("e3", "change") + 0.1
    k = 1 - round(8 * ease(t, t + 1.3, T)) / 8
    cam = travel(T, [(0, 1, 2300, 575, 1.05), (0.1, 1.6, *ALL)])
    f = wood(cam)
    board(f, cam, words=k)
    lay_chart(f, cam, CHART, chart(0.0, k))
    f = foot(film(f, i, 0.5), 300, 0.90)
    u = word("e3", "numbers") - 0.05
    cap(f, T, starts("e3"), u, "Only the WORDS change.", 960, 112)
    cap(f, T, u, 99, "The numbers stay.", 960, 112, YELLOW)
    tag(f, "Made-up story, real numbers", y=1040)
    return f


# ---------------------------------------------------------------- what it was
def notballoon(T, a, b, i):
    ids = ("f1",)
    t = word("f1", "balloon") + 0.10
    k = ease(t, t + 0.55, T)
    x, y, turn = PLACES["flights"]
    cam = travel(T, [(0, 1, *ALL), (0.0, 0.9, x + 20, y + 30, 2.1), (t + 0.30, 1.6, x, y + 20, 2.6)])
    f = wood(cam)
    for n, (X, Y, r) in PLACES.items():
        lay(f, cam, turned(card(n, words=0.0), card(n, True), k) if n == "flights" else card(n, words=0.0), X, Y, r)
    f = foot(film(f, i, 0.5), 300, 0.90)
    cap(f, T, starts("f1") - 0.05, 99, "It wasn’t a balloon.", 960, 124)
    label(f, "Real photograph: NASA, 28 January 1986", y=1040, al=ease(t + 0.4, t + 0.6, T))
    return f


def turning(T, a, b, i):
    """The other cards, one by one."""
    ids = ("f2", "f3")
    ringt, man, she = word("f2", "rubber") - 0.15, word("f2", "engineer") - 0.40, starts("f3") + 0.10
    P = PLACES
    flips = {"flights": -9.0, "seals": ringt, "note": man, "teacher": she, "delays": b - 1.00, "cold": b - 0.75}
    cam = travel(T, [(0, 1, P["seals"][0], P["seals"][1] + 50, 2.1), (word("f2", "technician") - 0.45, 0.8, P["note"][0], P["note"][1] + 40, 2.1), (she - 0.40, 0.8, P["teacher"][0] + 40, P["teacher"][1] + 40, 2.1), (b - 1.25, 1.0, *ALL)])
    f = wood(cam)
    for n, (x, y, r) in P.items():
        lay(f, cam, turned(card(n, words=0.0), card(n, True), ease(flips[n], flips[n] + 0.5, T)), x, y, r)
    lay_chart(f, cam, CHART, chart(round(8 * ease(b - 1.0, b - 0.4, T)) / 8, 0.0))
    f = foot(film(f, i, 0.5), 320, 0.88)
    for t, u, s in ((starts("f2"), word("f2", "technician") - 0.15, "A rubber ring in a rocket."), (word("f2", "technician") - 0.15, starts("f3") - 0.05, "An engineer: Roger Boisjoly."), (starts("f3") - 0.05, 99, "And the teacher: Christa McAuliffe.")):
        cap(f, T, t, u, s, 960, 98)
    label(f, "Real photographs: NASA. Real drawing and chart: report of the Presidential Commission, 1986", y=1040, size=27)
    return f


def evening(T, a, b, i):
    ids = ("f4",)
    f = film(photo("ice", 640, 820 - 14 * T, 1260), i, 0.9)
    f = dim(f, 0.72)
    t, u, v = word("f4", "engineers") - 0.05, word("f4", "thirty") - 0.05, word("f4", "their") - 0.05
    write(f, "27 January 1986", W / 2, 250, 118, WHITE, ease(starts("f4"), starts("f4") + 0.2, T))
    write(f, "The engineers:", 760, 500, 92, GREY, ease(t, t + 0.2, T), "r")
    write(f, "WAIT", 820, 506, 160, GREEN, ease(t + 0.35, t + 0.55, T), "l")
    write(f, "30 minutes later", W / 2, 660, 62, GREY, ease(u, u + 0.2, T))
    write(f, "Their managers:", 760, 850, 92, GREY, ease(v, v + 0.2, T), "r")
    write(f, "FLY", 820, 856, 160, RED, ease(v + 0.45, v + 0.65, T), "l")
    label(f, "Behind: real photograph of the launch tower, 28 January 1986. NASA", y=1030, size=26)
    return f


def takeoff(T, a, b, i):
    ids = ("f5",)
    f = foot(film(photo("launch", 640, 520 - 26 * T, 1190 - 22 * T), i, 0.6), 300)
    cap(f, T, starts("f5") - 0.05, word("f5", "space") - 0.05, "The next morning, …", 930, 104)
    cap(f, T, word("f5", "space") - 0.05, 99, "… Challenger took off.", 930, 118)
    label(f, "Real photograph: NASA, 28 January 1986", y=1010)
    return f


CREW = ("Francis Scobee", "Michael Smith", "Judith Resnik", "Ellison Onizuka", "Ronald McNair", "Gregory Jarvis", "Christa McAuliffe")


def lost(T, a, b, i):
    """The picture stops before anything happens. Then their names, in silence."""
    ids = ("f6",)
    t = word("f6", "lost") - 0.10
    e_ = ends("f6")
    f = film(photo("frame70", 480, 470 - 10 * T, 900 - 6 * T), i, 0.8)
    f = dim(f, ease(t, t + 1.0, T))
    cap(f, T, starts("f6") - 0.05, t + 0.2, "73 seconds", 930, 124)
    if T < t + 0.4:
        label(f, "Real photograph: Challenger climbing, 28 January 1986. NASA", x=120, y=1010, an="l", size=27)
    for j, n in enumerate(CREW):
        s = e_ + 0.5 + 0.42 * j
        write(f, n, W / 2, 268 + 92 * j, 66, WHITE, ease(s, s + 0.6, T) * (1 - ease(b - 0.6, b - 0.1, T)), shadow=0)
    return f


# ---------------------------------------------------------------- what was missing
def stamped(i: str, w: str) -> str:
    """When a word is said, on the clock of the player."""
    t = word(i, w) - starts("o1") + 0.10
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def again(T, a, b, i):
    ids = ("g1", "g2", "g3", "g4", "o1", "a1", "d1")
    seven_, how, yes, right, then = word("g2", "seven") - 0.05, word("g2", "how") - 0.05, starts("g3") - 0.05, word("g3", "right") - 0.3, word("g3", "again") - 0.3
    many = starts("g4") - 0.05
    cam = travel(T, [(0, 1, *ALONE[:2], 2.15), (0, 9, ALONE[0], ALONE[1] + 26, 2.32)])
    f = wood(cam)
    lay_chart(f, cam, ALONE, chart(1.0, 0.0))
    f = foot(film(f, i, 0.35), 240, 0.82)
    for j, (x, y) in enumerate(BAD):
        t = seven_ + 0.09 * j
        if t <= T < yes + 9:
            x, y = on_chart(cam, ALONE, x, y)
            ring(f, x, y, 27, RED, 8, ease(t, t + 0.18, T), seed=j)
    if T >= yes:
        f = dim(f, 0.66 * ease(yes, yes + 0.25, T) * (1 - ease(many - 0.1, many + 0.2, T)))
    if T < many:
        cap(f, T, seven_, how, "7 flights", 988, 110, YELLOW)
        cap(f, T, how, yes, "How many did I say there were?", 988, 100)
        if T >= yes:
            write(f, "24", W / 2, 500, 420, YELLOW, ease(yes, yes + 0.15, T), scale=1.06 - 0.06 * ease(yes, yes + 0.2, T))
            write(f, "I told you", W / 2, 640, 84, WHITE, ease(right - 0.4, right - 0.2, T))
            write(f, f"at {stamped('a1', 'twenty')}", W / 2 - 230, 760, 110, WHITE, ease(right, right + 0.2, T))
            write(f, f"and at {stamped('d1', 'twenty')}", W / 2 + 230, 760, 110, WHITE, ease(then, then + 0.2, T))
    else:
        cap(f, T, many, word("g4", "nobody") - 0.05, "17 came back with nothing wrong.", 988, 96)
        cap(f, T, word("g4", "nobody") - 0.05, 99, "They are not on the chart.", 988, 104, YELLOW)
    label(f, "Real chart: figure 6 of the Commission’s report. The numbers in blue are ours", y=1055, size=27)
    return f


def fall(j: int, T: float, t0: float) -> float:
    """How high dot j still is: it drops, bounces once, and lies."""
    t = T - t0 - 0.085 * j
    if t < 0:
        return 1.0
    return max(0.0, 1 - (t / 0.30) ** 2) if t < 0.30 else 0.10 * max(0.0, 1 - ((t - 0.40) / 0.10) ** 2) if t < 0.50 else 0.0


def missing(T, a, b, i):
    ids = ("g5", "g6", "g7")
    t0, warm, below, one = word("g5", "put") - 0.05, starts("g6") - 0.05, starts("g7") - 0.05, word("g7", "not") - 0.05
    cam = travel(T, [(0, 1, ALONE[0], ALONE[1] + 26, 2.32)])
    f = wood(cam)
    lay_chart(f, cam, ALONE, chart(1.0, 0.0))
    k = ease(below, below + 0.35, T)
    if k > 0:  # everything colder than the coldest flight without damage
        x0, y0 = on_chart(cam, ALONE, e.AX, e.TOP)
        x1, y1 = on_chart(cam, ALONE, e.F(65), e.ZERO)
        o = f[int(y0) : int(y1), int(x0) : int(x1)]
        o[:] = cv2.addWeighted(o, 1 - 0.34 * k, np.full_like(o, (235, 176, 92)), 0.34 * k, 0)
    f = foot(film(f, i, 0.35), 240, 0.82)
    for j, (x, y) in enumerate(GOOD):
        h = fall(j, T, t0)
        if h < 1:
            x, y = on_chart(cam, ALONE, x, y)
            disc(f, x, y - h * (y + 40), 13.5, (0.20, 0.72, 0.28) if T < 99 else INK)
    k = ease(warm, warm + 0.4, T)
    if k > 0:
        (x0, y), (x1, _) = on_chart(cam, ALONE, GOOD[0][0] - 16, e.ZERO - 58), on_chart(cam, ALONE, GOOD[-1][0] + 16, e.ZERO - 58)
        m = (x0 + x1) / 2
        line(f, [(m - (m - x0) * k, y + 30), (m - (m - x0) * k, y), (m + (x1 - m) * k, y), (m + (x1 - m) * k, y + 30)], WARM, 9)
    if T >= below:
        for j in range(4):
            x, y = on_chart(cam, ALONE, *BAD[j])
            ring(f, x, y, 30, RED, 9, ease(below + 0.5 + 0.12 * j, below + 0.75 + 0.12 * j, T), seed=j)
    cap(f, T, t0 - 0.2, warm, "The 17 that were missing", 988, 104, GREEN)
    cap(f, T, warm, below, "Every one of them was warm.", 988, 104, WARM)
    cap(f, T, below, one, "Below 18 °C: never a flight without damage.", 988, 88)
    cap(f, T, one, 99, "Not one.", 988, 124, RED)
    label(f, "Real chart. The green dots are figure 7 of the same report", y=1055, size=27, al=ease(t0, t0 + 0.4, T))
    return f


def tomorrow(T, a, b, i):
    """The camera has to leave the paper to get there."""
    ids = ("g8", "g9")
    here, that = word("g8", "over") - 0.55, starts("g9") - 0.05
    X = e.C(-2.2)
    k = e.CHART_W / 1421
    x = ALONE[0] + (X - 710.5) * k
    cam = travel(T, [(0, 1, ALONE[0], ALONE[1] + 26, 2.32), (starts("g8") - 0.1, 1.5, x + 150, ALONE[1] + 60, 2.32), (that - 0.1, 1.5, (x + ALONE[0] + 360) / 2 - 10, ALONE[1] + 60, 1.52)])
    f = wood(cam)
    lay_chart(f, cam, ALONE, chart(1.0, 0.0))
    for q, (gx, gy) in enumerate(GOOD):
        gx, gy = on_chart(cam, ALONE, gx, gy)
        disc(f, gx, gy, 13.5 * cam.z / 2.32, (0.20, 0.72, 0.28))
    f = foot(film(f, i, 0.45), 250, 0.82)
    (x0, y0), (x1, _) = on_chart(cam, ALONE, X, e.ZERO), on_chart(cam, ALONE, e.AX, e.ZERO)
    n = 15
    for q in range(n):  # the line of the chart goes on over the wood
        if ease(starts("g8") + 0.2, here + 0.6, T) > q / n:
            s0, s1 = x1 + (x0 - x1) * q / n, x1 + (x0 - x1) * (q + 0.55) / n
            line(f, [(s0, y0), (s1, y0)], WHITE, 6)
    q = ease(here + 0.25, here + 0.55, T)
    z = cam.z / 2.32
    if q > 0:
        for sg in (-1, 1):
            line(f, [(x0 - 34 * z * q, y0 - sg * 34 * z * q), (x0 + 34 * z * q, y0 + sg * 34 * z * q)], RED, 15 * z)
        write(f, "−2°", x0, y0 - 84 * z, 150 * z, RED, q)
        write(f, "that morning", x0, y0 + 124 * z, 70 * z, WHITE, q)
    cap(f, T, starts("g8") - 0.05, that, "And tomorrow is over here.", 988, 104)
    cap(f, T, that, word("g9", "it") - 0.05, "That was the proof.", 988, 112, YELLOW)
    cap(f, T, word("g9", "it") - 0.05, 99, "It was hiding in the flights that went well.", 988, 90, YELLOW)
    label(f, "Real chart. The line beyond the paper is ours; −2 °C is the Commission’s estimate for the ring", y=1055, size=27)
    return f


@lru_cache(1)
def _page() -> np.ndarray:
    """Page 146: the two figures under each other, as they are printed."""
    a, c = e._picture("fig6"), e._picture("fig7")
    c = cv2.resize(c, (a.shape[1], round(c.shape[0] * a.shape[1] / c.shape[1])), interpolation=cv2.INTER_CUBIC)
    m = np.full((26, a.shape[1], 3), 252, np.uint8)
    im = cv2.copyMakeBorder(np.vstack([m, a, m, c, m]), 0, 0, 60, 60, cv2.BORDER_CONSTANT, value=(252, 252, 252)).astype(np.float32) / 255
    return (1 - (1 - im) * 0.95) * np.float32([0.85, 0.93, 0.955])


def page(T, a, b, i):
    ids = ("h1",)
    t, only_ = word("h1", "that") - 0.05, word("h1", "only") - 0.10
    im = _page()
    h, w = im.shape[:2]
    cam = travel(T, [(0, 1, w / 2, h / 2 + 40, 0.54), (t - 0.5, 1.4, w / 2, 560, 0.93)])
    f = wood(Cam(700, 560, 1.0), 0.8)
    x, y = cam.at(w / 2, h / 2)
    paper(f, im, x, y, marks=((84, 26 + 772, 84 + 580 * 1.0, 26 + 806, ease(only_, only_ + 0.5, T)), (84, 26 + 806, 84 + 450, 26 + 840, ease(only_ + 0.4, only_ + 0.8, T))), turn=-0.5, scale=cam.z)
    f = foot(film(f, i, 0.35), 270, 0.92)
    for u, v, s, col in ((starts("h1"), t, "The Commission drew the same 2 charts.", WHITE), (t, only_, "That night, they wrote, the managers …", WHITE), (only_, 99, "… had only compared the flights with damage.", YELLOW)):
        cap(f, T, u, v, s, 985, 90, col)
    label(f, "Real page: report of the Presidential Commission, 1986, volume 1, page 146. The yellow marks are ours", y=1050, size=27)
    return f


def easy(T, a, b, i):
    ids = ("h2",)
    f = dim(film(photo("ice", 700, 760 + 16 * T, 1200 - 12 * T), i, 0.8), 0.45)
    t = word("h2", "it", 1) - 0.05
    cap(f, T, starts("h2") - 0.05, t, "It’s easy to see now.", 560, 118)
    cap(f, T, t, 99, "It wasn’t easy that evening.", 560, 118)
    label(f, "Real photograph: ice on the launch tower, 28 January 1986. NASA", y=1010)
    return f


# ---------------------------------------------------------------- where you will see it again
GOLD, SHADE = (0.18, 0.70, 0.96), (0.27, 0.27, 0.28)


def person(f, x, y, s, col, al=1.0) -> None:
    """Nobody in particular."""
    disc(f, x, y - 0.30 * s, 0.19 * s, col, al)
    q = np.linspace(math.pi, 2 * math.pi, 18)
    pts = np.stack([x + 0.36 * s * np.cos(q), y + 0.36 * s + 0.40 * s * np.sin(q)], 1)
    o = f.copy() if al < 0.99 else f
    cv2.fillPoly(o, [np.round(pts * 16).astype(np.int32)], tuple(255 * c for c in col), cv2.LINE_AA, 4)
    if al < 0.99:
        cv2.addWeighted(o, al, f, 1 - al, 0, f)


@lru_cache(1)
def _crowd() -> np.ndarray:
    f = dark()
    for r in range(14):
        for c in range(26):
            person(f, 60 + c * 72, 66 + r * 80, 58, SHADE)
    return f


SPOTS = [(8 + 2 * (k % 5), 5 + 3 * (k // 5)) for k in range(10)]  # the ten who are on the poster: column and row in the crowd


@lru_cache(1)
def _poster() -> np.ndarray:
    f = np.full((900, 1180, 3), np.uint8((236, 242, 244)), np.uint8)
    box(f, 0, 0, 1180, 190, (0.45, 0.16, 0.10), 1, 2)
    write(f, "OUR TOPPERS", 590, 142, 150, WHITE, shadow=0)
    for k in range(10):
        x, y = 134 + 228 * (k % 5), 360 + 300 * (k // 5)
        box(f, x - 92, y - 118, x + 92, y + 98, (0.86, 0.80, 0.72), 1, 12, GOLD, 6)
        person(f, x, y - 10, 150, (0.42, 0.30, 0.22))
        write(f, f"{k + 1}", x, y + 156, 54, (0.45, 0.16, 0.10), shadow=0)
    return f.astype(np.float32) / 255 * np.float32([0.92, 0.95, 0.96])


def poster(T, a, b, i):
    ids = ("i1", "i2")
    t, u = starts("i2") - 0.10, word("i2", "how") - 0.10
    if T < u:
        cam = Cam(700, 594, 1.0)
        f = wood(cam, 0.9)
        k = ease(t, t + 0.35, T)
        paper(f, _poster(), W / 2, 470 + 40 * (1 - k), turn=-1.5 + 4 * (1 - k), al=k, scale=0.82 + 0.015 * (T - t))
        f = foot(film(f, i, 0.5), 300, 0.88)
        cap(f, T, starts("i1") - 0.05, t, "Once you know this trick, …", 560, 112)
        cap(f, T, t, u, "10 toppers on the poster.", 980, 100)
    else:
        k = ease(u, u + 0.9, T)
        f = cv2.addWeighted(_crowd(), k, dark(), 1 - k, 0)
        for j, (c, r) in enumerate(SPOTS):
            x0, y0 = W / 2 + (134 + 228 * (j % 5) - 590) * 0.84, 470 + (360 + 300 * (j // 5) - 460) * 0.84
            x1, y1 = 60 + c * 72, 66 + r * 80
            person(f, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, 126 + (62 - 126) * k, GOLD)
        f = foot(film(f, i, 0.4), 330, 0.94)
        cap(f, T, u, 99, "How many students did it have?", 980, 108, YELLOW)
    tag(f, "Drawing", y=1040)
    return f


def dropout(T, a, b, i):
    ids = ("i3",)
    t = word("i3", "how") - 0.10
    k = ease(t, t + 0.9, T)
    f = cv2.addWeighted(_crowd(), k, dark(), 1 - k, 0)
    x1, y1 = 60 + 12 * 72, 66 + 5 * 80
    x, y, s = W / 2 + (x1 - W / 2) * k, 430 + (y1 - 430) * k, 330 + (62 - 330) * k
    person(f, x, y, s, GOLD)
    f = foot(film(f, i, 0.4), 330, 0.94)
    v = word("i3", "became") - 0.05
    cap(f, T, starts("i3") - 0.05, v, "He dropped out of college …", 980, 104)
    cap(f, T, v, t, "… and became a billionaire.", 980, 104)
    cap(f, T, t, 99, "How many dropped out, and didn’t?", 980, 104, YELLOW)
    tag(f, "Drawing", y=1040)
    return f


def ask(T, a, b, i):
    ids = ("i4",)
    t, u = word("i4", "dont") - 0.05, word("i4", "ask") - 0.10
    k = ease(u, u + 0.6, T)
    cam = Cam(ALONE[0], ALONE[1] + 26, 2.10 + 0.012 * T)
    f = wood(cam, 0.85)
    lay_chart(f, cam, ALONE, chart(1.0, 0.0))
    f = dim(foot(film(f, i, 0.35), 260, 0.86), 0.30 * k)
    for j, (x, y) in enumerate(GOOD):
        if k > 0:
            x, y = on_chart(cam, ALONE, x, y)
            ring(f, x, y, 17, YELLOW, 6, k, seed=j)
    cap(f, T, starts("i4") - 0.05, t, "When somebody shows you their evidence, …", 990, 84)
    cap(f, T, t, u, "… don’t only look at what’s there.", 990, 96)
    cap(f, T, u, 99, "Ask what’s missing.", 990, 132, YELLOW)
    label(f, "Real chart: figure 6 of the Commission’s report", y=1055, size=27)
    return f


def honest(T, a, b, i):
    """The last question. The right half stays free for YouTube's end screen."""
    ids = ("j1",)
    cam = Cam(700 + 4 * math.sin(T * 0.3), 594, 1.0)
    f = dim(film(wood(cam), i, 0.8), 0.45)
    t = word("j1", "did") - 0.05
    write(f, "Be honest.", 500, 350, 124, WHITE, ease(starts("j1") - 0.05, starts("j1") + 0.15, T))
    k = ease(t, t + 0.2, T)
    q = T - ends("j1")
    boxes(f, k, YELLOW if math.sin(T * 2.2) > 0 or q < 0 else WHITE, YELLOW if math.sin(T * 2.2) <= 0 or q < 0 else WHITE, 540, x=500)
    write(f, "Tell me in the comments.", 500, 760, 74, GREY, ease(word("j1", "tell") - 0.05, word("j1", "tell") + 0.2, T))
    return f


SHOTS = [
    ("o1", 0.10, opening), ("o3", 0.30, jobs), ("a1", 0.25, yours), ("a2", 0.20, little), ("a4", 0.15, seven),
    ("b1", 0.45, cards), ("c2", 0.20, proof), ("d1", 0.30, vote), ("e1", 0.15, answers), ("e3", 0.20, only),
    ("f1", 0.40, notballoon), ("f2", 0.25, turning), ("f4", 0.30, evening), ("f5", 0.25, takeoff), ("f6", 0.25, lost),
    ("g1", 0.30, again), ("g5", 0.20, missing), ("g8", 0.15, tomorrow), ("h1", 0.25, page), ("h2", 0.25, easy),
    ("i1", 0.25, poster), ("i3", 0.25, dropout), ("i4", 0.25, ask), ("j1", 0.30, honest),
]
