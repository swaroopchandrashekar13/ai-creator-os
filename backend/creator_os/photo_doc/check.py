"""What can be measured in a finished film: `creator-os photo-doc FILM --check`.

It exists because nobody who makes these films with a computer can hear or watch them. It finds what is broken. Whether a sentence sounds
right, or a picture is dull, still takes a person."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import soundfile as sf

from . import narration as nar

if TYPE_CHECKING:
    from collections.abc import Callable

    from .produce import Film

BELOW = 18.0  # decibels under the voice in the pauses. The films the owner accepted measure about 20; the one he sent back was far louder


def _pairs(pattern: str, text: str) -> list[list[float]]:
    return [[round(float(v), 2) for v in m] for m in re.findall(pattern, text)]


def pauses(voice: np.ndarray, sr: int, lines: list[dict], end: float) -> list[float]:
    """How far everything else lies under the voice, in the pause after each line, in decibels."""
    def level(x: np.ndarray) -> float:
        return float(10 * np.log10(np.mean(x**2) + 1e-12))

    found = []
    for x, then in zip(lines, [*(y["start"] for y in lines[1:]), end]):
        said, rest = voice[int(x["start"] * sr) : int(x["end"] * sr)], voice[int((x["end"] + 0.12) * sr) : int((then - 0.06) * sr)]
        n = int(0.4 * sr)
        if len(rest) > 0.15 * sr and len(said):
            loud = np.percentile([level(said[k : k + n]) for k in range(0, max(1, len(said) - n), n // 2)], 70)
            found.append(round(float(loud) - level(rest), 1))
    return found


def report(film: Film, video: Path, listen: Callable | None = None) -> dict:
    """Length, loudness, pictures that stand still or are black, words that got lost in the mix, and how quiet the background is."""
    lines = json.loads((video.parent / "timeline.json").read_text(encoding="utf-8"))["lines"]
    said = {x.id: x for x in film.lines}
    seen = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af", "ebur128=peak=true",
                           "-vf", "freezedetect=n=0.0015:d=1.5,blackdetect=d=0.25:pix_th=0.03", "-f", "null", "-"], capture_output=True, text=True).stderr
    total = seen[seen.rindex("Summary:") :]
    seconds = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout)
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "sound.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-ac", "1", "-ar", str(nar.RATE), str(wav)], check=True)
        a, sr = sf.read(wav, dtype="float32")
    lost = {}
    for x in lines if listen else ():
        want = said[x["id"]].text.lower()
        for written, sounds in said[x["id"]].names:
            want = want.replace(written.lower(), sounds)
        heard = [w for w, _ in listen(a[max(0, int((x["start"] - 0.1) * sr)) : int((x["end"] + 0.15) * sr)], sr)]
        if wrong := nar.misheard(nar.spoken(want), heard):
            lost[x["id"]] = {"missing": wrong, "heard": " ".join(heard)}
    under = pauses(a, sr, lines, seconds)
    return {
        "seconds": round(seconds, 1),
        "loudness": float(re.search(r"I:\s+(-?[\d.]+) LUFS", total)[1]),
        "peak": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", total)[1]),
        "stands_still": _pairs(r"freeze_start: ([\d.]+)[\s\S]*?freeze_duration: ([\d.]+)", seen),
        "black": _pairs(r"black_start:([\d.]+) black_end:([\d.]+)", seen),
        "background_below_voice": round(float(np.median(under)), 1) if under else None,
        "background_is_quiet": not under or float(np.median(under)) >= BELOW,
        "words_to_listen_to": lost,
    }
