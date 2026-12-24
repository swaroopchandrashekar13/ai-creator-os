"""The vertical Short, framed for a phone from the start: same photographs, same rooms, its own shots.

Its chart stands upright, because a phone does: warm at the top, cold at the bottom, like a thermometer."""

from ... import parts as _parts
from . import shots as _film
from .shots import *  # noqa: F403

BASED_ON = (_film, _parts)  # these drawings change when the film's do
CAPTIONED = True
TAIL = 0.15
w = word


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


def captions(T, y=1430):
    for a, b, s in chunks():
        if a <= T < b:
            z = 1.0  # the words change; they don't jump
            ink.text(s, 540, y, int(88 * z), WHT, 1, "label", "m", shadow=0.95)


TOPF, BOTF = 82.5, 51.0  # °F at the two ends of the line


def Y(f, low=BOTF):
    return 340 + (TOPF - f) / (TOPF - low) * 880


def upright(T, reds_, whites_=None, low=BOTF, cw=None):
    """Every flight on one upright line: damaged on the left, undamaged on the right."""
    r = 17 - 3 * clamp((BOTF - low) / 27)
    ink.line([(540, 320), (540, 1240)], 1, WHT, 6, ease(reds_ - 0.6, reds_, T), 0)
    for flights, t0, sg, col, step in ((BAD, reds_, -1, RED, 0.08), (GOOD, whites_, 1, WHT, 0.06)):
        n = {}
        for j, f in enumerate(flights):
            if t0 is None:
                break
            k = n[f] = n.get(f, 0) + 1
            dot((540 + sg * (34 + r + (k - 1) * 2.5 * r), Y(f, low)), r * 1.25, col, ease(t0 + step * j, t0 + step * j + 0.3, T))
    if cw:
        typed("warm", 540, 290, 60, T, cw[1], HOT, "m")
        typed("cold", 540, 1300, 60, T, cw[0], ICE, "m")


def behind(T, b, i, dark=0.42):
    return pic("launch", path(T, [(0, 640, 560, 560), (b, 640, 520, 520)]), i, NIGHT, dark)


def v_puzzle(T, a, b, i):
    """The first frame already asks the question."""
    f = behind(T, b, i)
    ink.clear(i)
    d = w("s2", "dot") - 0.2
    upright(T, a - 2, cw=(w("s2", "cold") - 0.2, w("s2", "warm") - 0.2))
    ink.text("What’s missing?", 540, 190, 108, WHT, 1, "type", "m")
    typed("damaged", 440, 1180, 50, T, d + 0.6, RED, "r")
    captions(T)
    note(T, 0.3, "Real photograph behind, NASA. Chart redrawn from the Commission’s report")
    return ink.onto(f)


def v_no(T, a, b, i):
    f = pic("ice", path(T, [(a, 800, 1000, 560), (b, 770, 1020, 640)]), i, dark=0.85)
    ink.clear(i)
    n = w("s3", "no") - 0.05
    ink.text("No.", 540, 420, 250, WHT, 1, "type", "m", ease(n, n + 0.12, T))
    captions(T)
    note(T, a, "Real photograph, NASA. Challenger’s launch pad, 28 January 1986")
    return ink.onto(f)


def v_room(T, a, b, i):
    f = rebuilt("phone_tall", path(T, [(a, 405, 720, 800), (b, 405, 730, 730)]), i, 0.92, dx=-10 + 20 * T / b)
    ink.clear(i)
    typed("no clear", 540, 300, 104, T, w("s4", "no") - 0.1, WHT, "m")
    typed("pattern", 540, 420, 104, T, w("s4", "no") - 0.1, WHT, "m")
    captions(T)
    note(T, a, "Reconstruction")
    return ink.onto(f)


def v_reveal(T, a, b, i):
    f = behind(T, b, i, 0.34)
    ink.clear(i)
    m, h, al, c = w("s5", "missing") - 0.1, w("s6", "here") - 0.1, w("s6", "all") - 0.1, w("s7", "challenger") - 0.1
    low = BOTF - 27 * ease(c - 0.9, c + 0.3, T)
    q = ease(m, m + 0.4, T) * (1 - ease(h - 0.1, h + 0.3, T))
    ink.fill(rect(600, 330, 330, 900), (232, 226, 210), 0.10 * q)
    ink.line(loop(rect(600, 330, 330, 900)), 1, WHT, 5, 0.9 * q, 0)
    ink.text("?", 765, 850, 260, WHT, 1, "type", "m", q)
    upright(T, a - 2, h, low, (a - 2, a - 2))
    ink.text("damaged", 440, 230, 56, RED, 1, "type", "r", ease(h + 0.8, h + 1.2, T))
    ink.text("not damaged", 620, 230, 56, WHT, 1, "type", "l", ease(h + 0.8, h + 1.2, T))
    if T > c:
        v = ease(c + 0.1, c + 0.5, T)
        dot((476, Y(28, low)), 27, RED, v)
        ink.ring(476, Y(28, low), 52, 52, 1, YEL, 6, tilt=0, alpha=v)
        typed("Challenger", 590, Y(28, low) - 4, 64, T, c + 0.2, YEL)
        typed(f"{deg(-2)}", 590, Y(28, low) + 66, 56, T, c + 0.4)
    captions(T)
    note(T, a, "Real photograph behind, NASA. Chart redrawn from the Commission’s report")
    return ink.onto(f)


def v_why(T, a, b, i):
    """The answer is on the screen, and now there is a new question."""
    cam = path(T, [(a, 880, 495, 557), (b, 880, 495, 540)])
    f = rebuilt("clock", (cam[0], cam[1], 700), i, 0.95)
    ink.clear(i)
    hands((cam[0], cam[1], 700), 30 + 30 * ease(a + 0.2, b - 0.3, T))
    y, n = w("s8", "yes") - 0.1, w("s8", "no") - 0.1
    typed("No.", 300, 330, 150, T, a + 0.1, WHT, "m")
    typed("Yes?", 780, 330, 150, T, y, YEL, "m")
    typed("30 minutes", 540, 450, 70, T, w("s8", "thirty") - 0.1, WHT, "m")
    captions(T)
    note(T, a, "Reconstruction")
    return ink.onto(f)


def v_hat(T, a, b, i):
    """The last picture is one that the film explains, and it says where the film is."""
    f = rebuilt("hat_tall", path(T, [(a, 405, 720, 800), (b, 405, 735, 730)]), i, dx=-10 + 20 * T / b)
    ink.clear(i)
    g = w("s9", "full") - 0.5
    captions(T)
    typed("The 30 minutes", 540, 300, 100, T, a + 0.2, WHT, "m")
    k = ease(g, g + 0.4, T)
    ink.fill(rect(110, 1130, 860, 130), (232, 226, 210), 0.96 * k)
    ink.fill(rect(110, 1130, 14, 130), RED, k)
    ink.text("Full film: tap the link below", 555, 1212, 48, (34, 32, 34), 1, "type", "m", k, 0.0)
    ink.arrow((200, 1290), (200, 1350), ease(g + 0.3, g + 0.6, T), 0, WHT, 10, 30)
    note(T, a, "Reconstruction")
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_puzzle),
    ("s3", 0.2, v_no),
    ("s4", 0.15, v_room),
    ("s5", 0.35, v_reveal),
    ("s8", 0.4, v_why),
    ("s9", 0.2, v_hat),
]
