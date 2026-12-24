"""The film's music and sound. P holds each shot's start and end; everything else hangs on spoken words.

Loud only twice: when the engines light, and when the last dot lands. After "seventy three seconds" there is nothing at all."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403

Am, F, CC, G_, Em, Dm, E = (
    (33, 45, 52, 57, 60),
    (29, 41, 48, 57, 60),
    (36, 48, 55, 60, 64),
    (31, 43, 50, 59, 62),
    (28, 40, 47, 55, 59),
    (38, 45, 50, 57, 62),
    (28, 40, 47, 56, 59),
)


def build(P, END):
    m = Mix(END)
    w = word
    hit = lambda at, x, g, pan=0.0, wet=0.35: m.add(x, at, g, pan, wet)
    ink = lambda at, d, g=0.5, n=1, pan=0.0: hit(at, pen(d, 1.0, n), g, pan, 0.25)
    a0 = lambda n: P[n][0]

    def lay(a, b, chords, step, g, bright=1.5):
        t, k = a, 0
        while t < b - 0.5:
            L = min(step, b - t)
            m.add(pad(chords[k % len(chords)], L + 1.6, 1.4, 1.8, bright), t, g, wet=0.4)
            t += step
            k += 1

    beat = 60 / 84 / 2

    def pulse(a, b, pat, g, up=0):
        t, k = a, 0
        while t < b:
            if pat[k % len(pat)]:
                m.add(pluck(note(pat[k % len(pat)] + up), 0.9), t, (g(t) if callable(g) else g) * (1.15 if k % 4 == 0 else 0.8), pan=0.4 * (-1) ** k, wet=0.45)
            t += beat
            k += 1

    def chord(at, ch, g=0.55):
        for j, n in enumerate(ch):
            m.add(piano(note(n), 5.5), at + 0.035 * j, g, pan=(n - 48) / 30, wet=0.55)

    def wind(a, b, g):
        L = b - a
        m.add(water(L, lin([(0, 0), (min(1.2, L / 3), 1), (L - min(1.0, L / 3), 0.9), (L, 0)]), int(a * 7) % 97, 90, 620), a, g, wet=0.3)

    def gas(a, b, g, seed=70):
        L = max(0.3, b - a)
        m.add(water(L, lin([(0, 0), (min(0.5, L / 2), 1), (L - 0.06, 1), (L, 0)]), seed, 900, 6500), a, g, wet=0.2)

    # ---------- the bed
    vote0, half0, cold0, back0, t0 = a0("chart"), a0("half"), a0("cold"), a0("back"), a0("inquiry")
    lay(0.0, a0("same"), [Am, F], 8.0, 0.46, 1.7)
    lay(a0("same"), a0("boosters"), [Dm, E], 6.5, 0.50)
    lay(a0("boosters"), a0("gap"), [Am, F, CC, G_], 6.8, 0.52, 1.4)
    lay(a0("gap"), a0("memo"), [Dm, Am, F, E], 7.4, 0.50)
    lay(a0("memo"), a0("night"), [F, E], 5.6, 0.55)
    lay(a0("night"), w("k6", "mute") - 0.1, [Am, Em, F, Dm, E], 7.0, 0.46, 1.3)
    lay(vote0, ends("v7") + 0.2, [Am, Am, F, Dm, E], 7.0, 0.42)
    lay(half0, a0("four"), [Dm, Am, F, E], 6.6, 0.50, 1.7)
    lay(a0("fax"), cold0, [F, E], 6.0, 0.46)
    lay(back0, w("x8", "over") - 0.2, [Am, F, Dm, Am, F, E], 7.0, 0.46)
    lay(t0, a0("ask"), [F, CC, G_, Am, F, CC, E], 6.6, 0.56, 1.6)
    lay(a0("ask"), starts("e2") - 0.3, [F, G_, CC, CC], 5.6, 0.62, 1.9)
    lay(starts("e2") - 0.3, END - 0.5, [Dm, F, Am], 6.0, 0.55)
    p1, p2, p3 = [57, 0, 64, 60, 0, 64, 0, 60], [64, 69, 67, 64, 60, 64, 0, 67], [57, 64, 60, 64, 57, 64, 62, 64]
    pulse(a0("same"), a0("boosters") - 0.3, p1, lin([(a0("same"), 0.14), (a0("boosters"), 0.32)]), -12)
    pulse(a0("boosters"), a0("seal"), p2, 0.18)
    pulse(a0("pencil"), a0("gap"), p2, 0.18)
    pulse(a0("usa"), w("k6", "mute") - 0.15, p1, lin([(a0("usa"), 0.12), (a0("mute"), 0.30)]), -12)
    pulse(vote0, ends("v7"), p3, lin([(vote0, 0.12), (starts("v5"), 0.26), (starts("v7"), 0.24), (ends("v7"), 0.40)]), -12)
    pulse(half0, a0("hats") - 0.2, p3, lin([(half0, 0.30), (a0("lund"), 0.18), (a0("hats"), 0.10)]), -12)
    pulse(a0("reveal") + 2.2, w("x8", "over") - 0.4, p3, lin([(a0("reveal"), 0.10), (w("x8", "over"), 0.40)]), -12)
    pulse(a0("top"), a0("ask"), p1, 0.18, -12)
    pulse(starts("e2") - 0.2, END - 2.4, p2, 0.22)
    for at, ch in (
        (a0("boosters"), Am), (a0("rubber"), F), (a0("soot"), Dm), (a0("memo"), F), (a0("night"), Am), (a0("lund"), Dm),
        (a0("fax"), F), (a0("refuse"), E), (back0, Am), (starts("x5"), F), (t0, F), (starts("t4"), Am), (a0("top"), Dm), (a0("ask"), F),
        (starts("t7") - 0.05, CC), (starts("e1"), F), (starts("e2"), Dm),
    ):
        chord(at, ch)
    # ---------- the morning
    m.add(boom(50, 26, 2.8), 0, 0.50)
    wind(0, a0("dont") + 0.6, 0.55)
    for j, (at, f) in enumerate(((0.3, 88), (0.9, 91), (1.7, 86), (3.1, 93), (5.2, 89))):  # ice
        hit(at, bell(note(f), 1.6), 0.10, -0.5 + 0.25 * j, 0.8)
    ink(w("o2", "space"), 0.8, 0.45, 2)
    d, g = w("o3", "don") - 0.1, w("o4", "go") - 0.1
    ink(d, 0.6, 0.55, 6)
    ink(starts("o4") + 0.1, 0.6, 0.45, 5)
    hit(g - 0.3, pen(0.3, 1.4), 0.7)
    m.add(boom(52, 24, 3.0, 2.0), g, 0.85, wet=0.5)
    for k in ("forecast", "rocket"):
        ink(w("o5", k) - 0.2, 0.7, 0.5, 3, -0.3)
    q = w("o6", "thirty") - 0.5
    [hit(q + 1.4 * j / 15, tick(j % 2 == 0), 0.42, 0.3, 0.4) for j in range(15)]
    ink(starts("o6") + 0.1, 0.7, 0.5, 6, -0.3)
    [hit(a0("promise") + 0.05 * j, pop(420 + 24 * j), 0.30, -0.5 + j / 13) for j in range(13)]
    hit(w("o7", "room") - 0.2, thud(62, 0.6), 0.6)
    v = w("o7", "vote") - 0.6
    ink(v, 0.6, 0.5, 4, -0.3)
    ink(v + 0.25, 0.6, 0.5, 4, 0.3)
    # ---------- the ring
    ink(w("r1", "white") - 0.2, 0.7, 0.5, 2)
    [ink(w("r1", "pieces") - 0.2 + 0.12 * k, 0.2, 0.5) for k in range(3)]
    ink(w("r2", "join") - 0.1, 0.5, 0.55)
    z = w("r2", "inside") - 0.1
    L = P["seal"][1] - z
    m.add(rumble(L, lin([(0, 0), (0.7, 1), (L - 0.4, 0.8), (L, 0)]), 40, 220), z, 0.65, wet=0.2)
    gas(z, P["seal"][1], 0.35, 71)
    hit(a0("rubber"), paper(), 0.6)
    ink(w("r3", "rubber") - 0.2, 0.5, 0.55)
    ink(w("r3b", "way") - 0.4, 1.3, 0.5)
    ink(w("r3b", "pencil") - 0.35, 0.5, 0.5, 4, 0.3)
    p, g, s = w("r4", "pressure") - 0.2, w("r4", "gap") - 0.35, w("r5", "spring") - 0.1
    gas(p, s + 0.24, 0.85, 72)
    hit(g, crackle(0.9, 12), 0.6, 0.2, 0.4)
    m.add(rumble(1.4, lin([(0, 0), (0.4, 1), (1.4, 0)])), g, 0.6, wet=0.2)
    hit(s + 0.24, thud(74, 0.6), 0.95, -0.1, 0.3)
    c = w("r6", "warm") - 0.1
    gas(c, c + 0.75, 0.6, 73)
    hit(c + 0.75, thud(78, 0.4), 0.7, -0.4)
    c = w("r6", "cold") + 0.45
    gas(c, P["slow"][1] + 0.1, 0.95, 74)
    ink(w("r7", "five") - 0.1, 0.4, 0.6, 5, 0.3)
    hit(w("r7", "five"), thud(54, 0.8), 0.6)
    hit(a0("soot"), paper(), 0.6)
    s = w("r8", "soot") - 0.3
    hit(s, crackle(1.1, 18), 0.45, 0, 0.4)
    m.add(boom(46, 24, 2.6, 1.6), w("r8b", "black"), 0.5, wet=0.6)
    hit(a0("memo"), paper(), 0.6)
    n, s = w("r9", "roger") - 0.2, w("r9", "said") - 0.1
    [hit(n + 0.9 * j / 15, key_click(), G.uniform(0.26, 0.36), 0, 0.2) for j in range(15)]
    [hit(s + 2.2 * j / 34, key_click(), G.uniform(0.28, 0.40), G.uniform(-0.2, 0.2), 0.2) for j in range(34)]
    hit(s + 1.9, pen(0.5, 1.3), 0.6)
    # ---------- the phone call
    wind(a0("night"), P["night"][1] + 0.5, 0.42)
    [hit(starts("k1") + 0.1 + 1.1 * j / 13, key_click(), G.uniform(0.24, 0.34), 0, 0.2) for j in range(13)]
    [hit(w("k1", "quarter") - 0.1 + 0.8 * j / 7, key_click(), G.uniform(0.24, 0.34), 0, 0.2) for j in range(7)]
    ink(a0("usa"), 1.4, 0.40)
    for k, pan in (("utah", -0.4), ("alabama", 0.2), ("florida", 0.4)):
        hit(w("k2", k) - 0.2, pop(620), 0.7, pan)
        ink(w("k2", k) - 0.1, 0.4, 0.4, 4, pan)
    e, x = w("k3", "eight") - 0.5, w("k3", "twelve") - 0.5
    m.add(riser(0.9, 420, 160)[::-1], e - 0.4, 0.35, wet=0.4)
    m.add(riser(0.8, 180, 420), x, 0.35, wet=0.4)
    hit(e + 0.4, bell(note(88), 1.5), 0.10, -0.2, 0.8)
    ink(w("k3", "don") - 0.1, 0.9, 0.6, 6, -0.4)
    hit(w("k4", "appalled") - 0.1, thud(58, 0.7), 0.65)
    ink(w("k5", "warm") - 0.3, 0.9, 0.45, 9, -0.2)
    ink(w("k6", "five") - 0.2, 0.5, 0.5, 5)
    mu = w("k6", "mute") - 0.1
    hit(mu, clunk(), 0.95, 0, 0.15)  # and the music goes with the line: the room is alone now
    ink(mu + 0.05, 0.25, 0.4, 3)
    # ---------- your vote
    [hit(w("v2", "dot") - 0.2 + 0.10 * j, pop(560 + 40 * j), 0.65, -0.4 + 0.12 * j) for j in range(7)]
    ink(w("v2", "higher") - 0.2, 0.6, 0.45)
    for at, nn in ((w("v3", "twelve") - 0.2, 57), (w("v4", "twenty") - 0.2, 60)):
        ink(at, 0.5, 0.55, 2)
        hit(at + 0.1, brass(note(nn) / 2, 1.0), 0.70, 0, 0.55)
    ink(w("v5", "cold") - 0.2, 0.4, 0.5, 4, -0.3)
    ink(w("v5", "luck") - 0.5, 0.5, 0.5, 4, 0.3)
    wind(a0("waiting"), P["waiting"][1], 0.35)
    for k, pan in (("launch", -0.3), ("wait", 0.3)):
        hit(w("v7", k) - 0.22, clunk(), 0.22, pan)
        ink(ends("v7") - 1.4 + 0.2 * (k == "wait"), 0.3, 0.12, 3, pan)
    e = ends("v7") + 0.25
    for j in range(5):
        hit(e + j, tick(j == 4), 1.0, 0, 0.5)
        hit(e + j, thud(56, 0.35), 0.55, 0, 0.2)
        hit(e + j + 0.5, tick(True) * 0.5, 0.5, 0.1, 0.5)
    hit(e + 5.0, bell(note(69), 4), 0.38, 0, 0.8)
    ink(starts("v8") + 0.1, 0.9, 0.5, 8)
    # ---------- thirty minutes
    x = w("h1", "turned") - 0.2
    [hit(x + 1.0 * j / 25, tick(True), 0.26 + 0.01 * j, 0, 0.4) for j in range(25)]
    hit(x + 1.0, thud(54, 0.8), 0.7)
    ink(w("h2", "arguing") - 0.4, 0.5, 0.5, 2, 0.3)
    hit(w("h3", "bob") - 0.2, paper(), 0.5)
    ink(w("h3", "bob") - 0.2, 0.5, 0.45, 5)
    o, q = w("h4", "take") - 0.05, w("h4", "put") - 0.05
    m.add(whoosh(0.8, 200, 1800), o, 0.55, wet=0.4)
    hit(o + 0.85, clunk(), 0.45, -0.5)
    m.add(whoosh(0.8, 160, 1400), q, 0.55, wet=0.4)
    m.add(boom(48, 24, 3.0, 1.8), q + 0.86, 0.70, wet=0.6)
    [ink(w("h5", "managers") - 0.3 + 0.12 * j, 0.25, 0.5) for j in range(4)]
    hit(w("h6", "unmuted") - 0.1, clunk(), 0.8, 0, 0.15)
    m.add(boom(52, 22, 3.4, 2.2), w("h6", "go") - 0.08, 0.95, wet=0.6)
    a, b = P["fax"]
    t = np.arange(int((b - a) * SR)) / SR  # a fax machine, two rooms away
    whir = np.sin(2 * np.pi * (1100 + 500 * (np.sin(2 * np.pi * 3.1 * t) > 0.2) + 260 * (np.sin(2 * np.pi * 7.3 * t) > 0)) * t) * 0.05 * np.minimum(1, np.minimum(t, t[::-1]) / 0.3)
    hit(a, whir, 0.35, 0.3, 0.6)
    hit(a, paper(), 0.7)
    [hit(w("h7", k) - z, pen(0.8, 1.3), 0.6) for k, z in (("temperature", 0.0), ("recommends", -0.2))]
    hit(a0("refuse"), paper(), 0.6)
    ink(w("h8", "sign") - 0.5, 0.4, 0.5, 2, -0.3)
    hit(w("h8", "won") - 0.25, pen(0.4, 1.5, 5), 0.75)
    hit(w("h8", "won") - 0.2, thud(60, 0.7), 0.6)
    # ---------- the launch
    wind(cold0, a0("liftoff") + 0.3, 0.62)
    for j, (dt, f) in enumerate(((0.5, 88), (1.6, 91), (2.9, 86), (4.4, 93))):
        hit(cold0 + dt, bell(note(f), 1.6), 0.10, 0.4 - 0.25 * j, 0.8)
    a, sm, cl, he, fl, h0 = a0("liftoff"), a0("puff"), a0("clogged"), a0("held"), a0("flame"), starts("m7") - 0.35
    L = h0 - a
    level = lin([(0, 0), (0.5, 0.35), (1.1, 1.5), (sm - a - 0.2, 1.4), (sm - a + 0.6, 0.55), (cl - a, 0.45), (cl - a + 0.4, 0.24), (he - a, 0.24), (ends("m5") - a, 0.26), (ends("m5") - a + 0.5, 0.8), (fl - a, 0.75), (starts("m6") - a, 0.38), (ends("m6") - a, 0.42), (ends("m6") - a + 0.4, 0.9), (L - 0.05, 0.95), (L, 0)])
    m.add(rumble(L, level, 24, 170), a, 1.7, wet=0.15)
    m.add(water(L, lambda t: 0.8 * level(t), 81, 160, 2600), a, 0.85, wet=0.25)
    hit(a + 0.8, crackle(2.2, 60), 0.9, 0, 0.4)
    x = w("m3", "there") - 0.1
    m.add(brass(note(45) / 2, 1.0, 4), x, 0.75, wet=0.6)
    ink(x, 0.6, 0.6, 2, 0.3)
    x = w("m4", "stopped") - 0.2
    hit(w("m4", "clogged") - 0.3, crackle(0.8, 14), 0.5, 0, 0.3)
    m.add(pad(Em, max(1.0, h0 - fl), 1.0, 0.3, 1.6), fl, 0.75, wet=0.4)
    m.add(riser(max(1.0, h0 - fl), 60, 260), fl, 0.55, wet=0.3)
    # the line goes quiet: only the air in the room, then one note for each of them
    a, b = P["houston"]
    m.add(water(b - a + 1.0, lin([(0, 0), (0.6, 0.5), (b - a, 0.4), (b - a + 1, 0)]), 83, 110, 900), a, 0.10, wet=0.2)
    e = ends("m8") + 0.1
    m.add(pad((41, 48, 53, 57), P["seven"][1] - e + 1.5, 2.0, 2.4, 1.2), e - 0.8, 0.40, wet=0.6)
    for j, n in enumerate((69, 72, 76, 74, 72, 69, 65)):
        m.add(piano(note(n), 5.0), e + 0.55 * j, 0.52, pan=-0.45 + 0.15 * j, wet=0.7)
    # ---------- what was missing
    ink(w("x2", "missing") - 0.2, 0.8, 0.5, 6)
    ink(w("x3", "damage") - 0.3, 0.8, 0.16, 7)
    ink(w("x3", "wrong") - 0.6, 1.0, 0.5, 2)
    h = starts("x4") + 0.35
    for j in range(17):  # every flight that went well lands with a small, clean note
        hit(h + 0.075 * j + 0.32, piano(note((60, 64, 67, 69, 72, 76, 79)[j % 7]), 1.8), 0.34, -0.5 + j / 17, 0.6)
        hit(h + 0.075 * j + 0.33, pop(700 + 22 * j), 0.40, -0.5 + j / 17)
    hit(w("x6", "all") - 0.2, thud(56, 0.8), 0.75)
    ink(w("x6", "all") - 0.2, 0.4, 0.5, 4, -0.3)
    ink(w("x7", "three") - 0.3, 0.4, 0.5, 5, 0.3)
    z, o = w("x8", "ring") - 0.4, w("x8", "over") - 0.35
    m.add(riser(max(1.0, o - z), 80, 520), z, 0.85, wet=0.4)
    m.add(boom(52, 21, 4.0, 2.4), o + 0.02, 1.0, wet=0.6)
    ink(o + 0.2, 0.5, 0.5, 6, -0.4)
    a, b = P["sea"]
    m.add(water(b - a + 0.6, lin([(0, 0), (0.6, 1), (b - a, 0.8), (b - a + 0.6, 0)]), 84, 120, 900), a, 0.32, wet=0.5)
    m.add(bell(note(57), 7), a + 0.1, 0.32, wet=0.9)
    # ---------- the question
    hit(a0("inquiry"), shutter(), 0.6)
    ink(w("t3", "safe") - 0.8, 0.7, 0.5, 6)
    x = w("t3", "wasn") - 0.7
    m.add(whoosh(0.7, 200, 2600), x - 0.3, 0.8, wet=0.4)
    ink(x, 0.6, 0.6, 6)
    m.add(boom(46, 23, 2.8, 1.7), x + 0.4, 0.60, wet=0.6)
    [hit(w("t4", "days") - 0.2 + 1.0 * j / 20, key_click(), G.uniform(0.24, 0.34), 0, 0.2) for j in range(20)]
    [hit(a0("top") + 0.25 + 0.35 * j, pop(460 + 60 * j), 0.5, -0.1) for j in range(3)]
    hit(w("t5", "never") - 0.2, thud(54, 0.9), 0.75)
    ink(w("t5", "never") - 0.2, 0.35, 0.6, 2)
    ink(w("t6", "prove") - 0.1, 0.8, 0.35, 7)
    ink(starts("t7"), 0.9, 0.35, 6)
    ink(starts("e1") + 0.5, 0.7, 0.14, 7, -0.3)
    n, g = starts("e2"), w("e2", "lunchtime") - 0.3
    ink(n, 0.9, 0.45, 4, -0.3)
    l = w("e2", "leaking") - 0.2
    m.add(water(END - l, lin([(0, 0), (1, 0.4), (g - l, 0.6), (g - l + 1.2, 1.5), (END - l - 1, 0.5), (END - l, 0)]), 85, 180, 2600), l, 0.30, wet=0.3)
    ink(g + 0.4, 0.7, 0.5, 6, -0.3)
    return m.out(room(1.9, 4600))
