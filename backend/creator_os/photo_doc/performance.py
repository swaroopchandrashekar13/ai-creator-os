"""A narrator from outside, who reads a film's whole script and is then cut into its lines.

    creator-os photo-doc mars --script-for-narrator     what he has to read, in acts, with a few directions in [brackets]
    creator-os photo-doc mars --performance FOLDER      act1.mp3, act2.mp3 ... (and act1.json, if the words and their times came along)

Read whole, because that is what makes the difference: a voice that gets one line at a time begins again at every line. For short texts
ElevenLabs sends the words and their times with the sound; for an act it does not, and then our own recogniser listens to it."""

from __future__ import annotations

import difflib
import itertools
import json
import re
from pathlib import Path
from typing import Sequence

import numpy as np

from . import narration as nar

# the local voices needed help with names; a hired one gets them as they are written
WRITTEN = (("Chundra-yaan", "Chandrayaan"), ("Chen-nigh", "Chennai"), ("Kulpuhnah Chaavla", "Kalpana Chawla"), ("Kulpana Chaavla", "Kalpana Chawla"),
           ("Teeton", "Teton"), ("Bo-zha-lay", "Boisjoly"))
ACT = 2700  # letters in one go: long enough to stay in the story, short enough to say again when one act fails
BEFORE, AFTER = 0.05, 0.14  # seconds of quiet left on a passage


def as_written(text: str) -> str:
    for sounds, name in WRITTEN:
        text = text.replace(sounds, name)
    return text


def acts(lines: Sequence[nar.Line], direction: dict[str, str] | None = None, breaks: Sequence[str] = ()) -> list[str]:
    """The script the way a narrator gets it: a passage is a paragraph, and an act ends where a passage ends. `breaks` are lines that
    open a new act of their own accord: a last act of three sentences is read in a voice that has only just come into the room."""
    direction, out = direction or {}, [""]
    for _, group in itertools.groupby(lines, key=lambda x: x.within or x.id):
        group = list(group)
        said = " ".join((f"[{direction[x.id]}] " if x.id in direction else "") + as_written(x.text) for x in group)
        if out[-1] and (group[0].id in breaks or len(out[-1]) + len(said) > ACT):
            out.append("")
        out[-1] += ("\n\n" if out[-1] else "") + said
    return out


def part_of(name: str, lines: Sequence[nar.Line], narrator: str) -> list[nar.Line]:
    """What one voice has to say. A film can have more than one: the narrator, and the people on the radio."""
    return [x for x in lines if (x.by or narrator) == name and not x.again]


def still_to_read(narration: nar.Narration, name: str, lines: Sequence[nar.Line]) -> list[nar.Line]:
    """What the narrator still has to read, as whole passages. A Short says many lines of its film again, and those exist. If nothing is
    missing, somebody wants a new reading of everything."""
    passages = [list(g) for _, g in itertools.groupby(lines, key=lambda x: x.within or x.id)]
    out = [x for g in passages if not all(narration.recorded(x, name) for x in g) for x in g]
    return out or list(lines)


def heard(words: Sequence[dict]) -> list[tuple[str, float, float]]:
    """The words of a performance with start and end; the directions in brackets are in the list, too, and were not said."""
    found, inside = [], False
    for w in words:
        text = w["text"].strip()
        inside = inside or text.startswith("[")
        if not inside:
            parts = nar.spoken(text)
            step = (w["end"] - w["start"]) / max(1, len(parts))
            found += [(p, w["start"] + k * step, w["end"]) for k, p in enumerate(parts)]
        inside = inside and "]" not in text
    return found


def listened(a: np.ndarray, sr: int, listen, most: float = 14.0) -> list[tuple[str, float, float]]:
    """The words of a long recording. The recogniser hears a quarter of a minute at most, so it gets the sound in pieces that end in a pause."""
    hop = int(0.01 * sr)
    env = np.sqrt(np.convolve(a**2, np.ones(hop * 12) / (hop * 12), "same"))[::hop]
    found, i, n = [], 0, len(a) / sr
    while i < n - 0.2:
        j = n
        if n - i > most:
            lo, hi = int((i + most * 0.5) * 100), int((i + most) * 100)
            j = (lo + int(np.argmin(env[lo:hi]))) / 100
        found += [(w, i + t) for w, t in listen(a[int(i * sr) : int(j * sr)], sr)]
        i = j
    ends = [t for _, t in found[1:]] + [n]
    return [(p, t, min(e, t + 0.6)) for (w, t), e in zip(found, ends) for p in nar.spoken(w)]


def cut(narration: nar.Narration, name: str, lines: Sequence[nar.Line], a: np.ndarray, sr: int, said: Sequence[tuple[str, float, float]]) -> list[nar.Take]:
    """One act cut into its lines, each kept as a take. Between two lines of a passage the narrator's own pause stays, as in `tell`."""
    want = [(k, w) for k, x in enumerate(lines) for w in nar.spoken(as_written(x.text))]
    same = difflib.SequenceMatcher(None, [nar.SAME.get(w, w) for _, w in want], [nar.SAME.get(w, w) for w, _, _ in said], autojunk=False)
    at = {i + d: said[j + d] for i, j, n in same.get_matching_blocks() for d in range(n)}
    if len(at) < 0.85 * len(want):
        raise nar.NarrationError(f"This is not the script of these lines: only {len(at)} of {len(want)} words are in it")
    a = a * nar.LEVEL / (float(np.sqrt((a[np.abs(a) > 0.01] ** 2).mean())) + 1e-6)
    known, starts = sorted(at), [next(i for i, (line, _) in enumerate(want) if line == k) for k in range(len(lines))]
    edge = [_first_sound(a, sr)]  # around each line: where the quiet before it begins, and where it ends
    for i in starts[1:]:  # from the last word that was understood before it to the first one after it: the longest pause in there
        before, after = max(k for k in known if k < i), min(k for k in known if k >= i)
        edge.append(nar.quiet_between(a, sr, at[before][1], at[after][1]))
    end = _first_sound(a[::-1], sr)[1]
    edge.append((len(a) - end, len(a)))
    takes = []
    for k, x in enumerate(lines):
        def rest(q: tuple[int, int], together: bool, most: float) -> int:
            """How much of a pause belongs to this line: half of it inside a passage, a moment at its edges."""
            gap = (q[1] - q[0]) / sr
            return int(min(float(np.clip(gap, *nar.AFTER_LINE)) / 2 if together else most, gap / 2 if together else gap) * sr)

        first, last = edge[k], edge[k + 1]
        lead = rest(first, k > 0 and bool(x.within) and lines[k - 1].within == x.within, BEFORE)
        tail = rest(last, k + 1 < len(lines) and bool(x.within) and lines[k + 1].within == x.within, AFTER)
        i, j = max(0, first[1] - lead), min(len(a), last[0] + tail)
        mine = [(w, t - i / sr) for w, t, _ in said if i / sr - 0.05 <= t < j / sr - 0.02]
        takes.append(narration.keep(x, name, nar._faded(a[i:j], sr, 6), sr, nar.word_times(x.text, mine, (j - i) / sr), 1.0))
    return takes


def _first_sound(a: np.ndarray, sr: int) -> tuple[int, int]:
    env = np.sqrt(np.convolve(a[: 3 * sr] ** 2, np.ones(sr // 50) / (sr // 50), "same"))
    return 0, int(np.argmax(env > 0.004))


def take_in(narration: nar.Narration, name: str, lines: Sequence[nar.Line], folder: Path, direction: dict[str, str] | None = None, breaks: Sequence[str] = ()) -> list[nar.Take]:
    """Every act in the folder, in order. The film can then be made as if the narrator were one of our own."""
    takes, left = [], list(lines)
    for k, text in enumerate(acts(lines, direction, breaks), 1):
        sound, meta = next((x for x in (folder / f"act{k}{e}" for e in (".wav", ".flac", ".mp3")) if x.exists()), None), folder / f"act{k}.json"
        if not sound:
            raise nar.NarrationError(f"Act {k} is missing in {folder}")
        n = text.count("\n\n") + 1
        groups = [list(g) for _, g in itertools.groupby(left, key=lambda x: x.within or x.id)][:n]
        mine = [x for g in groups for x in g]
        a, sr = nar._mono(sound)
        said = heard(json.loads(meta.read_text(encoding="utf-8"))["words"]) if meta.exists() else listened(a, sr, narration.listen)
        takes += cut(narration, name, mine, a, sr, said)
        left = left[len(mine):]
    return takes


def letters(text: str) -> int:
    return len(re.sub(r"\s+", " ", text))
