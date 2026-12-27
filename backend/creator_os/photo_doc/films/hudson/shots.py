"""The Hudson film, shot by shot. T is the time in the shot, a and b its beginning and end, i the number of the picture.

From the thud to "time's up" there is only one place, the captain's seat, and the clock in its panel is in every picture. Nothing points at it, and
nothing hides it: the words stay on the left. The recording's words come at their own second. What the viewer must not get is a hint about time."""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from ... import album, kit
from ...kit import ends, starts, word
from ..tricks import panel as p
from ..tricks.panel import GREY, LABEL, RED, WHITE, YELLOW, box, cap, dim, ease, film, foot, label, ring, tag, write
from . import board as g
from . import script
from . import seat as s_
from .board import DITCH, LGA, STRIKE, TEB, Cam, Sky, above, along, between, cross, drift, flight, flown, named, part, photo, plane, runway, share, tick, trace
from .seat import CAPTAIN, TOWER, WIDE, seat, said

W, H = kit.W, kit.H
TAIL = 9.0  # room for YouTube's end screen
BASED_ON = (p, g, s_, album)
MADE = "Reconstruction: a real A320 cockpit, but another plane. View and instruments added by us"  # it doesn't say "clock": nothing may point at it
RECORD = "Reconstruction. Real words at their real second: cockpit voice recorder, report AAR-10/03"
MAP = "Drawn by us, simplified. Satellite picture: Antti Lipponen, Sentinel-2, 2017. Words: cockpit voice recorder"
RIVER = "Real photograph: Greg Lam Pak Ng, 15 January 2009"


def up(T, t, long=0.16) -> float:
    return ease(t, t + long, T)


def smooth(a: float, b: float, T: float) -> float:
    return s_.smoothly(a, b, T)


def left(f, s, y, size, col=WHITE, k=1.0, x=104) -> None:
    write(f, s, x, y, size, col, min(1.0, k), "l", 0.96 + 0.04 * min(1.0, k))


def corner(f: np.ndarray, k: float = 0.80) -> np.ndarray:
    """The lower left, darker, so that words can stand on the panel. The clock is on the other side."""
    f[:] = (f * _corner(k)).astype(np.uint8)
    return f


@lru_cache(4)
def _corner(k: float) -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.clip((y - 600) / 330, 0, 1) * np.clip((1240 - x) / 420, 0, 1)
    return (1 - k * a)[..., None]


def head(f: np.ndarray, high: int = 330, k: float = 0.72) -> np.ndarray:
    """The upper edge of a bright picture, darkened so that words can be read on it."""
    f[:high] = (f[:high] * (1 - k * np.linspace(1, 0, high, dtype=np.float32)[:, None, None] ** 1.2)).astype(np.uint8)
    return f


def since(T: float) -> float:
    """Seconds since the birds hit, in the film's own time. "o3" ends with his word for them."""
    return T - (ends("o3") + script.THUD)


def recorded(f, t: float) -> None:
    """What was said in the real cockpit at this second."""
    now = said(t)
    if now:
        who, words, k = now
        rows = words.split("|")
        left(f, who, 990 - 98 * len(rows), 50, GREY, k)
        for j, x in enumerate(rows):
            left(f, x, 992 - 98 * (len(rows) - 1 - j), 104 if len(rows) == 1 else 92, WHITE, k)


# ---------------------------------------------------------------- in his seat
def first(T, a, b, i):
    ids = ("o1", "o3")
    t = word("o1", "its") - 0.12
    if T < t:
        f = foot(film(photo("n106us", *drift(T, a, t, (735, 415, 1130), (735, 418, 1000))), i, 0.5), 470, 0.88)
        left(f, "You’re the CAPTAIN", 870, 150, YELLOW)
        left(f, "of this plane.", 1000, 130, WHITE)
        label(f, "Real photograph: this very plane, N106US, 2008. Photo: Charles", x=W - 100, an="r", y=1040, size=27)
        return f
    n, m = word("o1", "youve") - 0.12, word("o1", "with") - 0.12
    f = corner(film(seat(since(T), i, between(T, [(0, 1, Cam(1500, 860, 0.70)), (t, b - t + 1, Cam(1440, 830, 0.74))])), i, 0.45))
    if T < n:
        left(f, "15 January 2009, New York", 990, 110, WHITE, up(T, t + 0.05))
    elif T < m:
        left(f, "You’ve just taken off.", 990, 116, WHITE, up(T, n))
    else:
        left(f, "150 passengers", 990, 130, YELLOW, up(T, m))
    tag(f, MADE, y=1052)
    return f


def river(T, a, b, i):
    ids = ("o2", "o3")
    q = word("o2", "what") - 0.15
    f = corner(film(seat(since(T), i, between(T, [(0, 1, Cam(1440, 830, 0.74)), (0.0, 1.8, Cam(960, 640, 1.02)), (2.0, b, Cam(930, 620, 1.10))])), i, 0.45), 0.86)
    if T < q:
        cap(f, T, starts("o2") - 0.05, q, "The Hudson River is on your left.", 985, 104, x=104, an="l")
    else:
        left(f, "THE REAL CAPTAIN, 15:26:37", 790, 50, GREY, up(T, q))
        left(f, "“...what a view", 900, 120, YELLOW, up(T, q))
        left(f, "of the Hudson today.”", 1014, 120, YELLOW, up(T, q + 0.1))
    tag(f, "Real words: cockpit voice recorder. " + MADE, y=1064, size=22)
    return f


def birds(T, a, b, i):
    """His word, the birds, the blow, and two seconds in which nobody explains anything."""
    ids = ("o3",)
    t, w = since(T), word("o3", "birds") - 0.05
    cam = between(T, [(0, 1, Cam(1180, 760, 0.86)), (0.0, w - 0.3, WIDE)])
    f = seat(t, i, cam)
    if -1.5 < t < 0.02:  # they come at 110 metres a second
        away = max(1.6, -t * 110 + 1.6)
        view = cam.view(*s_.shake(t))
        q = 1 / away
        for u, v, beat in g.FLOCK:
            x, y = p.seen(view, (g.CU + 40 + g.F * u * 15 * q, 470 + g.F * (v * 9 - 0.4) * q))
            if y < 900 * view[1, 1] + view[1, 2] - 6:
                g.goose(f, x, y, g.F * 0.85 * q * view[0, 0], T * 26 + beat * 9)
        glass = cv2.warpAffine(g._glass(), np.float32(view[:2]), (W, H)) > 128
        plain = g.cockpit(cam, s_.eye(t), s_.state(t), i, s_.shake(t))
        f = np.where(glass[..., None], f, plain)
    f = corner(film(f, i, 0.45))
    if T < w:
        left(f, "Half a minute later:", 990, 116, WHITE, up(T, starts("o3")))
    elif t < 1.5:
        left(f, "“Birds.”", 1000, 230, YELLOW, up(T, w, 0.10))
    recorded(f, t)
    tag(f, RECORD if t > 0.3 else MADE, y=1056)
    return f


# ---------------------------------------------------------------- 35 seconds
DIALS = Cam(1640, 1560, 1.28)  # both engine dials, and the clock


def power(T, a, b, i):
    ids = ("e1", "o3")
    t = since(T)
    cam = between(T, [(0, 1, WIDE), (0.25, 1.7, DIALS), (2.0, b, Cam(1650, 1560, 1.32))])
    f = corner(film(seat(t, i, cam), i, 0.45), 0.72)
    k = up(T, word("e1", "both") - 0.1, 0.3)
    view = cam.view(*s_.shake(t))
    for q, s in zip(g.DIALS, ("ENGINE 1", "ENGINE 2")):
        x, y = p.seen(view, q)
        write(f, s, x, y - 92, 50, YELLOW, k)
    recorded(f, t)
    tag(f, RECORD, y=1056)
    return f


def again(T, a, b, i):
    ids = ("e2", "o3")
    t = since(T)
    cam = between(T, [(0, 1, Cam(1650, 1560, 1.32)), (0.0, b, Cam(1665, 1562, 1.40))])
    f = corner(film(seat(t, i, cam), i, 0.45), 0.72)
    view = cam.view(*s_.shake(t))
    for q, s in zip(g.DIALS, ("ENGINE 1", "ENGINE 2")):
        x, y = p.seen(view, q)
        write(f, s, x, y - 98, 53, YELLOW)
    recorded(f, t)
    tag(f, RECORD, y=1056)
    return f


def controls(T, a, b, i):
    ids = ("e3", "o3")
    cam = between(T, [(0, 1, Cam(1665, 1562, 1.40)), (0.0, 1.5, WIDE), (1.6, b, Cam(1510, 1040, 0.69))])
    t = since(T)
    f = corner(film(seat(t, i, cam), i, 0.45))
    recorded(f, t)
    if said(t) is None and T > word("e3", "written") - 0.2:
        left(f, "THE CHECKLIST", 898, 50, GREY)
        left(f, "For planes much higher up", 992, 104, WHITE)
    tag(f, RECORD, y=1056)
    return f


def radio(T, a, b, i):
    ids = ("e4", "o3")
    cam = between(T, [(0, 1, Cam(1510, 1040, 0.69)), (0.0, b, Cam(1490, 1055, 0.72))])
    t = since(T)
    f = corner(film(seat(t, i, cam), i, 0.45))
    h, d = word("e4", "three") - 0.12, word("e4", "only") - 0.15
    if T < h:
        recorded(f, t)
    elif T < d:
        left(f, "3,000 feet", 990, 170, WHITE, up(T, h))
    else:
        left(f, "Only down.", 990, 170, YELLOW, up(T, d))
    tag(f, RECORD, y=1056)
    return f


CHOICES = (("laguardia", "LAGUARDIA", "behind you"), ("teterboro", "TETERBORO", "in New Jersey"), ("river", "THE RIVER", "below you"))


def choices(f, T, ids_times, y=210, al=1.0, marks=(None, None, None), high=1.0) -> None:
    """The three places to land, side by side in front of the sky."""
    for j, ((_, name, where), t) in enumerate(zip(CHOICES, ids_times)):
        k = up(T, t) * al
        if k <= 0.01:
            continue
        x = W * (0.19 + 0.31 * j)
        box(f, x - 262, y - 104, x + 262, y + 98, (0.10, 0.08, 0.06), 0.80 * k, 22, YELLOW if marks[j] is None else None, 5)
        write(f, "ABC"[j], x - 206, y + 38, 128, YELLOW, k)
        write(f, name, x - 142, y + 4, 80, WHITE, k, "l")
        write(f, where, x - 142, y + 64, 50, GREY, k, "l")


def where(T, a, b, i):
    """The question. The bar tells how long the viewer has; the clock goes on by itself."""
    ids = ("d1", "o3", "r1")
    cam = between(T, [(0, 1, Cam(1490, 1055, 0.72)), (0.0, b, Cam(1500, 1040, 0.70))])
    f = corner(film(seat(since(T), i, cam), i, 0.45))
    choices(f, T, [word("d1", w) - 0.12 for w, *_ in CHOICES])
    left(f, "WHERE DO YOU LAND?", 960, 132, YELLOW, up(T, starts("d1") - 0.02))
    e = ends("d1") + 0.15
    if T > e:
        k = max(0.0, 1 - (T - e) / (b - e))
        box(f, 104, 1000, 104 + 900 * k, 1016, YELLOW, 1.0, 7)
    tag(f, MADE, y=1056)
    return f


def over(T, a, b, i):
    ids = ("r1", "o3")
    k = word("r1", "keep") - 0.1
    f = seat(since(T), i, Cam(1500, 1040, 0.70), 1.0)
    f = dim(film(f, i, 0.45), 0.62 * up(T, 0.0, 0.35))
    x, y = g.clock_at(Cam(1500, 1040, 0.70))
    g.digits(f, "00 35", x, y, 33 * 0.70, g.LIT)
    if T < k:
        write(f, "TIME’S UP.", W / 2, 600, 260, YELLOW, up(T, starts("r1") - 0.02, 0.08))
    else:
        write(f, "Keep your answer.", W / 2, 560, 190, WHITE, up(T, k))
        write(f, "We’ll need it later.", W / 2, 690, 110, GREY, up(T, word("r1", "because") - 0.1))
    tag(f, MADE, y=1056)
    return f


# ---------------------------------------------------------------- what he did
def chart(T, i, cam: Sky, t: float, light=0.70, size=30.0) -> np.ndarray:
    """New York from above, the way of the plane so far, and the plane, t seconds after the birds."""
    f = above(cam, light)
    line, k0 = flown()
    k = share(t)
    trace(f, cam, part(line, 0.0, min(k, k0)), WHITE, 5, 0.75)
    if k > k0 + 0.002:
        trace(f, cam, part(line, k0, k), YELLOW, 7)
    x, y = cam.at(STRIKE)
    ring(f, x, y, 24, RED, 6)
    q, h = along(line, k)
    x, y = cam.at(q)
    plane(f, x, y, size, h)
    return f


def heard(f, T, who: str, when: str, words: str, t: float, y: float, size: float, col=WHITE) -> None:
    """One line from the radio, with its real time."""
    k = up(T, t)
    if k > 0:
        write(f, f"{who}, {when}", 104, y - size * 0.92, 44, GREY, k, "l")
        left(f, words, y, size, col, k)


def _strip(f, cam, name: str, k: float, no: float, home=LGA, dx=0.0, dy=0.0) -> None:
    """A runway that the controller offers, its number, and the cross when the answer is no."""
    if k <= 0:
        return
    q = home[name]
    runway(f, cam, q, k, g.GREEN if no <= 0 else (0.62, 0.62, 0.66), 11)
    x, y = cam.at(q[0])
    write(f, name, x + dx, y + dy, 66, g.GREEN if no <= 0 else GREY, k)
    if no > 0:
        x, y = cam.at(((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2))
        cross(f, x, y, 26, no, wide=10)


TALK = Sky(1900, 1361, 2600)  # both airports, the whole way, and room for the words below


def _home(f, cam, k: float = 1.0, k2: float = 0.0) -> None:
    named(f, cam, LGA["31"][0], "LaGuardia", 62, 26, -34, k, an="l")
    named(f, cam, (1068, 866), "Teterboro", 62, -20, -92, k2)


def back(T, a, b, i):
    ids = ("a1",)
    o, n = word("a1", "so") - 0.1, word("a1", "were") - 0.15
    m = word("a1", "may") - 0.25
    cam = flight(T, [(0, 1, Sky(2120, 1200, 2150)), (0.0, o + 0.4, TALK)])
    f = foot(chart(T, i, cam, np.interp(T, (0, o, n, b), (22, 40, 59, 66))), 420, 0.88)
    q = along(flown()[0], share(np.interp(T, (0, o), (22, 40))))[0]
    k = up(T, word("a1", "back") - 0.1, 0.5) * (1 - up(T, o + 0.4, 0.4))
    if k > 0:
        p.arrow(f, cam.at(q), cam.at((2330, 1430)), WHITE, 8, k, -0.42)
    _home(f, cam, up(T, word("a1", "laguardia") - 0.2))
    _strip(f, cam, "13", up(T, word("a1", "runway") - 0.1), up(T, n + 0.35), dx=-40, dy=2)
    if T < n:
        heard(f, T, TOWER, "15:28:05", "“...do you want to try to land runway one three?”", word("a1", "offered") - 0.1, 985, 82)
    else:
        heard(f, T, CAPTAIN, "15:28:10", "“we’re unable.”" if T < m else "“we may end up in the Hudson.”", n if T < m else m, 985, 118, YELLOW)
    tag(f, MAP, y=1048)
    return film(f, i, 0.4)


def others(T, a, b, i):
    ids = ("a2",)
    u, o, n = word("a2", "unable") - 0.12, word("a2", "then") - 0.12, word("a2", "im") - 0.12
    cam = flight(T, [(0, 1, TALK), (0.0, b, Sky(1870, 1361, 2560))])
    f = foot(chart(T, i, cam, np.interp(T, (0, u, o, n, b), (78, 84, 94, 99, 106))), 420, 0.88)
    _home(f, cam)
    _strip(f, cam, "13", 1 if T < word("a2", "runway") - 0.1 else 0, 1, dx=-40, dy=2)
    _strip(f, cam, "31", up(T, word("a2", "runway") - 0.1) if T < word("a2", "runway", 1) - 0.1 else 0, up(T, u + 0.1), dx=40, dy=44)
    _strip(f, cam, "4", up(T, word("a2", "runway", 1) - 0.1), up(T, n + 0.5), dx=-36, dy=52)
    if T < u:
        heard(f, T, TOWER, "15:28:31", "“...its gonna be left traffic for runway three one.”", starts("a2"), 985, 82)
    elif T < o:
        heard(f, T, CAPTAIN, "15:28:35", "“unable.”", u, 985, 118, YELLOW)
    elif T < n:
        heard(f, T, TOWER, "15:28:46", "“...runway four’s available...”", o, 985, 92)
    else:
        heard(f, T, CAPTAIN, "15:28:50", "“I’m not sure we can make any runway.”", n, 985, 112, YELLOW)
    tag(f, MAP, y=1048)
    return film(f, i, 0.4)


def teterboro(T, a, b, i):
    ids = ("a3",)
    n, w, h = word("a3", "we") - 0.12, word("a3", "which") - 0.12, word("a3", "were") - 0.12
    cam = flight(T, [(0, 1, Sky(1870, 1361, 2560)), (0.0, 2.0, Sky(1640, 1270, 2240)), (2.0, b, Sky(1600, 1270, 2180))])
    f = foot(chart(T, i, cam, np.interp(T, (0, n, w, h, b), (124, 134, 135.5, 137, 141))), 420, 0.88)
    _home(f, cam, 1 - up(T, 0.4, 0.4), up(T, word("a3", "teterboro") - 0.15))
    _strip(f, cam, "1", up(T, word("a3", "teterboro") + 0.3), up(T, n + 0.3), TEB, dx=36, dy=44)
    if T < n:
        heard(f, T, TOWER, "15:29:21", "“...you can land runway one at Teterboro.”", starts("a3"), 985, 92)
    elif T < w:
        heard(f, T, CAPTAIN, "15:29:25", "“we can’t do it.”", n, 985, 118, YELLOW)
    elif T < h:
        heard(f, T, TOWER, "15:29:27", "“kay which runway would you like at Teterboro?”", w, 985, 88)
    else:
        heard(f, T, CAPTAIN, "15:29:28", "“we’re gonna be in the Hudson.”", h, 985, 124, YELLOW)
    tag(f, MAP, y=1048)
    return film(f, i, 0.4)


def silence(T, a, b, i):
    ids = ("a4",)
    n = word("a4", "there") - 0.1
    cam = flight(T, [(0, 1, Sky(1600, 1270, 2180)), (0.0, b, Sky(1580, 1400, 1700))])
    f = foot(chart(T, i, cam, np.interp(T, (0, b), (142, 176)), 0.70 - 0.18 * ease(n, n + 1.0, T)), 420, 0.88)
    if T < n:
        heard(f, T, TOWER, "15:29:33", "“I’m sorry say again Cactus?”", starts("a4") - 0.05, 985, 112)
    else:
        p.line(f, [(104, 940), (104 + 1200 * ease(n, n + 2.4, T), 940)], GREY, 4, 0.9)
        left(f, "No answer.", 912, 124, WHITE, up(T, n + 0.2))
    tag(f, MAP, y=1048)
    return film(f, i, 0.4)


# ---------------------------------------------------------------- the river
def down(T, a, b, i):
    ids = ("t1",)
    c = word("t1", "this") - 0.15
    if T < c:
        cam = flight(T, [(0, 1, Sky(1560, 1270, 1400)), (0.0, c, Sky(1490, 1440, 900))])
        t = np.interp(T, (0, c - 0.5), (180, 212))
        f = foot(chart(T, i, cam, t, 0.74, 42), 420, 0.88)
        x, y = cam.at(DITCH)
        for j in range(2):
            k = ease(c - 0.55 + 0.25 * j, c + 0.6 + 0.25 * j, T)
            if 0 < k < 1:
                cv2.circle(f, (round(x), round(y)), round(30 + 190 * k), [255 * (1 - k) + 60 * k] * 3, 5, cv2.LINE_AA)
        cap(f, T, starts("t1") - 0.05, 99, "3½ minutes after the birds", 985, 120, x=104, an="l")
        tag(f, "Drawn by us, simplified. Satellite picture: Antti Lipponen, Sentinel-2, 2017", y=1048)
        return film(f, i, 0.4)
    one, two = (735, 440, 1400), (735, 452, 640)
    f = foot(film(photo("alone", *drift(T, c, b, one, two)), i, 0.5), 200, 0.70)
    label(f, RIVER + ", 15:31:21", x=W - 100, an="r", y=1040, size=28)
    return f


def wings(T, a, b, i):
    ids = ("t2",)
    w, c, r = word("t2", "water") - 0.12, word("t2", "climbed") - 0.12, word("t2", "rafts") - 0.12
    f = foot(film(photo("wings", *drift(T, a, b, (650, 430, 1420), (640, 445, 1080))), i, 0.5), 430, 0.86)
    cap(f, T, starts("t2") - 0.05, w, "It was January.", 985, 120, x=104, an="l")
    cap(f, T, w, c, "The water: 5 °C, 41 °F", 985, 130, YELLOW, x=104, an="l")
    cap(f, T, c, 99, "They climbed out and waited.", 985, 120, x=104, an="l")
    label(f, RIVER + ", 15:32", x=W - 100, an="r", y=1044, size=28)
    return f


def ferry(T, a, b, i):
    ids = ("t3",)
    n = word("t3", "the") - 0.12
    f = foot(film(photo("ferry", *drift(T, a, b, (700, 430, 1300), (720, 430, 1440))), i, 0.5), 430, 0.86)
    cap(f, T, starts("t3") - 0.05, n, "They didn’t have to wait for long.", 985, 112, x=104, an="l")
    cap(f, T, n, 99, "The first ferry: within 3 minutes", 985, 124, YELLOW, x=104, an="l")
    label(f, RIVER + ", 15:34", x=W - 100, an="r", y=1044, size=28)
    return f


def everybody(T, a, b, i):
    ids = ("t4",)
    n = word("t4", "all") - 0.12
    f = dim(film(photo("ferries", *drift(T, a, b, (735, 400, 1440), (735, 400, 1180))), i, 0.5), 0.16 + 0.12 * up(T, n, 0.6))
    f = foot(f, 460, 0.80)
    if T < n:
        write(f, "155 people", W / 2, 940, 230, WHITE, up(T, starts("t4") - 0.05))
    else:
        write(f, "All of them lived.", W / 2, 940, 230, YELLOW, up(T, n, 0.3))
    label(f, RIVER + ", 15:44", x=W - 100, an="r", y=1044, size=28)
    return f


def names(T, a, b, i):
    ids = ("t5",)
    n = word("t5", "and") - 0.12
    f = foot(film(photo("n106us", *drift(T, a, b, (560, 420, 760), (520, 420, 640))), i, 0.5), 560, 0.92)
    left(f, "CAPTAIN", 762, 48, GREY, up(T, starts("t5") - 0.05))
    left(f, "Chesley Sullenberger", 862, 116, WHITE, up(T, starts("t5") - 0.05))
    left(f, "FIRST OFFICER", 934, 48, GREY, up(T, n))
    left(f, "Jeffrey Skiles", 1034, 116, WHITE, up(T, n))
    label(f, "Real photograph: N106US, 2008. Photo: Charles", x=W - 100, an="r", y=1040, size=27)
    return f


# ---------------------------------------------------------------- the simulator
def ask(T, a, b, i):
    ids = ("s1",)
    n, q = word("s1", "but") - 0.15, word("s1", "did") - 0.12
    if T < n + 1.6:
        f = foot(film(photo("engine", *drift(T, a, n + 1.6, (670, 440, 1340), (760, 430, 1120))), i, 0.5), 430, 0.86)
        cap(f, T, starts("s1") - 0.05, n, "The story could end here.", 985, 120, x=104, an="l")
        label(f, "Real photograph: one of its engines, 23 January 2009. LaDonna Davis, US Army Corps of Engineers", x=W - 100, an="r", y=1040, size=27)
        return f
    t0 = n + 1.6
    f = head(foot(film(photo("feather", *drift(T, t0, b, (474, 700, 940), (490, 850, 800))), i, 0.5), 460, 0.90), 260, 0.4)
    cap(f, T, q, 99, "Did it have to be the river?", 985, 140, YELLOW, x=104, an="l")
    label(f, "Real photograph: a feather from its left engine, January 2009. NTSB", x=W - 100, an="r", y=1044, size=27)
    return f


SAME = (("same", "the same plane"), ("same", "the same weather"), ("same", "the same place"))


def simulator(T, a, b, i):
    ids = ("s2", "o3")
    n = word("s2", "and", 1) - 0.12
    if T < n:
        t = -9.0 + 0.7 * T
        f = seat(t, i, between(T, [(0, 1, Cam(1540, 900, 0.64)), (0, n, Cam(1540, 880, 0.70))]))
        f = corner(film(f, i, 0.5), 0.86)
        left(f, "THE SIMULATOR", 760, 120, YELLOW, up(T, word("s2", "simulator") - 0.2))
        for j, s in enumerate(("Same plane", "Same weather", "Same place in the sky")):
            k = up(T, word("s2", "same", j) - 0.1)
            tick(f, 128, 836 + 76 * j, 20, k, g.GREEN, 8)
            left(f, s, 856 + 76 * j, 72, WHITE, k, 172)
        tag(f, "Reconstruction. The real simulator: Airbus, Toulouse, 14 to 16 April 2009", y=1056)
        return f
    cam = flight(T, [(0, 1, Sky(2060, 1010, 2300)), (n, b - n, Sky(1900, 1080, 2560))])
    f = foot(above(cam, 0.70), 420, 0.86)
    k = up(T, word("s2", "runway") - 0.5, 0.4)
    for home, n_ in ((LGA, "13"), (LGA, "22"), (TEB, "19")):
        runway(f, cam, home[n_], k, g.GREEN, 10)
    named(f, cam, (2370, 1496), "LaGuardia", 60, 0, 124, 1)
    named(f, cam, (1068, 866), "Teterboro", 60, 0, -120, 1)
    x, y = cam.at(STRIKE)
    ring(f, x, y, 26, RED, 7)
    plane(f, x, y, 32, 342)
    left(f, "“Reach a runway.”".replace("“", "").replace("”", ""), 990, 130, YELLOW, up(T, word("s2", "reach") - 0.15))
    tag(f, "Drawn by us, simplified. Satellite picture: Antti Lipponen, Sentinel-2, 2017", y=1048)
    return film(f, i, 0.4)


ALL = Sky(1880, 1090, 2600)


def _score(f, got: list[bool | None], y=968, x0=104, step=72, al=1.0) -> None:
    """A small plane for every attempt: green if it landed."""
    for j, x in enumerate(got):
        col = (0.40, 0.40, 0.42) if x is None else g.GREEN if x else RED
        plane(f, x0 + 30 + step * j, y, 30, 0, col, al)


def attempts(T, a, b, i):
    """All fifteen, one after the other: which runway, and whether it was reached, are the report's."""
    ids = ("s3", "s4")
    t0, each, long = 0.55, (starts("s4") - 0.35 - 1.5 - 0.55) / 14, 1.5
    f = foot(above(ALL, 0.62), 420, 0.90)
    for home, n in ((LGA, "13"), (LGA, "22"), (TEB, "19")):
        runway(f, ALL, home[n], 1, WHITE, 8)
    named(f, ALL, (2370, 1496), "LaGuardia", 56, 0, 116, 1)
    named(f, ALL, (1068, 866), "Teterboro", 56, 60, 170, 1)
    got: list[bool | None] = []
    for j, (line, ok, _) in enumerate(g.tries()):
        k = (T - t0 - each * j) / long
        got.append(None if k < 1 else ok)
        if k <= 0:
            continue
        k = min(k, 1.0)
        col = WHITE if k < 1 else g.GREEN if ok else RED
        trace(f, ALL, part(line, 0, k), col, 5 if k < 1 else 4, 1.0 if k < 1 else 0.75)
        q, h = along(line, k)
        x, y = ALL.at(q)
        if k < 1:
            plane(f, x, y, 22, h)
        elif not ok:
            cross(f, x, y, 13, 1, RED, 7)
    x, y = ALL.at(STRIKE)
    ring(f, x, y, 24, YELLOW, 6)
    write(f, "The 15 attempts that counted", 104, 900, 64, WHITE, 1, "l")
    _score(f, got)
    tag(f, "Runways and results: accident report, page 50. The flight paths are drawn by us. 20 were flown, 5 thrown out for bad data", y=1050)
    return film(f, i, 0.35)


def eight(T, a, b, i):
    ids = ("s4",)
    f = above(ALL, 0.62)
    for line, ok, _ in g.tries():
        trace(f, ALL, line, g.GREEN if ok else RED, 4, 0.75 if ok else 0.35)
    f = dim(f, 0.45 * up(T, 0.05, 0.4))
    m = word("s4", "thats") - 0.12
    write(f, "8 of 15", W / 2, 560, 330, YELLOW, up(T, starts("s4") - 0.05))
    write(f, "landed safely on a runway." if T < m else "That’s more than half.", W / 2, 700, 110, WHITE, up(T, m if T >= m else word("s4", "landed") - 0.1))
    f = foot(f, 300, 0.6)
    _score(f, sorted((ok for _, ok, _ in g.tries()), reverse=True), 860, W / 2 - 36 * 15 + 6, 72)
    tag(f, "Accident report AAR-10/03, page 50", y=1050)
    return film(f, i, 0.35)


# ---------------------------------------------------------------- the judge
def judge(T, a, b, i):
    ids = ("u1", "v1")
    q, e = word("u1", "was") - 0.12, ends("u1") + 0.2
    f = dim(film(photo("wings", *drift(T, a, b, (650, 430, 1300), (640, 440, 1120))), i, 0.5), 0.40)
    if T < q:
        write(f, "You’re the JUDGE.", W / 2, 520, 220, WHITE, up(T, starts("u1") - 0.05))
    else:
        write(f, "Was the captain", W / 2, 350, 180, WHITE, up(T, q))
        write(f, "WRONG?", W / 2, 620, 280, YELLOW, up(T, word("u1", "wrong") - 0.12))
    if T > e:
        for x, s in ((W * 0.36, "YES"), (W * 0.64, "NO")):
            box(f, x - 170, 730, x + 170, 890, (0.10, 0.08, 0.06), 0.75, 24, WHITE, 5)
            write(f, s, x, 850, 130, WHITE)
        k = max(0.0, 1 - (T - e) / (b - 0.35 - e))
        box(f, W / 2 - 450 * k, 960, W / 2 + 450 * k + 1, 974, YELLOW, 1.0, 6)
    label(f, RIVER, y=1046, size=27)
    return f


# ---------------------------------------------------------------- what the simulator left out
@lru_cache(12)
def sheet(name: str, crop: tuple[int, int, int, int], wide: int) -> np.ndarray:
    """A piece of a page, as printed: a little warmer than a screen."""
    x0, y0, x1, y1 = crop
    im = g.album.levels(name)[0][y0:y1, x0:x1]
    k = wide / (x1 - x0)
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    n = cv2.GaussianBlur(np.random.default_rng(5).standard_normal(im.shape[:2]).astype(np.float32), (0, 0), 1.2) * 0.016
    return np.clip((1 - (1 - im) * 0.96) * np.float32([0.84, 0.92, 0.95]) + n[..., None], 0, 1)


def quote(f, name, crop, marks, y, al=1.0, turn=0.0, to=None, near=0.0) -> None:
    """A piece of a page with its important words marked, all of it across the frame at first. Then the camera goes `near` (0 to 1) to the point `to`.
    `marks`: (x0, y0, x1, y1, how far). All places in pixels of the capture."""
    wide = 2700
    k = wide / (crop[2] - crop[0])
    m = [((u0 - crop[0]) * k, (v0 - crop[1]) * k, (u1 - crop[0]) * k, (v1 - crop[1]) * k, q) for u0, v0, u1, v1, q in marks]
    far = 1740 / wide
    s = far * (1.0 / far) ** near
    x = W / 2
    if to:
        x -= near * s * (to[0] - (crop[0] + crop[2]) / 2) * k
        y -= near * s * (to[1] - (crop[1] + crop[3]) / 2) * k
    p.paper(f, sheet(name, crop, wide), x, y, m, turn, al, s)


PAGE = "Real page: accident report NTSB/AAR-10/03, page 50"


def briefed(T, a, b, i):
    ids = ("v1",)
    n, w = word("v1", "page") - 0.3, word("v1", "fully") - 0.1
    f = p.desk()
    k = ease(0.0, 0.4, T)
    quote(f, "page50", (30, 14, 1380, 224), [(376, 34, 778, 70, ease(w, w + 0.6, T))], 390 + 40 * (1 - k), k, -0.4, (640, 60), smooth(w - 0.9, w + 0.7, T))
    cap(f, T, n, w, "Page 50 of the accident report", 985, 110)
    cap(f, T, w, 99, "“FULLY BRIEFED”", 960, 190, YELLOW)
    label(f, PAGE, y=1040, size=28)
    return film(f, i, 0.4)


def knew(T, a, b, i):
    ids = ("v2",)
    m, n = word("v2", "and") - 0.12, word("v2", "so") - 0.12
    f = p.desk()
    k = ease(-0.1, 0.3, T)
    im = word("v2", "immediately") - 0.2
    quote(f, "page50", (30, 608, 1380, 852), [(798, 650, 996, 684, ease(im, im + 0.45, T))], 390 + 30 * (1 - k), k, 0.3, (800, 690), smooth(n - 0.2, im + 0.5, T))
    cap(f, T, starts("v2") - 0.05, m, "They knew that the engines would stop.", 960, 118)
    cap(f, T, m, n, "They knew what they had to do.", 960, 118)
    cap(f, T, n, 99, "“AN IMMEDIATE TURN”", 960, 180, YELLOW)
    label(f, PAGE, y=1040, size=28)
    return film(f, i, 0.4)


def real(T, a, b, i):
    """The blow once more, and the two questions that come before every turn."""
    ids = ("v3", "o3")
    n, u, d = word("v3", "first") - 0.1, word("v3", "what") - 0.15, word("v3", "and") - 0.12
    t = T - n + 0.9
    f = corner(film(seat(t, i, between(T, [(0, 1, Cam(1540, 930, 0.64)), (0, b, Cam(1520, 960, 0.68))])), i, 0.45))
    cap(f, T, starts("v3") - 0.05, n, "In a real cockpit, nobody can do that.", 985, 100, x=104, an="l")
    cap(f, T, u, d, "1.  What was that noise?", 985, 126, YELLOW, x=104, an="l")
    cap(f, T, word("v3", "decide") - 0.35, 99, "2.  What do I do now?", 985, 126, YELLOW, x=104, an="l")
    tag(f, MADE, y=1056)
    return f


AT_ONCE = [STRIKE, (2305, 830), (2230, 790), (2145, 830), (2120, 940), (2150, 1100), (2215, 1290), LGA["13"][0], (2331, 1462)]


@lru_cache(None)
def _late() -> np.ndarray:
    """35 seconds further along the real way, and then the same turn: it ends before the airport. Where it ended the report doesn't say."""
    line = part(flown()[0], flown()[1], share(35.0))
    x, y = line[-1]
    return np.vstack([line, g.smooth([(x, y), (x - 66, y + 14), (x - 118, y + 78), (x - 108, y + 172), (x - 40, y + 330)])[1:]])


def delay(T, a, b, i):
    """One plane turns at once. The other flies on for 35 seconds first."""
    ids = ("v4", "v5")
    w, s, n = word("v4", "wait") - 0.35, word("v4", "thirty") - 0.12, starts("v5") - 0.1
    cam = flight(T, [(0, 1, Sky(2060, 1180, 2320)), (0.0, b, Sky(2080, 1150, 2120))])
    f = foot(above(cam, 0.66), 420, 0.88)
    named(f, cam, LGA["31"][0], "LaGuardia", 62, 26, -34, an="l")
    runway(f, cam, LGA["13"], 1, WHITE, 9)
    one = g.smooth(AT_ONCE)
    k1 = min(max((T - 0.5) / 2.6, 0.0), 1.0)
    trace(f, cam, part(one, 0, max(k1, 0.01)), g.GREEN, 6, 0.55 if T > w else 1.0)
    late = _late()
    first_ = 0.40  # the share of the late way that belongs to the 35 seconds
    k2 = 0.0 if T < w else first_ * min(1.0, (T - w) / max(0.1, ends("v4") + 0.2 - w)) if T < n - 0.9 else first_ + (1 - first_) * min(1.0, (T - n + 0.9) / 1.7)
    if k2 > 0:
        trace(f, cam, part(late, 0, max(0.01, min(k2, first_))), YELLOW, 8)
        if k2 > first_:
            trace(f, cam, part(late, first_, k2), RED, 8)
    x, y = cam.at(STRIKE)
    ring(f, x, y, 26, RED, 7)
    if k1 < 1:
        q, h = along(one, k1)
        x, y = cam.at(q)
        plane(f, x, y, 30, h)
    else:
        x, y = cam.at(LGA["13"][0])
        tick(f, x - 10, y - 40, 24, 1, g.GREEN, 9)
    if k2 > 0:
        q, h = along(late, k2)
        x, y = cam.at(q)
        plane(f, x, y, 34, h, YELLOW if k2 <= first_ else WHITE, 1.0 if k2 < 1 else 0.6)
        if k2 >= 1:
            cross(f, x, y, 30)
        if T > s and k2 <= first_ + 0.02:
            q = along(late, first_ * 0.5)[0]
            named(f, cam, q, "35 seconds", 96, 46, -22, up(T, s), YELLOW, "l")
    if T < n:
        cap(f, T, starts("v4") - 0.05, w, "1 attempt was different.", 985, 112, x=104, an="l")
        cap(f, T, w, n, "WAIT. THEN TURN.", 985, 140, YELLOW, x=104, an="l")
    tag(f, "Drawn by us, simplified: the report gives the runway, the delay and the result, not the flight path. Page 50", y=1050)
    return film(f, i, 0.35)


def failed(T, a, b, i):
    ids = ("v5",)
    f = p.desk()
    w = word("v5", "didnt") - 0.1
    quote(f, "page50", (30, 724, 1380, 852), [(432, 800, 716, 834, 1.0), (776, 800, 1246, 834, ease(w, w + 0.7, T))], 380, ease(-0.1, 0.2, T), 0.3, (840, 800), smooth(0.0, w + 0.9, T))
    write(f, "35 seconds later:", W / 2, 730, 100, GREY, up(T, 0.0))
    write(f, "It didn’t reach the runway.", W / 2, 890, 160, YELLOW, up(T, w))
    label(f, PAGE, y=1040, size=28)
    return film(f, i, 0.4)


# ---------------------------------------------------------------- the viewer's 35 seconds
def lens(f, state_t: float, x: float, y: float, r: float, k: float = 1.0) -> None:
    """The clock from the panel, larger, in a ring. Its frame is the photograph, its numbers are drawn."""
    if k <= 0.01:
        return
    z = r / 118
    im = cv2.warpAffine(g.album.levels("cockpit")[0], np.float32([[z, 0, r - z * g.CLOCK[0]], [0, z, r - z * (g.CLOCK[1] + 14)]]), (round(2 * r), round(2 * r)), flags=cv2.INTER_CUBIC)
    im = cv2.convertScaleAbs(im, alpha=1.25, beta=6)
    if state_t >= 0:
        n = int(min(state_t + 0.02, 35.0))
        g.digits(im, f"{n // 60:02d} {n % 60:02d}", r, r - z * 14, 36 * z, g.LIT)
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    m = np.clip(r - 2 - np.hypot(xx - r, yy - r), 0, 1)[..., None]
    p.stamp(f, im.astype(np.float32) / 255 * m, m, x - r, y - r, k)
    if k > 0.5:
        cv2.circle(f, (round(x), round(y)), round(r), [255 * c for c in YELLOW], 7, cv2.LINE_AA)


def feels(T, a, b, i):
    ids = ("w1", "o3")
    s = word("w1", "watch") - 0.1
    cam = between(T, [(0, 1, Cam(1540, 1000, 0.64)), (0.2, s, Cam(1530, 1020, 0.66)), (s, 1.5, Cam(1620, 1160, 0.76))])
    t = min(-0.9, -6.5 + 0.8 * T)
    f = corner(film(seat(t, i, cam), i, 0.45))
    y0 = word("w1", "but") - 0.12
    cap(f, T, starts("w1") - 0.05, y0, "35 seconds doesn’t sound like much.", 985, 100, x=104, an="l")
    cap(f, T, y0, s, "But you know how it feels.", 985, 116, x=104, an="l")
    cap(f, T, s, 99, "Watch the CLOCK.", 985, 150, YELLOW, x=104, an="l")
    x, y = g.clock_at(cam)
    k = ease(s + 0.3, s + 0.9, T)
    ring(f, x, y + 4, 74, YELLOW, 9, k)
    tag(f, MADE, y=1056)
    return f


def replay(T, a, b, i):
    """The viewer's own 35 seconds, twelve times as fast."""
    ids = ("w2", "o3")
    hit, end_ = word("w2", "hit"), word("w2", "times") - 0.05
    t = T - hit if T < hit + 0.5 else 0.5 + (34.5) * ease_flat((T - hit - 0.5) / max(0.2, end_ - hit - 0.5))
    cam = between(T, [(0, 1, Cam(1620, 1160, 0.76)), (0.0, 1.6, Cam(1560, 1050, 0.69))])
    f = corner(film(seat(t, i, cam), i, 0.45))
    lens(f, t, 1500, 560, 250, ease(0.0, 0.35, T))
    if T < hit + 0.9:
        left(f, "The birds hit.", 985, 140, WHITE, up(T, word("w2", "birds") - 0.2))
    elif T < end_:
        left(f, "Your 35 seconds, faster", 985, 100, GREY)
    else:
        left(f, "“Time’s up.”", 985, 160, YELLOW, up(T, end_, 0.08))
    tag(f, MADE, y=1056)
    return f


def ease_flat(k: float) -> float:
    return min(max(k, 0.0), 1.0)


@lru_cache(None)
def _proof() -> np.ndarray:
    """Four pictures from the film's own 35 seconds, with the clock ringed in each. They are drawn by the same code as the shots were."""
    out = p.dark()
    for j, (t, cam) in enumerate(((4.0, DIALS), (13.0, WIDE), (22.0, Cam(1510, 1040, 0.69)), (31.0, Cam(1500, 1040, 0.70)))):
        f = seat(t, j, cam)
        x, y = g.clock_at(cam)
        ring(f, x, y + 4, 70, YELLOW, 9)
        s = cv2.resize(f, (800, 450), interpolation=cv2.INTER_AREA)
        X, Y = 128 + 864 * (j % 2), 28 + 470 * (j // 2)
        out[Y : Y + 450, X : X + 800] = s
        cv2.rectangle(out, (X, Y), (X + 799, Y + 449), (90, 90, 90), 2)
    return out


def exactly(T, a, b, i):
    ids = ("w3", "o3")
    c = word("w3", "the") - 0.15
    if T < c:
        cam = between(T, [(0, 1, Cam(1956, 1750, 3.0)), (0.0, c, Cam(1956, 1750, 3.5))])
        f = seat(36.0, i, cam)
        f = head(film(f, i, 0.7), 420, 0.90)
        write(f, "Exactly.", W / 2, 190, 170, YELLOW, up(T, starts("w3") - 0.05))
        tag(f, MADE, y=1056)
        return f
    f = _proof().copy()
    k = ease(c, c + 0.35, T)
    f = dim(f, 0.8 * (1 - k))
    write(f, "It was there the whole time.", W / 2, 1036, 84, YELLOW, up(T, c + 0.2))
    tag(f, "Pictures from this film. Reconstruction", y=1066, size=20)
    return film(f, i, 0.25)


def late(T, a, b, i):
    ids = ("w4", "o3")
    s, w = word("w4", "and") - 0.12, word("w4", "thats") - 0.12
    f = seat(35.0 + T * 0.4, i, Cam(1500, 1040, 0.70))
    f = corner(film(f, i, 0.45), 0.86)
    x = word("w4", "too") - 0.2
    choices(f, T, (-1, -1, -1), marks=(None, None, None))
    for j in (0, 1):
        k = up(T, x + 0.25 * j)
        X = W * (0.19 + 0.31 * j)
        box(f, X - 262, 106, X + 262, 308, (0.05, 0.05, 0.05), 0.55 * k, 22)
        cross(f, X, 208, 84, k, RED, 16)
    k = up(T, x + 0.7)
    if k > 0:
        X = W * 0.81
        box(f, X - 262, 106, X + 262, 308, (0.1, 0.1, 0.1), 0.0, 22, g.GREEN, 9)
    if T < s:
        cap(f, T, starts("w4") - 0.05, x, "If you picked an airport...", 985, 112, x=104, an="l")
        cap(f, T, x, s, "...you were TOO LATE.", 985, 140, YELLOW, x=104, an="l")
    else:
        cap(f, T, s, w, "And you weren’t slow.", 985, 130, x=104, an="l")
        cap(f, T, w, 99, "That’s how long it takes.", 985, 130, YELLOW, x=104, an="l")
    tag(f, "“...immediately after the bird strike”: accident report, page 89. Reconstruction", y=1056)
    return f


def verdict(T, a, b, i):
    ids = ("w5",)
    n = word("w5", "best") - 0.2
    f = p.desk()
    k = ease(0.0, 0.35, T)
    quote(f, "page89", (30, 284, 1546, 462), [(1004, 372, 1518, 408, ease(n, n + 0.45, T)), (48, 416, 620, 452, ease(n + 0.45, n + 0.95, T))], 380 + 30 * (1 - k), k, -0.3)
    write(f, "THE RIVER:", W / 2, 730, 110, GREY, up(T, word("w5", "river") - 0.15))
    write(f, "the best chance to survive", W / 2, 890, 160, YELLOW, up(T, n))
    label(f, "Real page: accident report NTSB/AAR-10/03, page 89", y=1040, size=28)
    return film(f, i, 0.4)


# ---------------------------------------------------------------- the lesson
def looking(T, a, b, i):
    ids = ("x1", "o3")
    g_, e = word("x1", "we", 2) - 0.12, word("x1", "and") - 0.12
    if T < g_:
        f = corner(film(seat(-9 + 0.7 * T, i, between(T, [(0, 1, Cam(1540, 900, 0.64)), (0, g_, Cam(1540, 880, 0.68))])), i, 0.5), 0.86)
        cap(f, T, starts("x1") - 0.05, word("x1", "were") - 0.12, "When we look back at a decision,", 985, 104, x=104, an="l")
        cap(f, T, word("x1", "were") - 0.12, g_, "we’re all in that simulator.", 985, 120, YELLOW, x=104, an="l")
        tag(f, MADE, y=1056)
        return f
    if T < e:
        f = foot(film(photo("geese", *drift(T, g_, e, (740, 420, 1240), (760, 400, 1050))), i, 0.4), 430, 0.80)
        cap(f, T, g_, e, "We know about the birds.", 985, 124, x=104, an="l")
        label(f, "Real photograph: Canada geese, Minnesota, 2025. Courtney Celley, US Fish and Wildlife Service", x=W - 100, an="r", y=1044, size=27)
        return f
    f = foot(film(photo("ferry", *drift(T, e, b, (900, 420, 1100), (860, 420, 1260))), i, 0.5), 430, 0.86)
    cap(f, T, e, 99, "And we know how it ends.", 985, 124, x=104, an="l")
    label(f, RIVER, x=W - 100, an="r", y=1044, size=27)
    return f


FACE = Cam(1956, 1750, 3.0)


def begin(T, a, b, i):
    """The clock goes back to nothing, and starts."""
    ids = ("x2", "x3", "o3")
    s = word("x2", "start") - 0.05
    h = word("x2", "somebody") - 0.12
    if T < s - 0.3:
        f = foot(film(photo("alone", *drift(T, a, s, (735, 440, 1300), (735, 446, 1060))), i, 0.5), 430, 0.86)
        cap(f, T, starts("x2") - 0.05, h, "So before you judge a decision,", 985, 112, x=104, an="l")
        cap(f, T, h, 99, "somebody else’s or your own,", 985, 112, x=104, an="l")
        label(f, RIVER, x=W - 100, an="r", y=1044, size=27)
        return f
    t = -0.5 if T < s + 0.25 else T - s - 0.25
    f = seat(t, i, between(T, [(0, 1, FACE), (s - 0.3, b - s + 4, Cam(1956, 1750, 3.3))]), 1.0)
    if t < 0:
        x, y = g.clock_at(FACE)
        g.digits(f, "00 00", x, y, 33 * 3.0, g.LIT)
    f = foot(head(film(f, i, 0.7), 360, 0.88), 330, 0.88)
    write(f, "START THE CLOCK", W / 2, 190, 150, YELLOW, up(T, s))
    write(f, "where they were.", W / 2, 960, 150, WHITE, up(T, word("x2", "where") - 0.12))
    tag(f, MADE, y=1056)
    return f


def give(T, a, b, i):
    ids = ("x3", "x2", "o3")
    s = word("x2", "start") - 0.05 + 0.25
    t = T - s
    f = seat(t, i, between(T, [(0, 1, Cam(1956, 1750, 3.12)), (0, b, Cam(1956, 1750, 3.5))]), 1.0)
    f = foot(head(film(f, i, 0.7), 360, 0.88), 330, 0.88)
    write(f, "Give them their", W / 2, 190, 140, WHITE, up(T, starts("x3") - 0.05))
    write(f, "35 seconds.", W / 2, 970, 190, YELLOW, up(T, word("x3", "thirty") - 0.12))
    tag(f, MADE, y=1056)
    return f


def end(T, a, b, i):
    """The last picture leaves room for YouTube's end screen on the right."""
    ids = ("y1", "o3")
    c, x = word("y1", "tell") - 0.1, word("y1", "and") - 0.1
    f = seat(-14 + 0.8 * T, i, between(T, [(0, 1, Cam(1540, 960, 0.64)), (0, b, Cam(1540, 930, 0.68))]))
    f = corner(film(f, i, 0.5), 0.84)
    k = ease(x, x + 0.7, T)
    f = dim(f, 0.58 * k)
    if T < x:
        choices(f, T, (0.05, 0.05, 0.05))
        cap(f, T, starts("y1") - 0.05, c, "Where did you want to land?", 985, 130, YELLOW, x=104, an="l")
        cap(f, T, c, x, "Tell me in the comments: A, B or C", 985, 112, x=104, an="l")
    else:
        left(f, "Want to be", 420, 130, WHITE, up(T, x, 0.3))
        left(f, "tested again?", 565, 160, YELLOW, up(T, x + 0.2))
        left(f, "The next film is right here.", 690, 92, WHITE, up(T, word("y1", "next") - 0.2))
    tag(f, MADE, y=1056)
    return f


SHOTS = [
    ("o1", 0.08, first), ("o2", 0.12, river), ("o3", 0.15, birds),
    ("e1", 0.25, power), ("e2", 0.12, again), ("e3", 0.12, controls), ("e4", 0.12, radio), ("d1", 0.12, where), ("r1", 0.0, over),
    ("a1", 0.30, back), ("a2", 0.12, others), ("a3", 0.12, teterboro), ("a4", 0.12, silence),
    ("t1", 0.25, down), ("t2", 0.20, wings), ("t3", 0.15, ferry), ("t4", 0.25, everybody), ("t5", 0.30, names),
    ("s1", 0.30, ask), ("s2", 0.15, simulator), ("s3", 0.15, attempts), ("s4", 0.12, eight), ("u1", 0.30, judge),
    ("v1", 0.25, briefed), ("v2", 0.12, knew), ("v3", 0.15, real), ("v4", 0.15, delay), ("v5", 0.0, failed),
    ("w1", 0.30, feels), ("w2", 0.12, replay), ("w3", 0.12, exactly), ("w4", 0.25, late), ("w5", 0.12, verdict),
    ("x1", 0.35, looking), ("x2", 0.12, begin), ("x3", 0.12, give), ("y1", 0.35, end),
]
