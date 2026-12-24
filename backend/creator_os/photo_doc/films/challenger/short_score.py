"""Sound for the vertical Short, from the same instruments as the film."""

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from .score import Am, Dm, E, F


def build(P, END):
    m = Mix(END)
    w = word
    hit = lambda at, x, g, pan=0.0, wet=0.35: m.add(x, at, g, pan, wet)
    ink = lambda at, d, g=0.5, n=1, pan=0.0: hit(at, pen(d, 1.0, n), g, pan, 0.25)
    ice, dont, comp, go, seven, miss, rev = [P[k][0] for k in ("v_ice", "v_dont", "v_compare", "v_go", "v_seven", "v_missing", "v_reveal")]
    here = w("s9", "here") - 0.25
    for at, ch, L in ((0, Am, dont + 0.8), (dont, F, comp - dont + 0.6), (comp, Dm, go - comp), (miss, Am, rev - miss), (rev, F, starts("s8") - rev + 0.6), (starts("s8"), E, here - starts("s8"))):
        m.add(pad(ch, L, 0.5, 0.7, 1.6), at, 0.52, wet=0.4)
    beat = 60 / 92 / 2
    pat = [45, 52, 48, 52, 45, 52, 50, 52]
    for a, b, g0, g1 in ((dont, go - 0.1, 0.18, 0.34), (miss, ends("s6"), 0.22, 0.40), (rev + 1.2, here - 0.1, 0.20, 0.50)):
        t, k = a, 0
        while t < b:
            m.add(pluck(note(pat[k % 8]), 0.9), t, float(np.interp(t, [a, b], [g0, g1])) * (1.15 if k % 4 == 0 else 0.8), pan=0.4 * (-1) ** k, wet=0.45)
            t += beat
            k += 1
    m.add(boom(54, 28, 2.4), 0, 0.42)
    m.add(water(dont + 0.4, lin([(0, 1), (dont, 0.9), (dont + 0.4, 0)]), 21, 90, 620), 0, 0.60, wet=0.3)
    [hit(at, bell(note(f), 1.6), 0.11, pan, 0.8) for at, f, pan in ((0.1, 88, -0.3), (0.8, 91, 0.3), (1.6, 86, 0))]
    d = w("s2", "don") - 0.1
    hit(d, thud(60, 0.6), 0.7)
    ink(d, 0.6, 0.6, 6)
    ink(w("s2", "cold") - 0.2, 0.4, 0.5, 4)
    [hit(w("s3", "every") - 0.2 + 0.08 * j, pop(560 + 40 * j), 0.7, -0.4 + 0.12 * j) for j in range(7)]
    [ink(w("s3", k) - 0.2, 0.4, 0.22, 3) for k in ("cold", "warm")]
    ink(w("s3", "no") - 0.1, 0.4, 0.14, 5)
    L = seven - go
    m.add(rumble(L, lin([(0, 0), (0.35, 1.3), (L - 0.12, 1.1), (L, 0)]), 24, 170), go, 1.6, wet=0.15)
    m.add(water(L, lin([(0, 0), (0.35, 1), (L - 0.12, 0.9), (L, 0)]), 81, 160, 2600), go, 0.80, wet=0.2)
    hit(go + 0.2, crackle(max(0.6, L - 0.5), 30), 0.8, 0, 0.4)
    m.add(bell(note(57), 5), seven + 0.35, 0.40, wet=0.9)  # and nothing else
    q, e = w("s6", "missing") - 0.2, ends("s6") + 0.1
    ink(q, 0.6, 0.6, 8)
    for j in range(3):
        hit(e + j, tick(j == 2), 1.0, 0, 0.5)
        hit(e + j, thud(56, 0.35), 0.6, 0, 0.2)
        hit(e + j + 0.5, tick(True) * 0.5, 0.5, 0, 0.5)
    h = w("s7", "here") - 0.1
    for j in range(17):
        hit(h + 0.06 * j + 0.32, piano(note((60, 64, 67, 69, 72, 76, 79)[j % 7]), 1.8), 0.36, -0.5 + j / 17, 0.6)
        hit(h + 0.06 * j + 0.33, pop(700 + 22 * j), 0.45, -0.5 + j / 17)
    ink(w("s8", "all") - 0.1, 0.4, 0.5, 5)
    hit(w("s8", "every") + 0.3, thud(56, 0.8), 0.75)
    s = starts("s9") - 0.15
    m.add(riser(max(0.6, here - s), 80, 560), s, 0.95, wet=0.4)
    m.add(boom(52, 22, 2.6, 2.3), here, 1.0, wet=0.5)
    ink(here + 0.1, 0.4, 0.6, 6)
    return m.out(room(1.6, 4600))
