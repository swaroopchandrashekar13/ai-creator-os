"""The film's music and sound. P holds each shot's start and end; everything else hangs on spoken words."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403


def build(P, END):
    m = Mix(END)
    hit = lambda at, x, g, pan=0.0, wet=0.35: m.add(x, at, g, pan, wet)
    w = word
    ink = lambda at, d, g=0.5, n=1, pan=0.0: hit(at, pen(d, 1.0, n), g, pan, 0.25)
    # ---------- the bed: which chords, how strong
    Dm, Bb, F, C, Gm, A = (
        (38, 50, 57, 62, 65),
        (34, 46, 53, 62, 65),
        (41, 48, 57, 60, 65),
        (36, 48, 55, 60, 64),
        (31, 43, 50, 58, 62),
        (33, 45, 52, 57, 61),
    )
    act1, act2, g0, d0, n0 = P["gorge"][0], P["tennis"][0], P["turn"][0], P["rising"][0], P["night"][0]
    mis = P["missing"][0]
    p0 = P["stands"][0]

    def lay(a, b, chords, step, g, bright=1.5):
        t, k = a, 0
        while t < b - 0.5:
            L = min(step, b - t)
            m.add(pad(chords[k % len(chords)], L + 1.6, 1.4, 1.8, bright), t, g, wet=0.4)
            t += step
            k += 1

    lay(0.0, P["town"][0], [Dm, Dm, Bb], 9.0, 0.50, 1.9)
    lay(P["tease"][0], P["title"][0] + 0.1, [Gm, A], 5.0, 0.55)
    lay(act1, act2, [Dm, Bb, F, C, Dm, Bb, Gm, A], 7.2, 0.55)
    lay(act2, g0, [F, C, Dm, Bb], 6.4, 0.52, 1.4)
    lay(g0, ends("g8") + 0.2, [Dm, Dm, Bb, Gm, Dm, Bb, A], 6.6, 0.42)
    lay(d0, n0, [Gm, Dm, Bb, A, Dm, Dm], 7.0, 0.60, 1.7)
    lay(mis, w("n6", "found") + 0.3, [Dm, Bb, Gm, A], 6.0, 0.50)
    lay(p0, starts("p8") - 0.3, [Dm, F, C, Bb, Dm, F, Gm, A, Bb], 6.8, 0.62)
    lay(starts("p8") - 0.3, END - 0.5, [Bb, C, Dm, Dm], 6.0, 0.62)
    # ---------- the pulse: plucked notes that come and go with the questions
    beat = 60 / 88 / 2

    def pulse(a, b, pat, g, up=0):
        t, k = a, 0
        while t < b:
            gg = g(t) if callable(g) else g
            (
                m.add(pluck(note(pat[k % len(pat)] + up), 0.9), t, gg * (1.15 if k % 4 == 0 else 0.8), pan=0.4 * (-1) ** k, wet=0.45)
                if pat[k % len(pat)]
                else None
            )
            t += beat
            k += 1

    A1, A2, A3 = [50, 0, 57, 53, 0, 57, 0, 53], [57, 62, 60, 57, 53, 57, 0, 60], [50, 57, 53, 57, 50, 57, 55, 57]
    pulse(P["question"][0], P["town"][0] - 0.2, A1, lin([(P["question"][0], 0.12), (P["lake"][0], 0.30)]))
    pulse(P["tease"][0], P["title"][0], A3, 0.34)
    pulse(P["cake"][0], P["slope"][0], A2, 0.20)
    pulse(P["crack"][0], act2, A1, 0.22, -12)
    pulse(act2, P["dial"][0], A2, 0.24)
    pulse(g0, ends("g8"), A3, lin([(g0, 0.14), (starts("g6"), 0.28), (starts("g8"), 0.40)]))
    pulse(P["rising"][0], n0 - 1.6, A1, lin([(d0, 0.16), (n0, 0.30)]), -12)
    pulse(mis, w("n6", "found") - 0.2, A3, lin([(mis, 0.16), (w("n6", "found"), 0.42)]))
    pulse(P["again"][0], P["choice"][0], A2, 0.18)
    pulse(starts("p9") - 0.2, END - 2.4, A2, 0.26)
    for at, ch in (
        (P["title"][0] + 0.12, (26, 38, 50, 57)),
        (act1, (38, 50, 57, 65)),
        (P["slope"][0], (34, 46, 53, 61)),
        (P["mass"][0], (31, 43, 50, 58)),
        (starts("m6"), (33, 45, 52, 61)),
        (d0, (31, 43, 50, 58)),
        (starts("d7") - 0.1, (26, 38, 45, 50)),
        (p0, (38, 50, 57, 65)),
        (P["held"][0], (41, 48, 57, 60)),
        (P["verdict"][0], (36, 48, 55, 64)),
        (w("p3b", "failed") - 0.1, (26, 38, 50, 53)),
        (P["choice"][0], (34, 46, 53, 62)),
        (w("p5", "everything"), (31, 43, 50, 58)),
        (P["ask"][0], (33, 45, 52, 57)),
        (ends("p7") + 0.05, (26, 38, 50, 57, 65)),
        (starts("p8"), (34, 46, 58, 62)),
        (starts("p9"), (36, 48, 55, 60)),
    ):
        for j, n in enumerate(ch):
            m.add(piano(note(n), 5.5), at + 0.035 * j, 0.55, pan=(n - 48) / 30, wet=0.55)
    # ---------- cold open: gravel, water, the first strokes of the pen
    m.add(boom(54, 28, 2.6), 0, 0.50)
    m.add(water(P["answer"][0], lin([(0, 0), (0.3, 1), (P["answer"][0] - 1, 1), (P["answer"][0], 0)]), 21, 220, 2600), 0, 0.16, wet=0.3)
    q = w("c1", "it")
    m.add(whoosh(1.7, 160, 2200), q - 0.1, 0.8, wet=0.4)
    hit(q + 1.55, thud(58, 0.7), 0.55)
    ink(w("c2", "mountain") - 0.15, 0.7, 0.5, 1, -0.3)
    ink(w("c2", "gravel") + 0.25, 0.6, 0.45, 6, -0.3)
    m.add(stones(1.0, lambda t: 220, 1.1, 31), ends("c2") - 0.05, 0.32, wet=0.3)
    c = w("c3", "mountain") - 0.1
    ink(c - 0.3, 0.5, 0.45)
    ink(c, 0.6, 0.5)
    m.add(stones(1.8, lambda t: 420 * np.exp(-(((t - 0.7) / 0.6) ** 2)) + 20, 1.2, 32), c + 0.1, 0.55, wet=0.35)
    m.add(water(2.6, lin([(0, 0), (0.4, 1), (1.4, 0.7), (2.6, 0)]), 33, 200, 3000), w("c3", "lake") - 0.1, 0.55, wet=0.4)
    ink(w("c3", "how") - 0.1, 0.9, 0.5, 2, 0.3)
    for j in range(3):
        ink(P["answer"][0] + 0.5 + j * 0.75, 0.8, 0.4, 1, -0.4 + 0.4 * j)
    ink(w("c4b", "seven") - 0.1, 0.45, 0.6, 3)
    hit(w("c4b", "seven"), thud(52, 0.8), 0.55)
    z = w("c4c", "absolute") - 0.15
    for j in range(17):
        hit(z + 0.9 * j / 17, key_click(), G.uniform(0.28, 0.40), G.uniform(-0.2, 0.2), 0.2)
    ink(w("c5", "exactly") - 0.3, 0.8, 0.5)
    ink(w("c5", "exactly") + 0.2, 0.4, 0.5, 3)
    m.add(water(P["lake"][1] - P["lake"][0], lambda t: 0.8, 34, 200, 1800), P["lake"][0], 0.16, wet=0.3)
    n = w("c6", "after") - 0.12
    hit(n, shutter(), 0.7)
    m.add(boom(50, 23, 3.4, 2.2), n + 0.02, 0.85, wet=0.6)
    m.add(bell(note(50)), n + 0.1, 0.20, wet=0.9)
    # ---------- the promise and the title
    for k in range(5):
        hit(P["tease"][0] + 0.7 + k * 0.13, pop(420 + 60 * k), 0.5, -0.4 + 0.2 * k)
    hit(w("c7", "hiding") - 0.1, thud(74, 0.6), 0.5)
    ink(w("c7", "hiding") - 0.1, 0.3, 0.6)
    t0 = P["title"][0]
    m.add(whoosh(0.7), t0 - 0.35, 0.8)
    m.add(boom(56, 26, 3.0, 1.8), t0 + 0.15, 0.60, wet=0.5)
    ink(t0 + 0.8, 0.6, 0.6)
    # ---------- act one
    ink(w("a1", "deep") - 0.1, 0.8, 0.45, 2)
    ink(w("a1", "called") + 0.2, 0.6, 0.5, 4)
    ink(w("a2", "two") - 0.1, 0.6, 0.55, 3)
    ink(w("a2", "tallest") - 0.1, 0.7, 0.5, 6)
    hit(P["cake"][0] + 0.28, paper(), 0.85)
    ink(w("a2b", "actual") - 0.2, 0.6, 0.30)
    ink(ends("a2b"), 0.6, 0.40, 3, 0.4)
    ink(w("a3", "hold") - 0.1, 0.7, 0.5, 4, 0.3)
    ink(w("a3", "hold") + 0.4, 0.6, 0.45)
    ink(w("a4", "mountain") - 0.2, 1.2, 0.5)
    ink(w("a4", "mountain") + 0.6, 0.4, 0.5, 3)
    c = w("a5", "crack") - 0.1
    hit(c, crackle(1.7, 34), 0.46, 0, 0.4)
    ink(c, 1.7, 0.30)
    m.add(rumble(2.4, lin([(0, 0), (0.3, 1), (1.6, 0.6), (2.4, 0)])), c, 0.45, wet=0.2)
    ink(w("a5", "two") - 0.1, 0.6, 0.5, 4)
    g, s = w("a6", "let") - 0.1, w("a6", "straight") - 0.1
    ink(g - 0.5, 0.5, 0.45)
    ink(g - 0.2, 0.5, 0.5, 5)
    m.add(stones(1.6, lambda t: 700 * np.exp(-(((t - 0.8) / 0.4) ** 2)), 1.5, 35), g + 0.1, 0.7, wet=0.4)
    m.add(rumble(2.4, lin([(0, 0), (0.7, 1), (1.3, 0.6), (2.4, 0)])), g + 0.1, 0.8, wet=0.2)
    m.add(water(3.2, lin([(0, 0), (0.12, 1.6), (0.8, 0.8), (3.2, 0)]), 36, 260, 4200), s + 0.25, 0.95, wet=0.5)
    ink(w("a6", "seven") - 0.1, 0.7, 0.5, 4, 0.4)
    ink(starts("a7") + 0.3, 0.5, 0.5, 5, 0.4)
    a = P["mass"][0]
    ink(a + 0.8, 1.8, 0.45)
    n = w("a8", "two") - 0.15
    ink(n - 0.9, 1.5, 0.5, 14)
    hit(n, thud(48, 1.0), 0.7)
    a = P["times300"][0]
    hit(a + 0.12, pop(700), 0.6, -0.5)
    m.add(whoosh(0.7, 120, 1800), a + 0.45, 0.8)
    m.add(boom(58, 25, 2.6, 2.0), a + 1.05, 0.80, wet=0.5)
    # ---------- the model
    c = w("m1", "miniature") - 0.1
    m.add(whoosh(1.1, 140, 900), c - 0.55, 0.5, wet=0.35)
    ink(w("m1", "miniature") + 0.6, 0.5, 0.30, 4)
    ink(w("m1", "tennis") - 0.3, 0.9, 0.32, 6)
    m.add(water(1.8, lin([(0, 0), (0.4, 1), (1.8, 0)]), 37, 300, 3000), ends("m1") - 0.1, 0.24, wet=0.4)
    hit(P["photo2"][0], shutter(), 0.95)
    m.add(water(P["pebbles"][1] - P["photo2"][0], lambda t: 0.7, 38, 220, 2200), P["photo2"][0], 0.14, wet=0.3)
    ink(w("m3", "round") - 0.1, 0.8, 0.5)
    m.add(stones(2.2, lambda t: 60, 0.8, 39), w("m3", "round"), 0.45, wet=0.3)
    ink(w("m3", "pea") - 0.3, 0.6, 0.5, 5, 0.4)
    ink(w("m3", "net") - 0.4, 1.0, 0.45, 12)
    r = w("m4", "slide") - 0.35
    ink(P["release"][0], 0.7, 0.5, 4)
    m.add(stones(3.0, lin([(0, 40), (0.5, 420), (2.2, 380), (3.0, 10)]), 1.2, 40), r, 0.75, wet=0.35)
    m.add(water(3.6, lin([(0, 0), (0.9, 0.9), (2.4, 0.8), (3.6, 0)]), 41, 240, 2600), r + 0.4, 0.50, wet=0.4)
    ink(w("m4", "measure") - 0.25, 0.7, 0.5, 3, 0.3)
    p = w("m5", "pulled") - 0.15
    [ink(p + j * 0.15, 0.5, 0.45) for j in range(3)]
    [hit(p + 0.1 * j, clunk(), 0.10 + 0.004 * j, 0.2, 0.3) for j in range(16)]
    m.add(stones(1.8, lambda t: 260, 1.2, 42), p + 0.1, 0.5, wet=0.3)
    ink(w("m5", "speed") - 0.3, 0.7, 0.5, 6, 0.3)
    a, b = P["dial"]
    [hit(t, tick(j % 2 == 0), 0.55, 0.2 * (-1) ** j, 0.35) for j, t in enumerate(np.arange(a + 0.4, b - 0.1, 0.30))]
    # ---------- your turn
    a = P["guess"][0]
    ink(w("g1", "your") - 0.1, 0.55, 0.35, 4, 0.3)
    ink(a + 0.2, 0.9, 0.5, 2)
    hit(P["stand"][0], shutter(), 0.6)
    ink(w("g7b", "standing") - 0.25, 1.4, 0.30, 6, -0.4)
    q = starts("g2")
    ink(q, 0.5, 0.5)
    ink(w("g2", "height") - 0.1, 0.9, 0.45, 3)
    ink(w("g2", "along") - 0.1, 1.0, 0.45, 2)
    for at, nn, pan in (
        (w("g3", "ten") - 0.5, 62, 0.5),
        (w("g4", "seventeen") - 0.4, 65, 0.05),
        (w("g5", "twenty") - 0.4, 69, -0.35),
        (w("g6", "only") - 0.1, 74, -0.4),
    ):
        hit(at + 0.28, brass(note(nn) / 2, 1.0), 0.80, pan, 0.55)
        hit(at + 0.3, clunk(), 0.16, pan, 0.3)
        hit(at, whoosh(0.35, 500, 4000), 0.35)
    c = w("g6", "top") - 0.3
    ink(c, 0.8, 0.6)
    m.add(brass(note(50) / 2, 1.0, 4), c + 0.2, 0.7, wet=0.6)
    hit(w("g7", "missing") - 0.1, thud(60, 0.8), 0.7)
    ink(w("g7", "missing") - 0.1, 0.3, 0.6)
    [hit(starts("g8") + 0.05 + 0.32 * j, pop(520 + 90 * j), 0.75, 0.1 * j) for j in range(3)]
    t0 = ends("g8") + 0.25
    for j in range(5):
        hit(t0 + j, tick(j == 4), 1.0, 0, 0.5)
        hit(t0 + j, thud(56, 0.35), 0.55, 0, 0.2)
        hit(t0 + j + 0.5, tick(True) * 0.5, 0.5, 0.1, 0.5)
    hit(t0 + 5.0, bell(note(69), 4), 0.42, 0, 0.8)
    ink(starts("g9") + 0.3, 0.8, 0.5, 6, 0.2)
    # ---------- the lake goes up, and comes down
    a = P["rising"][0]
    m.add(water(n0 - a, lambda t: 0.8, 43, 180, 1700), a, 0.15, wet=0.3)
    ink(starts("d2"), 0.9, 0.45, 4, 0.4)
    z = w("d2", "all")
    m.add(riser(1.8, 110, 330), z, 0.55, wet=0.4)
    [ink(starts("d3") + 0.1 * j, 0.5, 0.5, 1, -0.2) for j in range(3)]
    hit(starts("d3") + 0.1, crackle(1.6, 16), 0.5, -0.2, 0.5)
    m.add(rumble(3.0, lin([(0, 0), (0.8, 1), (3, 0)])), starts("d3"), 0.5, wet=0.2)
    ink(w("d4", "teena") - 0.1, 0.6, 0.5, 5, -0.3)
    ink(w("d4b", "court") - 0.3, 0.5, 0.5, 5, -0.3)
    hit(w("d4c", "won") - 0.2, thud(66, 0.5), 0.5)
    ink(w("d4c", "won") - 0.2, 0.8, 0.55, 4, -0.3)
    n = w("d5", "twenty") - 0.2
    hit(P["ruler"][0] + 0.25, paper(), 0.6)
    ink(n - 0.8, 2.0, 0.45)
    hit(n - 0.7, crackle(1.9, 12), 0.4, 0.2, 0.5)
    s = w("d6", "back") - 0.2
    m.add(riser(max(1.2, starts("d7") - s), 330, 110)[::-1], s, 0.40, wet=0.4)
    ink(starts("d7"), 0.7, 0.55)
    # ---------- the night: wind, the whole mountain, then a clock
    a, b = P["night"]
    f0, f1 = P["falls"]
    m.add(water(f1 - a, lin([(0, 0), (1.2, 0.7), (f1 - a, 0.7)]), 44, 110, 620), a, 0.42, wet=0.3)
    [hit(a + 0.3 + 1.5 * j / 21, key_click(), G.uniform(0.26, 0.38), 0, 0.2) for j in range(21)]
    hit(a, clunk(), 0.35, 0, 0.6)
    g = w("n2", "went") - 0.15
    L = f1 - g
    m.add(stones(L + f1 * 0, lambda t: 2400 * min(1, (t / L) ** 0.7), 1.7, 45), g, 1.0, wet=0.35)
    m.add(rumble(L + 0.5, lambda t: min(1.0, t / (0.55 * L)) ** 1.3, 24, 120), g - 0.5, 1.7, wet=0.1)
    m.add(water(L, lambda t: max(0, (t - 0.2 * L) / (0.8 * L)) ** 1.5, 46, 140, 3800), g, 2.0, wet=0.3)
    m.add(riser(L, 70, 500), g, 0.9, wet=0.3)
    hit(g, crackle(1.2, 20), 0.9, 0, 0.5)
    m.add(boom(46, 20, 3.0, 2.4), f1, 0.85, wet=0.6)
    a, b = P["watch"]
    n = w("n4", "twenty") - 0.15
    [hit(t, tick(j % 2 == 0), 0.80, 0, 0.6) for j, t in enumerate(np.arange(ends("n3") + 0.15, n - 0.2, 0.5))]
    [hit(n - 0.1 + 0.036 * j, tick(True), 0.28 + 0.012 * j, 0, 0.4) for j in range(25)]
    m.add(boom(44, 24, 3.2, 1.8), n + 0.82, 0.75, wet=0.6)
    # ---------- the test nobody ran
    r = w("n5", "missing") - 0.1
    ink(r, 1.0, 0.55, 16, -0.5)
    ink(r + 0.5, 0.6, 0.5, 4, -0.5)
    [
        hit(t + 0.75, thud(76, 0.5), 0.75, pan, 0.4) or m.add(stones(0.7, lambda t: 240, 1.4, 47 + k), t + 0.35, 0.45, wet=0.3)
        for k, (t, pan) in enumerate(((w("n5", "one") - 0.1, 0.0), (w("n5", "other") - 0.2, 0.3)))
    ]
    ink(w("n5", "full") - 0.3, 0.9, 0.5, 2, -0.4)
    t = w("n5b", "whole") - 0.2
    hit(t, clunk(), 0.5)
    m.add(stones(1.2, lambda t: 900, 1.6, 50), t + 0.45, 0.22, wet=0.4)
    m.add(boom(54, 24, 2.6, 2.0), t + 0.85, 0.42, wet=0.5)
    ink(t, 0.7, 0.5, 5, 0.1)
    z = w("n6", "found") - 0.3
    m.add(riser(1.0, 90, 700), z - 0.2, 0.9, wet=0.4)
    m.add(boom(52, 22, 3.2, 2.2), z + 0.75, 0.90, wet=0.6)
    ink(z + 0.7, 0.6, 0.5, 5)
    # ---------- the water
    a, b = P["climbs"]
    c, h, e = w("n7", "climbed") - 0.1, w("n7", "two") - 0.1, ends("n7") - 0.15
    m.add(
        water(b - c + 0.5, lin([(0, 0), (0.6, 0.8), (e - c, 0.5), (e - c + 0.4, 1.9), (b - c - 0.1, 1.4), (b - c + 0.5, 0)]), 51, 130, 4200),
        c,
        0.82,
        wet=0.35,
    )
    m.add(rumble(b - c + 0.4, lin([(0, 0), (0.6, 0.8), (e - c, 0.5), (e - c + 0.4, 1.4), (b - c + 0.4, 0)]), 26, 120), c, 0.85, wet=0.15)
    ink(h, 0.8, 0.25)
    ink(h + 0.1, 0.7, 0.3, 4)
    q = w("n8", "this") + 0.5
    hit(q, pop(760), 0.8, -0.1)
    hit(q, brass(note(74), 0.5), 0.25, -0.1, 0.6)
    z = starts("n9") + 0.55
    m.add(
        rumble(z - starts("n9") + 0.5, lin([(0, 0), (z - starts("n9") + 0.2, 1), (z - starts("n9") + 0.5, 0.2)]), 26, 160), starts("n9"), 1.2, wet=0.1
    )
    m.add(boom(62, 22, 3.8, 2.6), z + 0.30, 1.05, wet=0.5)
    hit(z + 0.30, thud(60, 0.8), 0.9)
    ink(w("n9", "hundred") - 0.25, 0.8, 0.45, 8)
    a, b = P["longarone"]
    m.add(water(b - a, lin([(0, 0.5), (0.55 * (b - a), 0.6), (b - a - 0.35, 2.0), (b - a, 0)]), 52, 90, 1500), a, 0.55, wet=0.4)
    m.add(rumble(b - a, lin([(0, 0), (0.5 * (b - a), 0.25), (b - a - 0.35, 1.1), (b - a, 0)]), 24, 110), a, 1.1, wet=0.1)
    # ---------- the people: one bell, nothing else
    m.add(bell(note(57), 8), P["people"][0] + 0.25, 0.42, pan=0.1, wet=0.9)
    # ---------- what it means
    n = w("p2", "eight") - 0.1
    hit(n, thud(54, 0.8), 0.7)
    ink(n, 0.4, 0.5, 2, 0.3)
    ink(w("p3b", "passed") - 0.1, 0.4, 0.5, 4)
    m.add(boom(48, 23, 3.0, 1.8), w("p3b", "failed") - 0.08, 0.65, wet=0.6)
    ink(w("p3b", "failed") - 0.1, 0.4, 0.6, 4)
    a = P["again"][0]
    c = w("p4", "climbed") - 0.5
    ink(a + 0.3, 0.7, 0.5, 4)
    ink(w("p4", "right") - 0.1, 0.7, 0.25, 5)
    m.add(stones(1.2, lambda t: 1100 * np.exp(-(((t - 0.5) / 0.35) ** 2)), 1.3, 53), c - 1.15, 0.14, wet=0.35)
    m.add(water(3.0, lin([(0, 0), (0.5, 1.3), (1.4, 0.9), (3, 0)]), 54, 220, 3800), c - 0.7, 0.20, wet=0.4)
    ink(w("p4", "two") - 0.1, 0.6, 0.5, 3, 0.4)
    ink(starts("p7") - 0.05, 0.85, 0.22, 7)
    ink(starts("p8"), 0.7, 0.22, 6, -0.3)
    n = starts("p9")
    ink(n, 0.9, 0.45, 4, -0.3)
    ink(w("p9", "twice") - 0.1, 0.8, 0.6, 1, -0.3)
    hit(w("p9", "twice") + 0.6, crackle(1.0, 10), 0.5, -0.2, 0.5)
    return m.out(room(1.9, 4600))
