"""A film in Hindi: the same pictures, with Hindi words on them, told by the same man.

    creator-os photo-doc panshet --hindi

The drawings hang on English words ("when he says *hammers*"). In Hindi each of those cues has a Hindi word instead, named in films/<film>/hindi.py, and a
recogniser that knows Hindi says when it is spoken. So the film gets its own times, not a voice pressed into the English ones."""
from __future__ import annotations

import difflib
import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

from . import kit
from . import narration as nar

FACE = "khand.ttf"
LETTER = re.compile(r"[\u0900-\u097f]")
AT_ONCE = 210  # letters he says in one go
GOOD = 0.06  # so small a share of wrong letters is the recogniser’s own


# ---------------------------------------------------------------- what stands on the pictures
class Words:
    """Every English text of a film's drawings, and what stands there in Hindi."""

    def __init__(self, shown: dict[str, str], patterns=(), as_it_is: str = r"^$"):
        self.shown, self.patterns, self.as_it_is, self.missing = shown, [(re.compile(a), b) for a, b in patterns], re.compile(as_it_is), set()

    def __call__(self, s: str) -> str:
        if s in self.shown:
            return self.shown[s]
        for a, b in self.patterns:
            if a.search(s):
                return a.sub(b, s)
        if not self.as_it_is.search(s) and not LETTER.search(s):
            self.missing.add(s)
        return s


_spoken: Words | None = None
_own: dict[str, Callable] = {}


def write_in(words: Words | None) -> None:
    """From here on every text is drawn in Hindi, or in English again. The drawing code stays as it is, so the English shots stay valid."""
    global _spoken
    from .films.tricks import panel

    if not _own:
        _own.update(sprite=panel.sprite, width=panel.width)
    _spoken = words
    panel.sprite, panel.width = (_sprite, _width) if words else (_own["sprite"], _own["width"])


@lru_cache(64)
def _font(size: float) -> ImageFont.FreeTypeFont:
    if not features.check("raqm"):
        raise RuntimeError("The Hindi letters need FriBiDi. On Linux: sudo apt install libfribidi0")
    return ImageFont.truetype(str(kit.FONTS / FACE), size, layout_engine=ImageFont.Layout.RAQM)


def _fitting(s: str, size: float, small: bool) -> ImageFont.FreeTypeFont:
    """Khand is narrower than the English letters, but its signs reach higher, and two lines must not touch. A line that would not fit into the frame is set smaller."""
    size = size * (1.12 if small else 0.92)
    most = kit.W - (90 if kit.H > kit.W else 120)
    return _font(min(size, size * most / max(1.0, _font(size).getlength(s))))


def _width(s: str, size: float, face: str = "") -> float:
    t = _spoken(s)
    return _fitting(t, size, size < 40).getlength(t) if LETTER.search(t) else _own["width"](t, size, *([face] if face else []))


@lru_cache(400)
def _sprite(s: str, size: float, col=(1.0, 1.0, 1.0), face: str = "barlow-condensed.ttf", shadow: float = 0.9):
    import cv2

    t = _spoken(s)
    if not LETTER.search(t):
        return _own["sprite"](t, size, col, face, shadow)
    font, pad = _fitting(t, size, size < 40), int(size * 0.55) + 8
    w, h, base = int(font.getlength(t)) + 2 * pad, int(size * 1.55) + 2 * pad, pad + size
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text((pad, base), t, font=font, fill=255, anchor="ls", language="hi")
    a = np.array(im, np.float32)[..., None] / 255
    rgb = a * np.float32(col)
    if shadow:
        b = np.clip(cv2.GaussianBlur(a, (0, 0), size * 0.11)[..., None] * 1.5, 0, 1) * shadow
        a = a + b * (1 - a)
    return rgb, a, float(pad), float(base)


# ---------------------------------------------------------------- what is said
class Listener:
    """Omnilingual ASR (Meta, Apache 2.0) on the CPU: writes Hindi and says when each letter is spoken."""

    def __init__(self, model: Path | None = None):
        from . import models

        self.model, self._it = Path(model or models.folder() / "listener-hi"), None

    def __call__(self, a: np.ndarray, sr: int) -> list[tuple[str, float]]:
        import sherpa_onnx as so

        if self._it is None:
            self._it = so.OfflineRecognizer.from_omnilingual_asr_ctc(model=str(self.model / "model.int8.onnx"), tokens=str(self.model / "tokens.txt"), num_threads=2)
        s = self._it.create_stream()
        s.accept_waveform(sr, a)
        self._it.decode_stream(s)
        words, now, at = [], "", 0.0
        for letter, t in [*zip(s.result.tokens, s.result.timestamps), (" ", 0.0)]:
            if letter.strip():
                now, at = now + letter, at if now else t
            elif now:
                words.append((now, float(at)))
                now = ""
        return words


def plain(s: str) -> str:
    """Letters as they sound: the dot under a letter and the kind of nose sound are the recogniser's guess."""
    s = s.replace("\u093c", "").replace("ँ", "ं").replace("ज़", "ज").replace("फ़", "फ").replace("ड़", "ड").replace("ढ़", "ढ")
    return re.sub(r"[^\u0900-\u0963\u0966-\u097f]", "", s)


def tokens(text: str) -> list[str]:
    return [w for w in (plain(x) for x in text.split()) if w]


def wrong(text: str, heard: list[tuple[str, float]]) -> float:
    """The share of letters that came out differently."""
    a, b = "".join(tokens(text)), "".join(plain(w) for w, _ in heard)
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1):
            q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1] / max(1, len(a))


def times(text: str, heard: list[tuple[str, float]], seconds: float) -> list[tuple[str, float]]:
    """When each written word is said, letter by letter: a word that the recogniser splits or misspells still keeps its place."""
    want = tokens(text)
    a, b, at = "".join(want), "", []
    for k, (w, t) in enumerate(heard):
        w = plain(w)
        end = heard[k + 1][1] if k + 1 < len(heard) else min(seconds, t + 0.12 * len(w))
        at += [t + (min(end, t + 0.13 * len(w)) - t) * i / max(1, len(w)) for i in range(len(w))]
        b += w
    known = {0: at[0] if at else 0.05}
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        known.update({i + k: at[j + k] for k in range(n)})
    xs = sorted(known)
    ys = np.maximum.accumulate([known[x] for x in xs])
    xs, ys = [*xs, len(a)], [*ys, max(float(ys[-1]), seconds - 0.05)]
    out, n = [], 0
    for w in want:
        out.append((w, float(np.interp(n, xs, ys))))
        n += len(w)
    return out


def cues(text: str, asked: str, at: list[tuple[str, float]]) -> list[list]:
    """The English cue words with the times of their Hindi words."""
    found = []
    for pair in asked.split():
        key, _, w = pair.partition("=")
        w, _, n = w.partition("#")
        hits = [t for x, t in at if x.startswith(plain(w))]
        if len(hits) < int(n or 1):
            raise ValueError(f"“{w}” is not in: {text}")
        found.append([key, round(hits[int(n or 1) - 1], 3)])
    return found


def goes(parts: list[tuple[int, str]]) -> list[list[tuple[int, str]]]:
    """Sentences that are said in one breath, never more than he can say at once."""
    out: list[list[tuple[int, str]]] = [[]]
    for k, s in parts:
        if out[-1] and sum(len(x) + 1 for _, x in out[-1]) + len(s) > AT_ONCE:
            out.append([])
        out[-1].append((k, s))
    return out


def tell(film, voice: nar.Voice, listen: Callable, folder: Path) -> list[nar.Take]:
    """The whole script, passage by passage, each go as often as it needs until the recogniser writes down what was written."""
    said = film.module_of("hindi").SAID[film.suffix[1:]]
    lines, i, takes = film.lines, 0, []
    if missing := [x.id for x in lines if x.id not in said]:
        raise nar.NarrationError(f"No Hindi for: {', '.join(missing)}")
    folder.mkdir(parents=True, exist_ok=True)
    while i < len(lines):
        j = i + 1
        while j < len(lines) and lines[j].within and lines[j].within == lines[i].within:
            j += 1
        group = lines[i:j]
        texts = [said[x.id][0] for x in group]
        mark = hashlib.sha256(json.dumps([texts, voice.settings(group[0]), 1], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
        files = [folder / f"{x.id}-{mark}.wav" for x in group]
        if not all(f.with_suffix(".json").exists() for f in files):
            _record(texts, files, voice, listen)
        for x, text, f in zip(group, texts, files):
            d = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
            _, asked, *caption = said[x.id]
            takes.append(nar.Take(replace(x, text=text, caption=caption[0] if caption else text), voice.name, f, d["seconds"], cues(text, asked, [tuple(w) for w in d["said"]])))
        i = j
    return takes


def _record(texts: list[str], files: list[Path], voice: nar.Voice, listen: Callable) -> None:
    import soundfile as sf

    parts = [(k, s.strip()) for k, t in enumerate(texts) for s in re.findall(r"[^।?!]+[।?!]", t)]
    sound: list[list[np.ndarray]] = [[] for _ in texts]
    worst, before, sr = 0.0, 0, 44100
    for go in goes(parts):
        text, best = " ".join(s for _, s in go), None
        for attempt in range(voice.takes):
            a, sr = voice.speak(nar.Line("", text), attempt)
            a = nar.trim(a, sr)
            a = a * nar.LEVEL / (float(np.sqrt((a[np.abs(a) > 0.01] ** 2).mean())) + 1e-6)
            heard = listen(a, sr)
            bad = wrong(text, heard)
            if best is None or bad < best[0]:
                best = (bad, a, heard)
            if bad <= GOOD:
                break
        bad, a, heard = best
        worst = max(worst, bad)
        at, n, x0 = times(text, heard, len(a) / sr), 0, 0
        for q, (k, s) in enumerate(go):
            n += len(tokens(s))
            if q == len(go) - 1:
                x1, x2, extra = len(a), len(a), int(sum(nar.AFTER_LINE) / 2 * sr)
            else:
                q0, q1 = nar.quiet_between(a, sr, at[n - 1][1], at[n][1])
                least, most = nar.WITHIN if go[q + 1][0] == k else nar.AFTER_LINE
                extra = int(float(np.clip((q1 - q0) / sr, least, most)) * sr) - (q1 - q0)
                middle, less = (q0 + q1) // 2, max(0, -extra) // 2
                x1, x2, extra = middle - less, middle + less, max(0, extra)
            sound[k] += [np.zeros(before, np.float32), nar._faded(a[x0:x1], sr, 4), np.zeros(extra // 2, np.float32)]
            x0, before = x2, extra // 2
    sound[-1].pop()
    for t, f, mine in zip(texts, files, sound):
        a = np.concatenate(mine)
        sf.write(str(f), a, sr)
        d = {"text": t, "seconds": len(a) / sr, "wrong": round(worst, 3), "said": times(t, listen(a, sr), len(a) / sr)}
        f.with_suffix(".json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
