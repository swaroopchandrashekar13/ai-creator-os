"""The Tacoma film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

Two numbers carry it: five seconds for a twist, one second for a push. They stand on the screen from the moment they are found until the wrong answer falls."""
from __future__ import annotations

import math

import cv2
import numpy as np

from ... import album, kit
from ...kit import ends, starts, word
from ..tricks import panel as p
from ..tricks.panel import GREY, LABEL, RED, WHITE, YELLOW, box, cap, dim, disc, ease, film, foot, label, line, ring, tag, write
from . import board as g
from . import script
from .board import drift, photo

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, g, album)
ICE, DARK = (1.0, 0.90, 0.74), (0.07, 0.06, 0.05)  # blue, green, red, as everywhere in panel.py
FILMED = "Real film, 7 November 1940: F. B. Farquharson, University of Washington"
TUNNEL = "Simulation by us: the cross-section of the real bridge, its real width, weight and stiffness, in a steady wind. Simplified, two-dimensional"
DRIVE = "Reconstruction, simplified. The waves are ours"
MISSING = "ROUGH CUT: the moving film of 1940 goes here"


def up(T, t, long=0.16) -> float:
    return ease(t, t + long, T)


def smooth(a: float, b: float, T: float) -> float:
    x = min(1.0, max(0.0, (T - a) / max(1e-6, b - a)))
    return x * x * (3 - 2 * x)


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.96 + 0.04 * min(1.0, k))


def head(f: np.ndarray, high: int = 330, k: float = 0.72) -> np.ndarray:
    f[:high] = (f[:high] * (1 - k * np.linspace(1, 0, high, dtype=np.float32)[:, None, None] ** 1.2)).astype(np.uint8)
    return f


def shoot(f, i, k=0.45):
    return film(f, i, k)


TOWER = {"left": ((628, 520, 1100), (640, 560, 860)), "right": ((628, 520, 1100), (640, 600, 860))}


def reel(T, a, b, i, t0: float, speed: float = 1.0, name: str = "left") -> np.ndarray:
    """The film of 1940, or, until it is here, one of its pictures and a note that says so."""
    f = g.reel(t0 + T - a, speed)
    if f is None:
        f = photo(name, *drift(T, a, b, *TOWER[name]))
        write(f, MISSING, W - 60, 60, 30, YELLOW, 0.95, "r", face=LABEL)
    return shoot(f, i, 0.40)


# ---------------------------------------------------------------- what this is
def tears(T, a, b, i):
    ids = ("o1",)
    n, m = word("o1", "less") - 0.12, word("o1", "five") - 0.25
    f = foot(reel(T, a, b, i, 62.0, 1.0, "right"), 460, 0.86)
    if T < n:
        left(f, "This bridge is", 890, 120)
        left(f, "TEARING ITSELF APART", 1000, 120, YELLOW)
    elif T < m:
        left(f, "in a wind of", 890, 120, WHITE, up(T, n))
        left(f, "LESS THAN 70 KM/H", 1000, 120, YELLOW, up(T, n))
    else:
        left(f, "Five days earlier", 890, 120, WHITE, up(T, m))
        left(f, "THE CURE WAS FOUND", 1000, 120, YELLOW, up(T, word("o1", "cure") - 0.5))
    label(f, FILMED, x=W - 60, an="r", y=1052, size=26)
    return f



# ---------------------------------------------------------------- the drive
GONE = 7.35      # the second of the drive in which the car in front is out of sight


def _road(T: float) -> float:
    return T - (ends("r1") + 1.15) + GONE


def across(T, a, b, i):
    ids = ("r1",)
    n = max(a + 1.2, _start())
    if T < n:
        f = foot(shoot(photo("opening", *drift(T, a, n, (560, 500, 1180), (430, 560, 760))), i), 330, 0.80)
        left(f, "Summer 1940", 985, 122, WHITE, up(T, a))
        label(f, "Real photograph: opening day, 1 July 1940. University of Washington Libraries", x=W - 60, an="r", y=1052, size=26)
        return f
    f = foot(shoot(g.clip("drive", _road(T)), i, 0.35), 330, 0.78)
    m, w = word("r1", "paid") - 0.25, word("r1", "watched") - 0.15
    if m < T < w:
        left(f, "55 cents to drive across", 985, 116, WHITE, up(T, m))
    elif w <= T < ends("r1") + 0.9:
        left(f, "Watch the car in front.", 985, 126, YELLOW, up(T, w))
    tag(f, DRIVE, y=1052)
    return f

def _start() -> float:
    """The drive begins when its first picture is reached."""
    return ends("r1") + 1.15 - GONE


def queue(T, a, b, i):
    ids = ("r3",)
    n = word("r3", "called") - 0.3
    f = foot(shoot(photo("opening", *drift(T, a, b, (300, 640, 760), (560, 480, 1100))), i), 360, 0.84)
    if T < n:
        left(f, "They queued up for this.", 985, 122, WHITE, up(T, a))
    else:
        left(f, "“Galloping Gertie”", 985, 140, YELLOW, up(T, n))
    label(f, "Real photograph: opening day, 1 July 1940. University of Washington Libraries", x=W - 60, an="r", y=1052, size=26)
    return f


# ---------------------------------------------------------------- 7 November
def twist(T, a, b, i):
    ids = ("t1",)
    n = word("t1", "then") - 0.15
    if T < n:
        f = foot(shoot(photo("wave", *drift(T, a, n, (640, 560, 1180), (560, 640, 960))), i), 360, 0.84)
        left(f, "Only up and down.", 985, 118, WHITE, up(T, a))
    else:
        f = foot(reel(T, n, b, i, 8.0, 1.0, "right"), 360, 0.84)
        k = word("t1", "twist") - 0.12
        left(f, "7 November 1940", 985, 122, WHITE, up(T, n)) if T < k else left(f, "IT TWISTS", 985, 150, YELLOW, up(T, k))
    label(f, FILMED, x=W - 60, an="r", y=1052, size=26)
    return f


def crawled(T, a, b, i):
    ids = ("t2",)
    n, d = word("t2", "hour") - 0.25, word("t2", "his", 2) - 0.12
    if T < n:
        f = foot(shoot(photo("left", *drift(T, a, n, (690, 590, 640), (690, 590, 420))), i), 360, 0.84)
        x, y = g.on("left", drift(T, a, n, (690, 590, 640), (690, 590, 420)), 697, 590)
        ring(f, x, y, 190 * (1 + 0.35 * smooth(a, n, T)), YELLOW, 9, up(T, a + 0.4, 0.5))
        left(f, "A reporter’s car", 985, 122, WHITE, up(T, a))
    elif T < d:
        f = foot(shoot(photo("fall", *drift(T, n, d, (575, 420, 1120), (560, 470, 900))), i), 360, 0.84)
        left(f, "One hour later", 985, 130, WHITE, up(T, n))
    else:
        f = foot(shoot(dim(photo("left", *drift(T, d, b, (697, 590, 420), (697, 590, 380))), 0.72), i), 360, 0.5)
        left(f, "Tubby, a dog. The only one who died.", 985, 92, WHITE, up(T, d, 0.5))
        return f
    label(f, "Real film, 7 November 1940", x=W - 60, an="r", y=1052, size=26)
    return f


CHOICE = (("A", "Too much wind", "strong"), ("B", "The right rhythm", "rhythm"), ("C", "Neither", "neither"))


def choice(T, a, b, i):
    ids = ("c1",)
    f = dim(reel(T, a, b, i, 14.0, 1.0, "right"), 0.62)
    write(f, "Why?", W / 2, 230, 190, WHITE, up(T, a))
    for j, (c, s, w) in enumerate(CHOICE):
        k = up(T, word("c1", w) - 0.35)
        if k > 0:
            y = 400 + 160 * j
            box(f, 400, y - 66, 1520, y + 66, DARK, 0.86 * k, 20, YELLOW if T > ends("c1") else None)
            write(f, c, 480, y + 38, 110, YELLOW, k)
            write(f, s, 580, y + 34, 96, WHITE, k, "l")
    t = ends("c1") + 0.15
    if T > t:
        q = min(1.0, (T - t) / (script.VOTE - 0.3))
        box(f, 400, 930, 1520, 956, DARK, 0.8, 13)
        box(f, 400, 930, 1520 - 1120 * q + 1, 956, YELLOW, 0.95, 13)
    return f


def book(T, a, b, i):
    ids = ("v1",)
    m, r, q, n = word("v1", "month") - 0.25, word("v1", "resonance") - 0.12, word("v1", "answer") - 0.2, word("v1", "lets") - 0.12
    if T < word("v1", "b") - 0.2:
        f = foot(shoot(photo("wave", *drift(T, a, word("v1", "b"), (640, 560, 1180), (560, 640, 900))), i), 440, 0.86)
        left(f, "A  Too much wind?", 890, 120, WHITE) if T < m else left(f, "A month before", 890, 120, WHITE, up(T, m))
        left(f, "NO", 1005, 150, RED, up(T, a)) if T < m else left(f, "IT STOOD MORE", 1000, 120, YELLOW, up(T, word("v1", "stood") - 0.1))
        label(f, FILMED, x=W - 60, an="r", y=1052, size=26)
        return f
    f = dim(reel(T, a, b, i, 18.0, 1.0, "left"), 0.70)
    if T < q:
        write(f, "B" if T < r else "B: resonance", W / 2, 560, 260 if T < r else 210, YELLOW, up(T, word("v1", "b") - 0.2 if T < r else r))
    elif T < n:
        k = up(T, q)
        box(f, 210, 300, 1710, 760, (0.82, 0.90, 0.93), k, 8)
        ink = (0.10, 0.11, 0.13)
        write(f, "“… in resonance with a natural", 290, 470, 92, ink, k, "l", face=LABEL, shadow=0)
        write(f, "frequency of the structure.”", 290, 590, 92, ink, k, "l", face=LABEL, shadow=0)
        write(f, "Halliday and Resnick, physics textbook, early 1960s. Quoted in Physics Today, 2015", 290, 700, 34, (0.30, 0.32, 0.35), k, "l", face=LABEL, shadow=0)
    else:
        f = foot(shoot(g.tunnel("W", 2.0 + T - n), i, 0.35), 330, 0.80)
        left(f, "Take the rhythm away.", 985, 140, YELLOW, up(T, n))
        tag(f, TUNNEL, y=1052)
    return f


def numbers(T, a, b, i):
    ids = ("v2",)
    n = word("v2", "two") - 0.12
    if T < n:
        f = foot(shoot(g.tunnel("A", 66.0 + T - a), i, 0.35), 440, 0.82)
        left(f, "Where does the rhythm", 890, 120, WHITE, up(T, a))
        left(f, "COME FROM?", 1005, 140, YELLOW, up(T, word("v2", "come") - 0.1))
        tag(f, TUNNEL, y=1052)
        return f
    f = dim(reel(T, n, b, i, 18.0, 1.0, "left"), 0.70)
    for j, s in enumerate(("1  How long is one twist?", "2  How often does the wind push?")):
        left(f, s, 480 + 190 * j, 130, WHITE if j else YELLOW, up(T, n + 0.35 * j), 250)
    return f

# ---------------------------------------------------------------- number one
def watch(f, x, y, r, t, k=1.0, turn=10.0) -> None:
    """A stopwatch at t seconds."""
    disc(f, x, y - r * 1.16, r * 0.13, (0.44, 0.45, 0.46), k)
    disc(f, x, y, r * 1.08, (0.46, 0.49, 0.50), k)
    disc(f, x, y, r, (0.87, 0.93, 0.95), k)
    for j in range(20):
        q = 2 * math.pi * j / 20
        c, s = math.sin(q), -math.cos(q)
        line(f, [(x + r * 0.90 * c, y + r * 0.90 * s), (x + r * (0.74 if j % 2 == 0 else 0.82) * c, y + r * (0.74 if j % 2 == 0 else 0.82) * s)], (0.13, 0.14, 0.15), 6 if j % 2 == 0 else 3, k)
        if j % 4 == 0:
            write(f, str(round(j * turn / 20)), x + r * 0.56 * c, y + r * 0.56 * s + r * 0.09, r * 0.26, (0.13, 0.14, 0.15), k, shadow=0)
    q = 2 * math.pi * t / turn
    line(f, [(x - r * 0.18 * math.sin(q), y + r * 0.18 * math.cos(q)), (x + r * 0.84 * math.sin(q), y - r * 0.84 * math.cos(q))], RED, 9, k)
    disc(f, x, y, r * 0.06, RED, k)


FAST = 10 / 3  # what the famous video shows for one twist


def famous(T, a, b, i):
    ids = ("n1",)
    t = word("n1", "about") - 0.1
    f = reel(T, a, b, i, 20.0, g.TOO_FAST, "right")
    f = foot(f, 400, 0.84)
    left(f, "1  One twist", 160, 110, YELLOW, up(T, a), 90)
    c = ends("n1") + 0.1
    s = min(FAST, max(0.0, T - c))
    watch(f, 1640, 300, 170, s if T > c else 0.0, up(T, a + 0.2))
    if T > t:
        left(f, "Famous video: 3 seconds", 985, 124, WHITE, up(T, t))
    label(f, "Real film, 7 November 1940, at the usual speed", x=W - 60, an="r", y=1052, size=26)
    return f


def copied(T, a, b, i):
    ids = ("n2",)
    n, q = word("n2", "film") - 0.3, word("n2", "professor") - 0.25
    if T < q:
        f = dim(reel(T, a, q, i, 26.0, g.TOO_FAST, "right"), 0.45)
        if T < n:
            write(f, "TOO FAST", W / 2, 600, 230, RED, up(T, word("n2", "too") - 0.1))
            return f
        for j, (s, v, w, col) in enumerate((("Filmed at", 16, "one", WHITE), ("Copied as if at", 24, "another", YELLOW))):
            k = up(T, word("n2", w) - 0.3)
            y = 420 + 300 * j
            write(f, s, 250, y - 70, 80, col, k, "l")
            write(f, f"{v} pictures a second", 1670, y - 70, 80, col, k, "r")
            for z in range(24):
                x = 250 + 60 * z
                if z < v and k > 0:
                    on = (T * v) % v
                    box(f, x, y - 30, x + 46, y + 60, col if z < on else (0.25, 0.26, 0.28), 0.95 * k, 6)
        label(f, "D. W. Olson and others, Physics Today, November 2015", y=1040)
        return f
    f = p.dark()
    m = word("n2", "five") - 0.1
    k = up(T, q)
    watch(f, 640, 560, 330, min(5.0, 5.0 * smooth(q + 0.3, m, T)), k)
    write(f, "A stopwatch,", 1060, 440, 120, WHITE, k, "l")
    write(f, "on the day itself", 1060, 560, 120, WHITE, k, "l")
    write(f, "5 SECONDS", 1060, 740, 190, YELLOW, up(T, m), "l")
    label(f, "F. B. Farquharson counted 12 twists a minute", y=1040)
    return shoot(f, i, 0.3)


def side_by_side(T, a, b, i):
    ids = ("n3",)
    f = p.dark()
    for j, (s, speed, col, name) in enumerate((("The famous video", g.TOO_FAST, GREY, "right"), ("What it really looked like", 1.0, YELLOW, "right"))):
        q = g.reel(20.0 + T - a, speed)
        if q is None:
            q = photo(name, *TOWER[name][0])
        q = cv2.resize(q, (900, 506), interpolation=cv2.INTER_AREA)
        x = 40 + 940 * j
        f[250 : 250 + 506, x : x + 900] = q
        write(f, s, x + 450, 190, 78, col, up(T, a + 0.1 + 0.5 * j))
        write(f, ("3", "5")[j] + " seconds", x + 450, 880, 110, col, up(T, a + 0.3 + 0.5 * j))
    if not g.REEL.exists():
        write(f, MISSING, W / 2, 1040, 30, YELLOW, 0.95, face=LABEL)
    else:
        label(f, "Real film, 7 November 1940. Left as it is usually shown, right at the measured speed", y=1040)
    return shoot(f, i, 0.3)


# ---------------------------------------------------------------- number two
def beats(f, T, t0, y, long: float, col, k: float, r: float, a: float = 250, b: float = 1670, secs: float = 10.0) -> None:
    """Dots on a line, one for every push or twist, that light up as time passes."""
    line(f, [(a, y), (b, y)], (0.35, 0.36, 0.38), 5, k)
    t = T - t0
    for j in range(int(secs / long) + 1):
        x = a + (b - a) * j * long / secs
        disc(f, x, y, r * (1.35 - 0.35 * min(1.0, max(0.0, t - j * long) / 0.3)) if t >= j * long else r * 0.8, col if t >= j * long else (0.30, 0.31, 0.33), k)


def whirls(T, a, b, i):
    ids = ("w1",)
    t0 = 1.0
    f = g.tunnel("W", t0 + T - a)
    q = g.pushes("W", 0, t0 + T - a)
    f = head(foot(shoot(f, i, 0.35), 300, 0.70), 260, 0.7)
    left(f, "2  How often does the wind push?", 150, 100, YELLOW, up(T, a), 90)
    n, m, e = word("w1", "above") - 0.1, word("w1", "below") - 0.1, word("w1", "push", 1) - 0.4
    if n < T < e:
        write(f, "above", 1230, 380, 80, WHITE, up(T, n))
        write(f, "below", 1230, 760, 80, WHITE, up(T, m))
    if T > e:
        near = min((abs(t0 + T - a - s) for s in q), default=9)
        write(f, "PUSH", 640, 330, 120, YELLOW, max(0.0, 1 - near / 0.45))
    tag(f, TUNNEL, y=1052)
    return f


def count(T, a, b, i):
    ids = ("w2",)
    f = dim(g.tunnel("W", 1.0 + T - starts("w1")), 0.60)
    n = word("w2", "bridge") - 0.4
    write(f, "The wind: one push a second", 250, 330, 92, ICE, up(T, a), "l")
    beats(f, T, a, 430, 1.0, ICE, up(T, a), 26)
    write(f, "The bridge: one twist every five", 250, 660, 92, YELLOW, up(T, n), "l")
    beats(f, T, a, 760, 5.0, YELLOW, up(T, n), 40)
    label(f, "Report of 1941; Billah and Scanlan, 1991. In our simulation: 0.9 a second", y=1000)
    return shoot(f, i, 0.3)


def swings(T, a, b, i):
    """Both swings run from the first picture on; the right one stays covered until she is pushed five times as often."""
    ids = ("s1", "s2", "s3")
    t = 2.0 + T - a
    n, e = starts("s2") - 0.15, starts("s3") - 0.1
    f = np.zeros((H, W, 3), np.uint8)
    f[:, : W // 2] = g.swing(1, t)
    k = up(T, n, 0.4)
    r = g.swing(5, t)
    f[:, W // 2 :] = r if k >= 1 else dim(r, 0.82 * (1 - k))
    f[:, W // 2 - 4 : W // 2 + 4] = 12
    f = head(foot(shoot(f, i, 0.3), 260, 0.72), 230, 0.55)
    for j, (times, x) in enumerate(((1, W // 4), (5, 3 * W // 4))):
        if j and k <= 0:
            continue
        beat = g.BEAT / times
        q = (t % beat)
        if q < 0.30:
            p.arrow(f, (x - 330, 905), (x - 330 + 190 * min(1, q / 0.16), 905), YELLOW, 16, 1 - q / 0.32, 0.0, 44)
        write(f, ("1 push for each swing", "5 pushes for each swing")[j], x, 150, 76, WHITE if j else YELLOW, up(T, a) if j == 0 else k)
    if T > e:
        f = dim(f, 0.5 * up(T, e, 0.3))
        write(f, "So it wasn’t B.", W / 2, 600, 200, WHITE, up(T, e))
    tag(f, "Simulation by us: a swing with ropes of 2.5 metres. Every push is equally hard", y=1052)
    return f


# ---------------------------------------------------------------- the experiment
FASTER = 7


def _sim(s: float) -> float:
    """How far the tunnel is when the film is s seconds after letting go: one twist as it was, then seven times as fast."""
    if s < 5.2:
        return s
    x = s - 5.2
    return 5.2 + (x + (FASTER - 1) * (x - 0.5) if x > 1 else x + (FASTER - 1) / 2 * x * x)


def ready(T, a, b, i):
    ids = ("e1",)
    f = head(shoot(g.tunnel("W", 6.0 + T - a), i, 0.35), 260, 0.72)
    f = foot(f, 320, 0.78)
    left(f, "The same bridge, no rhythm", 150, 100, YELLOW, up(T, a), 90)
    for j, (w, s) in enumerate((("steady", "Steady wind: 68 km/h"), ("gusts", "No gusts"), ("rhythm", "No rhythm"))):
        left(f, s, 960, 96, WHITE, up(T, word("e1", w) - 0.12), (104, 1010, 1420)[j])
    tag(f, TUNNEL, y=1052)
    return f


def trace(f, run, now: float, x0, y0, x1, y1, col, secs: float, k: float = 1.0, most: float = 36.0) -> None:
    """The angle so far, as one line."""
    mid = (y0 + y1) / 2
    line(f, [(x0, mid), (x1, mid)], (0.32, 0.33, 0.36), 3, k)
    t = np.linspace(0, max(0.05, min(now, secs)), max(2, int(6 * min(now, secs)) * 4))
    pts = [(x0 + (x1 - x0) * s / secs, mid - (y1 - y0) / 2 * g.angle(run, s) / most) for s in t]
    line(f, pts, col, 6, k)
    disc(f, *pts[-1], 11, col, k)


def _angle(f, s: float, k: float) -> None:
    """The size of the twist and the seconds since letting go, with the whole curve beside them."""
    big = max(abs(g.angle("A", q)) for q in np.linspace(max(0, s - 5), max(0.01, s), 40))
    write(f, f"{big:.0f}°", 200, 200, 190, YELLOW, k)
    write(f, f"{max(0, s):.0f} s", 420, 200, 90, WHITE, k, "l")
    trace(f, "A", s, 700, 60, 1840, 250, YELLOW, 88.0)


def alone(T, a, b, i):
    ids = ("e2", "g1")
    let = word("e2", "let") + 0.1
    s = min(88.0, _sim(T - let)) if T > let else -(let - T)
    f = head(foot(shoot(g.tunnel("A", max(-2.9, s)), i, 0.35), 330, 0.80), 230, 0.6)
    if T > let:
        _angle(f, s, up(T, let))
        if T - let > 5.2:
            write(f, f"{FASTER} x faster", 420, 100, 60, ICE, 1.0, "l")
    n, m = word("g1", "nobodys") - 0.1, word("g1", "twists") - 0.1
    if T < let + 2.0:
        left(f, "Tilt it a little, and let go.", 985, 116, WHITE, up(T, a))
    elif n < T < m:
        left(f, "Nobody is pushing.", 985, 130, YELLOW, up(T, n))
    elif T >= m:
        left(f, "It twists more and more.", 985, 130, YELLOW, up(T, m))
    tag(f, TUNNEL, y=1052)
    return f


def itself(T, a, b, i):
    """Real speed again, so that the air can be seen rolling along the deck."""
    ids = ("h1",)
    s = 74.0 + T - a
    f = head(foot(shoot(g.tunnel("A", s), i, 0.35), 330, 0.80), 230, 0.6)
    n, m = word("h1", "when") - 0.15, word("h1", "more") - 0.25
    if T < n:
        left(f, "Steady wind. How?", 985, 130, WHITE, up(T, a))
    elif T < m:
        left(f, "The air rolls along, and pushes it further.", 985, 104, WHITE, up(T, word("h1", "air") - 0.1))
    else:
        left(f, "The more it twists, the harder it gets twisted.", 985, 100, YELLOW, up(T, m))
    tag(f, TUNNEL, y=1052)
    return f

def strip(T, a, b, i):
    ids = ("e4",)
    n = word("e4", "never") - 0.6
    f = foot(shoot(g.fan(T), i, 0.4), 330, 0.80)
    if T < n:
        left(f, "Try it: paper and a fan", 985, 120, WHITE, up(T, a))
    else:
        left(f, "The fan never changes.", 985, 120, YELLOW, up(T, n))
    tag(f, "Reconstruction, simplified", y=1052)
    return f


def rhythm(T, a, b, i):
    ids = ("e5",)
    n = word("e5", "bridge") - 0.35
    f = dim(reel(T, a, b, i, 30.0, 1.0, "left"), 0.55)
    write(f, "The wind didn’t bring the rhythm.", W / 2, 470, 120, WHITE, up(T, a))
    write(f, "THE BRIDGE DID.", W / 2, 700, 210, YELLOW, up(T, n))
    return f


# ---------------------------------------------------------------- the same wind
def open_sides(T, a, b, i):
    ids = ("f1",)
    let = ends("f1") + 0.05
    s = T - let
    f = p.dark()
    t = _calm(max(0.0, s)) if s > 0 else s
    for j, (run, name, col) in enumerate((("A", "1940: closed sides", RED), ("B", "Open sides, slots in the road", YELLOW))):
        q = g.tunnel(run, max(-2.9, t))
        q = q[30:1050, 120:1600]
        q = cv2.resize(q, (936, 645), interpolation=cv2.INTER_AREA)
        x = 16 + 952 * j
        f[170 : 170 + 645, x : x + 936] = q
        write(f, name, x + 468, 130, 74, WHITE, up(T, a if j == 0 else word("f1", "open") - 0.1))
        if s > 0:
            big = max(abs(g.angle(run, z)) for z in np.linspace(max(0, t - 5), max(0.01, t), 40))
            write(f, f"{big:.0f}°", x + 468, 965, 150, col, 1.0)
    tag(f, "Simulation by us, simplified: the same steady wind, 68 km/h, and the same start. 9 x faster", y=1045)
    return shoot(f, i, 0.3)


def _calm(s: float) -> float:
    return s if s < 1.2 else 1.2 + (s - 1.2) * 9.0


def stands(T, a, b, i):
    ids = ("f2",)
    f = foot(shoot(g.tunnel("B", 20.0 + T - a), i, 0.35), 340, 0.80)
    left(f, "The bridge of 1950 still stands.", 985, 124, YELLOW, up(T, a))
    tag(f, TUNNEL, y=1052)
    return f


def cure(T, a, b, i):
    ids = ("f3",)
    n, m = word("f3", "professor") - 0.1, word("f3", "five") - 0.15
    f = foot(shoot(photo("wave", *drift(T, a, b, (560, 640, 1000), (640, 560, 1180))), i), 470, 0.88)
    if T < n:
        left(f, "And the cure?", 880, 120, WHITE, up(T, a))
        left(f, "HOLES IN THE SIDES", 1000, 130, YELLOW, up(T, word("f3", "holes") - 0.1))
    elif T < m:
        left(f, "2 November: tests finished", 985, 122, WHITE, up(T, n))
    else:
        left(f, "7 November: gone", 985, 150, RED, up(T, m))
    label(f, "Real film, 7 November 1940. Washington State Department of Transportation", x=W - 60, an="r", y=1052, size=26)
    return f


# ---------------------------------------------------------------- the lesson
def survived(T, a, b, i):
    ids = ("x1",)
    n = word("x1", "famous") - 0.4
    f = foot(reel(T, a, b, i, 34.0, 1.0, "right"), 440, 0.86)
    left(f, "It sounds right.", 890, 120, WHITE, up(T, word("x1", "sounds") - 0.15))
    left(f, "And there’s a famous video.", 1005, 120, WHITE, up(T, n))
    return f


def number(T, a, b, i):
    ids = ("x2",)
    f = dim(g.tunnel("A", 60.0 + T - a), 0.55)
    n = word("x2", "number") - 0.5
    write(f, "Ask for the one number", W / 2, 480, 150, WHITE, up(T, n))
    write(f, "THAT HAS TO FIT.", W / 2, 680, 200, YELLOW, up(T, word("x2", "fit") - 0.35))
    tag(f, TUNNEL, y=1052)
    return shoot(f, i, 0.35)


def look_up(T, a, b, i):
    ids = ("y1",)
    f = foot(shoot(photo("runner", *drift(T, a, b, (612, 560, 1180), (612, 600, 900))), i), 330, 0.80) if T < ends("y1") + 0.2 else dim(shoot(photo("runner", *drift(T, a, b, (612, 560, 1180), (612, 600, 900))), i), 0.55)
    if T < ends("y1") + 0.4:
        left(f, "What does YOUR physics book say?", 985, 112, YELLOW, up(T, word("y1", "your") - 0.2))
        label(f, "Real film, 7 November 1940: Howard Clifford, photographer, gets off the bridge. University of Washington Libraries", x=W - 60, an="r", y=1052, size=26)
    return f


SHOTS = [
    ("o1", 0.08, tears), ("c1", 0.15, choice), ("v1", 0.12, book), ("e1", 0.15, ready), ("e2", 0.12, alone), ("v2", 0.20, numbers),
    ("n1", 0.20, famous), ("n2", 0.12, copied), ("n3", 0.15, side_by_side), ("w1", 0.30, whirls), ("w2", 0.15, count), ("s1", 0.25, swings),
    ("h1", 0.20, itself), ("e4", 0.25, strip), ("e5", 0.25, rhythm), ("r1", 0.30, across), ("r3", 0.15, queue), ("t1", 0.25, twist), ("t2", 0.20, crawled),
    ("f3", 0.35, cure), ("f1", 0.25, open_sides), ("f2", 0.12, stands), ("x1", 0.25, survived), ("x2", 0.12, number), ("y1", 0.35, look_up),
]
