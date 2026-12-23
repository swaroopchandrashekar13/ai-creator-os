"""Sound for the vertical Short, from the same instruments as the film."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403


def build(P, END):
    m = Mix(END)
    w = word
    hit = lambda at, x, g, pan=0.0, wet=0.35: m.add(x, at, g, pan, wet)
    ink = lambda at, d, g=0.5, n=1, pan=0.0: hit(at, pen(d, 1.0, n), g, pan, 0.25)
    beat = 60 / 96 / 2
    Dm, Bb, Gm, A = (38, 50, 57, 62, 65), (34, 46, 53, 62, 65), (31, 43, 50, 58, 62), (33, 45, 52, 57, 61)
    a0, a1, a2, a3, a4, a5, a6, a7 = [P[k][0] for k in ("v_model", "v_drop", "v_safe", "v_chart", "v_falls", "v_climb", "v_people", "v_end")]
    for at, ch, L in (
        (0, Dm, a1 + 1),
        (a1, Bb, a2 - a1 + 1),
        (a2, Gm, a3 - a2 + 1),
        (a3, Dm, a4 - a3),
        (a7, Bb, 3.2),
        (a7 + 2.6, Dm, END - a7 - 2.6),
    ):
        m.add(pad(ch, L, 0.5, 0.7, 1.6), at, 0.55, wet=0.4)
    t, k = beat * 2, 0
    pat = [50, 57, 53, 57, 50, 57, 55, 57]
    e = ends("v4") + 0.15
    while t < a4 - 0.25:
        m.add(
            pluck(note(pat[k % 8]), 0.9),
            t,
            float(np.interp(t, [0, a2, a3, a4], [0.18, 0.26, 0.34, 0.55])) * (1.15 if k % 4 == 0 else 0.8),
            pan=0.4 * (-1) ** k,
            wet=0.45,
        )
        t += beat
        k += 1
    m.add(boom(56, 28, 2.4), 0, 0.38)
    m.add(water(a2, lin([(0, 1), (a2 - 0.6, 1), (a2, 0)]), 21, 220, 2600), 0, 0.17, wet=0.3)
    q = w("v0", "isn")
    m.add(whoosh(1.3, 160, 2400), q - 0.1, 1.0, wet=0.4)
    hit(q + 1.15, thud(58, 0.7), 0.7)
    ink(w("c2", "mountain") - 0.15, 0.6, 0.5)
    ink(w("c2", "gravel") + 0.25, 0.55, 0.45, 6)
    m.add(stones(1.0, lambda t: 240, 1.1, 31), ends("c2") - 0.05, 0.36, wet=0.3)
    for j, h in enumerate((w("v1", "dropped") - 0.1, w("v1", "again") - 0.1, w("v1", "again", 1) - 0.1)):
        ink(h, 0.4, 0.5)
        m.add(stones(1.1, lambda t: 520 * np.exp(-(((t - 0.45) / 0.35) ** 2)) + 10, 1.2, 60 + j), h + 0.05, 0.65, wet=0.35)
        m.add(water(1.6, lin([(0, 0), (0.15, 1), (1.6, 0)]), 70 + j, 240, 3400), h + 0.45, 0.55, wet=0.45)
    ink(w("v1", "how") - 0.1, 0.8, 0.5, 3)
    s = w("v2", "absolute") - 0.1
    [hit(s + 0.8 * j / 17, key_click(), G.uniform(0.34, 0.46), 0, 0.2) for j in range(17)]
    m.add(piano(note(38), 5), s, 0.6, wet=0.5)
    m.add(piano(note(45), 5), s + 0.03, 0.5, wet=0.5)
    ink(a3, 1.0, 0.5, 3)
    for at, nn in ((w("v3", "four"), 62), (w("v3", "two"), 65), (w("v3", "one"), 69)):
        hit(at + 0.12, brass(note(nn) / 2, 1.0), 0.85, 0, 0.55)
        hit(at + 0.13, clunk(), 0.18)
    q = w("v4", "forget") - 0.1
    ink(q, 0.7, 0.6, 9)
    hit(q + 0.2, thud(60, 0.8), 0.8)
    for j in range(3):
        hit(e + j, tick(j == 2), 1.0, 0, 0.5)
        hit(e + j, thud(56, 0.35), 0.6, 0, 0.2)
        hit(e + j + 0.5, tick(True) * 0.5, 0.5, 0, 0.5)
    ink(e, 0.5, 0.45, 5)
    g = w("v5", "fell") - 0.25
    L = a5 - g
    m.add(boom(50, 26, 1.8), a4 + 0.05, 0.75, wet=0.5)
    m.add(stones(L, lambda t: 2400 * min(1, (t / L) ** 0.6), 1.7, 45), g, 1.0, wet=0.35)
    m.add(rumble(L + 0.4, lambda t: min(1.0, t / (0.5 * L)) ** 1.3, 24, 120), g - 0.4, 1.7, wet=0.1)
    m.add(water(L, lambda t: max(0, (t - 0.18 * L) / (0.82 * L)) ** 1.4, 46, 140, 3800), g, 1.9, wet=0.3)
    hit(g, crackle(1.0, 18), 0.9, 0, 0.5)
    ink(w("v5", "twenty") - 0.1, 0.5, 0.5, 4)
    c, o = w("v6", "climbed") - 0.1, w("v6", "over") - 0.3
    b = a6
    m.add(
        water(b - c + 0.1, lin([(0, 0.8), (0.5, 1), (o - c, 0.8), (o - c + 0.5, 1.6), (b - c - 0.25, 1.4), (b - c + 0.1, 0)]), 51, 130, 4200),
        c,
        0.85,
        wet=0.35,
    )
    m.add(rumble(b - c, lin([(0, 0.5), (0.6, 0.8), (o - c + 0.4, 1.2), (b - c - 0.1, 0.6), (b - c, 0)]), 26, 120), c, 0.85, wet=0.15)
    ink(w("v6", "two") - 0.1, 0.9, 0.5, 5)
    m.add(boom(46, 21, 3.0, 2.2), b - 0.02, 0.8, wet=0.6)
    m.add(bell(note(57), 6), b + 0.30, 0.42, wet=0.9)
    for at, ch in ((a7, (34, 46, 53, 62)), (w("v7", "failed") - 0.1, (26, 38, 50, 53))):
        [m.add(piano(note(n), 5), at + 0.03 * j, 0.6, pan=(n - 48) / 30, wet=0.5) for j, n in enumerate(ch)]
    x = w("v7", "failed") - 0.1
    m.add(boom(48, 23, 2.4, 1.8), x, 0.7, wet=0.5)
    ink(x, 0.3, 0.55, 4)
    m.add(water(END - x, lin([(0, 0), (1, 1), (END - x, 1)]), 72, 220, 2600), x, 0.17, wet=0.3)
    m.add(whoosh(1.4, 160, 2000)[::-1], x + 0.35, 0.6, wet=0.4)
    return m.out(room(1.6, 4600))
