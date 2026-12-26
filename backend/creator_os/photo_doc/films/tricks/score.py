"""The film's sound. P holds each shot's start and end; everything else hangs on spoken words.

Here sound is part of the tests. The altitude alert in number 1 is as loud as it needs to be to be heard by somebody who listens for it, the
two calls in number 2 have the narrator's loudness, and the alarm in number 5 is unpleasant enough to want it gone, and no louder. Apart
from that the house rules hold: only things on the screen make a sound, one quiet chord at a time, and silence where people died."""

from pathlib import Path

import soundfile as sf
from scipy.signal import resample_poly

from ...kit import ends, starts, word
from ...sound import *  # noqa: F403
from . import shots as film

HERE = Path(__file__).parent / "sounds"
HOME, AWAY, OPEN, UP = (43, 50, 55, 58), (39, 51, 55, 58), (46, 53, 58, 62), (48, 55, 60, 63)
VOICE = 0.27  # what a sound needs here to be as loud as the narrator


def at_level(x, level):
    """A sound brought to a loudness, measured where it sounds."""
    loud_ = x[np.abs(x) > 0.02 * np.abs(x).max()]
    return x * level * VOICE / (np.sqrt(np.mean(loud_**2)) + 1e-9)


def recorded(name):
    a, sr = sf.read(HERE / f"{name}.flac")
    return resample_poly(a, SR, sr)


def ends_softly(x, sec=0.012):
    n = int(sec * SR)
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def alert():
    """The altitude alert of that aeroplane: one C major chord, half a second."""
    t = T(0.62)
    e = np.minimum(1, t / 0.008) * np.where(t < 0.46, 1.0, np.exp(-(t - 0.46) / 0.035))
    return sum(a * np.sin(2 * np.pi * f * t + p) + 0.18 * a * np.sin(4 * np.pi * f * t) for f, a, p in ((523.25, 1.0, 0), (659.25, 0.9, 1), (783.99, 0.8, 2))) * e


def relay(seed=1, lo=900, hi=5200):
    """A lamp going on or off, a button going in."""
    n = int(0.03 * SR)
    return bp(np.random.default_rng(seed).standard_normal(n) * np.exp(-np.arange(n) / SR / 0.0035), lo, hi)


def cricket(sec):
    """The alarm that is meant to be unpleasant: a chirp nine times a second and the word, once every second and a half."""
    t = T(sec)
    chirp = np.clip(np.sin(2 * np.pi * 9.0 * t), 0, 1) ** 0.6 * (0.55 + 0.45 * np.sin(2 * np.pi * 74 * t))
    x = (np.sin(2 * np.pi * 2350 * t) + 0.5 * np.sin(2 * np.pi * 2920 * t)) * chirp * np.where((t % 1.5) < 0.72, 1.0, 0.0)
    word_ = bp(recorded("stall"), 300, 3600)
    word_ = np.tanh(word_ / np.abs(word_).max() * 2.2)
    x = x * 0.30
    for k in np.arange(0.78, sec, 1.5):
        i = int(k * SR)
        w = word_[: len(x) - i]
        x[i : i + len(w)] += w * 0.95
    return ends_softly(x, 0.01)


def on_the_radio(x, seed=3):
    """What a cheap loudspeaker leaves of a voice, with the breath of the channel under it."""
    r = np.random.default_rng(seed)
    x = np.tanh(bp(x, 380, 2700, 3) / (np.abs(x).max() + 1e-9) * 3.0)
    x = np.concatenate([np.zeros(int(0.09 * SR)), x, np.zeros(int(0.10 * SR))])
    hiss = bp(r.standard_normal(len(x)), 500, 2600) * 0.045
    return ends_softly(x + hiss, 0.006)


def bed(m, a, b, g, chords=(HOME, OPEN, AWAY), step=9.0):
    """Quiet chords from a to b, one flowing into the next."""
    k = max(1, round((b - a) / step))
    L = (b - a) / k
    for j in range(k):
        m.add(warm(chords[j % len(chords)], L + 3.0, 3.0, 3.2), a + j * L - (1.5 if j else 0), g, wet=0.35)


def cabin(m, a, b, g=1.0, fall=0.12, seed=5):
    """The inside of an airliner at night: air along the wall, and engines a long way behind."""
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    shape_ = np.minimum(1, t / 0.25) * np.minimum(1, (b - a - t) / fall)
    hum = 0.10 * np.sin(2 * np.pi * 116 * t) * (1 + 0.15 * np.sin(2 * np.pi * 0.7 * t)) + 0.05 * np.sin(2 * np.pi * 233.4 * t)
    side = []
    for c in (0, 1):
        q = np.random.default_rng(seed + c).standard_normal(n)
        side.append((bp(q, 40, 420) + 0.30 * bp(q, 420, 2200)) * 0.5 + hum)
    m.add(np.stack(side, 1) * shape_[:, None], a, 0.17 * g, wet=0.05)


def clock(m, t0, sec):
    """While the viewer decides: one soft tick a second."""
    for j in range(int(sec) + 1):
        m.add(tick(True), t0 + 0.30 + j, 0.30, 0, 0.35)


def shudder(m, s, e, shape):
    """An aeroplane that shakes: more to be felt than heard, with enough of it high up that a phone lets go when it stops."""
    L = e - s
    m.add(rumble(L, shape, 28, 150, 46), s, 0.24, wet=0.08)
    t, grid = T(L), np.linspace(0, L, 400)
    buzz = bp(np.random.default_rng(47).standard_normal(len(t)), 110, 1000) * (0.5 + 0.5 * np.sin(2 * np.pi * 11.3 * t) * np.sin(2 * np.pi * 2.3 * t))
    m.add(buzz * np.interp(t, grid, [shape(q) for q in grid]), s, 0.20, wet=0.08)


def tower(m, after):
    """The two calls, on the places that the picture gives them."""
    calls = recorded("calls")
    for j, (t, p, q) in enumerate(film.CALLS):
        x = on_the_radio(calls[int(p * SR) : int(q * SR)], 3 + j)
        m.add(at_level(x, 0.98), after + t - 0.09, 1, 0, 0.05)
        m.add(at_level(relay(40 + j, 600, 2600), 0.35), after + t - 0.09, 1, 0, 0.05)


def board(m, a, b):
    """The hum of a control room."""
    n = b - a
    m.add((np.sin(2 * np.pi * 100 * T(n)) + 0.35 * np.sin(2 * np.pi * 200 * T(n))) * np.minimum(1, T(n) / 0.4) * np.minimum(1, (n - T(n)) / 0.3), a, 0.030, wet=0.1)


def never_quite_nothing(m, END):
    """Complete silence sounds like a fault."""
    m.add(water(END, lin([(0, 0), (0.8, 1), (END - 0.8, 1), (END, 0)]), 21, 80, 300), 0, 0.05, wet=0.2)


def build(P, END):
    m = Mix(END)
    a0, a1 = lambda n: P[n][0], lambda n: P[n][1]
    never_quite_nothing(m, END)
    # the first seconds: a switch for every picture
    for j, t in enumerate((0.42, 0.84, 1.26, 1.68, word("o1", "times") - 0.05)):
        m.add(at_level(relay(j), 0.55), t, 1, 0.3 * (-1) ** j, 0.3)
    five, off = word("o2", "five"), word("o2", "sixth") - 0.10
    for j in range(5):
        m.add(at_level(relay(10 + j), 0.55), five + 0.34 * j, 1, -0.4 + 0.2 * j, 0.3)
    m.add(at_level(relay(20, 500, 3000), 0.6), off, 1, 0, 0.3)
    bed(m, 0.0, a1("count") - 0.3, 0.50, (OPEN, HOME, AWAY))
    # 1: watch. The alert stands in the open, in the one pause in which he says nothing
    t0, chord_, green, t1 = film.test_times()
    cabin(m, a0("watch"), t1, 1.25, 0.004)
    m.add(at_level(alert(), 0.62), chord_, 1, -0.25, 0.15)
    m.add(at_level(relay(31), 0.35), chord_ - 0.10, 1, 0.3, 0.2)
    m.add(at_level(relay(32), 0.45), starts("a5") - 0.38, 1, 0.3, 0.2)
    m.add(at_level(relay(33, 700, 4200), 0.75), green, 1, 0.3, 0.2)
    cabin(m, a0("replay"), a1("chord"), 0.6)
    m.add(at_level(alert(), 0.85), ends("a9") + 0.28, 1, 0, 0.15)
    bed(m, a0("flightpath"), a1("lesson1") - 0.2, 0.42, (AWAY, HOME, OPEN))
    cabin(m, a0("lesson1"), a1("lesson1"), 0.7)
    # 2: listen
    cabin(m, a0("listen"), a1("howhigh"), 0.9)
    tower(m, ends("b1"))
    clock(m, word("b2", "one") + 0.4, a1("howhigh") - word("b2", "one") - 1.2)
    b = word("b3", "into") + 0.12
    m.add(rumble(b - a0("meeting") - 1.6, lin([(0, 0), (2.0, 0.5), (b - a0("meeting") - 1.64, 0.9), (b - a0("meeting") - 1.6, 0)]), 30, 180, 44), a0("meeting") + 1.6, 0.16, wet=0.1)
    bed(m, a0("tape"), a1("tape"), 0.36, (AWAY, HOME))
    bed(m, a0("heard"), a1("lesson2") - 0.2, 0.40, (HOME, OPEN, UP))
    # 3: trust
    board(m, a0("trust"), a1("trust"))
    p = film.pressing()
    m.add(at_level(clunk(), 0.75), p, 1, 0.15, 0.25)
    m.add(at_level(relay(50, 700, 4200), 0.6), p + 0.12, 1, 0, 0.3)
    clock(m, word("c2", "is") + 0.2, a1("trust") - word("c2", "is") - 1.0)
    bed(m, a0("controlroom"), a1("nowire"), 0.40, (OPEN, AWAY))
    s, e = word("c5", "stuck") - 0.2, a1("core")
    m.add(water(e - s, lin([(0, 0), (0.5, 0.8), (e - s - 0.5, 0.8), (e - s, 0)]), 9, 250, 1900), s, 0.20, wet=0.2)
    bed(m, a0("core"), a1("phone") - 0.2, 0.40, (AWAY, HOME, OPEN, UP))
    # 4: fix it. The shaking is felt more than heard, and it stops where he says so
    s, e = a0("shaking"), word("d3", "stops") + 0.1
    cabin(m, s, a1("goodone"), 1.0)
    L = e - s
    shape = lin([(0, 0), (0.3, 0.9), (word("d2", "so") - s, 0.9), (word("d2", "so") - s + 0.4, 0.6), (a1("shaking") - s, 0.6), (word("d3", "took") - s + 0.4, 0.8), (L, 0)])
    shudder(m, s, e, shape)
    clock(m, word("d2", "so") + 0.2, a1("shaking") - word("d2", "so") - 1.0)
    bed(m, a0("smallneedle"), a1("kegworth") - 0.3, 0.40, (AWAY, HOME, OPEN, AWAY))
    bed(m, a0("lesson4"), a1("lesson4") - 0.2, 0.40, (OPEN,))
    # 5: the alarm
    s = a0("shouting")
    cabin(m, s, a1("falling"), 0.9)
    back, on_ = word("e2", "back"), ends("e2") + 0.55
    m.add(at_level(cricket(back - s - 0.2), 0.62), s + 0.2, 1, 0, 0.12)
    m.add(at_level(cricket(a1("shouting") - on_), 0.62), on_, 1, 0, 0.12)
    clock(m, starts("e3") + 0.6, a1("shouting") - starts("e3") - 1.5)
    s, e = starts("e5") - 0.6, a1("falling")
    m.add(water(e - s, lin([(0, 0), (e - s - 0.05, 1), (e - s, 0)]), 12, 160, 900), s, 0.30, wet=0.1)
    bed(m, a0("wings"), a1("wings"), 0.36, (HOME,))
    s, q1, q2 = a0("quietroom"), word("e7", "goes") - 0.1, word("e7", "starts") - 0.1
    cabin(m, s, a1("quietroom"), 0.8)
    m.add(at_level(cricket(q1 - s), 0.42), s, 1, 0, 0.12)
    m.add(at_level(cricket(a1("quietroom") - q2), 0.42), q2, 1, 0, 0.12)
    bed(m, a0("af447"), a1("af447") - 0.2, 0.38, (AWAY, HOME))
    bed(m, a0("lesson5"), a1("lesson5") - 0.2, 0.40, (OPEN,))
    # 6: what ran all the time
    for j in range(5):
        m.add(at_level(relay(60 + j), 0.5), a0("howmany") + 0.1 * j, 1, -0.4 + 0.2 * j, 0.3)
    bed(m, starts("f3") - 0.3, a1("colours"), 0.50, (HOME, UP))
    bed(m, a0("slowly"), a1("firstday"), 0.44, (AWAY, HOME, OPEN))
    bed(m, a0("you"), END - 0.4, 0.52, (OPEN, HOME, UP, OPEN))
    return 0.70 * m.out(room(1.6, 4200))
