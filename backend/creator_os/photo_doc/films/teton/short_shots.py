"""The vertical Short, framed for a phone from the start. The photographs are wide, so they stand in a band across the middle, whole:
a hole in a dam only means something when the dam can be seen around it."""

from ... import colour as _colour
from ... import parts as _parts
from ... import scenes as _scenes
from . import shots as _film
from .shots import *  # noqa: F403

BASED_ON = (_film, _parts, _scenes)  # these drawings change when the film's do
CAPTIONED = True
TAIL = 0.15
TALL = {n: Still(SCENES / f"{n}.jpg") for n in ("glasses_tall", "phone_tall")}
TOP, BAND = 400, 900  # where the band starts, and how high it is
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
            ink.text(s, 540, y, 88, WHT, 1, "label", "m", shadow=0.95)


def tall(n, cam, i, dark=1.0, dx=0.0):
    return develop_colour(TALL[n].at(*cam, dx, 0.0), i, _colour.DAY, dark)


def band(T, i, view):
    """A wide picture across the middle of the screen; `view` is what a full-height camera sees, of which the middle is used."""
    f = board(T, i, 0.34)
    y = (H - BAND) // 2
    f[TOP : TOP + BAND] = view[y : y + BAND]
    return f


def v_which(T, a, b, i):
    """The first frame already asks the question."""
    f = tall("glasses_tall", path(T, [(a, 540, 760, 860), (b, 540, 760, 790)]), i, 1.0)
    ink.clear(i)
    ink.text("Which one", 540, 230, 116, WHT, 1, "type", "m")
    ink.text("is dangerous?", 540, 350, 116, WHT, 1, "type", "m")
    captions(T)
    note(T, 0.3, "Reconstruction, to show the difference")
    return ink.onto(f)


def v_clear(T, a, b, i):
    f = tall("glasses_tall", path(T, [(a, 540, 760, 790), (a + 0.9, 352, 745, 610), (b, 352, 745, 580)]), i, 1.12)
    ink.clear(i)
    c = w("s2", "clear") - 0.2
    typed("clear", 540, 240, 130, T, c, WATER, "m")
    typed("can be normal", 540, 340, 76, T, w("s2", "normal") - 0.5, WHT, "m")
    captions(T)
    note(T, a - 1, "Reconstruction, to show the difference")
    return ink.onto(f)


def v_mud(T, a, b, i):
    f = tall("glasses_tall", path(T, [(a, 352, 745, 580), (a + 0.9, 720, 745, 610), (b, 720, 745, 575)]), i, 1.12)
    ink.clear(i)
    m, q = w("s3", "muddy") - 0.2, w("s3", "where") - 0.2
    typed("muddy", 540, 240, 130, T, m, MUD, "m")
    typed("Where does it come from?", 540, 345, 68, T, q, WHT, "m")
    captions(T)
    note(T, a - 1, "Reconstruction, to show the difference")
    return ink.onto(f)


def v_inside(T, a, b, i):
    v = develop_colour(SEEP.frame(T + 20, reach=1.0, grow=0.30 + 0.70 * ease(a, b, T), mud=1.0, cam=(720, 405, 972)), i, _colour.DAY, 1.04)
    f = band(T, i, v)
    ink.clear(i)
    typed("The mud is the dam.", 540, 290, 92, T, w("s4", "inside") - 0.2, WHT, "m")
    captions(T)
    note(T, a - 0.5, "Reconstruction: a cut through the edge of the dam")
    return ink.onto(f)


def photo(T, i, cam, keys):
    n = keys[0][1]
    f = P[f"hole{n}"].at(*cam)
    for t, m in keys[1:]:
        k = ease(t, t + 0.5, T)
        if k > 0:
            f = mix(f, P[f"hole{m}"].at(*cam), k)
    return develop_colour(f, i)


def v_seven(T, a, b, i):
    f = band(T, i, photo(T, i, path(T, [(a, 1240, 700, 1200), (b, 1230, 690, 1090)]), [(a, 1)]))
    ink.clear(i)
    typed("Teton Dam, Idaho", 540, 220, 92, T, a + 0.1, WHT, "m")
    typed("5 June 1976", 540, 320, 68, T, a + 0.3, YEL, "m")
    captions(T)
    note(T, a, "Real photograph, US Bureau of Reclamation. Later that morning")
    return ink.onto(f)


def v_hole(T, a, b, i):
    """The four photographs lie on one another, so only the hole moves. Then the dam is gone."""
    n = w("s6", "before") - 0.1
    if T < n:
        f = band(T, i, photo(T, i, (1235, 566, 776), [(a, 2), (a + 0.9, 3), (a + 1.9, 4)]))
        ink.clear(i)
        typed("real photographs", 540, 290, 92, T, a - 1, WHT, "m")
    else:
        f = band(T, i, pic("breach", path(T, [(n, 700, 640, 1180), (b, 690, 620, 1000)]), i))
        ink.clear(i)
        typed("11:57 am", 540, 290, 116, T, n, YEL, "m")
    captions(T)
    note(T, a - 1, "Real photographs, US Bureau of Reclamation. Lined up by us")
    return ink.onto(f)


def v_call(T, a, b, i):
    f = tall("phone_tall", path(T, [(a, 540, 700, 760), (b, 540, 710, 680)]), i, 0.95, dx=-8 + 16 * T / b)
    ink.clear(i)
    typed("10:43 am", 540, 230, 116, T, w("s7", "until") - 0.2, WHT, "m")
    typed("the first call to the valley", 540, 325, 58, T, w("s7", "until") + 0.1, DIM, "m")
    captions(T)
    note(T, a, "Reconstruction")
    return ink.onto(f)


def v_end(T, a, b, i):
    """The question that the film answers, and where the film is."""
    f = tall("phone_tall", path(T, [(a, 540, 710, 680), (b, 540, 720, 600)]), i, 0.80, dx=8 * T / b)
    ink.clear(i)
    g = w("s8", "full") - 0.5
    captions(T)
    typed("Would you", 540, 230, 116, T, a, WHT, "m")
    typed("have waited?", 540, 350, 116, T, a, WHT, "m")
    k = ease(g, g + 0.4, T)
    ink.fill(rect(110, 1130, 860, 130), PAPER, 0.96 * k)
    ink.fill(rect(110, 1130, 14, 130), RED, k)
    ink.text("Full film: tap the link below", 555, 1212, 48, (34, 32, 34), 1, "type", "m", k, 0.0)
    ink.arrow((200, 1290), (200, 1350), ease(g + 0.3, g + 0.6, T), 0, WHT, 10, 30)
    note(T, a - 1, "Reconstruction")
    return ink.onto(f)


SHOTS = [
    ("s1", 0.1, v_which),
    ("s2", 0.3, v_clear),
    ("s3", 0.35, v_mud),
    ("s4", 0.3, v_inside),
    ("s5", 0.35, v_seven),
    ("s6", 0.25, v_hole),
    ("s7", 0.4, v_call),
    ("s8", 0.25, v_end),
]
