"""Real recordings instead of sounds made from noise.

Rain, water and sand that a computer makes from filtered noise sound like a badly tuned radio. The owner heard it at once (30 December 2026: "audio is worst").
What people know from life is recorded here: fifteen short recordings from freesound.org, all given away without conditions (CC0). Each lasts five
seconds, so `real` lays pieces of it over one another, each from another place, and nobody hears it go round."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from .sound import SR, bp

FOLDER = Path(__file__).with_name("recordings")


def credits() -> dict[str, dict]:
    return json.loads((FOLDER / "recordings.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def recording(name: str) -> np.ndarray:
    """One recording as it is, at our rate, with an even level."""
    a, sr = sf.read(FOLDER / f"{name}.ogg")
    a = resample_poly(a if a.ndim == 1 else a.mean(1), SR, sr)
    return a / (np.sqrt(np.mean(a**2)) + 1e-9) * 0.1


def real(name: str, seconds: float, lo: float = 60, hi: float = 9000, seed: int = 1, piece: float = 3.2, most: float = 6.0) -> np.ndarray:
    """`seconds` of a recording in stereo. Left and right are cut from other places, as two ears are in other places. `most` holds
    single loud events back: a drop on the microphone is not to jump out from under the voice."""
    x = bp(recording(name), lo, hi)
    x = np.tanh(x / (0.1 * most)) * 0.1 * most
    n, size, half = int(seconds * SR), int(piece * SR), int(piece * SR) // 2
    shape = np.sin(np.linspace(0, np.pi, size)) ** 1.0  # two of these, half a piece apart, keep the level: noises add up in power
    side = []
    for c in (0, 1):
        r = np.random.default_rng(100 * seed + c)
        y = np.zeros(n + 2 * size)
        for i in range(0, n + size, half):
            k = int(r.integers(0, max(1, len(x) - size)))
            y[i : i + size] += x[k : k + size] * shape
        side.append(y[half : half + n])
    return np.stack(side, 1)


def once(name: str, start: float = 0.0, seconds: float = 5.0, lo: float = 40, hi: float = 9000, fade: float = 0.25) -> np.ndarray:
    """A recording from beginning to end, for something that happens one time: a thunder, a splash."""
    x = bp(recording(name), lo, hi)[int(start * SR) : int((start + seconds) * SR)]
    n = min(int(fade * SR), len(x) // 3)
    x[: n // 8] *= np.linspace(0, 1, n // 8)
    x[-n:] *= np.linspace(1, 0, n) ** 1.5
    return np.stack([x, np.roll(x, 240)], 1)
