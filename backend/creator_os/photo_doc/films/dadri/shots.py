"""The Charkhi Dadri film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

Until the captain asks, the pictures give the viewer something to look for and say nothing about heights: no number, no words from the radio. The
altimeter is in every picture of the window and shows the recorder's real heights, and nobody points at it. Later the film shows that it was there."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ... import album, kit
from ...kit import ends, starts, word
from ..balloon import tall as people
from ..tricks import panel as p
from ..tricks.panel import GREY, LABEL, RED, WHITE, YELLOW, arrow, box, cap, dim, ease, film, foot, label, ring, tag, write
from . import board as g
from . import night as n_
from . import script
from .board import HIGH, LOW, crew, delhi, mine, report, road, scope, side, strip, theirs
from .night import ALT, CUE, THEIRS, Seat, altimeter, cockpit, height, outside, photo, spark, window

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, people, g, n_, album)
MADE = "Reconstruction: night and instruments drawn by us. Real words from the court’s report, read by synthetic voices"
SEAT = "Reconstruction: a real Ilyushin 76 cockpit, but another plane. Night added by us"
RECORD = "Cockpit voice recorder, translated from Russian. Court’s report, 1997, paragraph 4.21"
COURT = "Report of the Court of Inquiry, Government of India, July 1997, paragraph "
SPACE = "Real photograph: Delhi from the space station, NASA, 2025. Planes and lines drawn by us, not to scale"
RADAR = "Drawn by us, simplified. Places and heights from the court’s report"
GREEN = (0.45, 0.95, 0.50)


def up(T, t, long=0.16) -> float:
    return ease(t, t + long, T)


def smooth(a: float, b: float, T: float) -> float:
    k = min(max((T - a) / max(1e-3, b - a), 0.0), 1.0)
    return k * k * (3 - 2 * k)


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.96 + 0.04 * min(1.0, k))


def small(f, s) -> None:
    """What the picture is, on the last line of the frame."""
    tag(f, s, y=1062, size=23)


def push(f: np.ndarray, k: float, x: float, y: float) -> np.ndarray:
    """The camera a little closer: k 1 is the whole picture, and (x, y) stays where it is."""
    if k < 1.0005:
        return f
    return cv2.warpAffine(f, np.float32([[k, 0, x * (1 - k)], [0, k, y * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def glide(T: float, steps: list[tuple[float, float, Seat]]) -> Seat:
    """A camera in the cockpit that goes from place to place: (when it starts, how long it takes, where to)."""
    cam = steps[0][2]
    for t, long, to in steps[1:]:
        k = smooth(t, t + long, T)
        cam = Seat(cam.x + (to.x - cam.x) * k, cam.y + (to.y - cam.y) * k, cam.wide * (to.wide / cam.wide) ** k)
    return cam


def real(t: float) -> float:
    """Seconds since the radio call on the recorder's own clock. Up to the last radio message the film is as fast as the evening was; the quiet
    in the cloud is shorter."""
    c = starts("k1")
    return float(np.interp(t, (-20, 0, starts("k2") - c, starts("k4") - c, ends("k5") - c, starts("p1") - c), (-20, 0, 9, 34, 42, 60)))


def talk(T: float) -> float:
    """How loud the radio is right now."""
    for i in ("k1", "k2", "k3", "k4", "k5"):
        if starts(i) <= T < ends(i):
            e = g.bars(kit.LINES[i]["audio"])
            return float(e[min(len(e) - 1, int((T - starts(i)) * 50))])
    return 0.0


def flown(T: float, lights=None, inside: float = 0.0) -> np.ndarray:
    """The window as it is at this moment of the test."""
    t = T - starts("k1")
    down = 1.0 - 0.72 * smooth(20.0, 41.0, t)
    return window(t, height(real(t)), inside, down, lights, talk(T))


# ---------------------------------------------------------------- in the cockpit
TEST = ("k1", "k2", "k3", "k4", "k5", "p1")  # every shot of the test depends on all of these


def pilot(T, a, b, i):
    ids = ("o1", "k1", "k2", "k3", "k4", "k5", "p1")
    e = word("o1", "and") - 0.12
    f = film(cockpit(T - starts("k1"), glide(T, [(0, 1, Seat(712, 400, 1417)), (-0.8, b + 1.0, Seat(650, 410, 1200))])), i, 0.4)
    if T < e:
        write(f, "You’re one of", 1010, 190, 100, WHITE, 1, "l")
        write(f, "THE PILOTS", 1004, 344, 176, YELLOW, 1, "l")
    else:
        write(f, "ANOTHER PLANE", 1010, 190, 124, WHITE, up(T, e), "l")
        write(f, "straight at you", 1010, 326, 138, YELLOW, up(T, word("o1", "straight") - 0.15), "l")
    small(f, SEAT)
    return f


def other(T, a, b, i):
    ids = ("o2", "k1", "k2", "k3", "k4", "k5", "p1")
    d, j = word("o2", "youre") - 0.12, word("o2", "your", 2) - 0.12
    f = film(push(flown(T), 1 + 0.004 * T, 960, 1000), i, 0.35)
    if T < d:
        write(f, "A November evening", W / 2, 300, 130, WHITE, up(T, starts("o2")))
    elif T < j:
        write(f, "On your way down to", W / 2, 200, 100, WHITE, up(T, d))
        write(f, "DELHI", W / 2, 380, 210, WHITE, up(T, word("o2", "delhi") - 0.2))
    else:
        write(f, "Your job:", W / 2, 170, 100, WHITE, up(T, j))
        write(f, "FIND THAT PLANE", W / 2, 350, 176, YELLOW, up(T, word("o2", "find") - 0.18))
    small(f, MADE)
    return f


def eyes(T, a, b, i):
    ids = ("o3", "k1", "k2", "k3", "k4", "k5", "p1")
    s = word("o3", "and") - 0.12
    f = film(push(flown(T), 1.026, 960, 1000), i, 0.35)
    write(f, "Eyes on the window.", W / 2, 230, 124, WHITE, up(T, starts("o3")))
    k = up(T, s)
    if k > 0:
        write(f, "Listen to the radio.", W / 2, 380, 124, YELLOW, k)
        arrow(f, (430, 470), (196, 812), YELLOW, 9, k, 0.22, 34, ease(s, s + 0.45, T))
    small(f, MADE)
    return f


# ---------------------------------------------------------------- the radio, and she talks over it
def search(T, a, b, i):
    ids = ("n1", "k1", "k2", "k3", "k4", "k5", "p1")
    f = film(push(flown(T), 1 + 0.030 * smooth(0, b, T), 960, 1000), i, 0.35)
    small(f, MADE)
    return f


def blinking(T, a, b, i):
    """A light on the left that is no danger: it blinks, and it goes away."""
    ids = ("n2", "k1", "k2", "k3", "k4", "k5", "p1")
    t0 = word("n2", "what") - 0.35

    def lights(f):
        q = T - t0
        x, y = 660 - 36 * q - 5.5 * q * q, 300 - 8 * q
        k = up(T, t0, 0.3) * (1 - 0.10 * max(0.0, q))
        u = (q + 0.05) % 0.98
        spark(f, x, y, 4.2, (0.80, 0.90, 1.0), 0.75 * k)
        if u < 0.14:
            spark(f, x, y, 12.0, (1.0, 0.97, 0.95), 1.5 * k)
        elif 0.40 < u < 0.62:
            spark(f, x + 3, y + 1, 8.5, (0.22, 0.25, 1.0), 1.4 * k)

    f = film(push(flown(T, lights), 1.03 + 0.05 * smooth(0.0, 1.4, T), 500, 1000), i, 0.35)
    small(f, MADE)
    return f


def traffic(T, a, b, i):
    ids = ("k3", "k1", "k2", "k4", "k5", "p1")
    f = film(cockpit(T - starts("k1"), glide(T, [(0, 1, Seat(700, 405, 1330)), (-0.5, b + 0.5, Seat(560, 420, 960))]), 0.0, 0.7), i, 0.4)
    t, m = word("k3", "ten") - 0.1, word("k3", "report") - 0.1
    if t < T < m:
        write(f, "10 miles", 1440, 300, 170, WHITE, up(T, t))
    elif T >= m:
        write(f, "“Report if in sight.”", 1410, 260, 96, WHITE, up(T, m))
    small(f, SEAT + ". Real words from the court’s report")
    return f


def ahead(T, a, b, i):
    ids = ("n3", "k1", "k2", "k3", "k4", "k5", "p1")
    s, m, o = word("n3", "twelve") - 0.1, word("n3", "ten") - 0.12, word("n3", "its") - 0.12
    f = film(push(flown(T), 1 + 0.04 * smooth(s, s + 2.4, T), 960, 1000), i, 0.35)
    k = up(T, s, 0.25)
    if k > 0:
        x, y = 960, 520
        q = 300 - 90 * smooth(s, s + 0.8, T)
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.line(f, [(x + sx * q, y + sy * (q * 0.62 - 50)), (x + sx * q, y + sy * q * 0.62), (x + sx * (q - 50), y + sy * q * 0.62)], YELLOW, 7, 0.95 * k)
    if s < T < m:
        write(f, "Straight ahead", W / 2, 230, 140, YELLOW, k)
    elif m <= T < o:
        write(f, "10 miles sounds far.", W / 2, 230, 120, WHITE, up(T, m))
    elif T >= o:
        write(f, "It’s only about", W / 2, 160, 96, WHITE, up(T, o))
        write(f, "1 MINUTE", W / 2, 310, 180, YELLOW, up(T, word("n3", "minute") - 0.25))
    small(f, MADE)
    return f


def eight(T, a, b, i):
    ids = ("k4", "k1", "k2", "k3", "k5", "p1")
    f = film(push(flown(T), 1.04 + 0.02 * T / b, 960, 1000), i, 0.35)
    small(f, MADE)
    return f


def grey(T, a, b, i):
    """Into the cloud."""
    ids = ("n4", "k1", "k2", "k3", "k4", "k5", "p1")
    k = smooth(-0.2, 1.1, T)
    c = ends("n4") + 0.5
    if T < c:
        f = film(flown(T, None, k), i, 0.35)
        small(f, MADE)
    else:
        f = film(cockpit(T - starts("k1"), glide(T - c, [(0, 1, Seat(690, 410, 1300)), (0.0, 4.6, Seat(600, 420, 1080))]), 1.0, 0.3), i, 0.4)
        small(f, SEAT)
    return f


# ---------------------------------------------------------------- the captain's question
def captain(T, a, b, i):
    ids = ("p1", "k1", "k2", "k3", "k4", "k5")
    f = film(cockpit(T - starts("k1"), Seat(600, 420, 1080), 1.0, 0.3), i, 0.4)
    write(f, "THE CAPTAIN:", 1400, 150, 54, GREY, up(T, starts("p1") - 0.05))
    write(f, "“What level", 1400, 286, 140, YELLOW, up(T, starts("p1") - 0.03))
    write(f, "we were given?”", 1400, 424, 140, YELLOW, up(T, word("p1", "were") - 0.08))
    small(f, SEAT + ". The question is real")
    return f


def number(f, T: float, x: float, y: float, size: float, digit: str = "", col=YELLOW, k: float = 1.0) -> None:
    """One, something, zero: the viewer has to fill the gap."""
    step = size * 0.52
    write(f, "1", x - step, y, size, WHITE, k)
    write(f, "0", x + step, y, size, WHITE, k)
    if digit:
        write(f, digit, x, y, size, col, k)
    elif (T % 1.0) < 0.62:
        box(f, x - step * 0.36, y - size * 0.045, x + step * 0.36, y + size * 0.02, YELLOW, k, 5)


def question(T, a, b, i):
    ids = ("d1", "p1", "k1", "k2", "k3", "k4", "k5")
    w, s, e = word("d1", "what") - 0.1, word("d1", "say") - 0.1, ends("d1") + 0.1
    f = cockpit(T - starts("k1"), Seat(600, 420, 1080), 1.0, 0.3)
    f = film(dim(f, 0.72 * ease(0.0, 0.5, T)), i, 0.4)
    if T < w:
        write(f, "He’s asking YOU.", W / 2, 520, 190, WHITE, up(T, word("d1", "hes") - 0.1))
    else:
        write(f, "What level were YOU given?", W / 2, 270, 138, WHITE, up(T, w))
        number(f, T, W / 2, 760, 430, k=up(T, w + 0.25, 0.25))
        write(f, "Say it out loud.", W / 2, 905, 92, YELLOW, up(T, s))
    if T > e:
        k = max(0.0, 1 - (T - e) / (b - e - 0.05))
        box(f, W / 2 - 560 * k, 968, W / 2 + 560 * k + 1, 986, YELLOW, 1.0, 8)
    small(f, SEAT)
    return f


# ---------------------------------------------------------------- listen again
def hers(T, a, b, i):
    """140 was the other plane."""
    ids = ("r1",)
    s = word("r1", "that") - 0.12
    f = delhi(1050, 1200 - 6 * T, 2100 - 12 * T)
    road(f, LOW, THEIRS, ease(s, s + 0.6, T), "", 60, 1860)
    x = 1330 - 60 * T
    side(f, x, LOW, 330, "jumbo", THEIRS, up(T, s, 0.25), 0, 0.5 + 0.5 * math.sin(T * 7))
    f = film(f, i, 0.35)
    if T < s:
        number(f, 0.9, W / 2, 330, 330, "4", THEIRS)
    else:
        number(f, 0.9, 420, 330, 260, "4", THEIRS)
        write(f, "THE OTHER PLANE", 1110, 300, 120, THEIRS, up(T, word("r1", "other") - 0.15))
    small(f, SPACE)
    return f


ME, RADIO = 420.0, 700.0
SEC = 98.0  # pixels for one second of the recordings


def _rows(f, k: float, me: float, both: float, T: float) -> None:
    """The two moments: what she said in the upper row, what the radio said under it."""
    for line, mine_, x0, w0 in (("k1", "n1", 236.0, 1), ("k2", "n2", 1220.0, 0)):
        t0 = starts(line)
        wide = 8.1 if line == "k1" else 5.0
        box(f, x0 - 34, 262, x0 + wide * SEC + 20, 836, (0.075, 0.07, 0.07), 0.86 * k, 16)
        n = "one", w0
        u0 = x0 + (word(line, *n) - 0.04 - t0) * SEC
        u1 = x0 + (word(line, "zero", w0) + 0.44 - t0) * SEC
        q = both
        if q > 0:
            box(f, u0, 286, u1, 812, YELLOW, 0.20 * q, 8, YELLOW if q > 0.6 else None, 4)
        strip(f, line, x0, RADIO, SEC, t0, 78, GREEN, k)
        if me > 0:
            strip(f, mine_, x0, ME, SEC, t0, 78, WHITE, k * me)
        if q > 0.3:
            write(f, "“one five zero”", (u0 + u1) / 2, 890, 62, CUE, q)
    write(f, "ME", 110, ME + 22, 62, WHITE, k * me)
    write(f, "RADIO", 104, RADIO + 22, 62, GREEN, k)


def yours(T, a, b, i):
    """Your level, and why you may have missed it: both recordings of this film, one above the other."""
    ids = ("r2", "k1", "n1", "k2", "n2")
    r, bo, o, s = word("r2", "the") - 0.12, word("r2", "both") - 0.12, word("r2", "i", 2) - 0.1, word("r2", "so") - 0.12
    if T < r:
        f = delhi(1050, 1200, 2080)
        road(f, HIGH, CUE, ease(0, 0.6, T))
        road(f, LOW, THEIRS, 1.0)
        side(f, 560 + 60 * T, HIGH, 330, "cargo", CUE, up(T, 0.05, 0.25), 0, 0.5 + 0.5 * math.sin(T * 7 + 2))
        side(f, 1220 - 60 * T, LOW, 330, "jumbo", THEIRS, 0.55)
        f = film(f, i, 0.35)
        write(f, "YOUR LEVEL:", 1060, 210, 100, CUE, 1, "r")
        number(f, 0.9, 1330, 236, 230, "5", CUE, up(T, word("r2", "one") - 0.15))
        small(f, SPACE)
        return f
    f = p.dark()
    _rows(f, up(T, r, 0.25), up(T, bo - 0.1, 0.3), up(T, word("r2", "twice") - 0.2 if T < bo else bo - 1, 0.3), T)
    f = film(f, i, 0.3)
    if T < bo:
        write(f, "The radio said it twice.", W / 2, 170, 110, WHITE, up(T, r))
    elif T < o:
        write(f, "Both times, I was talking to you.", W / 2, 170, 110, YELLOW, up(T, bo))
    elif T < s:
        write(f, "On purpose.", W / 2, 170, 120, WHITE, up(T, o))
    else:
        write(f, "Listen again, without me.", W / 2, 170, 116, YELLOW, up(T, s))
    small(f, "The sound of this film, as you heard it a minute ago")
    return f


def replay(T, a, b, i):
    """The same recordings, alone."""
    ids = ("j1", "j2")
    one = T < starts("j2") - 0.2
    j = "j1" if one else "j2"
    f = p.dark()
    long = ends(j) - starts(j)
    sec = 1300 / max(2.0, long + 0.2)
    x0 = W / 2 - long * sec / 2
    box(f, x0 - 50, 300, x0 + long * sec + 50, 600, (0.075, 0.07, 0.07), 0.9, 18)
    strip(f, j, x0, 450, sec, starts(j), 118, GREEN, 1.0, T)
    k = min(max((T - starts(j)) / long, 0.0), 1.0)
    p.line(f, [(x0 + k * long * sec, 318), (x0 + k * long * sec, 582)], WHITE, 4, 0.9)
    f = film(f, i, 0.3)
    t = word(j, "one") - 0.06
    write(f, "THE PLANE YOU WERE IN, 18:38:59" if one else "DELHI, A FEW SECONDS LATER", W / 2, 236, 54, GREY)
    write(f, "“Now reached" if one else "“Roger, maintain FL", 940 if one else 1040, 790, 120, WHITE, up(T, starts(j)), "r")
    write(f, "one five zero.”" if one else "150.”", 975 if one else 1070, 790, 120, CUE, up(T, t), "l")
    small(f, "Real words, read by synthetic voices. " + COURT + "4.21 (c). Indian time")
    return f


def words(T, a, b, i):
    """Real words, and the two pilots who talked at the same moment."""
    ids = ("r3",)
    n = word("r3", "and") - 0.15
    if T < n:
        f = p.desk()
        report(f, "“Kazak-1907, now reached one five zero,|four six miles from Delta Papa|November (DPN), radial two seven zero.”", W / 2, 420, T, 0.5, "one five zero", "REPORT OF THE COURT OF INQUIRY, JULY 1997", 1330, 58, turn=-0.5, al=ease(-0.1, 0.25, T), scale=1.0 + 0.01 * T)
        f = film(f, i, 0.35)
        cap(f, T, word("r3", "twelfth") - 0.15, 99, "12 November 1996", 900, 130, YELLOW)
        small(f, "Set by us from the court’s report, Annexure I")
        return f
    f = film(cockpit(20 + T, glide(T - n, [(0, 1, Seat(470, 440, 900)), (0, b - n + 0.5, Seat(440, 450, 820))]), 0.0, 0.7, None, 1.15), i, 0.4)
    k = up(T, word("r3", "two") - 0.15, 0.3)
    q = Seat(440, 450, 820)
    if k > 0:
        for j in range(3):
            u = (T * 1.5 + j / 3) % 1
            cv2.ellipse(f, (905, 505), (round(46 + 96 * u), round(30 + 66 * u)), 0, -70, 70, [255 * c * k * (1 - u) for c in YELLOW], 6, cv2.LINE_AA)
            cv2.ellipse(f, (905, 505), (round(46 + 96 * u), round(30 + 66 * u)), 0, 110, 250, [255 * c * k * (1 - u) for c in YELLOW], 6, cv2.LINE_AA)
        write(f, "The two pilots:", 1210, 170, 90, WHITE, k, "l")
        write(f, "talking about", 1210, 280, 90, YELLOW, k, "l")
        write(f, "the other plane", 1210, 380, 90, YELLOW, k, "l")
    del q
    small(f, SEAT + ". What they talked about: court’s report, 4.21 (d)")
    return f


def five(T, a, b, i):
    ids = ("r4",)
    o, s, m = word("r4", "only") - 0.15, word("r4", "so") - 0.12, word("r4", "better") - 0.2
    f = p.dark()
    k = ease(o, o + 0.5, T)
    crew(f, 560, 250, k, CUE, 300, 330, up(T, 0.25, 0.4))
    if k > 0:
        ring(f, 300 + 330 * 4, 532, 158, YELLOW, 9, ease(o + 0.1, o + 0.7, T))
    f = film(f, i, 0.3)
    if T < o:
        write(f, "FIVE people in the cockpit", W / 2, 230, 130, WHITE, up(T, 0.0))
    elif T < s:
        write(f, "ONE of them understood the radio.", W / 2, 230, 130, YELLOW, up(T, o))
    else:
        write(f, "You said 150?", W / 2, 230, 130, WHITE, up(T, s))
        write(f, "Better than most of them.", W / 2, 920, 120, YELLOW, up(T, m))
    small(f, COURT + "4.22 (ii)")
    return f


# ---------------------------------------------------------------- two planes on one route
def place(T, a, b, i):
    ids = ("h1",)
    n, m, q = word("h1", "the") - 0.12, word("h1", "kazakhstan") - 0.15, word("h1", "with") - 0.1
    if T < n:
        f = film(delhi(1120, 1180 + 14 * T, 2150 - 60 * T, 0.95), i, 0.35)
        f = head(f)
        write(f, "Near CHARKHI DADRI", W / 2, 190, 150, WHITE, up(T, word("h1", "near") - 0.15))
        write(f, "West of Delhi, 12 November 1996", W / 2, 300, 80, GREY, up(T, 0.1))
        small(f, "Real photograph: Delhi and its surroundings from the space station, NASA, 2025")
        return f
    f = foot(film(photo("il76", 672, 520 - 8 * (T - n), 1344 - 9 * (T - n)), i, 0.45), 460, 0.86)
    write(f, "YOUR PLANE", 104, 905, 60, CUE, up(T, n), "l")
    if T < q:
        write(f, "From Kazakhstan, on the way down to Delhi", 104, 1000, 92, WHITE, up(T, m), "l")
    else:
        write(f, "37 people on board", 104, 1005, 116, WHITE, up(T, q), "l")
    small(f, "An Ilyushin 76 like it, not the same plane. Real photograph: Sgt. Sabrina Johnson, U.S. Air Force, 2008")
    return f


def head(f: np.ndarray, high: int = 360, k: float = 0.80) -> np.ndarray:
    f[:high] = (f[:high] * (1 - k * np.linspace(1, 0, high, dtype=np.float32)[:, None, None] ** 1.2)).astype(np.uint8)
    return f


def boeing(T, a, b, i):
    ids = ("h2",)
    s, t, q = word("h2", "on", 1) - 0.1, word("h2", "it", 1) - 0.12, word("h2", "with") - 0.1
    k = smooth(0.0, b, T)
    f = foot(film(photo("hzaih", 900 + 900 * k, 460, 1560), i, 0.45), 430, 0.88)
    write(f, "THE OTHER PLANE", 104, 905, 60, THEIRS, up(T, 0.05), "l")
    if T < s:
        write(f, "A Boeing 747", 104, 1005, 116, WHITE, up(T, word("h2", "boeing") - 0.1), "l")
    elif T < t:
        write(f, "From Delhi to Saudi Arabia", 104, 1000, 100, WHITE, up(T, s), "l")
    elif T < q:
        write(f, "Took off a few minutes before", 104, 1000, 100, WHITE, up(T, t), "l")
    else:
        write(f, "312 people on board", 104, 1005, 116, WHITE, up(T, q), "l")
    small(f, "Real photograph of this very plane, HZ-AIH, ten years earlier. Photo: Lewis Grant, 1986")
    return f


def _gap(f, x: float, k: float) -> None:
    """The distance between the two heights."""
    if k > 0:
        m = (HIGH + LOW) / 2
        d = (LOW - HIGH) / 2 - 12
        for sg in (-1, 1):
            arrow(f, (x, m), (x, m + sg * d), WHITE, 8, k, 0.0, 28, k)


def route(T, a, b, i):
    ids = ("h3",)
    o1, o2, t, m = word("h3", "one") - 0.12, word("h3", "one", 1) - 0.12, word("h3", "thousand") - 0.35, word("h3", "three") - 0.15
    f = delhi(1050, 1200, 2090 - 4 * T)
    x1, x2 = -260 + 215 * max(0.0, T - o1 + 0.4), 2160 - 215 * max(0.0, T - o2 + 0.4)
    x1, x2 = min(x1, 520 + 12 * (T - o1)), max(x2, 1400 - 12 * (T - o2))
    road(f, HIGH, CUE, ease(0.1, 1.0, T))
    road(f, LOW, THEIRS, ease(0.3, 1.2, T))
    side(f, x1, HIGH, 330, "cargo", CUE, 1, 0, 0.5 + 0.5 * math.sin(T * 7))
    side(f, x2, LOW, 330, "jumbo", THEIRS, 1, 0, 0.5 + 0.5 * math.sin(T * 7 + 2))
    k = ease(t, t + 0.4, T)
    _gap(f, 960, k)
    f = film(f, i, 0.35)
    if T < t:
        write(f, "One route. One in, one out.", W / 2, 170, 112, WHITE, up(T, 0.1))
    else:
        write(f, "1,000 feet", W / 2, 170, 140, YELLOW, up(T, t))
        write(f, "= 300 metres", 1010, (HIGH + LOW) / 2 + 26, 84, WHITE, up(T, m), "l")
    small(f, SPACE)
    return f


def numbers(T, a, b, i):
    ids = ("h4",)
    o, q = word("h4", "one") - 0.12, word("h4", "one", 1) - 0.12
    f = delhi(1050, 1200, 2040 - 4 * T)
    for y, c, which, x in ((HIGH, CUE, "cargo", 560 + 10 * T), (LOW, THEIRS, "jumbo", 1340 - 10 * T)):
        road(f, y, c, 1.0)
        side(f, x, y, 330, which, c, 1, 0, 0.5 + 0.5 * math.sin(T * 7 + y))
    f = film(f, i, 0.35)
    if T < o:
        write(f, "That’s what the numbers mean.", W / 2, 170, 104, WHITE, up(T, 0.05))
    k1, k2 = up(T, o), up(T, q)
    write(f, "150", 820, HIGH - 26, 150, CUE, k1, "l")
    write(f, "= 15,000 feet", 1080, HIGH - 26, 100, WHITE, up(T, word("h4", "fifteen") - 0.12), "l")
    write(f, "140", 620, LOW + 150, 150, THEIRS, k2, "r")
    write(f, "= 14,000 feet", 660, LOW + 150, 100, WHITE, up(T, word("h4", "fourteen") - 0.12), "l")
    small(f, SPACE)
    return f


# ---------------------------------------------------------------- the controller
RX, RY, RR = 610.0, 540.0, 440


def _air(T: float):
    """Both planes while the viewer is the controller, from the first line on: they come closer to each other, and nothing on the screen says how high they are."""
    return mine(0.0, 52.0, 45.0, 90.0), theirs(0.0, 27.0, 34.0, 90.0)


def radar(T, a, b, i):
    ids = ("c1",)
    y, d, w, h = word("c1", "you") - 0.12, word("c1", "two") - 0.15, word("c1", "where") - 0.12, word("c1", "it") - 0.12
    s = word("c1", "youre") - 0.12
    if T < word("c1", "and") - 0.15:
        f = photo("tower", 482, 470 - 16 * T, 900 - 26 * T)
        f = cv2.convertScaleAbs(cv2.multiply(f, np.full_like(f, (255, 196, 158)), scale=0.52 / 255))
        f = foot(film(f, i, 0.6), 420, 0.86)
        if T < s:
            write(f, "Change seats.", 104, 990, 150, WHITE, 1, "l")
        else:
            write(f, "You’re the CONTROLLER in Delhi.", 104, 985, 116, YELLOW, up(T, s), "l")
        small(f, "Delhi’s control tower today, darkened by us. Real photograph: Quintin Soloviev, 2026, CC BY 4.0")
        return f
    f = p.dark()
    where = scope(f, RX, RY, RR, T, _air(T))
    f = film(f, i, 0.3)
    x = 1130
    if T < w - 0.3:
        write(f, "Two dots", x, 420, 150, WHITE, up(T, d), "l")
        write(f, "on your radar", x, 540, 104, WHITE, up(T, d + 0.3), "l")
    else:
        write(f, "WHERE they are:", x, 400, 96, WHITE, up(T, w), "l")
        write(f, "yes", x, 510, 130, GREEN, up(T, w + 0.3), "l")
        write(f, "HOW HIGH they are:", x, 680, 96, WHITE, up(T, h), "l")
        write(f, "no", x, 790, 130, RED, up(T, word("c1", "cant") - 0.05), "l")
    del where, y
    small(f, RADAR)
    return f


def _says(f, x: float, y: float, to: tuple[float, float], s: str, col, k: float, wide: float = 560) -> None:
    """What a pilot has told the controller, and the dot that it belongs to."""
    if k <= 0.01:
        return
    p.line(f, [to, (x, y - 24)], col, 3, 0.75 * k)
    box(f, x, y - 78, x + wide, y + 34, (0.09, 0.08, 0.08), 0.92 * k, 14, col if k > 0.6 else None, 4)
    write(f, s, x + 34, y + 2, 72, WHITE, k, "l")


def told(T, a, b, i):
    ids = ("c2", "c1")
    o, q = word("c2", "one") - 0.12, word("c2", "and") - 0.12
    f = p.dark()
    t = T - starts("c1")
    where = scope(f, RX, RY, RR, t, _air(t))
    f = film(f, i, 0.3)
    write(f, "You only know", 1130, 190, 84, WHITE, up(T, 0.05), "l")
    write(f, "what they TELL you.", 1130, 290, 92, YELLOW, up(T, word("c2", "tell") - 0.15), "l")
    _says(f, 1130, 480, where[0], "“I’m at 150.”", CUE, up(T, o, 0.25))
    _says(f, 1130, 690, where[1], "“I’ll stay at 140.”", THEIRS, up(T, q, 0.25))
    small(f, RADAR + ". What the pilots said, shortened")
    return f


def warn(T, a, b, i):
    ids = ("c3", "c1")
    n, d, e = word("c3", "and") - 0.12, word("c3", "do", 1) - 0.12, ends("c3") + 0.1
    f = p.dark()
    t = T - starts("c1")
    scope(f, RX, RY, RR, t, _air(t))
    f = film(f, i, 0.3)
    x = 1130
    if T < d:
        write(f, "1,000 feet apart:", x, 420, 96, WHITE, 1, "l")
        write(f, "that’s enough.", x, 540, 120, GREEN, up(T, word("c3", "thats") - 0.1), "l")
        write(f, "You don’t have to", x, 700, 84, GREY, up(T, n), "l")
        write(f, "say anything more.", x, 790, 84, GREY, up(T, n), "l")
    else:
        k = up(T, d)
        write(f, "Do you still", x, 300, 120, YELLOW, k, "l")
        write(f, "WARN them?", x, 440, 146, YELLOW, k, "l")
        for j, s in enumerate(("YES, I warn them", "NO, I say nothing")):
            q = up(T, d + 0.55 + 0.2 * j)
            box(f, x, 540 + 150 * j, x + 640, 660 + 150 * j, (0.10, 0.08, 0.07), 0.95 * q, 16, WHITE if q > 0.6 else None, 4)
            write(f, s, x + 36, 625 + 150 * j, 76, WHITE, q, "l")
    if T > e:
        k = max(0.0, 1 - (T - e) / (b - e - 0.05))
        box(f, x, 872, x + 640 * k + 1, 888, YELLOW, 1.0, 7)
    small(f, RADAR + ". 1,000 feet: paragraph 4.32")
    return f


# ---------------------------------------------------------------- what the real one did
def did(T, a, b, i):
    ids = ("a1",)
    t, q, e = word("a1", "the", 1) - 0.12, word("a1", "didnt") - 0.12, word("a1", "english") - 0.15
    f = p.dark()
    scope(f, RX, RY, RR, T + 26.0, _air(T))
    f = film(f, i, 0.3)
    x = 1130
    if T < t:
        write(f, "The real one", x, 480, 120, WHITE, 1, "l")
        write(f, "WARNED THEM.", x, 640, 150, YELLOW, up(T, word("a1", "did") - 0.1), "l")
    else:
        write(f, "The court of inquiry:", x, 330, 62, GREY, up(T, t), "l")
        write(f, "He didn’t have to.", x, 460, 104, WHITE, up(T, q), "l")
        write(f, "He did it because", x, 620, 84, WHITE, up(T, word("a1", "did", 2) - 0.1), "l")
        write(f, "ENGLISH was difficult", x, 720, 92, YELLOW, up(T, e), "l")
        write(f, "for this crew.", x, 810, 84, WHITE, up(T, word("a1", "for") - 0.1), "l")
    small(f, COURT + "4.34.1")
    return f


def _sentence(f, k: float = 1.0) -> None:
    write(f, "“Traffic is at eight miles,", W / 2, 150, 104, WHITE, k)
    write(f, "level one four zero.”", W / 2, 268, 124, THEIRS, k)


UPPER, LOWER = 470.0, 690.0


def right(T, a, b, i):
    """What the sentence meant: the other plane is there."""
    ids = ("a2",)
    t, m = word("a2", "traffic") - 0.12, word("a2", "he", 1) - 0.12
    f = delhi(1050, 1180, 2080, 0.50)
    road(f, UPPER, CUE, ease(m, m + 0.5, T))
    road(f, LOWER, THEIRS, ease(m, m + 0.5, T))
    side(f, 470 + 14 * (T - m), UPPER, 300, "cargo", CUE, up(T, m, 0.3))
    side(f, 1390 - 14 * (T - m), LOWER, 300, "jumbo", THEIRS, up(T, m, 0.3))
    f = film(f, i, 0.35)
    if T < t:
        write(f, "Every word he said was RIGHT.", W / 2, 230, 124, WHITE, up(T, 0.0))
    else:
        _sentence(f, up(T, t))
    k = up(T, word("a2", "thats") - 0.12)
    if k > 0:
        ring(f, 1390 - 14 * (T - m), LOWER - 6, 176, YELLOW, 9, ease(word("a2", "thats") - 0.1, word("a2", "thats") + 0.5, T))
        write(f, "He meant: the OTHER plane is there.", W / 2, 965, 96, YELLOW, k)
    small(f, COURT + "4.21 (e). Real photograph: NASA. Planes and lines drawn by us")
    return f


def understood(T, a, b, i):
    """What the pilots took it for."""
    ids = ("a3",)
    s, w, g_ = word("a3", "something") - 0.15, word("a3", "allowed") - 0.2, word("a3", "go") - 0.1
    f = delhi(1050, 1180, 2080, 0.50)
    road(f, UPPER, CUE, 1)
    road(f, LOWER, THEIRS, 1)
    x = 470 + 14 * (T + 2)
    side(f, x, UPPER, 300, "cargo", CUE, 1, 5 * ease(g_, g_ + 0.6, T))
    side(f, 1390 - 14 * (T + 2), LOWER, 300, "jumbo", THEIRS, 0.55)
    k = ease(g_, g_ + 0.6, T)
    if k > 0:
        arrow(f, (x + 40, UPPER + 60), (x + 210, LOWER - 26), RED, 12, 1.0, -0.12, 44, k)
    f = film(f, i, 0.35)
    _sentence(f, 1.0)
    if T > s:
        write(f, "The pilots understood: go DOWN to 140." if T > w else "The pilots understood something else.", W / 2, 965, 96, RED if T > w else WHITE, up(T, w if T > w else s))
    small(f, COURT + "4.22 (ii). Real photograph: NASA. Planes and lines drawn by us")
    return f


# ---------------------------------------------------------------- the last seconds
def down(T, a, b, i):
    """The altimeter of the test, the whole time."""
    ids = ("q1",)
    p0, w, t = word("q1", "past") - 0.1, word("q1", "the", 2) - 0.12, word("q1", "it", 1) - 0.12
    r = float(np.interp(T, (0.0, p0, p0 + 0.7, b), (0.0, 24.0, 33.0, 60.0)))  # real seconds after the call: the test again, but faster
    f = window(8 + 4 * T, height(r), 0.0, 0.8)
    z = 1 + 1.9 * smooth(0.0, 1.0, T) * (1 - 0.86 * smooth(t - 0.1, t + 0.7, T))
    x, y = ALT[0] + (ALT[0] - 1180) * 0.0, ALT[1]
    m = np.float32([[z, 0, x * (1 - z) - 330 * (z - 1) / 1.9], [0, z, y * (1 - z) - 250 * (z - 1) / 1.9]])
    f = film(cv2.warpAffine(f, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), i, 0.35)
    ax, ay = z * ALT[0] + m[0, 2], z * ALT[1] + m[1, 2]
    side_ = 1 - smooth(t - 0.1, t + 0.5, T)
    if side_ > 0.01:  # words on the left, on a darker panel
        f = (f * (1 - 0.90 * side_ * np.clip((1010 - np.arange(W, dtype=np.float32)) / 150, 0, 1))[None, :, None]).astype(np.uint8)
    if T > t:
        ring(f, ax, ay, 150 * z / 1.0, YELLOW, 10, ease(t, t + 0.6, T))
        write(f, "It was in front of you, too.", W / 2, 250, 130, YELLOW, up(T, t))
        small(f, "Reconstruction: the window of the test, drawn by us. Heights from the flight recorder; the real altimeter showed metres")
        return f
    if T < w:
        write(f, "YOUR LEVEL:", 120, 330, 84, WHITE, 1, "l")
        write(f, "15,000 feet", 120, 450, 130, CUE, 1, "l")
        if height(r) < 14990:
            write(f, "PAST IT", 120, 640, 170, RED, up(T, p0 + 0.55), "l")
    else:
        write(f, "The altimeter", 120, 400, 120, WHITE, up(T, w), "l")
        write(f, "showed it", 120, 520, 120, WHITE, up(T, w), "l")
        write(f, "the whole time.", 120, 660, 130, YELLOW, up(T, word("q1", "whole") - 0.15), "l")
    small(f, "Heights from the flight recorder, paragraphs 4.20 and 4.21. The altimeter is drawn by us, the real one showed metres")
    return f


def asked(T, a, b, i):
    ids = ("q2", "p2")
    e, s = word("q2", "eighteen") - 0.12, starts("p2") - 0.05
    f = film(dim(cockpit(46 + T, glide(T, [(0, 1, Seat(600, 420, 1080)), (0.0, b + 1, Seat(560, 420, 960))]), 1.0, 0.3), 0.15), i, 0.4)
    if T < e:
        write(f, "The captain", 1400, 240, 120, WHITE, up(T, 0.05))
        write(f, "asked his question.", 1400, 360, 104, WHITE, up(T, 0.05))
    elif T < s:
        write(f, "18 SECONDS", 1400, 270, 170, YELLOW, up(T, e))
        write(f, "before the end", 1400, 390, 104, WHITE, up(T, word("q2", "before") - 0.1))
    else:
        write(f, "“What level", 1400, 270, 140, YELLOW, up(T, s))
        write(f, "we were given?”", 1400, 410, 140, YELLOW, up(T, s))
    small(f, "Reconstruction. " + RECORD + " (g)")
    return f


def answer(T, a, b, i):
    ids = ("q3", "p3")
    s = starts("p3") - 0.05
    f = film(dim(cockpit(52 + T, glide(T, [(0, 1, Seat(840, 480, 1100)), (0.0, b + 1, Seat(900, 500, 980))]), 1.0, 0.3), 0.15), i, 0.4)
    if T < s:
        write(f, "The RIGHT answer:", 980, 190, 130, WHITE, up(T, word("q3", "right") - 0.2))
    else:
        write(f, "THE RADIO OPERATOR:", 980, 150, 54, GREY, up(T, s))
        write(f, "“...keep the 150th,", 980, 280, 130, YELLOW, up(T, s))
        write(f, "don’t descend.”", 980, 420, 130, YELLOW, up(T, word("p3", "dont") - 0.08))
    small(f, "Reconstruction. " + RECORD + " (h)")
    return f


def low(T, a, b, i):
    """Already too low. And then the radar, without a word."""
    ids = ("q4",)
    e = ends("q4") + 0.35
    if T < e:
        f = delhi(1050, 1200, 2050, 0.50)
        road(f, HIGH, CUE, 1)
        road(f, LOW, THEIRS, 1)
        side(f, 500 + 60 * T, LOW - 40 + 5 * T, 330, "cargo", CUE, 1, 2.5)
        side(f, 1440 - 60 * T, LOW, 330, "jumbo", THEIRS, 1)
        f = film(f, i, 0.35)
        write(f, "YOUR LEVEL", 80, HIGH - 22, 56, CUE, 0.9, "l")
        write(f, "TOO LOW", W / 2, 190, 170, RED, up(T, word("q4", "too") - 0.12))
        small(f, SPACE)
        return f
    f = np.zeros((H, W, 3), np.uint8) + 4
    t = T - e
    scope(f, RX, RY, RR, t + 1.2, (mine(0.0, 40.62, 40.0, 2.35), theirs(0.0, 39.38, 40.0, 2.35)), light=1.0, start=215.0)
    f = film(f, i, 0.3)
    small(f, RADAR)
    return dim(f, 1 - ease(0.0, 0.25, t))


def gone(T, a, b, i):
    ids = ("q5",)
    c = word("q5", "the", 1) - 0.12
    f = np.zeros((H, W, 3), np.uint8) + 4
    scope(f, RX, RY, RR, T + 5.6, (lambda t: None, lambda t: None), start=215.0)
    f = film(f, i, 0.3)
    write(f, "Both dots: gone.", 1130, 420, 110, WHITE, up(T, word("q5", "disappeared") - 0.1), "l")
    write(f, "He called them", 1130, 610, 96, GREY, up(T, c), "l")
    write(f, "again and again.", 1130, 720, 96, GREY, up(T, word("q5", "again") - 0.1), "l")
    small(f, RADAR + ", 2.2.6")
    return f


def dead(T, a, b, i):
    """The number, and then nothing."""
    ids = ("q6",)
    f = film(delhi(1050, 1090 - 5 * T, 2250 - 14 * T, 0.52), i, 0.45)
    write(f, "349 people", W / 2, 420, 220, WHITE, ease(word("q6", "three") - 0.3, word("q6", "three") + 0.5, T))
    write(f, "Nobody survived.", W / 2, 560, 96, WHITE, ease(word("q6", "nobody") - 0.2, word("q6", "nobody") + 0.5, T))
    small(f, "Real photograph: Delhi from the space station, NASA, 2025")
    return f


def never(T, a, b, i):
    ids = ("q7",)
    n = word("q7", "and") - 0.12
    f = film(dim(outside(50 + T, n_.PANE, 1.0, 0.3).astype(np.uint8), 0.10), i, 0.5)
    if T < n:
        write(f, "The worst collision", W / 2, 480, 150, WHITE, up(T, 0.1))
        write(f, "there has ever been in the air", W / 2, 620, 96, WHITE, up(T, 0.1))
        small(f, "Guinness World Records: worst mid-air collision")
    else:
        write(f, "They never saw each other in time:", W / 2, 460, 104, WHITE, up(T, n))
        write(f, "both were in CLOUD.", W / 2, 620, 150, YELLOW, up(T, word("q7", "both") - 0.1))
        small(f, COURT + "4.22 (vii). The cloud is drawn by us")
    return f


# ---------------------------------------------------------------- what the court said
def court(T, a, b, i):
    ids = ("w1",)
    q, c, z = word("w1", "the", 1) - 0.12, word("w1", "the", 3) - 0.12, word("w1", "and", 1) - 0.12
    f = p.desk()
    k = ease(-0.1, 0.25, T)
    y = 390 - 60 * smooth(c - 0.2, c + 0.5, T)
    report(f, "“...the unauthorised descending by the|Kazak aircraft to FL-140 and failure|to maintain the assigned FL-150.”", W / 2, y, T, word("w1", "left") - 0.2, "failure|maintain the assigned FL-150", "THE CAUSE, REPORT OF THE COURT OF INQUIRY, JULY 1997", 1330, 60, turn=-0.4, al=k)
    f = film(f, i, 0.35)
    if T < c:
        cap(f, T, q, 99, "The plane from Kazakhstan left its level.", 880, 104, YELLOW)
    else:
        for j, (t, s) in enumerate(((c, "The controller: did his job properly"), (z, "The Boeing: exactly at its height"))):
            u = up(T, t, 0.25)
            if u > 0:
                yy = 790 + 130 * j
                p.line(f, [(420, yy - 30), (446, yy - 4), (494, yy - 66)], GREEN, 11, u)
                write(f, s, 540, yy, 84, WHITE, u, "l")
    small(f, "Set by us from the court’s report. Cause: 5.2 (i). Controller: 4.34.3 and 5.2 (l). Boeing: 5.2 (g)")
    return f


def changed(T, a, b, i):
    """One route became two; and then a warning that needs no radio."""
    ids = ("w2",)
    s, n, t = word("w2", "split") - 0.2, word("w2", "and") - 0.15, word("w2", "today") - 0.15
    if T < n:
        f = cv2.convertScaleAbs(photo("delhi", 1050, 1420, 1300), alpha=0.34)
        k = smooth(s, s + 0.9, T)
        x = np.linspace(90, 1500, 60)
        for sg, c, d in ((-1, CUE, 1), (1, THEIRS, -1)):
            y = 560 + sg * 150 * k * np.sin(np.clip((1500 - x) / 1410, 0, 1) * math.pi) ** 0.7
            q = np.stack([x, y], 1)
            p.line(f, q, (0.02, 0.02, 0.03), 26, 0.5)
            p.line(f, q, c if k > 0.02 or sg == 1 else GREY, 12, 0.95)
            for j in range(4):
                u = ((j + 0.5) / 4 + 0.035 * T * d) % 1
                xx = 90 + 1410 * u
                yy = float(np.interp(xx, x, y))
                if k > 0.3:
                    p.line(f, [(xx - 20 * d, yy - 24), (xx + 14 * d, yy), (xx - 20 * d, yy + 24)], WHITE, 7, 0.95 * k)
        p.disc(f, 1520, 560, 30, WHITE)
        f = film(f, i, 0.35)
        write(f, "DELHI", 1580, 584, 76, WHITE, 1, "l")
        write(f, "One route became two.", W / 2, 200, 130, WHITE, up(T, s))
        write(f, "IN", 700, 560 - 150 * k - 40, 70, CUE, k)
        write(f, "OUT", 700, 560 + 150 * k + 90, 70, THEIRS, k)
        small(f, "One direction since August 1997: the government’s comment on the court’s finding 5.2 (o). Real photograph: NASA. Planes and lines drawn by us, not to scale")
        return f
    f = p.dark()
    _tcas(f, 620, 540, T - n)
    f = film(f, i, 0.3)
    x = 1130
    if T < t:
        write(f, "A device on board", x, 440, 104, WHITE, up(T, n), "l")
        write(f, "that WARNS the pilots", x, 556, 86, YELLOW, up(T, word("w2", "warns") - 0.12), "l")
        write(f, "all by itself", x, 670, 96, WHITE, up(T, word("w2", "all") - 0.1), "l")
        small(f, COURT + "6.8. The display is drawn by us, simplified")
    else:
        write(f, "Today, every big", x, 460, 104, WHITE, up(T, t), "l")
        write(f, "airliner has to", x, 575, 104, WHITE, up(T, t), "l")
        write(f, "carry one.", x, 700, 120, YELLOW, up(T, word("w2", "carry") - 0.12), "l")
        small(f, "ICAO, Annex 6, 6.18: airborne collision avoidance system. The display is drawn by us, simplified")
    return f


def _tcas(f, x: float, y: float, t: float) -> None:
    """The small screen of a collision warning: the plane itself, and one that comes closer."""
    box(f, x - 400, y - 400, x + 400, y + 400, (0.13, 0.13, 0.13), 1, 50, (0.26, 0.26, 0.26), 5)
    box(f, x - 352, y - 352, x + 352, y + 352, (0.03, 0.025, 0.02), 1, 26)
    for r in (150, 300):
        for q in range(12):
            u = math.radians(q * 30)
            p.disc(f, x + r * math.sin(u), y + 170 - r * math.cos(u) * 1.0, 5, (0.75, 0.75, 0.75)) if y + 170 - r * math.cos(u) < y + 340 else None
    s = 34
    p.line(f, [(x, y + 170 - s), (x, y + 170 + s * 0.9)], WHITE, 8)
    p.line(f, [(x - s * 0.9, y + 170 - 2), (x + s * 0.9, y + 170 - 2)], WHITE, 8)
    p.line(f, [(x - s * 0.45, y + 170 + s * 0.8), (x + s * 0.45, y + 170 + s * 0.8)], WHITE, 7)
    k = min(1.0, t / 4.2)
    yy = y - 270 + 300 * k
    c = THEIRS if k < 0.25 else (0.10, 0.72, 1.0) if k < 0.55 else (0.20, 0.24, 0.98)
    if k < 0.55:
        p.disc(f, x + 6, yy, 24, c) if k >= 0.25 else cv2.fillPoly(f, [np.int32([(x + 6, yy - 26), (x + 30, yy), (x + 6, yy + 26), (x - 18, yy)])], [255 * q for q in c], cv2.LINE_AA)
    else:
        box(f, x - 18, yy - 24, x + 30, yy + 24, c, 1, 2)
        if (t % 0.7) < 0.45:
            write(f, "CLIMB", x, y + 318, 92, (0.20, 0.24, 0.98))


# ---------------------------------------------------------------- the lesson
def late(T, a, b, i):
    ids = ("x1",)
    q = word("x1", "it") - 0.12
    f = film(cockpit(T, glide(T, [(0, 1, Seat(690, 405, 1330)), (-0.4, b + 1, Seat(620, 410, 1160))])), i, 0.4)
    write(f, "“What level", 1410, 210, 110, WHITE, up(T, 0.05))
    write(f, "we were given?”", 1410, 326, 110, WHITE, up(T, 0.05))
    if T < q:
        write(f, "The right question", 1410, 470, 92, GREEN, up(T, word("x1", "right") - 0.15))
    else:
        write(f, "TOO LATE", 1410, 500, 150, YELLOW, up(T, word("x1", "too") - 0.15))
    small(f, SEAT)
    return f


def you(T, a, b, i):
    ids = ("x2",)
    l, u, o = word("x2", "you", 1) - 0.12, word("x2", "you", 2) - 0.12, word("x2", "you", 4) - 0.12
    f = window(38 + T, height(40 + T), 0.0, 0.5)
    f = film(dim(push(f, 1 + 0.008 * T, 960, 430), 0.10), i, 0.35)
    if T < l:
        write(f, "Think about YOU.", W / 2, 330, 150, WHITE, up(T, 0.1))
    elif T < u:
        write(f, "You were listening.", W / 2, 330, 140, WHITE, up(T, l))
    elif T < o:
        write(f, "You thought you’d understood.", W / 2, 330, 120, WHITE, up(T, u))
    else:
        write(f, "You only found out", W / 2, 240, 110, WHITE, up(T, o))
        write(f, "when somebody ASKED.", W / 2, 400, 140, YELLOW, up(T, word("x2", "somebody") - 0.12))
    small(f, "Reconstruction: night and instruments drawn by us")
    return f


def _bubble(f, x: float, y: float, wide: float, s: str, k: float, col, tail: int, size: float = 84) -> None:
    if k <= 0.01:
        return
    box(f, x - wide / 2, y - 92, x + wide / 2, y + 44, (0.13, 0.12, 0.115), 0.97 * k, 34, col if k > 0.6 else None, 5)
    if k > 0.6:
        tx = x + tail * (wide / 2 - 90)
        p.line(f, [(tx, y + 44), (tx + tail * 34, y + 92), (tx + tail * -34, y + 44)], col, 5)
    write(f, s, x, y + 6, size, WHITE, k)


def back(T, a, b, i):
    """Two ways to ask."""
    ids = ("x3",)
    d, y_, m, s = word("x3", "dont") - 0.1, word("x3", "yes") - 0.15, word("x3", "ask", 1) - 0.12, word("x3", "say", 1) - 0.12
    f = p.dark()
    for x, c in ((330, WHITE), (1590, WHITE)):
        people.person(f, x, 800, 300, (0.40, 0.40, 0.41))
    f = film(f, i, 0.3)
    if T < d:
        write(f, "When something really matters:", W / 2, 430, 120, WHITE, up(T, word("x3", "when") - 0.1))
    if T < m:
        _bubble(f, 640, 330, 900, "Did you understand me?", up(T, d, 0.2), GREY, -1)
        _bubble(f, 1500, 520, 330, "Yes.", up(T, y_, 0.2), GREY, 1)
        q = ease(word("x3", "mean") - 0.1, word("x3", "mean") + 0.35, T)
        if q > 0:
            for sg in (-1, 1):
                p.line(f, [(640 - 420, 290 - sg * 90), (640 - 420 + 840 * q, 290 - sg * 90 + sg * 180 * q)], RED, 13, 0.92)
    else:
        _bubble(f, 640, 330, 900, "What did I just say?", up(T, m, 0.2), YELLOW, -1)
        _bubble(f, 1390, 520, 560, "One five zero.", up(T, s, 0.2), CUE, 1)
        write(f, "Let them SAY IT BACK.", W / 2, 990, 130, YELLOW, up(T, s + 0.25))
    return f


def end(T, a, b, i):
    """The last picture leaves room for YouTube's end screen on the right."""
    ids = ("y1",)
    c, x = word("y1", "be") - 0.12, word("y1", "and", 1) - 0.1
    k = ease(x, x + 0.7, T)
    f = film(dim(window(T, 16300, 0.0, 1.0), 0.45 * k), i, 0.4)
    if T < x:
        write(f, "Did you say the right level?", W / 2, 250, 124, WHITE, up(T, 0.05))
        write(f, "Be honest.", W / 2, 410, 140, YELLOW, up(T, c))
    else:
        left(f, "Want to be", 330, 130, WHITE, up(T, x, 0.3))
        left(f, "tested again?", 475, 160, YELLOW, up(T, x + 0.2))
        left(f, "The next film is right here.", 600, 92, WHITE, up(T, word("y1", "next") - 0.2))
    small(f, "Reconstruction: night and instruments drawn by us")
    return f


SHOTS = [
    ("o1", 0.10, pilot), ("o2", 0.12, other), ("o3", 0.12, eyes),
    ("k1", 0.10, search), ("k2", 0.10, blinking), ("k3", 0.12, traffic), ("n3", 0.15, ahead), ("k4", 0.12, eight), ("n4", 0.15, grey),
    ("p1", 0.12, captain), ("d1", 0.14, question),
    ("r1", 0.14, hers), ("r2", 0.12, yours), ("j1", 0.16, replay), ("r3", 0.14, words), ("r4", 0.14, five),
    ("h1", 0.14, place), ("h2", 0.14, boeing), ("h3", 0.14, route), ("h4", 0.12, numbers),
    ("c1", 0.14, radar), ("c2", 0.12, told), ("c3", 0.12, warn), ("a1", 0.14, did), ("a2", 0.12, right), ("a3", 0.12, understood),
    ("q1", 0.14, down), ("q2", 0.12, asked), ("q3", 0.12, answer), ("q4", 0.12, low), ("q5", 0.14, gone), ("q6", 0.14, dead), ("q7", 0.14, never),
    ("w1", 0.14, court), ("w2", 0.14, changed), ("x1", 0.14, late), ("x2", 0.12, you), ("x3", 0.12, back), ("y1", 0.14, end),
]
