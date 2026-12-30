"""Instruments and sound effects made from sine waves and noise: no samples, so nothing to license and nothing to claim."""

import json
import os

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR = 48000
G = np.random.default_rng(12)
R = np.random.default_rng(63)


def bp(x, lo, hi, o=2):
    if lo <= 20:
        return sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
    if hi >= 20000:
        return sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def T(n):
    return np.arange(int(n * SR)) / SR


def env(n, a, d):
    t = T(n)
    return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)


def room(sec=1.6, bright=4200, seed=1):
    """A stereo workshop: a few early reflections, then a soft tail."""
    g = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    ir = np.stack([bp(g.normal(0, 1, n), 120, bright) * np.exp(-t * 6.2 / sec) for _ in range(2)], 1) * 0.06
    for ms, a in ((11, 0.5), (17, 0.42), (29, 0.3), (41, 0.24), (57, 0.18)):
        for c in (0, 1):
            ir[int((ms + c * 2.3) * SR / 1000), c] += a * 0.35
    return ir


class Mix:
    def __init__(self, sec):
        self.b = {k: np.zeros((int(sec * SR) + SR * 4, 2)) for k in ("dry", "wet")}
        self.n = int(sec * SR)

    def add(self, x, at, gain=1.0, pan=0.0, wet=0.25):
        x = np.asarray(x, float)
        if x.ndim == 1:
            x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
        i = int(max(0, at) * SR)
        m = min(len(x), len(self.b["dry"]) - i)
        if m > 0:
            self.b["dry"][i : i + m] += x[:m] * gain * (1 - wet * 0.4)
            self.b["wet"][i : i + m] += x[:m] * gain * wet

    def out(self, ir):
        w = np.stack([fftconvolve(self.b["wet"][:, c], ir[:, c])[: len(self.b["wet"])] for c in (0, 1)], 1)
        return (self.b["dry"] + w)[: self.n]


# ---- instruments
def brass(freq, amp=1.0, dur=3.2):
    """A struck metal rod: stretched partials that die at different speeds."""
    t = T(dur)
    x = np.zeros_like(t)
    for k, (r, a, d) in enumerate(((1, 1, 1.5), (2.756, 0.52, 0.85), (5.404, 0.30, 0.42), (8.93, 0.16, 0.20), (13.3, 0.09, 0.10))):
        x += a * np.sin(2 * np.pi * freq * r * t * (1 + 0.0003 * k) + k) * np.exp(-t / d)
    x[: int(0.012 * SR)] += bp(R.normal(0, 1, int(0.012 * SR)), 2500, 9000) * 0.5
    return x * np.minimum(1, t / 0.0015) * amp * 0.34


def piano(freq, dur=4.5, soft=0.6):
    t = T(dur)
    x = np.zeros_like(t)
    B = 3.5e-4
    for k in range(1, 11):
        f = freq * k * np.sqrt(1 + B * k * k)
        if f > 9000:
            break
        for det in (-0.35, 0.3):
            x += np.sin(2 * np.pi * (f + det) * t + k * 1.3) * np.exp(-t * (0.55 + 0.32 * k)) / k ** (1.15 + soft)
    return x * np.minimum(1, t / 0.006) * 0.20


def bell(freq=294, dur=7):
    t = T(dur)
    x = 0
    for r, a, d in (
        (0.5, 0.55, 4.5),
        (1, 0.8, 3.0),
        (1.19, 0.5, 2.4),
        (1.5, 0.3, 1.6),
        (2, 0.55, 1.4),
        (2.51, 0.2, 0.8),
        (3.01, 0.16, 0.6),
        (4.1, 0.1, 0.35),
    ):
        x = x + a * np.sin(2 * np.pi * freq * r * t + r) * np.exp(-t / d)
    return x * np.minimum(1, t / 0.004) * 0.22


def tick(low=False):
    t = T(0.09)
    f = 1500 if low else 2150
    x = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.52 * t)) * np.exp(-t * 95) + bp(R.normal(0, 1, len(t)), 1800, 7000) * np.exp(
        -t * 260
    ) * 0.8
    return x * 0.4


def pluck(freq, dur=0.8, damp=0.985):
    n, p = int(dur * SR), int(SR / freq)
    buf = bp(R.normal(0, 1, p + 64), 60, 2600)[-p:]
    out = np.empty(n)
    for i in range(0, n, p):
        m = min(p, n - i)
        out[i : i + m] = buf[:m]
        buf = damp * 0.5 * (buf + np.roll(buf, 1))
    return out * np.minimum(1, T(dur)[:n] / 0.002) * np.exp(-T(dur)[:n] * 2.2) * 0.5


def drone(sec, root=36.71, bright=0.0, seed=2):
    g = np.random.default_rng(seed)
    t = T(sec)
    x = np.zeros((len(t), 2))
    for c in (0, 1):
        for k, a in ((1, 0.9), (2, 0.8), (3, 0.34), (4, 0.26 + bright), (6, 0.10 + bright), (8, 0.05 + bright)):
            for det in (0.997, 1.0, 1.0035):
                x[:, c] += (
                    a
                    * np.sin(2 * np.pi * root * k * det * t + g.uniform(0, 6.28))
                    * (1 + 0.3 * np.sin(2 * np.pi * (0.05 + 0.013 * k) * t + g.uniform(0, 6.28)))
                )
        x[:, c] += bp(g.normal(0, 1, len(t)), 90, 420) * 0.8 * (1 + 0.5 * np.sin(2 * np.pi * 0.07 * t + c))
    return x * 0.055


def stones(sec, density, size=1.0, seed=5):
    """Gravel: thousands of small knocks, each a pebble with its own pitch. `density(t)` is knocks per second."""
    g = np.random.default_rng(seed)
    n = int(sec * SR)
    x = np.zeros((n + SR, 2))
    t = 0.0
    while t < sec:
        d = max(1.0, density(t))
        t += g.exponential(1 / d)
        if t >= sec:
            break
        a = g.random() ** 2.6
        f = g.uniform(700, 4200) / (size * (0.7 + 1.6 * a))
        m = int(SR * (0.012 + 0.035 * a))
        q = np.arange(m) / SR
        k = (
            (np.sin(2 * np.pi * f * q + g.uniform(0, 6.28)) + 0.7 * np.sin(2 * np.pi * f * 1.71 * q) + g.normal(0, 0.55, m))
            * np.exp(-q * (260 - 130 * a))
            * (0.10 + 0.9 * a)
        )
        i = int(t * SR)
        p = g.uniform(-0.8, 0.8)
        x[i : i + m, 0] += k * np.cos((p + 1) * np.pi / 4)
        x[i : i + m, 1] += k * np.sin((p + 1) * np.pi / 4)
    return x[:n] * 0.30


def rumble(sec, shape, lo=28, hi=140, seed=8):
    g = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    s = np.array([shape(v) for v in t[::480]])
    s = np.interp(t, t[::480], s)
    return np.stack([bp(g.normal(0, 1, n), lo, hi, 3) for _ in (0, 1)], 1) * s[:, None] * 2.4


def water(sec, shape, seed=9, lo=180, hi=2400):
    g = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    s = np.interp(t, t[::480], np.array([shape(v) for v in t[::480]]))
    out = []
    for c in (0, 1):
        w = bp(g.normal(0, 1, n), lo, hi)
        a = bp(g.normal(0, 1, n), 20, 5)
        a = np.abs(a) / (np.abs(a).max() + 1e-9)
        out.append(w * (0.35 + 1.2 * a) * s)
    return np.stack(out, 1) * 0.55


def boom(f0=52, f1=27, dur=2.6, drive=1.6):
    t = T(dur)
    f = f1 + (f0 - f1) * np.exp(-t * 7)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.7)
    x = np.tanh(x * drive) + bp(R.normal(0, 1, len(t)), 40, 400) * np.exp(-t * 16) * 0.8
    return x * np.minimum(1, t / 0.003) * 0.8


def riser(sec, f0=90, f1=620):
    t = T(sec)
    k = (t / sec) ** 2.2
    x = np.zeros((len(t), 2))
    g = np.random.default_rng(4)
    for c in (0, 1):
        for d in (0.99, 1, 1.012):
            x[:, c] += np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / sec) * d) / SR + g.uniform(0, 6)) * 0.25
        x[:, c] += bp(g.normal(0, 1, len(t)), 500, 6000) * 0.5
    return x * k[:, None] * 0.20


def clunk():
    t = T(0.35)
    return (
        np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)
        + np.sin(2 * np.pi * 1230 * t) * np.exp(-t * 120) * 0.6
        + bp(R.normal(0, 1, len(t)), 900, 6000) * np.exp(-t * 90)
    ) * 0.6


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def lin(points):
    """A line through (time, level) points, as a function of time."""
    return lambda t: float(np.interp(t, [p[0] for p in points], [p[1] for p in points]))


def pen(dur, hard=1.0, strokes=1):
    """A marker on paper: hiss that follows the hand, with a dry touch where the tip lands."""
    n = int((dur + 0.06) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(strokes):
        a, b = dur * k / strokes, dur * (k + 0.86) / strokes
        u = np.clip((t - a) / max(0.02, b - a), 0, 1)
        e = np.sin(np.pi * u) ** 0.6 * ((t >= a) & (t <= b))
        q = G.uniform(0.85, 1.2)
        x += (
            (bp(G.normal(0, 1, n), 1300 * q, 4300 * q) + 0.5 * bp(G.normal(0, 1, n), 5200, 9500))
            * e
            * (1 + 0.35 * np.sin(2 * np.pi * G.uniform(13, 22) * t))
        )
        i = int(a * SR)
        m = min(int(0.018 * SR), n - i)
        x[i : i + m] += bp(G.normal(0, 1, m), 300, 2600) * np.exp(-np.arange(m) / SR * 260) * 2.0
    return x * 0.16 * hard


def key_click():
    t = T(0.07)
    return (bp(G.normal(0, 1, len(t)), 900, 5200) * np.exp(-t * 170) + np.sin(2 * np.pi * G.uniform(240, 300) * t) * np.exp(-t * 90) * 0.7) * 0.5


def shutter():
    x = np.zeros(int(0.22 * SR))
    a = key_click()
    x[: len(a)] += a
    i = int(0.085 * SR)
    x[i : i + len(a)] += a[: len(x) - i] * 0.7
    return x * 1.1


def paper():
    t = T(0.30)
    return (bp(G.normal(0, 1, len(t)), 250, 3200) * np.exp(-t * 22) + np.sin(2 * np.pi * 92 * t) * np.exp(-t * 30)) * 0.55


def thud(f=70, d=0.5):
    t = T(d)
    return (
        np.tanh(
            (np.sin(2 * np.pi * (f + 50 * np.exp(-t * 30)) * t) * np.exp(-t * 11) + bp(G.normal(0, 1, len(t)), 60, 900) * np.exp(-t * 38) * 0.5) * 1.5
        )
        * 0.6
    )


def pop(f=520):
    t = T(0.11)
    return np.sin(2 * np.pi * (f + 260 * np.exp(-t * 60)) * t) * np.exp(-t * 42) * 0.30


def whoosh(d=0.6, lo=250, hi=3600):
    t = T(d)
    e = np.sin(np.pi * t / d) ** 2
    return np.stack([bp(G.normal(0, 1, len(t)), lo, hi) * e for _ in (0, 1)], 1) * 0.30


def crackle(d, n=26):
    x = np.zeros(int(d * SR) + SR)
    for q in np.sort(G.uniform(0, d, n)):
        a = G.random() ** 2
        t = T(0.16)
        k = (bp(G.normal(0, 1, len(t)), 200, 2600) * np.exp(-t * 70) + np.sin(2 * np.pi * G.uniform(70, 150) * t) * np.exp(-t * 30)) * (0.25 + a)
        i = int(q * SR)
        x[i : i + len(k)] += k
    return x * 0.7


def pad(notes, sec, a=1.8, r=2.2, bright=1.5):
    """A soft held chord."""
    t = T(sec)
    x = np.zeros((len(t), 2))
    for n in notes:
        f = note(n)
        for k in range(1, 9):
            if f * k > 3200:
                break
            for c in (0, 1):
                for d in (0.9975, 1.0022):
                    x[:, c] += (
                        np.sin(2 * np.pi * f * k * d * t + G.uniform(0, 6.28))
                        / k ** (bright + 0.25)
                        * (1 + 0.18 * np.sin(2 * np.pi * G.uniform(0.08, 0.2) * t + G.uniform(0, 6.28)))
                    )
    return x * (np.minimum(1, t / a) * np.minimum(1, (sec - t) / r))[:, None] ** 1.2 * 0.030


def warm(notes, sec, a=3.0, r=3.5):
    """A held chord that stays out of the way: almost pure tones, no beating, nothing below 80 Hz and nothing that moves."""
    t = T(sec)
    x = np.zeros((len(t), 2))
    for j, n in enumerate(notes):
        f = max(note(n), 80.0)
        for k, g in ((1, 1.0), (2, 0.22), (3, 0.06)):
            s = np.sin(2 * np.pi * f * k * t + 1.7 * j + k) * (1 + 0.10 * np.sin(2 * np.pi * (0.05 + 0.013 * j) * t + j))
            x += s[:, None] * g * np.array([1.0 + 0.25 * (-1) ** j, 1.0 - 0.25 * (-1) ** j])
    up, down = np.clip(t / a, 0, 1), np.clip((sec - t) / r, 0, 1)
    return x * (np.sin(up * np.pi / 2) ** 2 * np.sin(down * np.pi / 2) ** 2)[:, None] * 0.028


# ---- voice chain
SOFTEST = 3.5  # decibels. A line that is said softly may be this much softer than the others: more than that is lost on a phone


def spoken_level(a):
    """How loud a line is where somebody speaks, in decibels."""
    h = SR // 20
    e = np.sqrt((a[: len(a) // h * h].reshape(-1, h) ** 2).mean(1)) if len(a) >= h else np.abs(a) + 1e-9
    e = e[e > e.max() * 0.1]
    return 20 * np.log10(np.sqrt((e**2).mean()) + 1e-9)


OPENS = 0.16  # a radio is heard so many seconds before and after somebody speaks on it
# decibels: how far such a voice steps back while the narrator talks. It has to stay a little softer than she is and must still be heard: a radio's whole
# strength lies where words live, the loudspeakers of a hall reach the ear with less of it
UNDER = {"radio": 12.0, "cockpit": 12.0, "hall": 6.0}


def heard_through(a, how, seed=0):
    """A voice the way it comes out of a "radio": only its middle, pressed together, a little broken, with a hiss around it that begins and ends
    with the click of a button. Out of the loudspeakers of a "hall". Or in the same "cockpit", a step away. As loud as it was before."""
    n = int(OPENS * SR)
    x = np.pad(a, (n, n))
    r = np.random.default_rng(seed)
    if how == "radio":
        x = bp(x, 250, 3800)  # narrower sounds more like a radio, but then "four" is no longer a four
        top = np.sqrt((x[np.abs(x) > 0.1 * np.abs(x).max()] ** 2).mean())
        x = np.tanh(1.2 * x / top) * top / 1.2
        x = bp(x, 210, 4000)
        x += bp(r.standard_normal(len(x)), 900, 3600) * top * 0.045
        for i, g in ((0, 0.9), (len(x) - int(0.05 * SR), 1.3)):  # the button
            k = int(0.05 * SR)
            x[i : i + k] += bp(r.standard_normal(k), 700, 3200) * np.exp(-np.arange(k) / (0.011 * SR)) * top * g
    elif how == "hall":
        x = bp(x, 300, 4200)
        for late, g in ((0.071, 0.42), (0.133, 0.30), (0.219, 0.20)):  # the next loudspeakers along the platform
            d = int(late * SR)
            x[d:] += g * bp(x, 350, 3000)[:-d]
    else:
        x = bp(x, 150, 5200)
        late = int(0.021 * SR)
        x[late:] += 0.24 * bp(x, 200, 2600)[:-late]
    x[: SR // 200] *= np.linspace(0, 1, SR // 200)
    x[-SR // 100 :] *= np.linspace(1, 0, SR // 100)
    return x * 10 ** ((spoken_level(a) - spoken_level(x[n:-n])) / 20)


def voice_track(tl, sec):
    """The takes on their places, warmed a little, with the esses tamed and the level evened out. Who speaks on a radio steps back while the
    narrator talks, and can still be heard."""
    from .narration import pitch

    v, heights, takes = np.zeros(int(sec * SR) + SR), [], []
    for x in tl["lines"]:
        a, sr = sf.read(x["audio"])
        if len(heights) < 4 and not x.get("heard"):
            heights.append(pitch(a, sr))
        takes.append((int(x["start"] * SR), resample_poly(a, SR, sr), x.get("heard")))
    level = [spoken_level(a) for _, a, _ in takes]
    usual = float(np.median([q for q, (_, _, how) in zip(level, takes) if not how] or level))
    for (i, a, how), q in zip(takes, level):
        if not how:
            v[i : i + len(a)] += a * 10 ** (np.clip(usual - SOFTEST - q, 0, 9) / 20)
    if any(how for *_, how in takes):
        told = maximum_filter1d(rms(v, int(0.05 * SR)), int(0.30 * SR)) > 10 ** ((usual - 22) / 20)
        k = np.hanning(int(0.24 * SR) | 1)
        told = np.clip(fftconvolve(told.astype(float), k / k.sum(), "same"), 0, 1)
        for j, ((i, a, how), q) in enumerate(zip(takes, level)):
            if how:
                a = heard_through(a, how, j) * 10 ** ((usual - q) / 20)
                i = max(0, i - int(OPENS * SR))
                a = a[: len(v) - i]
                v[i : i + len(a)] += a * (1 - (1 - 10 ** (-UNDER[how] / 20)) * told[i : i + len(a)])
    deep = 0 < float(np.median(heights)) < 140  # a man's own note lies at 75 to 110: what clears the rumble under a woman's voice would cut it off
    v = bp(v, 48 if deep else 85, 20000)
    body = bp(v, 85, 260) * 0.12 if deep else bp(v, 150, 420) * 0.16
    air = bp(v, 3200, 9000) * 0.30
    v = v + body + air
    s = bp(v, 5600, 9500)
    e = np.sqrt(np.convolve(s**2, np.ones(480) / 480, "same"))
    v -= s * np.clip((e - 0.018) / 0.05, 0, 0.55)  # tame the esses
    e = np.sqrt(np.convolve(v**2, np.ones(1440) / 1440, "same")) + 1e-6
    g = np.minimum(1, (0.10 / e) ** 0.52)
    g = np.convolve(g, np.ones(960) / 960, "same")
    v = v * g
    return v / (np.abs(v).max() + 1e-9) * 0.82


def loud(path_in, path_out, lufs=-14.0):
    import subprocess, re

    o = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path_in, "-af", f"loudnorm=I={lufs}:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    j = json.loads(o[o.rindex("{") : o.rindex("}") + 1])
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            path_in,
            "-af",
            f"loudnorm=I={lufs}:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
            "-ar",
            "48000",
            path_out,
        ],
        check=True,
    )
    return j


def rms(x, n):
    """Loudness over a moving window. The running sum can end a hair below zero after a loud passage, and one such sample would silence the film."""
    return np.sqrt(np.maximum(uniform_filter1d(x**2, n), 0))


def make_room(effects, voice, above=10.0):
    """How far the effects step back, moment by moment, so that they stay `above` decibels under what is being said. 1 where nobody speaks."""
    level = lambda x: rms(bp(x, 300, 3400), int(0.06 * SR)) + 1e-6
    v = maximum_filter1d(level(voice), int(0.40 * SR))  # how loud she is around now: the gap between two words is not an opening
    need = np.where(v > 0.012, np.clip(v / (level(effects) * 10 ** (above / 20)), 0.05, 1), 1)
    need = minimum_filter1d(need, int(0.14 * SR))
    k = np.hanning(int(0.16 * SR) | 1)
    h = len(k) // 2
    return fftconvolve(np.pad(need, h, "edge"), k / k.sum(), "valid")


def master(mus, tl, sec, out, steps_back=0.82):
    """Music under the voice, both to -14 LUFS, which is where YouTube plays everything anyway. `steps_back`: how much of what lies where words live goes away while somebody speaks."""
    n = len(mus)
    v = voice_track(tl, sec)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    e = rms(v, 4800)
    k = np.hanning(9601)
    speaking = fftconvolve(np.pad(np.clip(e / 0.07, 0, 1), 4800, "edge"), k / k.sum(), "valid")[:n, None]
    low = np.stack([bp(mus[:, c], 0, 240) for c in (0, 1)], 1)
    high = (mus - low) * (1 - steps_back * speaking)  # words live above 240 Hz, so that is where everything else steps back
    high *= make_room(high.mean(1) * 0.60, v * 0.98)[:, None]
    mus = low * (1 - 0.42 * speaking) + high
    ir = room(0.6, 5200, 3)
    vr = np.stack([fftconvolve(v, ir[:, c])[:n] for c in (0, 1)], 1)
    x = mus * 0.60 + v[:, None] * 0.98 + vr * 0.06
    f = int(min(0.9, sec * 0.01) * SR)
    x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    x /= max(1, np.abs(x).max() / 0.98)
    raw = str(out) + ".raw.wav"
    sf.write(raw, x, SR, subtype="PCM_24")
    part = str(out) + ".part.wav"
    loud(raw, part)
    os.replace(part, out)
    os.unlink(raw)
