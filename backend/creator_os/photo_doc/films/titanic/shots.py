"""The Titanic film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

The telegram without a price stands on the screen as long as the others, just as large, and its words are the real ones. Later the six warnings
lie on the desk with their positions until the question is answered. The label under the desk says from the first picture on which telegrams are ours."""
from __future__ import annotations

import math

import cv2
import numpy as np

from ... import album, kit
from ...kit import ends, starts, word
from ..balloon import evidence as e
from ..tricks import panel as p
from ..tricks.panel import GREY, RED, WHITE, YELLOW, arrow, box, cap, dark, dim, ease, film, foot, label, ring, tag, write
from . import board as g
from . import script
from .board import ALL, HERE_, INK, JOB, OCEAN, ORDER, SIX, SLOTS, Cam, chart, cross, dive, drift, lay, mark, on, photo, pile, place, room, travel, watch, way

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, e, g, album)
SLIP = script.SLIP
JOB_ = "Reconstruction, computer animation. The telegrams with a price are examples, written by us"
OURS = "Reconstruction. Telegrams written out by us; words and positions from the British report of 1912"
DRAWN = "Drawn by us from the positions in the British report of 1912"


def up(T, t, long=0.16) -> float:
    return ease(t, t + long, T)


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.96 + 0.04 * min(1.0, k))


def head(f: np.ndarray, high: int = 330, k: float = 0.72) -> np.ndarray:
    """The upper edge of a bright photograph, darkened so that words can be read on it."""
    v = 1 - k * np.linspace(1, 0, high, dtype=np.float32)[:, None, None] ** 1.2
    f[:high] = (f[:high] * v).astype(np.uint8)
    return f


def desk(T, i, cam: Cam, have=(), minutes: float = 0.0, bright: float = 1.0, k: float = 0.55) -> np.ndarray:
    f = room(cam)
    watch(f, cam, minutes)
    for n in have:
        lay(f, cam, n, SLOTS[n])
    f = film(f, i, k)
    return f if bright >= 1 else dim(f, 1 - bright)


def named(f, n: int, k: float = 1.0) -> None:
    """Which warning this is, from whom, and when it came: the same corner every time."""
    who, when = g.ICE[n][:2]
    if k > 0:
        g.number(f, 128, 128, n, k, 62)
        write(f, who, 222, 164, 104, WHITE, k, "l")
        write(f, when, 222 + p.width(who + "   ", 104), 164, 84, YELLOW, k, "l")


def said_where(f, T, lines, t, x=104, y=(872, 1000), size=150) -> None:
    """The place, large, one line after the other as he says it."""
    for s, at, row in zip(lines, t, y):
        write(f, s, x, row, size, YELLOW, up(T, at), "l", 0.95 + 0.05 * up(T, at))


def vessel(T, a, b, i, n, one, two, shows, t, lines=None, size=150) -> np.ndarray:
    """A real photograph of the ship that sent the warning, and where it said the ice was."""
    name = {1: "caronia", 2: "baltic", 3: "amerika", 4: "californian", 5: "mesaba", 6: "californian"}[n]
    f = head(foot(film(photo(name, *drift(T, a, b, one, two)), i, 0.5), 470, 0.86))
    named(f, n)
    said_where(f, T, lines or g.ICE[n][3:5], t, size=size)
    label(f, f"Real photograph: {shows}", x=W - 100, an="r", y=1040, size=27)
    return f


def lands(T, i, n, t, cam, note, minutes=0.0, words=OURS) -> np.ndarray:
    """The warning comes to its place on the desk, and somebody writes on it what became of it."""
    f = room(cam)
    watch(f, cam, minutes)
    for m in range(1, n):
        lay(f, cam, m, SLOTS[m])
    lay(f, cam, n, SLOTS[n], ease(t, t + 0.34, T), note=ease(note, note + 0.95, T))
    f = foot(film(f, i, 0.6), 120, 0.75)
    tag(f, words, y=1052)
    return f


# ---------------------------------------------------------------- the job
MESS = [("a", 330, 560, -9), ("e", 1180, 620, 6), ("c", 2130, 560, -4), ("f", 2660, 700, 9), ("b", 640, 900, 4), ("e", 1650, 860, -7), ("a", 2360, 1010, 5), ("f", 220, 1230, 7), ("c", 980, 1240, -5),
        ("b", 1880, 1220, 3), ("a", 1420, 1420, 8), ("e", 2640, 1360, -8), ("f", 620, 1510, -3), ("b", 1440, 1010, -2)]


def mess(f, cam, T, t, each=0.10, al=1.0) -> None:
    for j, (key, x, y, turn) in enumerate(MESS):
        lay(f, cam, key, (x, y, turn), ease(t + each * j, t + each * j + 0.26, T), al)


def first(T, a, b, i):
    ids = ("o1",)
    t = word("o1", "its") - 0.12
    if T < t:
        f = foot(film(photo("ship", *drift(T, a, t, (1560, 860, 2560), (1500, 800, 2240))), i, 0.5), 470, 0.86)
        left(f, "You’re the radio man", 852, 132, WHITE)
        left(f, "on the TITANIC.", 984, 152, YELLOW)
        label(f, "Real photograph: Southampton, 10 April 1912", x=W - 100, an="r", y=1040, size=27)
        return f
    d = word("o1", "and") - 0.12
    cam = travel(T, [(0, 1, 1440, 700, 0.80), (t, b - t + 0.6, 1440, 812, 0.69)])
    f = room(cam)
    watch(f, cam, 20 * 60 + 12)
    mess(f, cam, T, t + 0.25, 0.15)
    f = foot(film(f, i, 0.6), 330, 0.86)
    cap(f, T, t, d, "It’s Sunday evening.", 985, 116)
    cap(f, T, d, 99, "Your desk is full of telegrams.", 985, 116)
    tag(f, JOB_, y=1052)
    return f


def task(T, a, b, i):
    ids = ("o2",)
    s, u = word("o2", "so") - 0.12, word("o2", "add") - 0.10
    cam = travel(T, [(0, 1, 1440, 812, 0.69), (0.1, s + 0.2, 1500, 960, 0.98), (s, b - s, *JOB)])
    f = room(cam)
    watch(f, cam, 20 * 60 + 12)
    mess(f, cam, 99, 0, al=1 - ease(b - 0.45, b - 0.10, T))
    f = foot(dim(film(f, i, 0.6), 0.30 * up(T, s, 0.3)), 330, 0.86)
    for key, x, y, turn in MESS[4:6] + MESS[-1:]:  # the prices on three of them
        q = math.radians(turn)
        dx, dy = 284, 124
        X, Y = cam.at(x + dx * math.cos(q) - dy * math.sin(q), y + dx * math.sin(q) + dy * math.cos(q))
        ring(f, X, Y, 150 * cam.z, YELLOW, 9, ease(word("o2", "pay"), word("o2", "pay") + 0.45, T) * (T < s))
    cap(f, T, starts("o2") - 0.05, s, "The passengers pay for every one of them.", 985, 104)
    cap(f, T, s, u, "So here’s your job:", 985, 116)
    if T >= u:
        write(f, "ADD UP THE PRICES", W / 2, 640, 230, YELLOW, up(T, u), scale=0.94 + 0.06 * up(T, u))
    tag(f, JOB_, y=1052)
    return f


def when_lands() -> dict[str, float]:
    """When each telegram of the job comes to rest."""
    one, two = word("o3", "twelve") - 0.30, word("o3", "plus") - 0.10
    three = ends("o3") + 0.05
    return {"a": one, "b": two, "c": three, "mesaba": three + SLIP, "e": three + 2 * SLIP, "f": three + 3 * SLIP}


def adding(T, a, b, i):
    """Nobody helps here after the second one. Each telegram has the same time."""
    ids = ("o3",)
    t = when_lands()
    cam = travel(T, [(0, 1, *JOB)])
    f = room(cam)
    watch(f, cam, 20 * 60 + 12)
    pile(f, cam, ORDER, {k: ease(v, v + 0.26, T) for k, v in t.items()})
    f = film(f, i, 0.6)
    n = sum(T >= v for v in t.values())
    f = foot(head(f, 190, 0.62), 130, 0.80)
    write(f, "Add up the prices", W / 2, 106, 92, WHITE)
    for j in range(6):  # how many there still are
        p.disc(f, W / 2 + (j - 2.5) * 44, 146, 9, YELLOW if j < n else (0.45, 0.45, 0.45))
    if T < t["c"]:
        write(f, "12" if T < t["b"] else "12 + 14", 210, 985, 112, YELLOW, shadow=1.0)
    tag(f, JOB_, y=1052, x=104 if T >= t["c"] else 640)
    return f


PRICES = (12, 14, 9, 16, 15)


def total(T, a, b, i):
    ids = ("o4", "o5")
    s = starts("o5") - 0.05
    cam = travel(T, [(0, 1, *JOB)])
    f = room(cam)
    pile(f, cam, ORDER)
    f = dim(film(f, i, 0.6), 0.30 + 0.45 * up(T, word("o4", "what") - 0.2, 0.35))
    cap(f, T, word("o4", "what") - 0.10, s, "What did you get?", 600, 190)
    if T >= s:
        k = up(T, s)
        write(f, " + ".join(str(x) for x in PRICES), W / 2, 400, 150, GREY, k)
        write(f, "= 66 shillings", W / 2, 620, 230, YELLOW, up(T, word("o5", "sixty") - 0.02), scale=0.94 + 0.06 * up(T, word("o5", "sixty")))
        write(f, "Then you’re good at this job.", W / 2, 800, 104, WHITE, up(T, word("o5", "good") - 0.35))
    tag(f, JOB_, y=1052)
    return f


def other(T, a, b, i):
    """The five with a price lie open, the sixth on its face."""
    ids = ("o6",)
    five, w = word("o6", "only") - 0.10, word("o6", "what") - 0.10
    cam = travel(T, [(0, 1, *SIX)])
    f = room(cam)
    watch(f, cam, 20 * 60 + 13)
    for j, key in enumerate(ORDER):
        x, y, turn = SLOTS[j + 1]
        if key == "mesaba":
            g.back(f, cam, (x, y, turn), up(T, 0.05 * j, 0.3))
        else:
            lay(f, cam, key, (x, y, turn), up(T, 0.05 * j, 0.3))
    f = film(f, i, 0.6)
    f = dim(f, 0.34 * up(T, w, 0.3))
    if T >= five and T < w:
        for j, key in enumerate(ORDER):
            if key != "mesaba":
                x, y = cam.at(SLOTS[j + 1][0] + 284, SLOTS[j + 1][1] + 140)
                ring(f, x, y, 106, YELLOW, 8, ease(five + 0.07 * j, five + 0.07 * j + 0.3, T))
    f = head(f, 330, 0.80)
    cap(f, T, starts("o6") - 0.05, five, "6 telegrams.", 196, 130)
    cap(f, T, five, w, "Only 5 of them had a price.", 196, 130)
    cap(f, T, w, 99, "What did the other one say?", 196, 150, YELLOW)
    x, y = cam.at(*SLOTS[4][:2])
    write(f, "?", x, y + 92, 260, YELLOW, up(T, w), shadow=1.0)
    tag(f, JOB_, y=1052)
    return f


def ice(T, a, b, i):
    ids = ("o7",)
    n, u = word("o7", "ice") - 0.35, word("o7", "if") - 0.10
    v = word("o7", "but") - 0.10
    cam = travel(T, [(0, 1, 1440, 985, 1.42), (0, b - a + 1, 1440, 990, 1.52)])
    f = room(cam)
    lay(f, cam, "mesaba", (1440, 960, 0.6), ease(-0.1, 0.25, T))
    f = film(f, i, 0.6)
    z = cam.z
    x0, y0 = cam.at(1440 - 430 + 34, 960 - 235)
    g.stroke(f, x0 - 6, y0 + 212 * z, 700 * z, 54 * z, ease(n, n + 0.45, T))
    g.stroke(f, x0 - 6, y0 + 269 * z, 512 * z, 54 * z, ease(n + 0.40, n + 0.8, T))
    f = foot(f, 300, 0.88)
    cap(f, T, starts("o7") - 0.05, u, "A warning about ICE.", 985, 140, YELLOW)
    cap(f, T, u, v, "You saw it? Well done.", 985, 120)
    cap(f, T, v, 99, "But you knew which ship this is.", 985, 120)
    tag(f, "Reconstruction. The words are real: British report, 1912", y=1052)
    return f


def real(T, a, b, i):
    ids = ("o8",)
    s, t, n = word("o8", "it") - 0.10, word("o8", "two") - 0.12, word("o8", "never") - 0.45
    cam = travel(T, [(0, 1, 1440, 602, 0.97), (0, b - a + 1, 1440, 606, 1.02)])
    f = room(cam)
    k = ease(t - 0.1, word("o8", "iceberg") + 0.3, T)
    watch(f, cam, 21 * 60 + 40 + 120 * k)
    lay(f, cam, "mesaba", (1440, 722, -0.8))
    f = foot(film(f, i, 0.6), 330, 0.90)
    cap(f, T, starts("o8") - 0.05, s, "This message is REAL.", 985, 130, YELLOW)
    cap(f, T, s, t, "It reached the Titanic at 9:40 PM.", 985, 116)
    cap(f, T, t, n, "2 hours before the iceberg.", 985, 124)
    cap(f, T, n, 99, "It never left the radio room.", 985, 130, YELLOW)
    tag(f, "Reconstruction. Words and time: British report, 1912", y=1052)
    return f


# ---------------------------------------------------------------- six warnings
def six(T, a, b, i):
    ids = ("a1",)
    s, n = word("a1", "that") - 0.12, word("a1", "at") - 0.10
    f = head(foot(film(photo("cobh", *drift(T, a, b, (700, 380, 1290), (880, 350, 1080))), i, 0.5), 480, 0.86), 200, 0.3)
    cap(f, T, starts("a1") - 0.05, s, "It wasn’t the only one.", 930, 130)
    if T >= s:
        left(f, "One Sunday.", 860, 116, WHITE, up(T, s))
        left(f, "At least 6 messages about ice.", 985, 132, YELLOW, up(T, n))
    label(f, "Real photograph: the Titanic at Queenstown, Ireland, 11 April 1912", x=W - 100, an="r", y=1040, size=27)
    return f


def coming(T, a, b, i):
    """Six telegrams on their faces, waiting."""
    ids = ("a2", "a3")
    y, w, r, q = word("a2", "but") - 0.10, starts("a3") - 0.08, word("a3", "remember") - 0.10, word("a3", "ill") - 0.15
    cam = travel(T, [(0, 1, 1440, 830, 0.74), (0, 3.0, *SIX)])
    f = room(cam)
    watch(f, cam, 9 * 60)
    for n in SLOTS:
        g.back(f, cam, SLOTS[n], up(T, 0.10 * n, 0.3), str(n))
    f = head(film(f, i, 0.6), 340, 0.84)
    cap(f, T, starts("a2") - 0.05, y, "Nobody on the bridge saw all of them.", 200, 118)
    cap(f, T, y, w, "You will.", 200, 160, YELLOW)
    cap(f, T, w, r, "Each one says WHERE the ice is.", 200, 128)
    cap(f, T, r, q, "Remember that.", 200, 140)
    cap(f, T, q, 99, "At the end: 1 question.", 200, 140, YELLOW)
    tag(f, OURS, y=1052)
    return f


def one(T, a, b, i):
    ids = ("b1",)
    c = word("b1", "captain") - 0.30
    if T < c:
        return vessel(T, a, c, i, 1, (700, 420, 1440), (640, 400, 1290), "the Caronia, 1906", (word("b1", "forty") - 0.1, word("b1", "forty", 1) - 0.1))
    return lands(T, i, 1, c + 0.05, travel(T, [(0, 1, 800, 575, 1.12), (c, 3, 780, 590, 1.18)]), word("b1", "answers") - 0.05, 9 * 60)


def two(T, a, b, i):
    ids = ("c1",)
    return vessel(T, a, b, i, 2, (780, 430, 1370), (700, 400, 1230), "the Baltic, 1904", (word("c1", "forty") - 0.1, word("c1", "forty", 1) - 0.1))


def lent(T, a, b, i):
    ids = ("c2",)
    t = word("c2", "he") - 0.1
    k = ease(t, word("c2", "seven") + 0.1, T)
    return lands(T, i, 2, 0.0, travel(T, [(0, 1, 1440, 560, 1.12), (0, b, 1440, 570, 1.18)]), t + 0.2, 13 * 60 + 42 + k * (5 * 60 + 33))


def three(T, a, b, i):
    ids = ("d1",)
    f = vessel(T, a, b, i, 3, (760, 470, 1440), (900, 520, 1230), "the Amerika, before 1918. Library of Congress", (word("d1", "forty") - 0.1, word("d1", "fifty") - 0.1))
    t = word("d1", "but") - 0.1
    if T >= t:
        k = up(T, t)
        box(f, 1000, 700, 1836, 1000, (0.05, 0.05, 0.05), 0.72 * k, 16)
        write(f, "To: an office in", 1040, 800, 84, WHITE, k, "l")
        write(f, "WASHINGTON", 1040, 940, 150, WHITE, up(T, word("d1", "washington") - 0.15), "l")
    return f


def telegram(T, a, b, i):
    """The one that arrived in Washington, and on it the name of the ship that passed it on."""
    ids = ("d2",)
    n = word("d2", "no") - 0.35
    if T < n:
        t, v = word("d2", "there") - 0.2, word("d2", "via") - 0.12
        cam = drift(T, a, n, (672, 420, 1300), (640, 400, 900)) if T < t else drift(ease(t, t + 1.0, T), 0, 1, (656 - 16 * 0, 410, 1100), (560, 372, 960))
        f = film(photo("telegram", *cam), i, 0.5)
        (x0, y0), (x1, y1) = on("telegram", cam, 303, 326), on("telegram", cam, 575, 362)
        g.stroke(f, x0, y0, x1 - x0, y1 - y0, ease(v, v + 0.7, T))
        f = foot(f, 460, 0.97)
        cap(f, T, starts("d2") - 0.05, t, "This is the real telegram.", 940, 124)
        cap(f, T, t, 99, "“via S S Titanic”", 940, 150, YELLOW)
        label(f, "Real document, 14 April 1912. Hydrographic Office, US Navy", y=1030, size=28)
        return f
    return lands(T, i, 3, n + 0.05, travel(T, [(0, 1, 2030, 575, 1.12), (n, 3, 2060, 590, 1.18)]), word("d2", "officer") - 0.05, 13 * 60 + 45)


def four(T, a, b, i):
    ids = ("e1",)
    return vessel(T, a, b, i, 4, (730, 440, 1440), (690, 430, 1240), "the Californian, 15 April 1912. US National Archives", (word("e1", "forty") - 0.1, word("e1", "forty", 1) - 0.1))


def whom(T, a, b, i):
    ids = ("e2",)
    f = lands(T, i, 4, 0.0, travel(T, [(0, 1, 760, 1130, 1.18), (0, b, 730, 1140, 1.26)]), word("e2", "bridge") - 0.1)
    t = word("e2", "couldnt") - 0.1
    if T >= t:
        write(f, "?", 1590, 960, 420, YELLOW, up(T, t), shadow=1.0)
    return f


def five(T, a, b, i):
    ids = ("f1",)
    y, n, m = word("f1", "you") - 0.10, word("f1", "it") - 0.10, word("f1", "because") - 0.10
    f = head(foot(film(photo("mesaba", *drift(T, a, b, (720, 330, 1400), (660, 320, 1240))), i, 0.5), 470, 0.86))
    named(f, 5)
    cap(f, T, y, n, "You know this one.", 960, 124)
    cap(f, T, n, m, "The one without a price.", 960, 130, YELLOW)
    cap(f, T, m, 99, "Messages from ship to ship were free.", 960, 118)
    label(f, "Real photograph: the Mesaba, about 1900. Royal Museums Greenwich", y=1036, size=27)
    return f


def area(T, a, b, i):
    ids = ("f2",)
    f = head(foot(film(photo("mesaba", *drift(T, a, b, (1000, 330, 1080), (860, 330, 900))), i, 0.5), 520, 0.90))
    named(f, 5)
    t = word("f2", "from") - 0.12
    if T < t:
        write(f, "“Much heavy pack ice and", W / 2, 850, 118, WHITE, up(T, word("f2", "heavy") - 0.2))
        write(f, "great number large icebergs.”", W / 2, 980, 118, WHITE, up(T, word("f2", "great") - 0.1))
    said_where(f, T, ("42° to 41°25' N", "49° to 50°30' W"), (t, word("f2", "from", 1) - 0.12))
    label(f, "Real photograph: the Mesaba, about 1900. The words are real too: British report, 1912", x=W - 100, an="r", y=1040, size=27)
    return f


def aside(T, a, b, i):
    ids = ("f3",)
    t, n = word("f3", "and") - 0.1, word("f3", "the", 2) - 0.25
    if T < n:
        f = head(foot(film(photo("operator", *drift(T, a, n, (540, 380, 1098), (440, 420, 900))), i, 0.5), 420, 0.90), 160, 0.3)
        cap(f, T, starts("f3") - 0.05, t, "The radio had been broken the night before.", 950, 112)
        cap(f, T, t, 99, "Now there’s a huge pile to send.", 950, 124, YELLOW)
        label(f, "Real photograph: a radio man on another ship, the Deutschland. Library of Congress", y=1032, size=27)
        return f
    return lands(T, i, 5, n + 0.05, travel(T, [(0, 1, 1440, 1120, 1.18), (n, 4, 1440, 1140, 1.28)]), word("f3", "put") - 0.1)


def stopped(T, a, b, i):
    ids = ("g1",)
    f = photo("californian", *drift(T, a, b, (980, 440, 1130), (900, 430, 980)))
    f = cv2.convertScaleAbs(f, alpha=0.62)
    f = cv2.multiply(f, np.full_like(f, (255, 218, 188)), scale=1 / 255)
    f = head(foot(film(f, i, 0.7), 470, 0.86), 330, 0.5)
    named(f, 6)
    s, n = word("g1", "it") - 0.12, word("g1", "because") - 0.1
    cap(f, T, s, n, "It has stopped for the night.", 960, 124)
    cap(f, T, n, 99, "Ice as far as they can see.", 960, 130, YELLOW)
    label(f, "Real photograph, darkened by us: the Californian the next morning. US National Archives", y=1036, size=27)
    return f


def call(T, a, b, i):
    ids = ("g2",)
    s, w, n, u = word("g2", "say") - 0.12, word("g2", "we") - 0.1, word("g2", "and", 1) - 0.1, word("g2", "shut") - 0.12
    cam = travel(T, [(0, 1, 640, 320, 1.72), (0, b, 620, 312, 1.80)])
    f = dim(desk(T, i, cam, (), 23 * 60, 1.0, 0.8), 0.42 + 0.16 * up(T, s, 0.4))
    if T < u:
        left(f, "“Say, old man,", 560, 150, WHITE, up(T, s), 150)
        left(f, "we are stopped and surrounded by ice.”", 700, 116, WHITE, up(T, w), 150)
    else:
        k = up(T, u)
        write(f, "“Shut up,", W / 2, 520, 230, YELLOW, k, scale=0.95 + 0.05 * k)
        write(f, "I am busy.”", W / 2, 760, 230, YELLOW, up(T, word("g2", "i", 1) - 0.1))
    label(f, "Real words, as the Californian’s radio man told them to the United States Senate, 1912", y=1000, size=30)
    tag(f, "Reconstruction, computer animation. Not a copy of the ship’s desk", y=1052)
    return f


def bed(T, a, b, i):
    ids = ("g3",)
    h, k_, t = word("g3", "half") - 0.12, word("g3", "he", 1) - 0.12, word("g3", "bed")
    cam = travel(T, [(0, 1, 1450, 1120, 0.98), (0, h, 1800, 1130, 1.16), (h, 1.1, 524, 288, 1.90), (h + 1.1, b, 520, 286, 1.96)])
    f = room(cam)
    watch(f, cam, 23 * 60 + ease(h, k_ + 0.6, T) * 35)
    for m in range(1, 6):
        lay(f, cam, m, SLOTS[m])
    lay(f, cam, 6, SLOTS[6], ease(0.0, 0.34, T), note=ease(0.3, 1.2, T))
    f = foot(dim(film(f, i, 0.6), 0.62 * ease(t - 0.1, t + 0.5, T)), 300, 0.88)
    cap(f, T, starts("g3") + 0.9, h, "That’s how radio men talked.", 985, 116)
    cap(f, T, h, k_, "11:35 PM", 985, 150, YELLOW)
    cap(f, T, k_, 99, "Headphones off. Good night.", 985, 124)
    tag(f, OURS, y=1052)
    return f


# ---------------------------------------------------------------- the captain
def knew(T, a, b, i):
    ids = ("h1",)
    n, t = word("h1", "he") - 0.1, word("h1", "at") - 0.1
    cam = drift(T, a, b, (1540, 640, 1500), (1700, 600, 1060))
    f = head(foot(film(photo("ship", *cam), i, 0.5), 470, 0.88), 160, 0.2)
    cap(f, T, starts("h1") - 0.05, n, "And the captain?", 950, 130)
    cap(f, T, n, t, "He KNEW there was ice ahead.", 950, 136, YELLOW)
    cap(f, T, t, 99, "9 PM: they talk about it on the bridge.", 950, 120)
    label(f, "Real photograph: Southampton, 10 April 1912", y=1032, size=27)
    return f


def speed(T, a, b, i):
    ids = ("h2",)
    s, w, t = word("h2", "so") - 0.1, word("h2", "that") - 0.1, word("h2", "for") - 0.1
    f = g.in_frame(g.night(T, light=1.3), 960 + 6 * math.sin(T * 0.5), 540 + 8 * math.sin(T * 0.37), 1880 - 10 * T)
    f = foot(film(f, i, 0.4), 400, 0.80)
    cap(f, T, starts("h2") - 0.05, s, "The night was clear.", 950, 130)
    cap(f, T, s, w, "So he kept his speed: 41 km/h", 950, 130, YELLOW)
    cap(f, T, w, t, "Every big liner did.", 950, 130)
    cap(f, T, t, 99, "For 25 years.", 950, 150, YELLOW)
    label(f, "22 knots, 25 mph. British report, 1912", y=1016, size=30)
    tag(f, "Reconstruction, computer animation, simplified", y=1056)
    return f


# ---------------------------------------------------------------- the question
WHERE = "41°46' N, 50°14' W"


def now(T, a, b, i):
    ids = ("k1",)
    n, x = word("k1", "forty") - 0.12, word("k1", "fifty") - 0.12
    f = g.in_frame(g.night(T + 20, light=1.3), 960, 540, 1860 - 14 * T)
    f = foot(film(f, i, 0.4), 480, 0.80)
    if T < n:
        cap(f, T, starts("k1") - 0.05, 99, "11:40 PM", 940, 190, YELLOW)
    else:
        write(f, "THE SHIP IS HERE:", W / 2, 800, 96, WHITE)
        write(f, "41°46' N,", 900, 960, 170, YELLOW, up(T, n), "r")
        write(f, "50°14' W", 960, 960, 170, YELLOW, up(T, x), "l")
    label(f, "The position the radio men sent out that night. British report, 1912", y=1016, size=30)
    tag(f, "Reconstruction, computer animation, simplified", y=1056)
    return f


def table(T, i, shade: float = 0.0) -> tuple[np.ndarray, Cam]:
    cam = travel(T, [(0, 1, *SIX)])
    f = desk(T, i, cam, SLOTS, 23 * 60 + 40, 1.0, 0.5)
    return head(dim(f, shade), 345, 0.86), cam


def which(T, a, b, i):
    ids = ("k2",)
    f, cam = table(T, i)
    f = foot(f, 110, 0.7)
    s, q = word("k2", "one") - 0.1, word("k2", "which") - 0.1
    write(f, "THE SHIP IS HERE:", 104, 100, 76, WHITE, 1, "l")
    write(f, WHERE, 104 + p.width("THE SHIP IS HERE:  ", 76), 104, 112, YELLOW, 1, "l")
    cap(f, T, starts("k2") - 0.05, s, "You’ve had 6 messages.", 250, 116)
    cap(f, T, s, 99, "Which one was about the ice right HERE?", 250, 122)
    start, end = ends("k2") + 0.25, b - 0.30
    if T >= q:
        k = min(1.0, max(0.0, (end - T) / (end - start)))
        box(f, 104, 1034, 1700, 1048, (0.30, 0.30, 0.30), 0.8, 7)
        if k > 0.01:
            box(f, 104, 1034, 104 + 1596 * k, 1048, YELLOW, 1, 7)
        if start <= T < end:
            write(f, str(min(6, math.ceil((end - T) * 6 / (end - start)))), 1800, 1052, 120, YELLOW)
    tag(f, OURS, y=1072, size=22)
    return f


def answer(T, a, b, i):
    ids = ("l1",)
    k, t = up(T, word("l1", "number") - 0.1, 0.25), word("l1", "the") - 0.1
    f, cam = table(T, i, 0.62 * k)
    lay(f, cam, 5, SLOTS[5], lift=1 + 0.06 * k)
    x, y = cam.at(*SLOTS[5][:2])
    dx, dy = 430 * cam.z * 1.06 + 10, 235 * cam.z * 1.06 + 10
    p.box(f, x - dx, y - dy, x + dx, y + dy, (0, 0, 0), 0, 14, YELLOW, 8) if k > 0.5 else None
    cap(f, T, word("l1", "number") - 0.1, t, "NUMBER 5", 200, 180, YELLOW)
    cap(f, T, t, 99, "The one without a price.", 200, 150, YELLOW)
    tag(f, OURS, y=1052)
    return f


# ---------------------------------------------------------------- the map
def flight(f, T, t, cam_from: Cam, cam_to: Cam, long=0.9, each=0.07, end=0.05) -> None:
    """The six telegrams leave the desk and shrink to their places on the chart."""
    for n in SLOTS:
        k = ease(t + each * (n - 1), t + each * (n - 1) + long, T)
        if k >= 0.999:
            continue
        x0, y0 = cam_from.at(*SLOTS[n][:2])
        x1, y1 = cam_to.at(*place(*g.SPOT[n]))
        s = cam_from.z / g.FINE * (end / (cam_from.z / g.FINE)) ** k
        half = s < 0.42
        g.drop(f, g._ready(n, True, half), x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - 90 * math.sin(math.pi * k), SLOTS[n][2] * (1 - k), s * (2 if half else 1), 1 - ease(0.86, 1.0, k))


def onto(T, a, b, i):
    ids = ("l2",)
    m, s = word("l2", "you", 1) - 0.1, word("l2", "so") - 0.10
    cam = travel(T, [(0, 1, *SIX)])
    f = room(cam)
    watch(f, cam, 23 * 60 + 40)
    k = ease(s, s + 0.7, T)
    if k > 0:
        c = chart(OCEAN)
        way(c, OCEAN)
        f = cv2.addWeighted(c, k, f, 1 - k, 0)
    flight(f, T, s + 0.1, cam, OCEAN)
    f = film(f, i, 0.5)
    f = head(f, 345, 0.84 * (1 - k)) if k < 1 else f
    cap(f, T, starts("l2") - 0.05, m, "You can’t see that on 6 pieces of paper.", 200, 118)
    cap(f, T, m, s, "You need a MAP.", 200, 160, YELLOW)
    on_map(f, T, s + 1.25, 99, "6 warnings, 1 map", 1000, 130)
    tag(f, OURS if k < 0.5 else DRAWN + ". Coasts: Natural Earth", y=1052) if k < 0.5 else note(f, DRAWN + ". Coasts: Natural Earth")
    return f


def note(f, s: str, al: float = 1.0, y: float = 1056, x: float = 100, an: str = "l") -> None:
    """The small line under the chart, dark on light paper."""
    p.write(f, s, x, y, 26, (0.33, 0.37, 0.39), al, an, face=p.LABEL, shadow=0)


def on_map(f, T, a, b, s, y=1000, size=112, col=INK, x=None) -> None:
    if a <= T < b:
        k = ease(a, a + 0.15, T)
        p.write(f, s, W / 2 if x is None else x, y, size, col, min(1.0, 0.2 + k), scale=0.96 + 0.04 * k, shadow=0)


CLOSE = Cam(-20.0, -4.0, 1.86)
FAR = 0.50  # how far the ship has come while the warnings are being drawn


def pieces(T, a, b, i):
    ids = ("m1",)
    k = ease(0.15, word("m1", "here") - 0.05, T)
    cam = dive(k)
    f = chart(cam)
    way(f, cam, FAR)
    q = 1 - ease(0.0, 0.35, k)
    if q > 0:
        for s, lat, west, dx, dy, an in (("Southampton", 50.9, 1.4, -22, -34, "r"), ("New York", 40.5, 73.8, 20, 62, "l")):
            x, y = cam.at(*place(lat, west))
            p.disc(f, x, y, 10, g.NAVY, q)
            p.write(f, s, x + dx, y + dy, 54, INK, q, an, shadow=0)
    for n, w in ((1, "one"), (2, "two"), (3, "three"), (4, "four")):
        t = word("m1", w) - 0.12
        mark(f, cam, n, ease(t, t + 0.45, T))
    note(f, DRAWN + (". Coasts: Natural Earth" if k < 0.8 else ""))
    return film(f, i, 0.35)


def whole(f, cam, have=(5, 1, 2, 3, 4, 6), k: float = FAR) -> None:
    for n in have:
        mark(f, cam, n)
    way(f, cam, k)


def all_(T, a, b, i):
    ids = ("m2",)
    cam = HERE_
    f = chart(cam)
    s, t = word("m2", "six") - 0.35, word("m2", "all") - 0.10
    mark(f, cam, 5, ease(t, t + 1.3, T))
    for n in (1, 2, 3, 4):
        mark(f, cam, n)
    mark(f, cam, 6, ease(s, s + 0.4, T))
    way(f, cam, FAR)
    note(f, DRAWN + ". The place of number 6 is from the Californian’s log")
    return film(f, i, 0.35)


def across(T, a, b, i):
    ids = ("m3",)
    r, t, w = word("m3", "it") - 0.1, word("m3", "the", 2) - 0.1, word("m3", "thats") - 0.05
    cam = travel(T, [(0, 1, *HERE_), (r, 5.0, *CLOSE)])
    f = chart(cam)
    whole(f, cam, k=FAR + (1 - FAR) * ease(t - 0.2, word("m3", "box"), T))
    on_map(f, T, starts("m3") - 0.05, r, "Not somewhere near the route …", 1000)
    on_map(f, T, r, t, "… but RIGHT ACROSS IT.", 1000, 130, g.RUST)
    if T >= w:
        cross(f, cam, g.WRECK, up(T, w), "")
        x, y = cam.at(*place(*g.WRECK))
        p.write(f, "Here it lies.", x - 30, y + 92, 62, INK, up(T, w), "r", shadow=0)
    note(f, DRAWN + ". The wreck: US Coast Guard. It lies 13 miles from the position that was sent out")
    return film(f, i, 0.35)


def left_over(T, a, b, i):
    """Without the ones that never got to the bridge, everything on the chart is north of the ship's way."""
    ids = ("n1",)
    t, c, q = word("n1", "never") - 0.1, word("n1", "cut") - 0.1, word("n1", "nobody") - 0.05
    cam = travel(T, [(0, 1, *CLOSE), (0.2, 3.2, *HERE_)])
    f = chart(cam)
    gone, off = 1 - ease(t, t + 0.7, T), 1 - ease(c, c + 0.5, T)
    if gone > 0.01:
        mark(f, cam, 5, 1.0) if gone >= 1 else _fade(f, cam, 5, gone)
    for n in (1, 2, 4):
        mark(f, cam, n)
    for n, k in ((3, gone), (6, off)):
        if k > 0.01:
            mark(f, cam, n, 1.0) if k >= 1 else _fade(f, cam, n, k)
    way(f, cam, 1.0, on_board=False)
    cross(f, cam, g.WRECK, 1.0, "")
    on_map(f, T, t, c, "2 never reached the bridge.", 990, 104)
    on_map(f, T, c, q, "1 was cut off.", 990, 104)
    if T >= q:
        k = up(T, q)
        p.write(f, "What the bridge had: all of it NORTH of the route.", W / 2, 990, 100, g.RUST, k, shadow=0)
    note(f, DRAWN)
    return film(f, i, 0.35)


def _fade(f, cam, n, k) -> None:
    o = f.copy()
    mark(o, cam, n)
    cv2.addWeighted(o, k, f, 1 - k, 0, f)


def perhaps(T, a, b, i):
    ids = ("n2",)
    t, w = word("n2", "the") - 0.1, word("n2", "perhaps") - 0.10
    cam = travel(T, [(0, 1, 1440, 985, 1.42), (0, b, 1440, 990, 1.50)])
    f = room(cam)
    lay(f, cam, "mesaba", (1440, 960, 0.6))
    f = dim(film(f, i, 0.7), 0.55 + 0.23 * up(T, t, 0.4))
    cap(f, T, starts("n2") - 0.05, t, "Would number 5 have changed anything?", 560, 124)
    if T >= t:
        cap(f, T, t, w, "The investigators chose a careful word:", 420, 100, GREY)
        if T >= w:
            write(f, "“… PERHAPS", W / 2, 520, 240, YELLOW, up(T, w))
            write(f, "have affected the navigation of the vessel.”", W / 2, 660, 92, WHITE, up(T, w + 0.35, 0.3))
    label(f, "British report, 1912, about the Mesaba’s message", y=1000, size=30)
    tag(f, "Reconstruction. The words are real", y=1052)
    return f


# ---------------------------------------------------------------- that night
def hit(T, a, b, i):
    ids = ("p1",)
    c, r = word("p1", "it") - 0.15, word("p1", "by") - 0.1
    if T < c:
        far = 760 * (300 / 760) ** ease(-0.6, c + 0.3, T)
        f = g.in_frame(g.night(T + 40, far, 1090, 1.3), 1010, 470, 1500 - 60 * T)
        f = foot(film(dim(f, 0.9 * ease(c - 0.25, c - 0.02, T)), i, 0.4), 330, 0.7)
        cap(f, T, starts("p1") - 0.05, 99, "11:40 PM", 950, 150, WHITE)
        tag(f, "Reconstruction, computer animation, simplified", y=1052)
        return f
    f = head(foot(film(photo("iceberg", *drift(T, c, b, (740, 420, 1440), (700, 440, 1190))), i, 0.6), 420, 0.86), 120, 0.2)
    cap(f, T, c, r, "It may have been this one.", 940, 130)
    cap(f, T, r, 99, "A man on board saw red paint on it.", 940, 124)
    label(f, "Real photograph: 15 April 1912, by the chief steward of the liner Prinz Adalbert. Nobody knows for sure", y=1026, size=28)
    return f


def key(T, a, b, i):
    """The lamp over the key. When the power goes, it goes."""
    ids = ("p2",)
    n, t = word("p2", "jack") - 0.1, word("p2", "now") - 0.1
    q, o = word("p2", "power") - 0.1, word("p2", "out")
    cam = travel(T, [(0, 1, 2270, 304, 1.80), (0, b, 2320, 290, 1.92)])
    f = room(cam)
    light = 0.80
    if T >= q:
        light = 0.80 * (0.62 + 0.38 * abs(math.sin(T * 31)) if T < o else 1.0)
        light *= 1 - 0.93 * ease(o, o + 0.35, T)
    f = dim(film(f, i, 0.95), 1 - light)
    f = foot(f, 420, 0.80)
    g.morse(f, T, g.sending(t + 0.2, o), 150, 800, 27, 1 - ease(o + 0.2, o + 0.6, T))
    cap(f, T, n, t, "Jack Phillips, 25", 960, 150)
    cap(f, T, t, q, "One message left: help.", 960, 136)
    cap(f, T, q, 99, "Until the power went out.", 960, 124)
    tag(f, "Reconstruction, computer animation. Not a copy of the ship’s desk", y=1052, al=1 - 0.5 * ease(o, o + 0.4, T))
    return f


def last(T, a, b, i):
    ids = ("p3",)
    t = word("p3", "three") - 0.12
    cam = travel(T, [(0, 1, 1440, 232, 2.5), (0, b, 1440, 226, 2.66)])
    f = room(cam)
    watch(f, cam, 2 * 60 + 17 + 3 * ease(t, t + 1.6, T))
    f = foot(head(dim(film(f, i, 1.0), 0.66), 200, 0.5), 380, 0.7)
    cap(f, T, word("p3", "stopped") - 0.1, t, "2:17 AM: the last signal", 960, 136)
    cap(f, T, t, 99, "2:20 AM: the ship is gone", 960, 136)
    tag(f, "Reconstruction. The times: British report, 1912", y=1052)
    return f


def saved(T, a, b, i):
    """No drawing and no music here."""
    ids = ("p4",)
    s, n = word("p4", "seven") - 0.12, word("p4", "about") - 0.12
    f = head(foot(film(photo("lifeboat", *drift(T, a, b, (800, 400, 1440), (840, 380, 1250))), i, 0.6), 480, 0.88), 100, 0.2)
    if T >= s:
        left(f, "711 people were saved.", 870, 124, WHITE, up(T, s, 0.3))
        left(f, "About 1,500 were not.", 990, 124, WHITE, up(T, n, 0.3))
    label(f, "Real photograph: a lifeboat of the Titanic, 15 April 1912. US National Archives", x=W - 100, an="r", y=1044, size=27)
    return f


def asleep(T, a, b, i):
    ids = ("p5",)
    n = word("p5", "but") - 0.1
    cam = travel(T, [(0, 1, 540, 300, 1.84), (0, b, 528, 288, 1.94)])
    f = foot(dim(film(room(cam), i, 0.9), 0.60), 330, 0.7)
    cap(f, T, starts("p5") - 0.05, n, "The Californian was closer.", 960, 130)
    cap(f, T, n, 99, "But its radio man was asleep.", 960, 130)
    tag(f, "Reconstruction, computer animation", y=1052)
    return f


# ---------------------------------------------------------------- the same map, every day
LIMIT = [(42.60, 51.75), (41.90, 51.60), (41.42, 51.25), (41.16, 50.60), (41.10, 49.85), (41.18, 49.10), (41.44, 48.62), (41.95, 48.42), (42.60, 48.38)]
ROUND = [(41.72, 46.9), (41.36, 47.9), (41.02, 48.75), (40.94, 49.8), (40.98, 50.8), (41.12, 51.9), (41.25, 53.0)]


def curve(pts, n=120):
    """A smooth line through the places, in chart pixels."""
    q = np.float64([place(*x) for x in pts])
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    from scipy.interpolate import CubicSpline

    return CubicSpline(t, q)(np.linspace(0, t[-1], n))


def limit(f, cam, k: float, r: float = 0.0) -> None:
    if k > 0.01:
        pts = [cam.at(*q) for q in curve(LIMIT)][: max(2, round(120 * k))]
        p.line(f, pts, WHITE, 17)
        p.line(f, pts, INK, 9)
    if r > 0.01:
        pts = [cam.at(*q) for q in curve(ROUND)]
        n = max(2, round(120 * r))
        g.dashed(f, pts[:n], (0.30, 0.50, 0.08), 9, 1.0, 30)
        if n < 120:
            g.ship(f, *pts[n - 1], pts[min(119, n + 2)], 74, (0.30, 0.50, 0.08))


WIDE = Cam(0.0, 30.0, 1.22)


def drawn(T, a, b, i):
    ids = ("q1",)
    t = word("q1", "they") - 0.1
    cam = travel(T, [(0, 1, *HERE_), (0.0, 1.4, *WIDE)])
    f = chart(cam)
    for n in (5, 1, 2, 3, 4, 6):
        mark(f, cam, n, words=False)
    way(f, cam, 1.0, 1 - 0.75 * ease(t, t + 0.4, T), on_board=False)
    limit(f, cam, ease(t, t + 1.5, T))
    on_map(f, T, t, 99, "They had that map drawn.", 168, 112, x=800)
    note(f, "Drawn by us to show the idea: one line around everything that was reported")
    return film(f, i, 0.35)


def patrol(T, a, b, i):
    ids = ("q2",)
    n, s, t = word("q2", "planes") - 0.1, word("q2", "and", 1) - 0.1, word("q2", "one") - 0.15
    if T < s:
        f = head(foot(film(photo("plane", *drift(T, a, s, (700, 420, 1440), (640, 400, 1150))), i, 0.5), 430, 0.88), 100, 0.2)
        cap(f, T, word("q2", "international") - 0.15, n, "The International Ice Patrol", 950, 130, YELLOW)
        cap(f, T, n, 99, "Planes look for icebergs.", 950, 130)
        label(f, "Real photograph: US Coast Guard", y=1030, size=28)
        return f
    cam = WIDE
    f = chart(cam)
    for j, m in enumerate((5, 1, 2, 3, 4, 6)):
        mark(f, cam, m, words=False)
    limit(f, cam, 1.0, ease(word("q2", "every") - 0.2, b, T))
    on_map(f, T, s, t, "In the ice season …", 168, 110, x=800)
    on_map(f, T, t, 99, "ONE MAP. Every day.", 168, 124, g.RUST, x=800)
    note(f, "Drawn by us to show the idea. The real one is made by the US Coast Guard")
    return film(f, i, 0.35)


def wreath(T, a, b, i):
    ids = ("q3",)
    s, t = word("q3", "no") - 0.12, word("q3", "has") - 0.12
    f = head(foot(film(photo("wreath", *drift(T, a, b, (760, 430, 1420), (690, 430, 1230))), i, 0.5), 520, 0.90), 100, 0.15)
    left(f, "No ship that stayed outside its line", 860, 104, WHITE, up(T, s))
    left(f, "has ever hit an iceberg.", 975, 124, YELLOW, up(T, t))
    label(f, "Says the patrol. Real photograph: it takes wreaths to the place where the Titanic sank, April 2011. US Coast Guard", x=104, an="l", y=1036, size=27)
    return f


# ---------------------------------------------------------------- the lesson
def price(T, a, b, i):
    ids = ("r1",)
    w, n, u = word("r1", "a") - 0.1, word("r1", "it") - 0.1, word("r1", "and") - 0.1
    y = word("r1", "busy") - 0.35
    cam = travel(T, [(0, 1, 1440, 970, 1.36), (0, b, 1440, 985, 1.46)])
    f = room(cam)
    lay(f, cam, "mesaba", PILE_[0])
    for j, k_ in enumerate(("e", "a", "f")):
        lay(f, cam, k_, PILE_[j + 1], ease(y + 0.22 * j, y + 0.22 * j + 0.24, T))
    f = film(f, i, 0.6)
    x, z = cam.at(1440 + 284, 960 + 145)
    if n <= T < y:
        ring(f, x, z, 172, RED, 12, ease(n + 0.1, n + 0.5, T))
    f = foot(f, 300, 0.88)
    cap(f, T, starts("r1") - 0.05, w, "Take this with you:", 985, 124)
    cap(f, T, w, n, "A warning doesn’t look important.", 985, 124)
    cap(f, T, n, u, "It has no price on it.", 985, 130, YELLOW)
    cap(f, T, u, 99, "And it always comes when you’re busy.", 985, 118)
    tag(f, "Reconstruction. The words on the telegram without a price are real", y=1052)
    return f


PILE_ = ((1440, 960, 0.6), (1462, 972, -3.2), (1418, 950, 2.6), (1450, 966, -1.4))


def side(T, a, b, i):
    """From one pile to six places."""
    ids = ("r2",)
    t, s = word("r2", "take") - 0.12, word("r2", "and") - 0.15
    cam = travel(T, [(0, 1, *JOB), (s - 0.9, 1.3, *SIX)])
    f = room(cam)
    watch(f, cam, 23 * 60)
    for n in (6, 4, 3, 2, 1, 5):
        k = ease(s + 0.10 * (n - 1), s + 0.10 * (n - 1) + 0.55, T)
        x0, y0, q0 = 1440 + 5 * n - 16, 985 + 4 * (n % 3) - 4, (-1) ** n * (0.8 + 0.5 * n)
        x1, y1, q1 = SLOTS[n]
        lay(f, cam, n, (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, q0 + (q1 - q0) * k))
    f = film(f, i, 0.6)
    f = foot(head(f, 340, 0.80 * ease(s - 0.6, s + 0.3, T)), 300, 0.88 * (1 - ease(s - 0.2, s + 0.3, T))) if T < s + 0.3 else foot(head(f, 340, 0.80), 110, 0.6)
    cap(f, T, starts("r2") - 0.05, t, "Before you stop for the day:", 985, 124)
    cap(f, T, t, s, "take everything you put aside …", 985, 124)
    cap(f, T, s, 99, "… and lay it SIDE BY SIDE.", 200, 140, YELLOW)
    tag(f, OURS, y=1052)
    return f


def one_map(T, a, b, i):
    ids = ("r3",)
    s = word("r3", "six") - 0.35
    cam = travel(T, [(0, 1, *SIX)])
    f = room(cam)
    watch(f, cam, 23 * 60)
    k = ease(s, s + 0.7, T)
    if k > 0:
        c = chart(HERE_)
        for n in (5, 1, 2, 3, 4, 6):
            q = ease(s + 0.07 * n + 0.45, s + 0.07 * n + 1.0, T)
            mark(c, HERE_, n, q)
        way(c, HERE_, 1.0, on_board=False)
        f = cv2.addWeighted(c, k, f, 1 - k, 0)
    flight(f, T, s, cam, HERE_, 0.85, 0.06, 0.10)
    f = film(f, i, 0.45)
    if k < 1:
        f = head(f, 340, 0.80 * (1 - k))
    cap(f, T, starts("r3") - 0.05, s, "1 piece of paper is easy to put away.", 200, 120)
    on_map(f, T, word("r3", "them") - 0.1, 99, "6 of them are a MAP.", 1000, 140, g.RUST)
    tag(f, OURS, y=1052) if k < 0.5 else note(f, DRAWN)
    return f


def end(T, a, b, i):
    """The last picture leaves room for YouTube's end screen on the right."""
    ids = ("s1",)
    c, x = word("s1", "tell") - 0.1, word("s1", "and") - 0.1
    cam = travel(T, [(0, 1, *SIX)])
    f = room(cam)
    watch(f, cam, 23 * 60 + 40)
    for n in SLOTS:
        lay(f, cam, n, SLOTS[n])
    f = dim(film(f, i, 0.6), 0.30 + 0.56 * ease(x, x + 0.7, T))
    f = head(f, 340, 0.80)
    if T < x:
        cap(f, T, starts("s1") - 0.05, c, "Which number did you pick?", 200, 140, YELLOW)
        cap(f, T, c, x, "Tell me in the comments.", 200, 140)
    else:
        left(f, "Want to be", 420, 130, WHITE, up(T, x, 0.3))
        left(f, "tested again?", 565, 160, YELLOW, up(T, x + 0.2))
        left(f, "The next film is right here.", 690, 92, WHITE, up(T, word("s1", "next") - 0.2))
    tag(f, OURS, y=1052)
    return f


SHOTS = [
    ("o1", 0.08, first), ("o2", 0.12, task), ("o3", 0.12, adding), ("o4", 0.10, total), ("o6", 0.15, other), ("o7", 0.12, ice), ("o8", 0.12, real),
    ("a1", 0.30, six), ("a2", 0.15, coming),
    ("b1", 0.30, one), ("c1", 0.25, two), ("c2", 0.12, lent), ("d1", 0.25, three), ("d2", 0.12, telegram), ("e1", 0.25, four), ("e2", 0.12, whom),
    ("f1", 0.25, five), ("f2", 0.12, area), ("f3", 0.12, aside), ("g1", 0.25, stopped), ("g2", 0.12, call), ("g3", 0.15, bed),
    ("h1", 0.30, knew), ("h2", 0.15, speed), ("k1", 0.30, now), ("k2", 0.12, which), ("l1", 0.25, answer), ("l2", 0.12, onto),
    ("m1", 0.12, pieces), ("m2", 0.12, all_), ("m3", 0.12, across), ("n1", 0.25, left_over), ("n2", 0.12, perhaps),
    ("p1", 0.30, hit), ("p2", 0.25, key), ("p3", 0.15, last), ("p4", 0.30, saved), ("p5", 0.30, asleep),
    ("q1", 0.35, drawn), ("q2", 0.12, patrol), ("q3", 0.15, wreath), ("r1", 0.35, price), ("r2", 0.12, side), ("r3", 0.12, one_map), ("s1", 0.35, end),
]
