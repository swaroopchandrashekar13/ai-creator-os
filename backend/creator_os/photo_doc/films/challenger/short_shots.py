"""The vertical Short, framed for a phone from the start: same photographs, same pen, its own shots."""

from . import shots as _film
from .shots import *  # noqa: F403

BASED_ON = (_film,)  # these drawings change when the film's do
CAPTIONED = True
TAIL = 0.15
w = word
LOW = 9.0


def note(T, a, s, y=1500, b=1e9):
    al = min(ease(a, a + 0.4, T), 1 - ease(b - 0.3, b, T))
    ink.text(s, 60, y, 34, WHT, 1, "label", alpha=0.88 * al)


def chunks() -> list[tuple[float, float, str]]:
    """Captions: up to four spoken words at a time, on the beat they are said."""
    found: list[list] = []
    for i, x in LINES.items():
        t, n, g = x["caption"].split(), len(x["words"]), []
        for k, q in enumerate(t):
            g.append((k, q))
            last = k == len(t) - 1
            if last or q[-1] in ".?!,:" or len(g) >= 4 or len(" ".join(z[1] for z in g)) > 17:
                at = starts(i) + (x["words"][min(n - 1, round(g[0][0] * n / len(t)))][1] if n else 0)
                found.append([at - 0.04, ends(i) + 0.15 if last else 0, " ".join(z[1] for z in g)])
                g = []
    for p, q in zip(found, found[1:]):
        p[1] = p[1] or q[0]
    found[0][0] = 0.0  # words from the very first frame: it is the one people scroll past
    return [tuple(p) for p in found]


def captions(T, y=1380):
    for a, b, s in chunks():
        if a <= T < b:
            z = 1 + 0.10 * (1 - out(a, a + 0.12, T))
            ink.text(s, 540, y, int(96 * z), WHT, 1, "label", "m", shadow=0.95)


def SX(c, low=LOW):
    return 120 + (c - low) / (28.8 - low) * 860


def SY(n):
    return 1180 - n * 215


def frame(T, t0, low=LOW):
    ink.line([(100, SY(0)), (1000, SY(0))], ease(t0, t0 + 0.5, T), WHT, 9)
    if low > 8:
        ink.line([(100, SY(0)), (100, SY(3.35))], ease(t0 + 0.1, t0 + 0.6, T), WHT, 9)
        ink.text("damage", 84, SY(3.5), 66, WHT, ease(t0 + 0.2, t0 + 0.6, T), "hand")
    for c in range(int(math.ceil(low / 10) * 10), 29, 10):
        ink.text(deg(c), SX(c, low), SY(0) + 72, 52, DIM, ease(t0 + 0.3, t0 + 0.6, T), "label", "m")


def reds(T, t0, low=LOW):
    for j, (d, n) in enumerate(BAD):
        z = ease(t0 + 0.08 * j, t0 + 0.08 * j + 0.18, T)
        if z:
            dot((SX(C(d), low), SY(n)), 25, RED, z)


def whites(T, t0, low=LOW):
    seen = {}
    for j, d in enumerate(GOOD):
        n = seen[d] = seen.get(d, -1) + 1
        k = clamp((T - t0 - 0.06 * j) / 0.34)
        if k > 0:
            dot((SX(C(d), low), SY(0.17 * n + 3.4 * (1 - k * k)) - 2), 22, WHT)


def v_ice(T, a, b, i):
    f = pic("ice", path(T, [(a, 905, 990, 330), (b, 760, 1010, 640)]), i)
    ink.clear(i)
    captions(T)
    note(T, 0.1, "Real photograph, NASA. 28 January 1986")
    return ink.onto(f)


def v_dont(T, a, b, i):
    f = pic("crawler", path(T, [(a, 606, 500, 545), (b, 606, 480, 470)]), i, NIGHT, 0.60)
    ink.clear(i)
    d, c = w("s2", "don") - 0.1, w("s2", "cold") - 0.2
    ink.text("“Don’t", 540, 330, 200, WHT, ease(d, d + 0.3, T), "marker", "m")
    ink.text("launch.”", 540, 520, 200, WHT, ease(d + 0.25, d + 0.6, T), "marker", "m")
    ink.text("too cold", 540, 1150, 170, ICE, ease(c, c + 0.4, T), "marker", "m")
    captions(T)
    note(T, a, "Real photograph, NASA, darkened. Challenger, December 1985")
    return ink.onto(f)


def v_compare(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    frame(T, a)
    reds(T, w("s3", "every") - 0.2)
    c, h, p = w("s3", "cold") - 0.2, w("s3", "warm") - 0.2, w("s3", "no") - 0.1
    ink.ring(SX(C(53)), SY(3), 62, 62, ease(c, c + 0.4, T), ICE, 12, tilt=0)
    ink.text("cold", SX(C(53)) + 90, SY(3) + 30, 100, ICE, ease(c + 0.1, c + 0.4, T))
    ink.ring(SX(C(75)), SY(2), 62, 62, ease(h, h + 0.4, T), HOT, 12, tilt=0)
    ink.text("warm", SX(C(75)) - 80, SY(2) - 100, 100, HOT, ease(h + 0.1, h + 0.4, T), "marker", "m")
    ink.text("no pattern", 540, 310, 130, WHT, ease(p, p + 0.4, T), "marker", "m")
    captions(T)
    note(T, a, "Redrawn from the Commission’s report")
    return ink.onto(f)


def v_go(T, a, b, i):
    f = pic("launch", path(T, [(a, 700, 560, 545), (b, 720, 485, 540)]), i)
    ink.clear(i)
    g = w("s4", "go") - 0.08
    ink.text("“Go.”", 800, 600, 180, WHT, ease(g, g + 0.2, T), "marker", "m")
    captions(T)
    note(T, a, "Real photograph, NASA. Challenger, 28 January 1986")
    return ink.onto(f)


def v_seven(T, a, b, i):
    k = ease(a, a + 0.5, T) * (1 - ease(b - 0.4, b, T))
    cam = path(T, [(a, 1238, 800, 2440), (b, 1238, 800, 2330, 0)])
    f = pic("crew", cam, i, dark=k)
    y0, y1 = (int(round(v)) for v in M(cam, [(0, 4), (0, 1680)])[:, 1])
    f[: max(0, y0)] = 0
    f[y1:] = 0
    ink.clear(i)
    note(T, a + 0.4, "Real photograph, NASA. January 1986", 1580, b)
    ink.text("7 people died.", 540, 1480, 90, WHT, 1, "type", "m", ease(starts("s5"), starts("s5") + 0.5, T) * (1 - ease(b - 0.4, b, T)))
    return ink.onto(f)


def v_missing(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    frame(T, a - 1)
    reds(T, a - 1)
    q, e = w("s6", "missing") - 0.2, ends("s6") + 0.1
    ink.text("what’s", 560, 215, 140, YEL, ease(q, q + 0.3, T), "marker", "m")
    ink.text("missing?", 560, 350, 140, YEL, ease(q + 0.2, q + 0.6, T), "marker", "m")
    left = 3 - (T - e)
    if T > e and left > 0:
        ink.text(str(int(math.ceil(left))), 540, 1460, 190, YEL, 1, "marker", "m")
        ink.ring(540, 1395, 130, 130, left / 3 * 0.93, YEL, 12, tilt=0)
    captions(T)
    return ink.onto(f)


def v_reveal(T, a, b, i):
    f = board(T, i)
    ink.clear(i)
    h, al, ev, m = w("s7", "here") - 0.1, w("s8", "all") - 0.1, w("s8", "every") - 0.1, starts("s9") - 0.15
    low = LOW - 14.5 * ease(m, m + 0.9, T)
    for c0, c1, col, t in ((18, 28.8, HOT, al), (9.3, 18, ICE, ev)):
        x0, x1 = SX(c0, low), SX(c1, low)
        ink.fill(rect(x0, SY(3.3), x1 - x0, SY(0) - SY(3.3)), col, 0.16 * ease(t, t + 0.4, T))
    frame(T, a - 1, low)
    reds(T, a - 1, low)
    whites(T, h, low)
    f1 = 1 - ease(m - 0.1, m + 0.2, T)
    ink.text("all warm", SX(23.4, low), SY(2.6), 100, WHT, ease(al, al + 0.4, T), "marker", "m", f1)
    ink.text("4 of 4", SX(13.8, low), SY(2.05), 100, RED, ease(ev + 0.4, ev + 0.8, T), "marker", "m", f1)
    t = w("s9", "here") - 0.25
    x = SX(-2, low)
    ink.line([(x, SY(0)), (x, SY(3.3))], ease(t, t + 0.3, T), RED, 14)
    dot((x, SY(0)), 32, RED, ease(t, t + 0.1, T))
    ink.text("that", x - 20, 305, 130, RED, ease(t + 0.1, t + 0.3, T))
    ink.text("morning", x - 20, 435, 130, RED, ease(t + 0.2, t + 0.5, T))
    captions(T)
    note(T, a, "Redrawn from the Commission’s report, 1986")
    return ink.onto(f)


SHOTS = [
    ("s1", 0.35, v_ice),
    ("s2", 0.2, v_dont),
    ("s3", 0.25, v_compare),
    ("s4", 0.25, v_go),
    ("s5", 0.4, v_seven),
    ("s6", 0.5, v_missing),
    ("s7", 0.15, v_reveal),
]
