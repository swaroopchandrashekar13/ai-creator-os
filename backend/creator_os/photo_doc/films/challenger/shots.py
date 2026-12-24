"""The film, shot by shot. T is the time in the shot. Every cue hangs on a spoken word, so a new take never breaks a scene.

Positions on a photograph are in that photograph's own pixels; M() turns them into screen positions."""

from pathlib import Path

from ... import colour as _colour
from ...colour import NIGHT, ColourPhoto, develop_colour
from ...kit import *  # noqa: F403

BASED_ON = (_colour,)
PHOTOS = Path(__file__).parent / "photos"
TAIL = 6.0  # the last picture stays this long after the last word, for the end screen
ICE, HOT, SOOT = (150, 205, 235), (255, 150, 60), (24, 22, 22)

P = {n: ColourPhoto(PHOTOS / f"{n}.jpg") for n in ("ice", "crew", "launch", "crawler", "smoke", "control", "tracks", "frame70")}
P["flame"] = ColourPhoto(PHOTOS / "flame.jpg", sharpen=0.0)
P["commission"] = ColourPhoto(PHOTOS / "commission.jpg", sat=0.0)
_s = P["control"].m[0]  # the monitor shows the shuttle breaking up; that is not ours to show
_s[452:572, 580:702] = cv2.GaussianBlur(_s[452:572, 580:702], (0, 0), 22)
P["control"].m = [_s, *(cv2.pyrDown(_s),) * (len(P["control"].m) > 1)]
DOC = {n: ColourPhoto(PHOTOS / f"{n}.jpg", sat=0.0, con=1.0, lift=-14, sharpen=0.1) for n in ("fax", "joint")}
ink = INK

_b = cv2.GaussianBlur(cv2.resize(P["ice"].m[0][500:1214], (640, 360), interpolation=cv2.INTER_AREA), (0, 0), 16)
BD = ColourPhoto.__new__(ColourPhoto)
BD.m, BD.h, BD.w = [_b], 360, 640


def M(cam, pts):
    cx, cy, w = cam
    p = np.asarray(pts, float).reshape(-1, 2)
    return np.stack([(p[:, 0] - cx) * W / w + W / 2, (p[:, 1] - cy) * W / w + H / 2], 1)


def smooth(pts, n=80):
    p = np.asarray(pts, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    q = np.linspace(0, s[-1], n)
    r = np.stack([np.interp(q, s, p[:, k]) for k in (0, 1)], 1)
    k = np.ones(7) / 7
    z = np.pad(r, ((3, 3), (0, 0)), "edge")
    return np.stack([np.convolve(z[:, j], k, "valid") for j in (0, 1)], 1)


def tag(T, a, s, b=1e9):
    """Where a picture comes from: small, honest, same place every time."""
    al = min(ease(a + 0.3, a + 0.8, T), 1 - ease(b - 0.4, b, T))
    ink.text(s, 64, H - 54, 34, WHT, 1, "label", alpha=0.86 * al)


def pic(n, cam, i, tone=_colour.DAY, dark=1.0):
    return develop_colour(P[n].at(*cam), i, tone, dark)


def board(T, i, dark=0.26):
    return develop_colour(BD.at(320 + 18 * math.sin(T * 0.05), 180 + 8 * math.cos(T * 0.06), 470), i, NIGHT, dark)


def paper(n, cam, i, dark=1.0):
    """A page of the report, lying on the desk."""
    return develop_colour(DOC[n].at(*cam), i, _colour.DAY, dark)


def strip(T, a):
    """A dark strip under the label, where the picture is a white page."""
    ink.fill(np.array([(0, H - 112), (W, H - 112), (W, H), (0, H)], float), (20, 20, 22), 0.62 * ease(a + 0.2, a + 0.7, T))


def sheet(i, shade=1.0):
    """An empty page: cream paper under a desk lamp."""
    f = np.full((H, W, 3), (206, 222, 230), np.uint8)
    return develop_colour(f, i, _colour.DAY, shade)


def mix(a, b, k):
    return a if k <= 0 else b if k >= 1 else cv2.addWeighted(a, 1 - k, b, k, 0)


def deg(c):
    return f"{c} °C".replace("-", "−")


def rect(x, y, w, h):
    return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)


def loop(p):
    p = np.asarray(p, float)
    return np.concatenate([p, p[:1]])


# ---------------------------------------------------------------- the morning
def icicles(T, a, b, i):
    f = pic("ice", path(T, [(a, 930, 985, 560), (word("o1", "launch") - 0.2, 905, 1000, 640), (b, 850, 1010, 780)]), i)
    ink.clear(i)
    tag(T, a, "Real photograph, NASA. Launch pad 39B, 28 January 1986")
    return ink.onto(f)


def behind(T, a, b, i):
    c = word("o2", "space") - 0.2
    cam = path(T, [(a, 850, 1010, 780), (c, 640, 800, 1230), (b, 635, 770, 1235)])
    f = pic("ice", cam, i)
    ink.clear(i)
    for x0, x1 in ((133, 141), (576, 585)):
        ink.line(M(cam, [(x0, 330), (x1, 1240)]), ease(c + 0.2, c + 0.9, T), YEL, 12)
    ink.text("a booster", *M(cam, [(618, 590)])[0], 96, YEL, ease(c + 0.7, c + 1.1, T))
    ink.text("the shuttle", *M(cam, [(618, 735)])[0], 96, YEL, ease(c + 1.1, c + 1.5, T))
    ink.arrow(*M(cam, [(935, 700), (1040, 560)]), ease(c + 1.4, c + 1.8, T), 0.2, YEL, 11)
    tag(T, a - 1, "Real photograph, NASA. 28 January 1986")
    return ink.onto(f)


def dont(T, a, b, i):
    cam = path(T, [(a, 600, 430, 900), (b, 640, 480, 1100)])
    f = pic("crawler", cam, i, NIGHT, 0.62)
    ink.clear(i)
    d, g = word("o3", "don") - 0.1, word("o4", "go") - 0.1
    m = starts("o4") + 0.1
    ink.text("the night before", 960, 250, 84, WHT, ease(a + 0.3, a + 1.2, T), "type", "m", 1 - ease(d - 0.4, d, T))
    ink.text("“Don’t launch.”", 960, 480, 200, WHT, ease(d, d + 0.6, T), "marker", "m", 1 - 0.55 * ease(m, m + 0.5, T))
    ink.text("30 minutes later", 960, 640, 80, YEL, ease(m, m + 0.6, T), "hand", "m")
    ink.line([(330, 430), (1590, 415)], ease(g - 0.3, g, T), RED, 20)
    ink.text("“Go.”", 960, 880, 230, RED, ease(g, g + 0.25, T), "marker", "m")
    tag(T, a, "Real photograph, NASA, darkened. Challenger on its way to the pad, December 1985")
    return ink.onto(f)


def same(T, a, b, i):
    q = starts("o6")
    f = board(T, i)
    ink.clear(i)
    for k, (w, s) in enumerate((("forecast", "same forecast"), ("rocket", "same rocket"))):
        t = word("o5", w) - 0.2
        y = 330 + 150 * k
        ink.line([(170, y - 40), (205, y), (275, y - 95)], ease(t, t + 0.3, T), YEL, 14)
        ink.text(s, 330, y, 100, WHT, ease(t + 0.1, t + 0.6, T))
    clock(1500, 470, 290, T, q, 30 * ease(word("o6", "thirty") - 0.5, word("o6", "thirty") + 0.9, T))
    t = word("o6", "thirty") + 0.5
    ink.text("30 minutes", 1500, 900, 110, RED, ease(t, t + 0.5, T), "marker", "m")
    ink.text("What changed?", 170, 740, 130, YEL, ease(q + 0.1, q + 0.8, T))
    return ink.onto(f)


def clock(x, y, r, T, t0, minutes, col=RED):
    ink.ring(x, y, r, r, ease(t0, t0 + 0.8, T), WHT, 13, tilt=0)
    for q in range(12):
        v = 2 * math.pi * q / 12
        ink.line([(x + r * 0.84 * math.sin(v), y - r * 0.84 * math.cos(v)), (x + r * 0.94 * math.sin(v), y - r * 0.94 * math.cos(v))], ease(t0 + 0.4, t0 + 0.8, T), WHT, 7, 1, 0)
    u = 2 * math.pi * minutes / 60
    if minutes > 0.2:
        v = np.linspace(0, u, 40)
        ink.fill(np.concatenate([[(x, y)], np.stack([x + r * 0.8 * np.sin(v), y - r * 0.8 * np.cos(v)], 1)]), col, 0.36)
    ink.line([(x, y), (x + r * 0.78 * math.sin(u), y - r * 0.78 * math.cos(u))], ease(t0 + 0.5, t0 + 0.8, T), col, 14)


def ballot(T, x, y, w, h, s, t0, col, tick=0.0, al=1.0):
    ink.line(loop(rect(x, y, w, h)), ease(t0, t0 + 0.6, T), col, 12, al)
    ink.text(s, x + w / 2, y + h / 2 + 52, 150, col, ease(t0 + 0.3, t0 + 0.8, T), "marker", "m", al)
    if tick:
        ink.line([(x + w - 150, y + 60), (x + w - 105, y + 110), (x + w - 10, y - 30)], tick, YEL, 20)


def promise(T, a, b, i):
    """The table, the phone in the middle, and an empty chair with your name on it."""
    f = board(T, i)
    ink.clear(i)
    v = word("o7", "vote") - 0.6
    room(T, a - 0.6, 960, 500 - 120 * ease(v, v + 0.6, T), 1.12 - 0.30 * ease(v, v + 0.6, T), you=word("o7", "room") - 0.2)
    ballot(T, 300, 830, 560, 190, "launch", v, WHT)
    ballot(T, 1060, 830, 560, 190, "wait", v + 0.25, WHT)
    return ink.onto(f)


HEADS = [(-560, -40), (-430, -215), (-215, -270), (0, -282), (215, -270), (430, -215), (560, -40), (560, 120), (430, 262), (215, 305), (0, 315), (-215, 305), (-430, 262), (-560, 120)]
BOSSES = (2, 3, 4, 5)  # ten engineers and four managers took part in the caucus


def phone(x, y, s, T, live=True, al=1.0):
    ink.fill(np.array([(x - 95 * s, y - 45 * s), (x + 95 * s, y - 45 * s), (x + 120 * s, y + 55 * s), (x - 120 * s, y + 55 * s)]), (52, 56, 62), 0.95 * al)
    ink.line(loop([(x - 95 * s, y - 45 * s), (x + 95 * s, y - 45 * s), (x + 120 * s, y + 55 * s), (x - 120 * s, y + 55 * s)]), 1, WHT, 6 * s, al)
    for r in range(3):
        for c in range(6):
            ink.c.new_path()
            ink.c.arc(x - 62 * s + c * 25 * s, y - 18 * s + r * 22 * s, 4.2 * s, 0, 6.29)
            ink.c.set_source_rgba(0.9, 0.9, 0.86, 0.8 * al)
            ink.c.fill()
    ink.c.new_path()
    ink.c.arc(x + 88 * s, y + 34 * s, 9 * s, 0, 6.29)
    c = (90, 230, 120) if live else RED
    ink.c.set_source_rgba(*[v / 255 for v in c], al * (1.0 if live or int(T * 2.5) % 2 == 0 else 0.3))
    ink.c.fill()


def room(T, t0, x, y, s, you=None, engineers=1.0, bosses=1.0, live=True):
    """The table from above: engineers in yellow, managers in white."""
    ink.fill(np.stack([x + 420 * s * np.cos(np.linspace(0, 6.283, 50)), y + 14 * s + 185 * s * np.sin(np.linspace(0, 6.283, 50))], 1), (92, 74, 58), 0.55 * ease(t0, t0 + 0.4, T))
    ink.ring(x, y + 14 * s, 420 * s, 185 * s, ease(t0, t0 + 0.7, T), DIM, 8, tilt=0)
    phone(x, y, 0.9 * s, T, live, ease(t0 + 0.3, t0 + 0.6, T))
    for k, (dx, dy) in enumerate(HEADS):
        t = t0 + 0.3 + 0.05 * k
        boss = k in BOSSES
        al = ease(t, t + 0.2, T) * (bosses if boss else engineers)
        px, py = x + dx * s, y + dy * s
        if you is not None and k == 10:
            z = ease(you, you + 0.4, T)
            ink.ring(px, py, 62 * s, 62 * s, z, RED, 12, tilt=0)
            ink.text("you", px, py + 170 * s, int(96 * s), RED, z, "marker", "m")
            continue
        c = WHT if boss else YEL
        ink.fill(np.stack([px + 44 * s * np.cos(np.linspace(0, 6.283, 24)), py + 44 * s * np.sin(np.linspace(0, 6.283, 24))], 1), c, 0.30 * al)
        ink.ring(px, py, 46 * s, 46 * s, 1, c, 7, a0=k, tilt=0, alpha=al)


# ---------------------------------------------------------------- the ring
def boosters(T, a, b, i):
    cam = path(T, [(a, 610, 500, 1200), (word("r1", "white") + 0.4, 608, 440, 520), (b, 608, 440, 470)])
    f = pic("crawler", cam, i)
    ink.clear(i)
    w = word("r1", "white") - 0.2
    for x in (580, 637):
        ink.line(M(cam, smooth(loop([(x - 11, 520), (x - 11, 372), (x, 344), (x + 11, 372), (x + 11, 520)]))), ease(w, w + 0.7, T), YEL, 11)
    p = word("r1", "pieces") - 0.2
    for k, y in enumerate((408, 445, 482)):
        for x in (580, 637):
            ink.line(M(cam, [(x - 17, y), (x + 17, y)]), ease(p + 0.12 * k, p + 0.3 + 0.12 * k, T), RED, 11)
    u, o = word("r1", "utah") - 0.1, word("r1", "florida") - 0.1
    ink.text("built in Utah", 120, 300, 92, WHT, ease(u, u + 0.6, T))
    ink.text("joined in Florida", 1180, 300, 92, WHT, ease(o, o + 0.6, T))
    tag(T, a, "Real photograph, NASA. Challenger, 22 December 1985")
    return ink.onto(f)


def seal(T, a, b, i):
    cam = path(T, [(a, 600, 900, 1150), (b, 420, 1070, 640)])
    f = pic("ice", cam, i)
    ink.clear(i)
    j, z = word("r2", "join") - 0.1, word("r2", "inside") - 0.1
    k = ease(z, z + 0.9, T)
    if k > 0:
        ink.wash(M(cam, [(186, 1700), (352, 1700), (352, 1700 - 1300 * k), (186, 1700 - 1240 * k)]), HOT, 0.0, T, -1.57)
        ink.wash(M(cam, [(356, 1700), (570, 1700), (570, 1700 - 1240 * k), (356, 1700 - 1300 * k)]), HOT, 0.55, T, -1.57, 420, (700, 150), 0.1)
    ink.line(M(cam, smooth([(140, 1066), (250, 1076), (360, 1077), (470, 1072), (584, 1056)])), ease(j, j + 0.5, T), RED, 16)
    ink.text("a join", *M(cam, [(610, 1050)])[0], 100, RED, ease(j + 0.3, j + 0.7, T))
    tag(T, a, "Real photograph, NASA. Fire drawn in by hand")
    return ink.onto(f)


def rubber(T, a, b, i):
    """The Commission's own drawing of the joint, then the pencil."""
    r = word("r3", "rubber") - 0.2
    cam = path(T, [(a, 272, 336, 530), (r, 250, 320, 420), (b, 246, 318, 330)])
    f = paper("joint", cam, i, 0.86)
    ink.clear(i)
    ink.ring(*M(cam, [(242, 305)])[0], 46 * 420 / cam[2], 46 * 420 / cam[2], ease(r, r + 0.5, T), RED, 13, tilt=0)
    x, y = M(cam, [(262, 292)])[0]
    ink.fill(rect(x - 20, y - 96, 520, 126), (226, 222, 210), 0.92 * ease(r + 0.2, r + 0.4, T))
    ink.text("the ring", x, y, 110, RED, ease(r + 0.3, r + 0.8, T), shadow=0.0)
    strip(T, a)
    tag(T, a, "Real drawing of the joint, cut through. Presidential Commission, 1986")
    return ink.onto(f)


def pencil(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    w, p = word("r3b", "way") - 0.4, word("r3b", "pencil") - 0.35
    ink.ring(610, 520, 390, 390, ease(w, w + 1.4, T), WHT, 15, tilt=0)
    ink.text("3.7 m", 610, 555, 120, WHT, ease(w + 0.9, w + 1.4, T), "marker", "m")
    ink.arrow((800, 520), (985, 520), ease(w + 1.0, w + 1.4, T), 0, DIM, 7, 24)
    ink.arrow((420, 520), (235, 520), ease(w + 1.0, w + 1.4, T), 0, DIM, 7, 24)
    al = ease(p, p + 0.3, T)
    x, y, L = 1190, 560, 560
    ink.fill(rect(x + 90, y - 34, L - 90, 68), (232, 178, 60), al)
    ink.fill(np.array([(x + 90, y - 34), (x, y), (x + 90, y + 34)]), (232, 205, 165), al)
    ink.fill(np.array([(x + 28, y - 11), (x, y), (x + 28, y + 11)]), (40, 38, 40), al)
    ink.line([(x + 90, y - 11), (x + L, y - 11)], al, (190, 138, 36), 5, 1, 0)
    ink.line(loop([(x, y), (x + 90, y - 34), (x + L, y - 34), (x + L, y + 34), (x + 90, y + 34)]), ease(p, p + 0.5, T), WHT, 6)
    c = np.stack([1465 + 34 * np.cos(np.linspace(0, 6.283, 40)), 400 + 34 * np.sin(np.linspace(0, 6.283, 40))], 1)
    ink.fill(c, SOOT, al)
    ink.line(loop(c), al, WHT, 7)
    ink.text("the ring, cut through: 7 mm", 1465, 320, 62, WHT, ease(p + 0.2, p + 0.8, T), "hand", "m")
    ink.text("a pencil", 1465, 700, 72, YEL, ease(p + 0.3, p + 0.8, T), "marker", "m")
    return ink.onto(f)


def joint(T, x, y, s, gap, ring, gas=0.0, soot=0.0, seed=0, label=None, al=1.0):
    """The joint cut through, much enlarged. The right-hand wall moves away by `gap`; the ring is `ring` wide and keeps its volume, as
    rubber does. gas runs up the slit: it stops at a ring that touches both walls."""
    q = lambda *p: np.array([(x + u * s, y + v * s) for u, v in p], float)
    steel, edge = (74, 82, 94), (226, 226, 220)
    left = q((-280, -330), (0, -330), (0, -112), (-104, -112), (-104, 112), (0, 112), (0, 330), (-280, 330))
    g = 14 + gap
    right = q((g, -330), (g + 250, -330), (g + 250, 330), (g, 330))
    rx = ring / 2
    ry = 78 * 78 / max(rx, 30)
    cx = -104 + rx
    tight = -104 + ring >= g - 5
    if gas > 0:
        top = 100 if tight else 100 - 520 * ease(0, 1, gas * 1.4 - 0.4)
        n = 26
        r = np.random.default_rng(seed)
        for j in range(n):
            u, v = r.random(), (T * r.uniform(1.1, 1.9) + r.random()) % 1
            ya = 330 - (330 - top) * v
            xa = 3 + (g - 6) * u
            if ya < top + 20:
                continue
            ink.line(q((xa, ya + 60), (xa, max(top + 6, ya - 30))), 1, HOT if j % 3 else YEL, max(4, 9 * s), al * min(1.0, gas * 2), 0, seed + j)
    ink.fill(left, steel, 0.92 * al)
    ink.fill(right, steel, 0.92 * al)
    ink.s.flush()
    for block in (left, right):  # the slanted lines every draughtsman uses for metal cut through
        ink.c.save()
        ink.c.new_path()
        ink.c.move_to(*block[0])
        [ink.c.line_to(*p) for p in block[1:]]
        ink.c.close_path()
        ink.c.clip()
        x0, y0 = block.min(0)
        x1, y1 = block.max(0)
        ink.c.set_source_rgba(0.62, 0.68, 0.76, 0.42 * al)
        ink.c.set_line_width(3.2 * s)
        for u in np.arange(x0 - (y1 - y0), x1, 34 * s):
            ink.c.new_path()
            ink.c.move_to(u, y1)
            ink.c.line_to(u + (y1 - y0), y0)
            ink.c.stroke()
        ink.c.restore()
    ink.line(loop(left), 1, edge, 7 * s, al, 0, seed + 60)
    ink.line(loop(right), 1, edge, 7 * s, al, 0, seed + 61)
    if soot > 0:
        r = np.random.default_rng(5)
        for j in range(int(46 * soot)):
            px, py = q((r.uniform(-70, g - 2), r.uniform(-190, -70)))[0]
            ink.c.new_path()
            ink.c.arc(px, py, r.uniform(9, 24) * s, 0, 6.29)
            ink.c.set_source_rgba(0.05, 0.045, 0.045, 0.75 * al)
            ink.c.fill()
    t = np.linspace(0, 2 * np.pi, 60)
    o = q(*np.stack([cx + rx * np.cos(t), ry * np.sin(t)], 1))
    ink.fill(o, (30, 29, 30), al)
    ink.line(loop(o), 1, WHT, 9 * s, al, 0, seed + 62)
    if label:
        ink.text(label, x - 10 * s, y + 455 * s, int(110 * s), WHT, 1, "marker", "m", al)


def gap(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    p, g, s, u = word("r4", "pressure") - 0.2, word("r4", "gap") - 0.35, word("r5", "spring") - 0.1, word("r5", "fraction") - 0.2
    o = 62 * ease(g, g + 0.7, T)
    joint(T, 900, 520, 1.25, o, 118 + o * ease(s, s + 0.28, T), ease(p, p + 0.8, T))
    ink.text("hot gas", 1130, 1010, 92, HOT, ease(p + 0.2, p + 0.7, T))
    ink.arrow((1100, 985), (935, 965), ease(p + 0.4, p + 0.8, T), 0.1, HOT, 10)
    ink.text("the gap", 1330, 200, 100, RED, ease(g + 0.3, g + 0.7, T), alpha=1)
    ink.arrow((1330, 520), (1520, 520), ease(g, g + 0.6, T), 0, RED, 14, 44)
    ink.arrow((1310, 175), (965, 210), ease(g + 0.4, g + 0.9, T), 0.12, RED, 10)
    ink.text("the metal bends", 1330, 460, 72, RED, ease(g + 0.2, g + 0.8, T), "hand")
    ink.arrow((430, 440), (770, 515), ease(s - 0.1, s + 0.3, T), 0.12, YEL, 11)
    ink.text("spring", 110, 290, 104, YEL, ease(s, s + 0.3, T))
    ink.text("back!", 110, 395, 104, YEL, ease(s + 0.2, s + 0.5, T))
    ink.text("in under a second", 60, 640, 66, WHT, ease(u, u + 0.7, T), "hand")
    return ink.onto(f)


def slow(T, a, b, i):
    """The same squeeze, warm and freezing. The Commission: at 75 °F the ring answers five times faster than at 30 °F."""
    f = board(T, i)
    ink.clear(i)
    w, c, n = word("r6", "warm") - 0.1, word("r6", "cold") + 0.45, word("r7", "five") - 0.1
    g1, g2 = 56 * ease(w + 0.3, w + 0.8, T), 56 * ease(c + 0.2, c + 0.7, T)
    joint(T, 520, 440, 0.86, g1, 118 + g1, ease(w, w + 0.5, T), seed=100)
    joint(T, 1420, 440, 0.86, g2, 118 + g2 * 0.16 * ease(c + 0.4, c + 2.4, T), ease(c, c + 0.6, T), seed=200, al=ease(c - 0.6, c - 0.2, T))
    ink.text(deg(24), 520, 850, 120, YEL, ease(w, w + 0.4, T), "marker", "m")
    ink.text("75 °F", 520, 925, 56, DIM, ease(w + 0.2, w + 0.5, T), "hand", "m")
    ink.text(deg(-1), 1420, 850, 120, ICE, ease(c - 0.5, c - 0.1, T), "marker", "m")
    ink.text("30 °F", 1420, 925, 56, DIM, ease(c - 0.3, c, T), "hand", "m")
    ink.text("5× slower", 1420, 1040, 110, RED, ease(n, n + 0.4, T), "marker", "m")
    return ink.onto(f)


def soot(T, a, b, i):
    """The Commission's drawing again, closer: the first ring, and behind it the place where the soot was."""
    s, k = word("r8", "soot") - 0.3, word("r8b", "black") - 0.1
    cam = path(T, [(a, 262, 326, 440), (s, 252, 322, 330), (b, 250, 322, 290)])
    f = paper("joint", cam, i, 0.86)
    ink.clear(i)
    r = np.random.default_rng(5)
    n = int(150 * ease(s, s + 1.0, T))
    for j in range(n):
        x, y = M(cam, [(r.normal(240.5, 1.6), r.uniform(311.5, 331.5))])[0]
        dot((x, y), r.uniform(7, 17) * 330 / cam[2], (14, 13, 13), 0.55)
    ink.ring(*M(cam, [(242, 305)])[0], 40 * 330 / cam[2], 40 * 330 / cam[2], ease(a + 0.5, a + 1.0, T), RED, 11, tilt=0)
    for u, v, txt, c, t0 in ((262, 297, "first ring", RED, a + 0.8), (262, 326, "soot", (30, 28, 28), s + 0.4)):
        x, y = M(cam, [(u, v)])[0]
        ink.fill(rect(x - 20, y - 92, 100 + 58 * len(txt), 122), (226, 222, 210), 0.92 * ease(t0 - 0.1, t0 + 0.1, T))
        ink.text(txt, x, y, 104, c, ease(t0, t0 + 0.5, T), shadow=0.0)
    ink.fill(rect(90, 86, 760, 122), (226, 222, 210), 0.94 * ease(k - 0.1, k + 0.1, T))
    ink.text("hot gas had got past it", 130, 170, 84, (30, 28, 28), ease(k, k + 0.8, T), "hand", shadow=0.0)
    strip(T, a)
    tag(T, a, "Real drawing, soot added by hand. Seen in January 1985, when the ring was at 12 °C")
    return ink.onto(f)


def memo(T, a, b, i):
    f = sheet(i, 0.94)
    ink.clear(i)
    n, m, s = word("r9", "roger") - 0.2, word("r9", "memo") - 0.2, word("r9", "said") - 0.1
    k = (34, 32, 34)
    ink.text("Roger Boisjoly, engineer", 230, 260, 70, k, ease(n, n + 0.9, T), "type", shadow=0.0)
    ink.text("31 July 1985", 230, 350, 56, (110, 104, 98), ease(m, m + 0.8, T), "type", shadow=0.0)
    ink.text("“The result would be", 230, 560, 96, k, ease(s, s + 0.9, T), "type", shadow=0.0)
    ink.text("a catastrophe", 230, 690, 96, k, ease(s + 0.8, s + 1.5, T), "type", shadow=0.0)
    ink.text("of the highest order”", 230, 820, 96, k, ease(s + 1.4, s + 2.2, T), "type", shadow=0.0)
    ink.line([(232, 722), (980, 716)], ease(s + 1.9, s + 2.4, T), RED, 12, shadow=0)
    strip(T, a)
    tag(T, a, "Quoted from his memo. The page is drawn")
    return ink.onto(f)


# ---------------------------------------------------------------- the phone call
USA = [(-124.7, 48.4), (-123, 48.3), (-122.8, 49), (-95.2, 49), (-94.6, 48.7), (-89.6, 48), (-92, 46.7), (-87.5, 46.5), (-84.5, 46.5), (-84.7, 45.8), (-87.5, 45), (-87.8, 43),
       (-87.5, 41.7), (-86.5, 42), (-86.3, 44), (-85, 45.7), (-83.4, 45), (-83.5, 43.8), (-82.5, 43), (-83.2, 41.9), (-81.5, 41.6), (-79, 42.8), (-79, 43.3), (-76.5, 43.5), (-75, 45),
       (-71.5, 45), (-70.5, 46.3), (-69.2, 47.4), (-68, 47.3), (-67.8, 45.7), (-67, 44.8), (-70, 43.7), (-70.7, 42.5), (-70, 41.8), (-73.5, 41), (-74, 40.5), (-74, 39.5), (-75.3, 38.5),
       (-76, 37), (-75.6, 35.3), (-77.5, 34.3), (-79, 33.3), (-81, 32), (-81.4, 30.5), (-80.5, 28.3), (-80.1, 26.5), (-80.5, 25.2), (-81.5, 25.8), (-82.6, 27.5), (-82.8, 29), (-84, 30),
       (-85.3, 29.7), (-88, 30.3), (-89.5, 30.2), (-89.3, 29.2), (-91, 29.2), (-94, 29.6), (-97, 28), (-97.3, 26), (-99, 26.5), (-101, 29.7), (-103, 29), (-104.5, 29.6), (-106.5, 31.8),
       (-108.2, 31.8), (-111, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-118.5, 34), (-120.6, 34.6), (-122.5, 37.5), (-124, 40), (-124.2, 43), (-124, 46.2)]


def LL(p):
    p = np.asarray(p, float).reshape(-1, 2)
    return np.stack([960 + (p[:, 0] + 95.8) * 27.2, 520 - (p[:, 1] - 38.0) * 34.0], 1)


UTAH, ALABAMA, FLORIDA = (-112.3, 41.6), (-86.6, 34.7), (-80.7, 28.6)


def night(T, a, b, i):
    f = pic("ice", path(T, [(a, 520, 420, 900), (b, 560, 440, 800)]), i, NIGHT, 0.42)
    ink.clear(i)
    t, q = starts("k1") + 0.1, word("k1", "quarter") - 0.1
    ink.text("27 January 1986", 150, 830, 96, WHT, ease(t, t + 1.1, T), "type")
    ink.text("8:45 pm", 150, 950, 96, YEL, ease(q, q + 0.8, T), "type")
    tag(T, a, "Real photograph, NASA, darkened")
    return ink.onto(f)


def usa(T, a, b, i):
    f = sheet(i, 0.92)
    ink.clear(i)
    k = (52, 50, 52)
    m = LL(smooth(loop(USA), 260))
    ink.fill(m, (150, 146, 128), 0.20 * ease(a + 0.6, a + 1.4, T))
    ink.line(m, ease(a, a + 1.4, T), (104, 100, 96), 8, shadow=0)
    u, l, o = word("k2", "utah") - 0.2, word("k2", "alabama") - 0.2, word("k2", "florida") - 0.2
    up, ap, fp = LL([UTAH, ALABAMA, FLORIDA])
    for t, p, q in ((l, up, ap), (o, up, fp)):
        ink.arrow(p, q, 0.79 * ease(t, t + 0.6, T), -0.18, RED, 8, 1)
        if T > t + 0.6:
            v = (T * 0.8) % 1
            c = (1 - v) ** 2 * p + 2 * v * (1 - v) * ((p + q) / 2 + np.array([-(q - p)[1], (q - p)[0]]) * -0.18) + v**2 * q
            dot(c, 13, RED)
    for t, p, s, s2, dx, dy, an in (
        (u, up, "Utah", "the engineers", -20, 110, "m"),
        (l, ap, "Alabama", "NASA", 45, -14, "l"),
        (o, fp, "Florida", "NASA, launch site", 60, 10, "l"),
    ):
        ink.ring(*p, 20, 20, ease(t, t + 0.3, T), k, 14, tilt=0)
        ink.text(s, p[0] + dx, p[1] + dy, 88, k, ease(t + 0.1, t + 0.5, T), "marker", an, shadow=0.0)
        ink.text(s2, p[0] + dx, p[1] + dy + (64 if dy > 0 else -84), 56, k, ease(t + 0.4, t + 0.9, T), "hand", an, shadow=0.0)
    return ink.onto(f)


def TY(c):
    return 760 - (c + 12) * 17.5


def thermo(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    e, w, d = word("k3", "eight") - 0.5, word("k3", "twelve") - 0.5, word("k3", "don") - 0.1
    lv = -8 + 20 * ease(w, w + 0.8, T) * (1 - 0.0)
    x = 620
    top = TY(lv if T > w else 24 - 32 * ease(e - 0.4, e + 0.5, T))
    ink.fill(np.array([(x - 26, top), (x + 26, top), (x + 26, 800), (x - 26, 800)]), ICE if T < w else YEL, 0.85 * ease(a, a + 0.4, T))
    t = np.linspace(0, 6.283, 40)
    ink.fill(np.stack([x + 72 * np.cos(t), 850 + 72 * np.sin(t)], 1), ICE if T < w else YEL, 0.85 * ease(a, a + 0.4, T))
    ink.line([(x - 40, 795), (x - 40, 150), (x, 110), (x + 40, 150), (x + 40, 795)], ease(a, a + 0.8, T), WHT, 10)
    ink.ring(x, 850, 84, 84, ease(a + 0.4, a + 0.9, T), WHT, 10, tilt=0)
    for c in range(-10, 26, 5):
        ink.line([(x + 52, TY(c)), (x + 52 + (44 if c % 10 == 0 else 24), TY(c))], ease(a + 0.6, a + 0.9, T), DIM, 6, 1, 0)
    ink.text(deg(-8), 780, TY(-8) + 40, 130, ICE, ease(e, e + 0.4, T))
    ink.text("the forecast for the night, 18 °F", 1120, TY(-8) + 30, 56, WHT, ease(e + 0.3, e + 1.0, T), "hand")
    ink.text(deg(12), 780, TY(12) + 40, 130, YEL, ease(w, w + 0.4, T))
    ink.text("the coldest ring so far, 53 °F", 1120, TY(12) + 30, 56, WHT, ease(w + 0.3, w + 1.0, T), "hand")
    ink.line([(420, TY(12)), (760, TY(12) - 3)], ease(d, d + 0.4, T), RED, 14)
    ink.text("“Don’t launch", 80, TY(12) + 96, 70, RED, ease(d, d + 0.5, T))
    ink.text("below this.”", 80, TY(12) + 176, 70, RED, ease(d + 0.4, d + 0.9, T))
    return ink.onto(f)


def pushback(T, a, b, i):
    f = pic("crawler", path(T, [(a, 640, 500, 1150), (b, 620, 450, 980)]), i, NIGHT, 0.40)
    ink.clear(i)
    p, g, w = word("k4", "appalled") - 0.1, starts("k5"), word("k5", "warm") - 0.3
    ink.text("“appalled”", 960, 400, 190, WHT, ease(p, p + 0.6, T), "type", "m", 1 - 0.6 * ease(g, g + 0.4, T))
    ink.text("a NASA manager, as the engineers remembered it", 960, 495, 56, WHT, ease(p + 0.5, p + 1.3, T), "hand", "m", 0.9 - 0.5 * ease(g, g + 0.4, T))
    x, y = 420, 770
    ink.ring(x, y, 66, 66, ease(w, w + 0.4, T), YEL, 13, tilt=0)
    for k in range(9):
        v = 6.283 * k / 9 + 0.08 * math.sin(T * 2)
        ink.line([(x + 94 * math.cos(v), y + 94 * math.sin(v)), (x + 134 * math.cos(v), y + 134 * math.sin(v))], ease(w + 0.2 + 0.03 * k, w + 0.4 + 0.03 * k, T), YEL, 11, 1, 0)
    ink.text(f"{deg(24)}. Damaged too.", 610, 815, 110, YEL, ease(w + 0.2, w + 0.9, T))
    tag(T, a, "Real photograph, NASA, darkened")
    return ink.onto(f)


def mute(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    m, v = word("k6", "mute") - 0.1, word("k6", "five") - 0.2
    phone(960, 560, 3.2, T, T < m)
    k = 1 - ease(m - 0.05, m + 0.12, T)
    x = np.linspace(0, 1, 90)
    for sg in (-1, 1):
        y = 560 + 90 * k * np.sin(x * 34 - T * 16) * np.sin(x * 9 + T * 3) * np.sin(np.pi * x)
        ink.line(np.stack([960 + sg * (430 + 420 * x), y], 1), ease(a, a + 0.5, T), WHT if k > 0.1 else DIM, 9)
    ink.text("“Five minutes?”", 960, 230, 130, YEL, ease(v, v + 0.5, T), "marker", "m")
    ink.text("muted", 960, 930, 150, RED, ease(m, m + 0.25, T), "marker", "m")
    return ink.onto(f)


# ---------------------------------------------------------------- the chart you vote on
BAD = [(53, 3), (57, 1), (58, 1), (63, 1), (70, 1.06), (70, 0.94), (75, 2)]  # °F, how many signs of damage: figure 6 of the report
GOOD = [66, 67, 67, 67, 68, 69, 70, 70, 72, 73, 75, 76, 76, 78, 79, 80, 81]  # figure 7: the flights without any
C = lambda f: (f - 32) / 1.8
CX = lambda c: 330 + (c - 10) / 18 * 1330
CY = lambda n: 850 - n * 205


def G(cam, c, n):
    return M(cam, [(CX(c), CY(n))])[0]


def size(cam, s):
    return max(8, int(round(s * W / cam[2] / 2)) * 2)


def dot(p, r, col, al=1.0):
    ink.c.new_path()
    ink.c.arc(p[0] + 2, p[1] + 3, r * 1.12, 0, 6.29)
    ink.c.set_source_rgba(0, 0, 0, 0.45 * al)
    ink.c.fill()
    ink.c.new_path()
    ink.c.arc(p[0], p[1], r, 0, 6.29)
    ink.c.set_source_rgba(*[v / 255 for v in col], al)
    ink.c.fill()


def axes(T, cam, t0, low=9.0, zero=False):
    k = W / cam[2]
    x0, x1, y0 = G(cam, low, 0)[0], G(cam, 29, 0)[0], G(cam, 10, 0)[1]
    ink.line([(x0, y0), (x1, y0)], ease(t0, t0 + 0.7, T), WHT, 9 * k)
    ink.line([(x0, y0), (x0, G(cam, 10, 3.45)[1])], ease(t0 + 0.2, t0 + 0.8, T), WHT, 9 * k)
    for c in range(int(math.ceil(low / 5) * 5), 30, 5):
        ink.text(deg(c), G(cam, c, 0)[0], y0 + 74 * k, size(cam, 54), DIM, ease(t0 + 0.6, t0 + 0.9, T), "label", "m")
    ink.text("damage", x0 - 20 * k, G(cam, 10, 3.6)[1], size(cam, 66), WHT, ease(t0 + 0.5, t0 + 0.9, T), "hand")


def damaged(T, cam, t0, step=0.10, dim=1.0):
    for j, (d, n) in enumerate(BAD):
        t = t0 + step * j
        z = ease(t, t + 0.18, T)
        if z:
            dot(G(cam, C(d), n), 23 * W / cam[2] * (1 + 0.5 * (1 - ease(t, t + 0.3, T))), RED, z * dim)


FULL = (960, 540, 1920)


def chart(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    c, w = starts("v3"), starts("v4")
    cam = path(T, [(c - 0.2, *FULL), (c + 0.9, 640, 380, 1080), (w - 0.1, 640, 380, 1060), (w + 0.9, 1330, 520, 1080), (b, 1330, 520, 1040)])
    axes(T, cam, a)
    damaged(T, cam, word("v2", "dot") - 0.2)
    k = W / cam[2]
    s1, s2, h = word("v2", "cold") - 0.2, word("v2", "warm") - 0.2, word("v2", "higher") - 0.2
    al = 1 - ease(c - 0.3, c, T)
    ink.text("cold", 420, 1030, 84, ICE, ease(s1, s1 + 0.4, T), "marker", "m", al)
    ink.text("warm", 1600, 1030, 84, HOT, ease(s2, s2 + 0.4, T), "marker", "m", al)
    ink.arrow((200, 720), (200, 330), ease(h, h + 0.6, T), 0, YEL, 12, 40, al)
    t = word("v3", "twelve") - 0.2
    p = G(cam, C(53), 3)
    ink.ring(*p, 62 * k, 62 * k, ease(t, t + 0.5, T), YEL, 11, tilt=0)
    ink.text(deg(12), p[0] + 95 * k, p[1] + 34 * k, size(cam, 100), YEL, ease(t + 0.2, t + 0.6, T))
    t = word("v4", "twenty") - 0.2
    p = G(cam, C(75), 2)
    ink.ring(*p, 62 * k, 62 * k, ease(t, t + 0.5, T), YEL, 11, tilt=0)
    ink.text(deg(24), p[0] + 70 * k, p[1] - 70 * k, size(cam, 100), YEL, ease(t + 0.2, t + 0.6, T))
    ink.text("Redrawn from the Commission’s report, figure 6", 64, H - 12, 28, WHT, 1, "label", alpha=0.7 * ease(a + 0.8, a + 1.2, T))
    return ink.onto(f)


def luck(T, a, b, i):
    f = pic("crawler", path(T, [(a, 606, 440, 700), (b, 606, 430, 560)]), i, NIGHT, 0.46)
    ink.clear(i)
    z, y = word("v5", "cold") - 0.2, word("v5", "luck") - 0.5
    ink.text("the cold?", 90, 470, 130, ICE, ease(z, z + 0.4, T))
    ink.text("bad luck?", 1180, 470, 130, WHT, ease(y, y + 0.5, T))
    tag(T, a, "Real photograph, NASA, darkened")
    return ink.onto(f)


def waiting(T, a, b, i):
    f = pic("ice", path(T, [(a, 700, 560, 1200), (b, 700, 620, 1080)]), i, NIGHT, 0.50)
    ink.clear(i)
    e = word("v6", "everybody") - 0.1
    ink.text("Launch time: 9:38 am", 150, 250, 86, WHT, ease(a + 0.4, a + 1.4, T), "type")
    phone(1480, 820, 1.7, T, False, ease(e, e + 0.3, T))
    ink.text("they’re waiting", 1480, 1010, 72, YEL, ease(e + 0.2, e + 0.8, T), "hand", "m")
    tag(T, a, "Real photograph, NASA, darkened")
    return ink.onto(f)


def vote(T, a, b, i):
    f = board(T, i, 0.22)
    ink.clear(i)
    l, w, e = word("v7", "launch") - 0.15, word("v7", "wait") - 0.15, ends("v7") + 0.25
    p = 1 + 0.02 * math.sin(T * 6)
    for t, x, s in ((l, 170, "launch"), (w, 1030, "wait")):
        ink.line(loop(rect(x, 200, 720, 330)), ease(t, t + 0.5, T), WHT, 14)
        ink.text(s, x + 360, 425, int(190 * (p if T > e else 1) / 2) * 2, WHT, ease(t + 0.1, t + 0.5, T), "marker", "m")
    left = 5 - (T - e)
    if T > e and left > 0:
        ink.text(str(int(math.ceil(left))), 960, 880, 260, YEL, 1, "marker", "m")
        ink.ring(960, 790, 180, 180, left / 5 * 0.93, YEL, 14, tilt=0)
    t = starts("v8")
    if T > t - 0.1:
        ink.text("Put your vote in the comments", 960, 830, 110, YEL, ease(t, t + 0.9, T), "marker", "m")
        ink.arrow((960, 880), (960, 1030), ease(t + 0.8, t + 1.2, T), 0, YEL, 14, 44)
    return ink.onto(f)


# ---------------------------------------------------------------- thirty minutes
def half(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    t = word("h1", "turned") - 0.2
    m = 5 * ease(a + 0.2, a + 0.7, T) + 25 * ease(t, t + 1.0, T)
    clock(960, 500, 340, T, a - 0.5, m)
    ink.text(f"{int(round(m))} minutes", 960, 1000, 130, RED, 1, "marker", "m")
    return ink.onto(f)


def argue(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    k, n = word("h2", "arguing") - 0.4, word("h2", "nobody") - 0.3
    fade = ease(n, n + 0.8, T)
    room(T, a - 0.9, 960, 520, 1.12, engineers=1.0, live=False)
    for j in (8, 9):
        x, y = 960 + HEADS[j][0] * 1.12, 520 + HEADS[j][1] * 1.12
        ink.ring(x, y, 72, 72, ease(k, k + 0.4, T), YEL, 13, tilt=0)
        for r in range(3):
            v = (T * 0.9 + r / 3) % 1
            if T > k and fade < 1:
                q = np.linspace(-2.5, -0.9, 20) + (0.0 if j == 9 else 0.25)
                R = 90 + 190 * v
                ink.line(np.stack([x + R * np.cos(q), y + R * np.sin(q)], 1), 1, YEL, 8, (1 - v) * (1 - fade) * ease(k, k + 0.3, T), 0, r)
    z = word("h2", "roger") - 0.1
    ink.text("Boisjoly", 1520, 1010, 88, YEL, ease(z, z + 0.5, T), "marker", "m")
    ink.arrow((1500, 930), (1465, 865), ease(z + 0.3, z + 0.6, T), 0.1, YEL, 9, 28)
    ink.text("the managers", 1500, 105, 76, WHT, ease(a + 0.6, a + 1.1, T), "hand", "m")
    ink.text("the engineers", 300, 1000, 76, YEL, ease(a + 0.9, a + 1.4, T), "hand", "m")
    return ink.onto(f)


EDGE = (46, 44, 48)


def hard_hat(x, y, s, al=1.0, rot=0.0):
    c, d = math.cos(rot), math.sin(rot)
    q = lambda p: np.stack([x + s * (np.asarray(p, float)[:, 0] * c - np.asarray(p, float)[:, 1] * d), y + s * (np.asarray(p, float)[:, 0] * d + np.asarray(p, float)[:, 1] * c)], 1)
    t = np.linspace(math.pi, 2 * math.pi, 40)
    dome = np.concatenate([np.stack([148 * np.cos(t), 132 * np.sin(t)], 1), [(148, 14), (-148, 14)]])
    ink.fill(q(dome), (244, 190, 44), al)
    for u in (-46, 0, 46):  # the ribs
        v = np.linspace(0, 1, 20)
        ink.line(q(np.stack([u * (0.72 + 0.5 * v), -112 * math.sqrt(1 - (u / 150) ** 2) * (1 - v) - 14 * v], 1)), 1, (206, 150, 22), 9 * s, al, 0, seed=u + 50)
    ink.line(loop(q(dome)), 1, EDGE, 7 * s, al, 0)
    brim = [(-196, 10), (196, 10), (186, 36), (-186, 36)]
    ink.fill(q(brim), (244, 190, 44), al)
    ink.line(loop(q(brim)), 1, EDGE, 7 * s, al, 0)


def felt_hat(x, y, s, al=1.0, rot=0.0):
    c, d = math.cos(rot), math.sin(rot)
    q = lambda p: np.stack([x + s * (np.asarray(p, float)[:, 0] * c - np.asarray(p, float)[:, 1] * d), y + s * (np.asarray(p, float)[:, 0] * d + np.asarray(p, float)[:, 1] * c)], 1)
    crown = smooth([(-128, 10), (-120, -120), (-70, -158), (0, -134), (70, -158), (120, -120), (128, 10)])
    ink.fill(q(crown), (92, 88, 96), al)
    ink.fill(q([(-128, -34), (128, -34), (128, 10), (-128, 10)]), (150, 60, 50), al)
    ink.line(q(crown), 1, EDGE, 7 * s, al, 0)
    brim = smooth([(-226, 2), (-120, 22), (0, 28), (120, 22), (226, 2), (120, 44), (0, 52), (-120, 44), (-226, 2)])
    ink.fill(q(brim), (92, 88, 96), al)
    ink.line(q(brim), 1, EDGE, 7 * s, al, 0)


def lund(T, a, b, i):
    """No picture of him is free to use, and a drawn face would be an invention. So: his name, and the hat."""
    f = sheet(i, 0.92)
    ink.clear(i)
    k = word("h3", "bob") - 0.2
    hard_hat(960, 520, 2.1, ease(a + 0.1, a + 0.5, T))
    ink.text("Bob Lund", 960, 790, 130, EDGE, ease(k, k + 0.5, T), "marker", "m", shadow=0.0)
    ink.text("head of engineering", 960, 880, 70, EDGE, ease(k + 0.5, k + 1.1, T), "hand", "m", shadow=0.0)
    return ink.onto(f)


def hats(T, a, b, i):
    f = sheet(i, 0.92)
    ink.clear(i)
    o, p = word("h4", "take") - 0.05, word("h4", "put") - 0.05
    u, v = ease(o, o + 0.9, T), ease(p, p + 0.9, T)
    hard_hat(960 - 580 * u, 520 - 190 * math.sin(math.pi * u) + 40 * u, 2.1 - 0.75 * u, 1, -0.22 * u)
    if v > 0:
        felt_hat(1900 - 670 * v, 560 - 200 * math.sin(math.pi * v), 2.1, ease(p, p + 0.12, T), 0.4 * (1 - v))
    e, m = word("h4", "engineering") - 0.1, word("h4", "management") - 0.1
    ink.text("engineering", 380, 790, 84, EDGE, ease(e, e + 0.5, T), "marker", "m", shadow=0.0)
    ink.text("management", 1230, 830, 112, RED, ease(m, m + 0.5, T), "marker", "m", shadow=0.0)
    strip(T, a - 1)
    tag(T, a - 0.2, "A drawing. The words are from Boisjoly’s testimony, February 1986")
    return ink.onto(f)


def four(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    m, e, u, g = word("h5", "managers") - 0.3, word("h5", "engineers") - 0.2, word("h6", "unmuted") - 0.1, word("h6", "go") - 0.08
    room(T, a - 1.2, 960, 520, 1.12, engineers=1 - 0.8 * ease(e, e + 0.6, T), live=T > u)
    for n, j in enumerate(BOSSES):
        x, y = 960 + HEADS[j][0] * 1.12, 520 + HEADS[j][1] * 1.12
        ink.ring(x, y, 74, 74, ease(m + 0.12 * n, m + 0.4 + 0.12 * n, T), RED, 13, tilt=0)
    ink.text("not asked", 960, 1000, 96, YEL, ease(e + 0.5, e + 1.0, T), "marker", "m", 1 - ease(g - 0.2, g, T))
    ink.text("“Go.”", 960, 1010, 210, RED, ease(g, g + 0.2, T), "marker", "m")
    return ink.onto(f)


def fax(T, a, b, i):
    t, r = word("h7", "temperature") - 0.4, word("h7", "recommends") - 0.3
    cam = path(T, [(a, 592, 480, 1170), (t, 575, 308, 1080), (r - 0.1, 575, 312, 1060), (r + 0.6, 500, 640, 900), (b, 500, 660, 860)])
    f = paper("fax", cam, i, 0.90)
    ink.clear(i)
    ink.line(M(cam, [(122, 192), (1000, 190)]), ease(t + 0.4, t + 1.3, T), RED, 13, shadow=0)
    ink.line(M(cam, [(130, 648), (856, 646)]), ease(r + 0.5, r + 1.2, T), RED, 13, shadow=0)
    strip(T, a)
    tag(T, a, "The real fax, 27 January 1986. From the Commission’s report")
    return ink.onto(f)


def refuse(T, a, b, i):
    f = sheet(i, 0.90)
    ink.clear(i)
    s, w = word("h8", "sign") - 0.2, word("h8", "won") - 0.25
    ink.line([(360, 640), (1560, 636)], ease(a + 0.2, a + 1.0, T), EDGE, 9, shadow=0)
    ink.line([(380, 560), (440, 620)], ease(s - 0.3, s - 0.1, T), EDGE, 11, shadow=0)
    ink.line([(440, 560), (380, 620)], ease(s - 0.2, s, T), EDGE, 11, shadow=0)
    ink.text("Allan McDonald, the company’s man in Florida", 360, 720, 62, EDGE, ease(a + 0.6, a + 1.6, T), "hand", shadow=0.0)
    ink.text("“I won’t.”", 990, 600, 230, RED, ease(w, w + 0.4, T), "marker", "m", shadow=0.0)
    strip(T, a - 1)
    tag(T, a, "A drawing. The words are from his testimony, February 1986")
    return ink.onto(f)


# ---------------------------------------------------------------- the launch
def cold(T, a, b, i):
    cam = path(T, [(a, 840, 1330, 760), (b, 860, 1000, 700)])
    f = pic("ice", cam, i)
    ink.clear(i)
    t = word("m1", "two") - 0.2
    ink.text(deg(2), 150, 260, 190, WHT, ease(t, t + 0.4, T))
    ink.text("36 °F", 160, 340, 66, WHT, ease(t + 0.3, t + 0.6, T), "hand")
    tag(T, a, "Real photograph, NASA. That morning")
    return ink.onto(f)


def liftoff(T, a, b, i):
    f = pic("launch", path(T, [(a, 690, 660, 780), (a + 2.6, 613, 372, 1215), (b + 0.1, 613, 345, 1205)]), i)
    ink.clear(i)
    ink.text("11:38 am", 130, 190, 96, WHT, ease(a + 0.3, a + 1.0, T), "type")
    tag(T, a, "Real photograph, NASA. Challenger, 28 January 1986")
    return ink.onto(f)


def puff(T, a, b, i):
    t, j = word("m3", "there") - 0.1, word("m3", "joint") - 0.2
    cam = path(T, [(a, 400, 240, 790), (t, 520, 300, 470), (b, 545, 305, 400)])
    f = pic("smoke", cam, i)
    ink.clear(i)
    ink.ring(*M(cam, [(640, 318)])[0], 64 * W / cam[2], 84 * W / cam[2], ease(t, t + 0.6, T), RED, 13, tilt=0)
    ink.line(M(cam, [(398, 302), (598, 302)]), ease(j, j + 0.4, T), YEL, 14)
    ink.text("the joint", *M(cam, [(402, 290)])[0], 96, YEL, ease(j + 0.2, j + 0.6, T))
    tag(T, a, "Real photograph, NASA. Less than three seconds after ignition")
    return ink.onto(f)


def clogged(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    s, c = word("m4", "stopped") - 0.2, word("m4", "clogged") - 0.3
    k = ease(c, c + 0.6, T)
    joint(T, 900, 520, 1.25, 56, 124, 1.0 - 0.75 * ease(s, s + 0.3, T), seed=400)
    if k > 0:
        r = np.random.default_rng(9)
        for j in range(int(60 * k)):
            dot((900 + r.uniform(6, 66) * 1.25, 520 + r.uniform(-20, 120) * 1.25), r.uniform(8, 19), [(96, 92, 88), (140, 134, 126), (62, 58, 56)][j % 3])
    ink.text("clogged?", 1270, 640, 112, YEL, ease(c + 0.3, c + 0.8, T))
    ink.arrow((1270, 610), (1010, 590), ease(c + 0.6, c + 1.0, T), 0.1, YEL, 12)
    return ink.onto(f)


def held(T, a, b, i):
    cam = path(T, [(a, 500, 470, 780), (b, 490, 450, 620)])
    f = pic("frame70", cam, i)
    ink.clear(i)
    n = 3 + 55 * clamp((T - a) / max(0.5, b - a - 0.15))
    ink.text(f"{int(n)} seconds", 130, 200, 110, WHT, ease(a, a + 0.3, T), "type")
    tag(T, a, "Real frame from a NASA tracking camera, 28 January 1986. Clock added by us")
    return ink.onto(f)


def flame(T, a, b, i):
    """Four frames of film, printed small on purpose: they are all there is, and enlarging them would only blur them."""
    f = board(T, i, 0.16)
    t = starts("m6") + 0.1
    for k in range(4):
        z = ease(t + 0.28 * k, t + 0.28 * k + 0.12, T)
        if z:
            s = P["flame"].m[0][2:220, [2, 190, 354, 536][k] : [2, 190, 354, 536][k] + 176]
            s = cv2.resize(s, (420, 520), interpolation=cv2.INTER_CUBIC)
            x = 66 + 456 * k
            f[258 : 258 + 520, x : x + 420] = cv2.addWeighted(f[258 : 258 + 520, x : x + 420], 1 - z, s, z, 0)
    ink.clear(i)
    for k, (x, y) in enumerate(((198, 176), (149, 200), (184, 192), (203, 194))):
        ink.ring(66 + 456 * k + x, 258 + y, 62, 50, ease(t + 0.9 + 0.12 * k, t + 1.3 + 0.12 * k, T), RED, 10, tilt=0)
    ink.text("59 seconds", 66, 190, 110, WHT, ease(a + 0.2, a + 0.8, T), "type")
    tag(T, a, "Real film frames, NASA")
    return ink.onto(f)


def houston(T, a, b, i):
    f = pic("control", path(T, [(a, 645, 466, 1285), (b, 560, 440, 960)]), i, dark=1 - ease(b - 0.7, b, T))
    ink.clear(i)
    t = starts("m7")
    ink.text("73 seconds", 1130, 210, 110, WHT, ease(t, t + 0.8, T), "type", alpha=1 - ease(b - 0.7, b, T))
    tag(T, a + 0.4, "Real photograph, NASA. Mission Control, Houston, moments later. Screen blurred by us", b - 0.5)
    return ink.onto(f)


# the seven, from left to right in the photograph: where each face is, and the name
SEVEN = [((370, 640), "Christa McAuliffe"), ((590, 500), "Greg Jarvis"), ((960, 640), "Judy Resnik"), ((1140, 470), "Dick Scobee"), ((1640, 550), "Ron McNair"), ((1890, 420), "Mike Smith"), ((2200, 560), "Ellison Onizuka")]
NAMES = [(330, 930, 0), (600, 990, 1), (820, 930, 0), (1010, 990, 1), (1290, 930, 0), (1470, 990, 1), (1672, 930, 0)]


def seven(T, a, b, i):
    k = ease(a + 0.1, a + 1.4, T) * (1 - ease(b - 1.2, b - 0.1, T))
    cam = path(T, [(a, 1238, 800, 2470), (b, 1238, 775, 2330, 0)])
    f = pic("crew", cam, i, dark=k)
    f = cv2.multiply(f, FOOT, scale=1 / 255.0)
    ink.clear(i)
    t0 = ends("m8") + 0.1
    al = 1 - ease(b - 1.2, b - 0.2, T)
    for j, ((_, name), (x, y, _r)) in enumerate(zip(SEVEN, NAMES)):
        t = t0 + 0.55 * j
        ink.text(name, x, y, 50, WHT, 1, "type", "m", ease(t, t + 0.7, T) * al)
    ink.text("Real photograph, NASA. The crew at the launch pad, January 1986", 960, 1052, 32, WHT, 1, "label", "m", 0.8 * ease(a + 1.0, a + 1.8, T) * al)
    return ink.onto(f)


FOOT = cv2.merge([np.repeat((255 * (1 - 0.80 * np.clip((np.arange(H) - 700) / 230.0, 0, 1) ** 1.1)).astype(np.uint8)[:, None], W, 1)] * 3)


# ---------------------------------------------------------------- what was missing
def clean(T, cam, t0, al=1.0):
    r = {}
    for j, d in enumerate(GOOD):
        n = r.get(d, 0)
        r[d] = n + 1
        t = t0 + 0.075 * j
        k = clamp((T - t) / 0.34)
        if k > 0:
            y = 0.0 + 0.135 * n
            p = G(cam, C(d), y + 2.6 * (1 - k * k))
            dot((p[0], p[1] - 2), 21 * W / cam[2], WHT, al)


def back(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    axes(T, FULL, a - 1.2)
    damaged(T, FULL, a - 0.6)
    m, w, g = word("x2", "missing") - 0.2, word("x3", "damage") - 0.3, word("x3", "wrong") - 0.6
    ink.text("your vote", 1120, 260, 100, YEL, ease(word("x1", "voted") - 0.2, word("x1", "voted") + 0.4, T), alpha=1 - ease(m - 0.3, m, T))
    ink.text("something is missing", 760, 250, 100, YEL, ease(m, m + 0.8, T), alpha=1 - ease(w - 0.4, w, T))
    ink.text("only flights with damage", 720, 250, 84, RED, ease(w, w + 0.8, T))
    x0, y0 = CX(10.3), CY(0.28)
    ink.line(loop(rect(x0, y0, CX(28.3) - x0, CY(-0.02) - y0)), ease(g, g + 1.0, T), WHT, 9)
    ink.text("nothing went wrong?", 960, y0 - 34, 76, WHT, ease(g + 0.4, g + 1.0, T), "hand", "m")
    ink.text("Redrawn from the Commission’s report, figure 6", 64, H - 12, 28, WHT, 1, "label", alpha=0.7)
    return ink.onto(f)


def reveal(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    h, w, q4, q20, m = starts("x4") + 0.35, starts("x5"), starts("x6"), starts("x7"), word("x8", "ring") - 0.4
    cam = path(T, [(m, *FULL), (m + 1.5, 560, 560, 2560)])
    low = 9.0 - 15 * ease(m, m + 1.3, T)
    y = CY(0)
    z = 1 - ease(m - 0.2, m + 0.3, T)
    if T > q4 - 0.1:
        for c0, c1, col, t in ((9.4, 18, ICE, q4), (18, 28.6, HOT, q20)):
            p = M(cam, rect(CX(c0), CY(3.35), CX(c1) - CX(c0), CY(0) - CY(3.35)))
            ink.fill(p, col, 0.13 * ease(t, t + 0.5, T))
        ink.line(M(cam, [(CX(18), CY(3.4)), (CX(18), y)]), ease(q4, q4 + 0.5, T), WHT, 6, 0.8)
    axes(T, cam, a - 2.0, low)
    damaged(T, cam, a - 2.0)
    clean(T, cam, h)
    ink.text("every one of them warm", 1080, 300, 80, WHT, ease(w + 0.2, w + 0.9, T), "marker", "m", 1 - ease(q4 - 0.3, q4, T))
    t = word("x6", "all") - 0.2
    ink.text("4 of 4", *G(cam, 13.7, 2.15), size(cam, 130), RED, ease(t, t + 0.4, T), "marker", "m")
    t = word("x7", "three") - 0.3
    ink.text("3 of 20", *G(cam, 21.6, 2.55), size(cam, 130), WHT, ease(t, t + 0.4, T), "marker", "m")
    t = word("x8", "over") - 0.35
    p = G(cam, -2, 0)
    ink.line([(p[0], p[1]), (p[0], G(cam, -2, 2.5)[1])], ease(t, t + 0.35, T), RED, 13)
    dot(p, 26, RED, ease(t, t + 0.1, T))
    ink.text("that morning", p[0] - 20, G(cam, -2, 2.72)[1], 104, RED, ease(t + 0.2, t + 0.7, T))
    ink.text(f"about {deg(-2)}", p[0] + 34, G(cam, -2, 2.05)[1], 78, WHT, ease(t + 0.5, t + 0.9, T), "hand")
    ink.text("Redrawn from the Commission’s report, figure 7", 64, H - 12, 28, WHT, 1, "label", alpha=0.7 * ease(h, h + 0.5, T))
    return ink.onto(f)


def sea(T, a, b, i):
    f = pic("tracks", path(T, [(a, 420, 430, 780), (b, 400, 500, 640)]), i, dark=0.94)
    ink.clear(i)
    tag(T, a, "Real photograph, NASA. A joint from the right-hand booster, recovered from the sea in 1986")
    return ink.onto(f)


# ---------------------------------------------------------------- the question
def inquiry(T, a, b, i):
    f = pic("commission", path(T, [(a, 620, 560, 1230), (b, 640, 660, 860)]), i, dark=0.95)
    ink.clear(i)
    tag(T, a, "Real photograph, NASA. The Commission arrives in Florida, March 1986")
    return ink.onto(f)


def turned(T, a, b, i):
    """The sentence he was used to, and the same sentence turned over."""
    f = board(T, i, 0.22)
    ink.clear(i)
    s, w = word("t3", "safe") - 0.8, word("t3", "wasn") - 0.7
    d = 0.45 * ease(w - 0.2, w + 0.2, T)
    ink.text("Prove it’s safe.", 960, 360, 190, WHT, ease(s, s + 0.7, T), "marker", "m", 1 - d)
    c = word("t3", "couldn") - 0.3
    ink.text("Prove it isn’t.", 960, 760, 190, RED, ease(w, w + 0.6, T), "marker", "m")
    for sg in (1,):
        t = np.linspace(-1.2, 1.2, 40)
        ink.line(np.stack([960 + sg * (690 + 120 * np.cos(t)), 520 + sg * 190 * np.sin(t)], 1), ease(w - 0.3, w + 0.4, T), YEL, 14)
    ink.line([(1722, 716), (1700, 700)], ease(w + 0.35, w + 0.45, T), YEL, 14)
    k = word("t4", "days") - 0.2
    ink.text("“We had to prove to them that we weren’t ready.”", 960, 960, 60, YEL, ease(k, k + 1.0, T), "type", "m")
    ink.text("Bob Lund to the Commission, February 1986", 960, 1030, 44, DIM, ease(k + 0.6, k + 1.2, T), "label", "m")
    return ink.onto(f)


def top(T, a, b, i):
    f = board(T, i, 0.24)
    ink.clear(i)
    n = word("t5", "never") - 0.2
    rows = [("the engineers", "“no”", YEL), ("their managers", "“go”", WHT), ("NASA’s booster team", "heard both", WHT), ("the final “go”", "never knew", RED)]
    for k, (s, r, c) in enumerate(rows):
        t = a + 0.25 + 0.35 * k if k < 3 else word("t5", "final") - 0.4
        y = 960 - 235 * k
        ink.line(loop(rect(330, y - 130, 760, 140)), ease(t, t + 0.5, T), c, 9)
        ink.text(s, 710, y - 36, 64, c, ease(t + 0.1, t + 0.5, T), "marker", "m")
        ink.text(r, 1160, y - 30, 88, c, ease(t + 0.3 if k < 3 else n, (t + 0.3 if k < 3 else n) + 0.5, T), "hand")
        if 0 < k < 3:
            ink.arrow((710, y + 95), (710, y + 24), ease(t, t + 0.3, T), 0, DIM, 9, 26)
    y = 960 - 235 * 3
    ink.line([(650, y + 30), (770, y + 80)], ease(n, n + 0.2, T), RED, 15)
    ink.line([(770, y + 30), (650, y + 80)], ease(n + 0.15, n + 0.35, T), RED, 15)
    return ink.onto(f)


def ask(T, a, b, i):
    q = starts("t7")
    f = pic("launch", path(T, [(a, 613, 470, 1200), (b, 640, 300, 760)]), i, _colour.DAY, 0.62 - 0.22 * ease(q - 0.4, q, T))
    ink.clear(i)
    ink.text("“Prove it isn’t safe.”", 960, 400, 130, WHT, ease(word("t6", "prove") - 0.1, word("t6", "prove") + 0.8, T), "marker", "m", 1 - 0.6 * ease(q - 0.2, q + 0.2, T))
    ink.text("Prove that it is.", 960, 660, 200, YEL, ease(q, q + 0.9, T), "marker", "m")
    tag(T, a, "Real photograph, NASA, darkened. Challenger, 28 January 1986")
    return ink.onto(f)


DAMX = [(210, 930), (520, 520), (620, 520), (960, 930)]


def ending(T, a, b, i):
    f = board(T, i, 0.24)
    ink.clear(i)
    n = starts("e2")
    al = 1 - ease(n - 0.3, n, T)
    ink.text("What was your vote?", 150, 230, 118, YEL, ease(a + 0.1, a + 0.8, T), alpha=al)
    for s, x in (("launch", 150), ("wait", 560)):
        t = word("e1", s) - 0.15
        ink.line(loop(rect(x, 330, 360, 170)), ease(t, t + 0.4, T), WHT, 11, al)
        ink.text(s, x + 180, 448, 100, WHT, ease(t + 0.1, t + 0.4, T), "marker", "m", al)
    if T > n - 0.1:
        ink.fill(np.array([(120, 575), (478, 575), (210, 930), (120, 930)], float), (70, 120, 150), 0.6 * ease(n, n + 0.5, T))
        ink.line([(110, 575), (478, 575)], ease(n, n + 0.4, T), (150, 200, 225), 8)
        ink.line(DAMX, ease(n, n + 0.8, T), WHT, 12)
        ink.line([(100, 934), (1060, 934)], ease(n + 0.2, n + 0.9, T), DIM, 9)
        l, g = word("e2", "leaking") - 0.2, word("e2", "lunchtime") - 0.3
        ink.line(smooth([(300, 850), (520, 800), (700, 780), (820, 800), (900, 880), (1000, 925)]), ease(l, l + 1.0, T), (196, 140, 84), 13 + 26 * ease(g, g + 1.0, T))
        ink.text("the leak", 640, 690, 72, YEL, ease(l + 0.4, l + 0.8, T))
        ink.text("before noon: gone", 180, 450, 100, RED, ease(g + 0.4, g + 1.1, T))
        ink.text("Teton Dam, 1976", 585, 1010, 62, DIM, ease(g + 1.0, g + 1.7, T), "hand", "m")
    return mix(ink.onto(f), np.zeros_like(f), ease(b - 0.6, b, T))


# (first line it covers, lead in seconds before that line, function)
SHOTS = [
    ("o1", 0.35, icicles),
    ("o2", 0.35, behind),
    ("o3", 0.3, dont),
    ("o5", 0.4, same),
    ("o7", 0.35, promise),
    ("r1", 0.45, boosters),
    ("r2", 0.3, seal),
    ("r3", 0.3, rubber),
    ("r3b", 0.2, pencil),
    ("r4", 0.4, gap),
    ("r6", 0.35, slow),
    ("r8", 0.4, soot),
    ("r9", 0.3, memo),
    ("k1", 0.6, night),
    ("k2", 0.3, usa),
    ("k3", 0.3, thermo),
    ("k4", 0.35, pushback),
    ("k6", 0.4, mute),
    ("v1", 0.5, chart),
    ("v5", 0.35, luck),
    ("v6", 0.35, waiting),
    ("v7", 0.3, vote),
    ("h1", 0.5, half),
    ("h2", 0.35, argue),
    ("h3", 0.35, lund),
    ("h4", 0.3, hats),
    ("h5", 0.6, four),
    ("h7", 0.4, fax),
    ("h8", 0.35, refuse),
    ("m1", 0.6, cold),
    ("m2", 0.45, liftoff),
    ("m3", 0.4, puff),
    ("m4", 0.4, clogged),
    ("m5", 0.3, held),
    ("m6", 0.4, flame),
    ("m7", 0.5, houston),
    ("m8", 0.7, seven),
    ("x1", 0.5, back),
    ("x4", 0.5, reveal),
    ("x9", 0.5, sea),
    ("t1", 0.5, inquiry),
    ("t3", 0.4, turned),
    ("t5", 0.5, top),
    ("t6", 0.5, ask),
    ("e1", 0.5, ending),
]
