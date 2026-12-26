"""A narrator from outside, who reads a film's whole script and is then cut into its lines.

    creator-os photo-doc mars --script-for-narrator     what he has to read, in acts, with a few directions in [brackets]
    creator-os photo-doc mars --performance FOLDER      act1.mp3 with act1.json (its words and when each is said), act2.mp3 ...

Read whole, because that is what makes the difference: a voice that gets one line at a time begins again at every line. The words and
their times come from ElevenLabs, together with the sound, so nothing has to be guessed about where a line ends."""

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


def acts(lines: Sequence[nar.Line], direction: dict[str, str] | None = None) -> list[str]:
    """The script the way a narrator gets it: a passage is a paragraph, and an act ends where a passage ends."""
    direction, out = direction or {}, [""]
    for _, group in itertools.groupby(lines, key=lambda x: x.within or x.id):
        said = " ".join((f"[{direction[x.id]}] " if x.id in direction else "") + as_written(x.text) for x in group)
        if out[-1] and len(out[-1]) + len(said) > ACT:
            out.append("")
        out[-1] += ("\n\n" if out[-1] else "") + said
    return out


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


def cut(narration: nar.Narration, name: str, lines: Sequence[nar.Line], a: np.ndarray, sr: int, words: Sequence[dict]) -> list[nar.Take]:
    """One act cut into its lines, each kept as a take. Between two lines of a passage the narrator's own pause stays, as in `tell`."""
    said = heard(words)
    want = [(k, w) for k, x in enumerate(lines) for w in nar.spoken(as_written(x.text))]
    same = difflib.SequenceMatcher(None, [w for _, w in want], [w for w, _, _ in said], autojunk=False)
    at = {i + d: j + d for i, j, n in same.get_matching_blocks() for d in range(n)}
    if len(at) < 0.97 * len(want):
        raise nar.NarrationError(f"This is not the script of these lines: only {len(at)} of {len(want)} words are in it")
    ends = []
    for k in range(len(lines)):
        mine = [i for i, (line, _) in enumerate(want) if line == k]
        if mine[0] not in at or mine[-1] not in at:
            raise nar.NarrationError(f"{lines[k].id}: its first or last word was not said")
        ends.append((said[at[mine[0]]], said[at[mine[-1]]]))
    a = a * nar.LEVEL / (float(np.sqrt((a[np.abs(a) > 0.01] ** 2).mean())) + 1e-6)
    edge = [(0, max(0, int((ends[0][0][1] - BEFORE) * sr)))]  # around each line: where the quiet before it begins, and where it ends
    edge += [nar.quiet_between(a, sr, x[1][1], y[0][1]) for x, y in zip(ends, ends[1:])]
    edge.append((min(len(a), int((ends[-1][1][2] + AFTER) * sr)), len(a)))
    takes = []
    for k, x in enumerate(lines):
        def rest(q: tuple[int, int], together: bool, most: float) -> int:
            """How much of a pause belongs to this line: half of it inside a passage, a moment at its edges."""
            gap = (q[1] - q[0]) / sr
            return int(min(float(np.clip(gap, *nar.AFTER_LINE)) / 2 if together else most, gap / (2 if together else 1)) * sr)

        first, last = edge[k], edge[k + 1]
        lead = rest(first, k > 0 and bool(x.within) and lines[k - 1].within == x.within, BEFORE)
        tail = rest(last, k + 1 < len(lines) and bool(x.within) and lines[k + 1].within == x.within, AFTER)
        i, j = max(0, first[1] - lead), min(len(a), last[0] + tail)
        mine = [(w, t - i / sr) for w, t, _ in said if i / sr - 0.02 <= t < j / sr]
        takes.append(narration.keep(x, name, nar._faded(a[i:j], sr, 6), sr, nar.word_times(x.text, mine, (j - i) / sr), 1.0))
    return takes


def take_in(narration: nar.Narration, name: str, lines: Sequence[nar.Line], folder: Path, direction: dict[str, str] | None = None) -> list[nar.Take]:
    """Every act in the folder, in order. The film can then be made as if the narrator were one of our own."""
    takes, left = [], list(lines)
    for k, text in enumerate(acts(lines, direction), 1):
        meta = folder / f"act{k}.json"
        if not meta.exists():
            raise nar.NarrationError(f"Act {k} is missing: {meta}")
        found = json.loads(meta.read_text(encoding="utf-8"))
        n = text.count("\n\n") + 1
        groups = [list(g) for _, g in itertools.groupby(left, key=lambda x: x.within or x.id)][:n]
        mine = [x for g in groups for x in g]
        a, sr = nar._mono(next(folder.glob(f"act{k}.[mwf]*")))
        takes += cut(narration, name, mine, a, sr, found["words"] if isinstance(found, dict) else found)
        left = left[len(mine):]
    return takes


def letters(text: str) -> int:
    return len(re.sub(r"\s+", " ", text))
