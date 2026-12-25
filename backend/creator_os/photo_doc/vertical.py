"""What every vertical Short needs: captions, a label, a band for wide pictures, and the last card with the way to the film.

A Short is one part of a small series around a film. Each part is complete in itself, and its last card says two things: where the full
film is, and what the next part is about. The number of the part is small on purpose: "part 2 of 3" as a title got the fewest views
of anything on this channel, and a question got the most."""
from __future__ import annotations

from . import kit
from .kit import DIM, INK, RED, WHT, YEL, ease, ends, starts
from .parts import rect, typed

TOP, BAND = 400, 900  # where the band for a wide picture starts, and how high it is
PAPER = (232, 226, 210)


def note(T, a, s, y=1500, b=1e9):
    """What the picture is: real or reconstructed, and from whom."""
    al = min(ease(a, a + 0.4, T), 1 - ease(b - 0.3, b, T))
    w = kit.sprite(s, 34, "label")[0].shape[1] - 34
    INK.fill(rect(48, y - 32, w + 24, 44), (12, 13, 17), 0.36 * al)
    INK.text(s, 60, y, 34, WHT, 1, "label", alpha=0.90 * al)


def chunks() -> list[tuple[float, float, str]]:
    """Captions: up to four spoken words at a time, on the beat they are said."""
    found: list[list] = []
    for i, x in kit.LINES.items():
        t, n, g = x["caption"].split(), len(x["words"]), []
        for k, q in enumerate(t):
            g.append((k, q))
            last = k == len(t) - 1
            if last or q.rstrip("”’)")[-1:] in tuple(".?!,:") or len(g) >= 4 or len(" ".join(z[1] for z in g)) > 17:
                at = starts(i) + (x["words"][min(n - 1, round(g[0][0] * n / len(t)))][1] if n else 0)
                found.append([at - 0.04, ends(i) + 0.15 if last else 0, " ".join(z[1] for z in g)])
                g = []
    for p, q in zip(found, found[1:]):
        p[1] = p[1] or q[0]
    found[0][0] = 0.0  # words from the very first frame: it is the one people scroll past
    return [tuple(p) for p in found]


def captions(T, y=1430):
    """On a dark plate that only shows where the picture behind it is bright."""
    for a, b, s in chunks():
        if a <= T < b:
            size = 88 if len(s) < 21 else 76
            w = kit.sprite(s, size, "label")[0].shape[1] - 2 * (size // 2)
            INK.fill(rect(540 - w / 2 - 26, y - 0.86 * size, w + 52, 1.20 * size), (12, 13, 17), 0.42)
            INK.text(s, 540, y, size, WHT, 1, "label", "m", shadow=0.95)


def band(back, view):
    """A wide picture across the middle; `view` is what a full-height camera sees, of which the middle is used."""
    y = (kit.H - BAND) // 2
    back[TOP : TOP + BAND] = view[y : y + BAND]
    return back


def in_band(p):
    """Where a point of the full-height view ends up when the view stands in the band."""
    return p[0], p[1] + TOP - (kit.H - BAND) / 2


def finish(T, t, part, why, what):
    """The way to the film, and then the next part, which is the reason to subscribe."""
    k = ease(t, t + 0.4, T)
    INK.fill(rect(110, 990, 860, 124), PAPER, 0.97 * k)
    INK.fill(rect(110, 990, 14, 124), RED, k)
    INK.text("Full film: tap the link below", 555, 1068, 48, (34, 32, 34), 1, "type", "m", k, 0.0)
    q = ease(t + 0.5, t + 0.9, T)
    INK.fill(rect(110, 1134, 860, 176), (14, 16, 22), 0.74 * q)
    INK.arrow((168, 1160), (168, 1280), ease(t + 0.5, t + 0.9, T), 0, WHT, 9, 28)
    INK.text(why, 226, 1202, 46, YEL, 1, "type", "l", q, 0.0)
    INK.text(what, 226, 1272, 46, WHT, 1, "type", "l", q, 0.0)
    typed(part, 540, 150, 44, T, t + 0.5, DIM, "m")
