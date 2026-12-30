"""Narration you can swap line by line.

Each line of a script is its own take. A take is stored under the voice that made it, and named by the words and that
voice's settings. So moving a line to another voice makes only that line again, moving it back costs nothing, and a line
you record yourself drops in next to synthetic ones. The pictures and the sound hang on spoken words (see kit.word), so
a new take never has to be cut in by hand: timeline() works out the new times."""
from __future__ import annotations

import difflib
import hashlib
import itertools
import json
import math
import os
import re
import subprocess
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import soundfile as sf

from .. import costs
from ..config import get_settings
from ..logging_setup import get_logger

log = get_logger("photo_doc.narration")
INR_PER_USD = 93.0  # same rate as gpu_setup.py, for the rupee figures only
RATE = 24000
FPS = 30  # lines start on a frame: then a shot is the same picture wherever it lands, and needn't be drawn again


class NarrationError(RuntimeError):
    pass


@dataclass(frozen=True)
class Line:
    """One line of a script. `text` is what is said (spell names the way they sound), `caption` what is read."""

    id: str
    text: str
    pause: float = 0.5  # silence after it, in seconds
    caption: str = ""
    within: str = ""  # the whole passage it belongs to, if it is read in one breath with its neighbours (see passage)
    names: tuple[tuple[str, str], ...] = ()  # (as spelled in `text`, as the recogniser writes it when it sounds right)
    by: str = ""  # who says it, if it isn't the narrator: a pilot, a controller
    heard: str = ""  # what it is heard through: "radio" or "cockpit"
    over: float | None = None  # starts so many seconds after the line before it has started, while that one is still being said
    again: str = ""  # an earlier line whose recording is played once more, or the part of it that says `text`


def passage(*lines: Line) -> list[Line]:
    """Lines that are read as one flow and cut apart afterwards. A line recorded alone starts and ends like a speech of its own;
    five of them in a row sound like five moods. `pause` is then extra time for the picture, on top of the natural pause."""
    whole = " ".join(x.text for x in lines)
    return [replace(x, within=whole) for x in lines]


@dataclass
class Take:
    line: Line
    voice: str
    audio: Path
    seconds: float
    words: list[list]  # [word, seconds from the start of the take]
    cached: bool = False


def spoken(text: str) -> list[str]:
    """The words of a line as a listener would write them down."""
    return re.sub(r"[^a-z' ]", " ", text.lower().replace("-", " ").replace("metres", "meters").replace("’", "'")).replace("'", "").split()


# ------------------------------------------------------------------------------------------------ voices
class Voice:
    """Something that can say a line. `takes` is how many tries it may use before the best one is kept."""

    name = "base"
    takes = 1
    synthetic = True
    hurries = True  # synthetic voices run sentences together; people don't
    credit = ""  # what the video description has to say

    def settings(self, line: Line) -> dict:
        """Everything besides the words that changes how a take sounds."""
        return {}

    def problem(self) -> str:
        """Why this voice can't be used right now, or an empty string."""
        return ""

    def usd(self, line: Line) -> float:
        return 0.0

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        raise NotImplementedError


class RecordedVoice(Voice):
    """Your own recording: one file per line, named after the line (g8.wav, g8.m4a ...)."""

    name = "recorded"
    synthetic = False
    hurries = False
    credit = "Narrated by the channel's owner."

    def __init__(self, folder: Path):
        self.folder = Path(folder)

    def file(self, line: Line) -> Path | None:
        return next((p for x in (".wav", ".m4a", ".mp3", ".flac") if (p := self.folder / f"{line.id}{x}").exists()), None)

    def settings(self, line: Line) -> dict:
        f = self.file(line)
        return {"sha": hashlib.sha256(f.read_bytes()).hexdigest()[:16] if f else ""}

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        f = self.file(line)
        if not f:
            raise NarrationError(f"Record line {line.id} and save it as {self.folder / (line.id + '.wav')}")
        clean = "highpass=f=75,afftdn=nr=8:nf=-42,loudnorm=I=-20:TP=-2:LRA=9"  # phone and headset recordings need a little help
        out = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file,pipe", "-i", str(f), "-vn", "-af", clean, "-ar", str(RATE),
                              "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(out, np.float32).copy(), RATE


class KokoroVoice(Voice):
    """The voice the app already ships with (Apache-2.0). Clear, but it reads rather than tells."""

    name = "kokoro"

    def __init__(self, voice: str = "", speed: float = 0.95):
        self.voice, self.speed = voice or get_settings().kokoro_voice, speed

    def settings(self, line: Line) -> dict:
        return {"voice": self.voice, "speed": self.speed}

    def problem(self) -> str:
        from ..providers.tts import KokoroTTS

        return "" if KokoroTTS().available() else "Kokoro's model files are not in backend/models (see docs/SETUP.md)"

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        from ..providers.tts import KokoroTTS

        a, sr = KokoroTTS()._engine().create(line.text, voice=self.voice, speed=self.speed, lang="en-us")
        return np.asarray(a, np.float32), sr


LIVELY, CALM = (0.80, 0.88, 0.76, 0.84, 0.92, 0.72), (0.50, 0.55, 0.45, 0.60, 0.50, 0.55)  # how far each try may stray from the likeliest reading


class PocketVoice(Voice):
    """Kyutai's Pocket TTS on the CPU: it copies the pace and melody of a short reference clip, which is why it sounds
    told rather than read. Each try is a different performance, so several are made and the best one is kept."""

    name = "pocket"
    takes = 6
    reads_passages = True
    warm_up = "Okay. "  # it swallows the first syllable when it starts cold; say something first and cut it off

    def __init__(self, model: Path | None = None, reference: Path | None = None):
        from . import models

        own = models.folder() / "narrator.wav"  # a clip of your own voice goes here
        self.model = Path(model or models.folder() / "pocket-tts")
        self.reference = Path(reference or (own if own.exists() else models.NARRATOR))
        self.credit = models.CREDIT if self.reference == models.NARRATOR else "Voice: Kyutai Pocket TTS (CC BY 4.0)."
        self._engine = None

    def settings(self, line: Line) -> dict:
        ref = hashlib.sha256(self.reference.read_bytes()).hexdigest()[:16] if self.reference.exists() else ""
        return {"reference": ref, "warm_up": self.warm_up} | ({"passage": 2} if line.within else {})

    def problem(self) -> str:
        try:
            import sherpa_onnx  # noqa: F401
        except ImportError:
            return "pip install -e '.[photo-doc]' (sherpa-onnx is missing)"
        if not (self.model / "lm_main.onnx").exists():
            return f"Pocket TTS is not in {self.model}. Run: creator-os photo-doc --get-models"
        return "" if self.reference.exists() else f"No reference clip at {self.reference}"

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        import sherpa_onnx as so

        if self._engine is None:
            m = self.model
            files = {k: str(m / f"{k}.onnx") for k in ("lm_flow", "lm_main", "encoder", "decoder", "text_conditioner")}
            pocket = so.OfflineTtsPocketModelConfig(**files, vocab_json=str(m / "vocab.json"), token_scores_json=str(m / "token_scores.json"))
            self._engine = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=pocket, num_threads=2, provider="cpu")))
        ref, sr = sf.read(str(self.reference), dtype="float32")
        g = so.GenerationConfig()
        g.reference_audio, g.reference_sample_rate, g.num_steps, g.silence_scale = ref if ref.ndim == 1 else ref.mean(1), sr, 10, 1.0
        g.extra = {"max_reference_audio_len": "12", "seed": str(21 + attempt), "temperature": str((CALM if line.within else LIVELY)[attempt % 6])}
        r = self._engine.generate(line.text if line.within else self.warm_up + line.text, g)
        return np.array(r.samples, np.float32), r.sample_rate


class SupertonicVoice(Voice):
    """Supertonic on the CPU: it says a whole passage in one go, up to about three hundred letters, the way a person does.

    That is the difference to Pocket, which starts from nothing at every full stop. Two of its own voices are blended, a warm
    storyteller and a deep, serious one, so that the narrator is nobody in particular and only this channel has him. Its random numbers are
    fixed, so the same words come out the same; another try is another pace, a few hundredths away."""

    name = "supertonic"
    takes = 6
    tells = True
    hurries = False
    credit = "Voice: Supertonic 2 by Supertone (Open RAIL-M), two of its voices blended."
    PACES = (1.04, 1.025, 1.055, 1.01, 1.07, 0.995)

    def __init__(self, model: Path | None = None, blend: dict[str, float] | None = None):
        from . import models

        self.model, self.blend, self._engine = Path(model or models.folder() / "supertonic"), blend or models.NARRATOR_BLEND, None

    def settings(self, line: Line) -> dict:
        return {"blend": self.blend, "told": TOLD}

    def problem(self) -> str:
        try:
            import sherpa_onnx  # noqa: F401
        except ImportError:
            return "pip install -e '.[photo-doc]' (sherpa-onnx is missing)"
        return "" if (self.model / "voice.bin").exists() else f"Supertonic is not in {self.model}. Run: creator-os photo-doc --get-models"

    def blended(self) -> Path:
        """One voice made of several: the file holds two tables of numbers for each voice, and their weighted mean is a voice too."""
        raw = (self.model / "voice.bin").read_bytes()
        shape, numbers = np.frombuffer(raw[:48], np.int64), np.frombuffer(raw[48:], np.float32)
        cut, total, parts = int(shape[:3].prod()), sum(self.blend.values()), []
        for table in (numbers[:cut].reshape(shape[:3]), numbers[cut:].reshape(shape[3:])):
            parts.append(sum(table["FM".index(v[0]) * 5 + int(v[1]) - 1] * (w / total) for v, w in self.blend.items()).astype(np.float32))
        out = self.model / f"blend-{'-'.join(f'{v}{w:g}' for v, w in sorted(self.blend.items()))}.bin"
        out.write_bytes(np.array([1, *shape[1:3], 1, *shape[4:]], np.int64).tobytes() + b"".join(x.tobytes() for x in parts))
        return out

    def engine(self):
        import sherpa_onnx as so

        if self._engine is None:
            m = self.model
            parts = [str(m / f"{x}.int8.onnx") for x in ("duration_predictor", "text_encoder", "vector_estimator", "vocoder")]
            config = so.OfflineTtsSupertonicModelConfig(*parts, str(m / "tts.json"), str(m / "unicode_indexer.bin"), str(self.blended()))
            self._engine = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=config, num_threads=2, provider="cpu")))
        return self._engine

    def asked(self, line: Line, attempt: int):
        """The settings of one try: a passage of a few words a little slower, each new try at a slightly different pace."""
        import sherpa_onnx as so

        g = so.GenerationConfig()
        g.sid, g.num_steps, g.speed = 0, 16, self.PACES[attempt % 6] * (WEIGHTY if len(spoken(line.text)) <= FEW else 1.0)
        g.extra = {"lang": "en"}
        return g

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        r = self.engine().generate(line.text, self.asked(line, attempt))
        return np.array(r.samples, np.float32), r.sample_rate


class TellerVoice(SupertonicVoice):
    """The deep storyteller since 30 December 2026, the same man in English and in Hindi: Supertonic 3, mostly its "warm, soothing" man, with some of the
    "deep, composed" one. About 89 Hz, and his pitch moves more than the old blend's (3.7 semitones against 3.1), which is what telling is made of."""

    credit = "Voice: Supertonic 3 by Supertone (Open RAIL-M), two of its voices blended."
    PACES = (0.97, 0.955, 0.985, 0.94, 1.0, 0.925)
    BLEND = {"en": {"M5": 0.65, "M2": 0.35}, "hi": {"M2": 1.0}}  # in Hindi the deep one alone: with him a recogniser wrote 96 letters of 100 as they stood in the script
    LANGUAGES = {"teller": "en", "teller-hi": "hi"}

    def __init__(self, name: str = "teller", model: Path | None = None, blend: dict[str, float] | None = None):
        from . import models

        self.name, self.lang = name, self.LANGUAGES[name]
        if self.lang == "hi":
            self.credit = "Voice: Supertonic 3 by Supertone (Open RAIL-M)."
        super().__init__(Path(model or models.folder() / "supertonic-3"), blend or self.BLEND[self.lang])

    def settings(self, line: Line) -> dict:
        return {**super().settings(line), "model": 3, "lang": self.lang}

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        g = self.asked(line, attempt)
        if self.lang == "hi":
            g.speed = 0.96 * self.PACES[attempt % 6]
        g.num_steps, g.extra = 24, {"lang": self.lang}
        r = self.engine().generate(line.text, g)
        return np.array(r.samples, np.float32), r.sample_rate


class HiredVoice(Voice):
    """A narrator who reads the whole script somewhere else, for instance in ElevenLabs. `performance.take_in` cuts what he sends into takes;
    from then on he is a voice like the others, except that he can't say anything new."""

    def __init__(self, name: str, who: str, voice_id: str, model: str = "eleven_v4"):
        self.name, self.voice_id, self.model = name, voice_id, model
        self.credit = f"Voice: {who}, a voice from the ElevenLabs library."

    def settings(self, line: Line) -> dict:
        return {"voice": self.voice_id, "model": self.model}

    def problem(self) -> str:
        return f"{self.name} has not read this line yet. See photo_doc/performance.py"

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        raise NarrationError(self.problem())


def hired() -> list[HiredVoice]:
    """Chosen by the owner on 26 December 2026: Samayra tells the films about India, David the others. The rest only play parts: people on a radio."""
    return [HiredVoice("david", "David", "5gLuKtB16QIQv1vuSas1"), HiredVoice("samayra", "Samayra", "Yba5xlLGSCgltNiVrSlX"),
            HiredVoice("george", "George", "JBFqnCBsd6RMkjVDRZzb"), HiredVoice("nishant", "Nishant", "j33FKwn3yd055HQ1DQKY"),
            HiredVoice("eric", "Eric", "cjVigY5qzO86Huf0OWal"), HiredVoice("chris", "Chris", "iP95p4xoKVk53GoZ742B"), HiredVoice("roger", "Roger", "CwhRBWXzGAHq8TQ4Fs17")]


class ElevenLabsVoice(Voice):
    """ElevenLabs, one request per line, only inside the budget. A request that breaks off half way is never repeated by
    itself: the line stays locked until someone has looked at the account, because it may have been charged."""

    name = "elevenlabs"

    def __init__(self, voice_id: str = "", model: str = "", settings_: dict | None = None):
        st = get_settings()
        self.voice_id, self.model = voice_id or st.elevenlabs_voice_id, model or st.elevenlabs_model
        self.tuning = settings_ or {"stability": 0.40, "similarity_boost": 0.75, "style": 0.30}

    def settings(self, line: Line) -> dict:
        return {"voice": self.voice_id, "model": self.model, **self.tuning}

    def usd(self, line: Line) -> float:
        return len(line.text) * get_settings().elevenlabs_usd_per_1000_chars / 1000

    def key(self) -> str:
        from ..secrets_store import resolve

        return resolve("elevenlabs_api_key", get_settings().elevenlabs_api_key.get_secret_value())

    def problem(self) -> str:
        st = get_settings()
        if not self.key():
            return "Set the ElevenLabs API key in Settings"
        if not re.fullmatch("[A-Za-z0-9_-]{1,128}", self.voice_id):
            return "Set CREATOR_OS_ELEVENLABS_VOICE_ID"
        if st.elevenlabs_usd_per_1000_chars <= 0:
            return "Set CREATOR_OS_ELEVENLABS_USD_PER_1000_CHARS, so the cost guard can count"
        return "" if st.allow_paid_calls else "Paid calls are off (CREATOR_OS_ALLOW_PAID_CALLS=false)"

    def speak(self, line: Line, attempt: int) -> tuple[np.ndarray, int]:
        import httpx

        usd = self.usd(line)
        costs.check_paid_call(usd)
        lock = get_settings().data_dir / "elevenlabs-pending" / f"{line.id}-{hashlib.sha1(line.text.encode()).hexdigest()[:10]}"
        if lock.exists():
            raise NarrationError(f"The last request for {line.id} broke off. Check your ElevenLabs usage, then delete {lock}")
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.touch()
        try:
            r = httpx.post(f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}", params={"output_format": f"pcm_{RATE}"},
                           headers={"xi-api-key": self.key()}, json={"text": line.text, "model_id": self.model, "voice_settings": self.tuning}, timeout=120)
        except httpx.HTTPError:
            raise NarrationError(f"ElevenLabs broke off on line {line.id}. Check your usage before trying again.") from None
        if r.status_code != 200:
            if 400 <= r.status_code < 500:  # refused, so not charged
                lock.unlink()
            raise NarrationError(f"ElevenLabs returned HTTP {r.status_code} for line {line.id}")
        costs.record("elevenlabs", self.model, {"characters": len(line.text)}, usd)
        lock.unlink()
        return np.frombuffer(r.content, np.int16).astype(np.float32) / 32768, RATE


# ------------------------------------------------------------------------------------------------ a second pair of ears
class Listener:
    """Speech recognition on the CPU. It checks that a take says the right words, and times every word."""

    def __init__(self, model: Path | None = None):
        import sherpa_onnx as so

        m = Path(model or get_settings().kokoro_model_path.parent / "listener")
        f = {k: str(sorted(m.glob(f"{k}-*.onnx"), key=lambda p: ("int8" in p.name) != (k != "decoder"))[0]) for k in ("encoder", "decoder", "joiner")}
        self.rec = so.OfflineRecognizer.from_transducer(**f, tokens=str(m / "tokens.txt"), num_threads=1)

    def __call__(self, audio: np.ndarray, sr: int) -> list[tuple[str, float]]:
        x = np.concatenate([np.zeros(3200, "f4"), resample(audio, sr, 16000), np.zeros(6400, "f4")])
        s = self.rec.create_stream()
        s.accept_waveform(16000, x)
        self.rec.decode_stream(s)
        out: list[list] = []
        for token, at in zip(s.result.tokens, s.result.timestamps):
            if token.startswith((" ", "▁")) or not out:
                out.append([token.strip(" ▁").lower(), max(0.0, at - 0.2)])
            else:
                out[-1][0] += token.lower()
        # spoken() writes "that's" as "thats". Left in, an apostrophe made every such word count as misheard.
        return [(w.replace("'", "").replace("’", ""), round(t, 3)) for w, t in out]


def resample(a: np.ndarray, sr: int, to: int) -> np.ndarray:
    from scipy.signal import resample_poly

    return a.astype("float32") if sr == to else resample_poly(a, to, sr).astype("float32")


def word_times(text: str, heard: Sequence[tuple[str, float]], seconds: float) -> list[list]:
    """Times for the words that were written, not the ones the recogniser believes it heard: matched where they agree,
    spread evenly where they don't. Every cue in a film looks up a written word, so none may be missing."""
    want = spoken(text)
    at: dict[int, float] = {}
    for i, j, n in difflib.SequenceMatcher(None, want, [w for w, _ in heard], autojunk=False).get_matching_blocks():
        at.update({i + k: heard[j + k][1] for k in range(n)})
    known = sorted(at)
    xs, ys = [-1, *known, len(want)], [0.0, *(at[k] for k in known), max(0.1, seconds - 0.15)]
    return [[w, round(float(np.interp(i, xs, ys)), 3)] for i, w in enumerate(want)]


# Words that sound the same. No take can make a listener choose the right one, so a difference between them is nobody's mistake.
SAME = {w: g.split()[0] for g in (
    "two too to", "four for", "hole whole", "no know", "sensor censor", "sensors censors", "there their theyre", "here hear", "right write", "new knew",
    "one won", "brake break", "brakes breaks", "piece peace", "see sea", "way weigh", "by buy", "plane plain", "steel steal", "wait weight", "week weak",
    "would wood", "scene seen", "site sight", "through threw", "where wear", "whether weather", "red read", "led lead", "passed past", "hour our", "its it's",
    "main mane", "role roll", "crew crue", "rows rose", "fourth forth", "eight ate") for w in g.split()}


def _one_hundred(words: Sequence[str]) -> list[str]:
    """"A hundred" and "one hundred" are the same number, and listeners write the second."""
    return ["one" if w == "a" and after in ("hundred", "thousand") else w for w, after in zip(words, [*words[1:], ""])]


def misheard(want: Sequence[str], got: Sequence[str]) -> list[str]:
    """The words that did not come across, and "+" for each stretch that was never written. A listener that writes "rocket" for
    "rockets" has understood; "old" for "cold" means that the first sound is missing, and that is what this is looking for."""
    wrong = []
    want, got = ([SAME.get(w, w) for w in _one_hundred(x)] for x in (want, got))
    for op, i, j, p, q in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if j - i == q - p:
            wrong += [a for a, b in zip(want[i:j], got[p:q]) if a[0] != b[0] or difflib.SequenceMatcher(None, a, b).ratio() < 0.7]
        else:
            wrong += list(want[i:j]) or ["+"]
    return wrong


def alike(name: str, heard: str) -> bool:
    """Stricter than misheard(): "chabla" is a good enough "table", but it is not somebody's name."""
    return bool(heard) and heard[0] == name[0] and difflib.SequenceMatcher(None, name, heard).ratio() >= 0.85


def trim(a: np.ndarray, sr: int) -> np.ndarray:
    on = np.flatnonzero(np.abs(a) > 0.010)
    if not len(on):
        raise NarrationError("The take is silent")
    a = a[max(0, on[0] - int(0.03 * sr)): on[-1] + int(0.11 * sr)].copy()
    f, g = int(0.01 * sr), int(0.06 * sr)
    a[:f] *= np.linspace(0, 1, f)
    a[-g:] *= np.linspace(1, 0, g)
    return a


def cut_warm_up(a: np.ndarray, sr: int, heard: Sequence[tuple[str, float]], warm: Sequence[str]) -> np.ndarray:
    """Drop the throwaway words at the start, at the last quiet moment before the first real one."""
    n = 0
    while n < len(heard) - 1 and n < len(warm) + 1 and (heard[n][0] in warm or heard[n][0] in ("ok", "o", "k", "kay")):
        n += 1
    if not n:
        return a
    env = np.sqrt(np.convolve(a**2, np.ones(480) / 480, "same"))
    lo = int((heard[n - 1][1] + 0.16) * sr)
    hi = max(lo + int(0.12 * sr), int((heard[n][1] + 0.06) * sr))
    q = env[lo:hi]
    if not len(q):
        return a
    quiet = np.flatnonzero(q <= q.min() + 0.12 * (np.percentile(env, 90) - q.min()))
    return a[lo + int(quiet[-1]):]


def sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.?!])\s+", text.strip())


def breathe(a: np.ndarray, sr: int, text: str, heard: Sequence[tuple[str, float]], least: float = 0.40) -> tuple[np.ndarray, float]:
    """Give every full stop at least `least` seconds of quiet. Returns the audio and how much of it is pause.

    Silence is only ever added, at the quietest point between two sentences. Nothing is cut away: the soft sounds a
    sentence starts with (th, s, p) are nearly as quiet as a pause, and cutting there would swallow them."""
    want, k, parts, last, pause = spoken(text), 0, [], 0, 0.0
    hop = int(sr * 0.01)
    env = np.sqrt(np.convolve(a**2, np.ones(hop * 2) / (hop * 2), "same"))[::hop]  # loudness, a hundred times a second
    floor = np.percentile(env, 90) * 0.05
    for s in sentences(text)[:-1]:
        k += len(spoken(s))
        near = [i for i in range(max(1, k - 3), min(len(heard), k + 4)) if k < len(want) and heard[i][0] == want[k]]
        if not near:
            continue
        i = min(near, key=lambda v: abs(v - k))
        before, after = heard[i - 1][1], heard[i][1]
        lo = int(max(before + 0.12, after - 0.60) * 100)
        quiet = lo + int(np.argmin(env[lo : int(after * 100) + 1]))
        i0 = i1 = quiet
        while i0 > int(before * 100) + 8 and env[i0 - 1] < floor:
            i0 -= 1
        while i1 < int(after * 100) and env[i1] < floor:
            i1 += 1
        there = (i1 - i0) / 100
        cut = (i0 + i1) * hop // 2
        parts += [_faded(a[last:cut], sr, 4), np.zeros(int(max(0.0, least - there) * sr), "f4")]
        last, pause = cut, pause + max(least, there)
    return np.concatenate([*parts, _faded(a[last:], sr, 4)]), pause


def _faded(a: np.ndarray, sr: int, ms: float = 8) -> np.ndarray:
    a, n = a.copy(), min(int(sr * ms / 1000), len(a) // 4)
    if n:
        a[:n] *= np.linspace(0, 1, n)
        a[-n:] *= np.linspace(1, 0, n)
    return a


LEVEL = 0.10  # how loud a passage is on average
TOLD = 3  # change it when tell() below changes: then every passage is told again
FEW, WEIGHTY = 13, 0.95  # a passage of so few words stands alone because it matters: said a little slower
AT_ONCE = 260  # letters: longer passages are told in two goes
WITHIN, AFTER_LINE = (0.25, 0.60), (0.12, 0.30)  # a pause as he made it, kept between these: inside a line; after one, where the script adds its own
BRISK = {"supertonic": 0.72, "teller": 0.80, "teller-hi": 0.80, "david": 0.72, "samayra": 0.72}  # the scripts' pauses were written for a voice without any of its own; these bring theirs, so they get less
LONG = 2.0  # seconds: a pause from here on is for a picture, a clock or the names of the dead, and stays as it is written
LEAD_IN, BETWEEN = 6, 0.42  # words of the last sentence that lead into the next one; seconds between two sentences
SENTENCE, COMMA, NOWHERE = (0.36, 0.60), (0.0, 0.28), (0.0, 0.14)  # shortest and longest pause, in seconds
ONSET = 90  # milliseconds before a word that are never cut


def steady(a: np.ndarray, sr: int, text: str, heard: Sequence[tuple[str, float]]) -> np.ndarray:
    """Pauses where the punctuation has them, and nowhere else. The voice sometimes stops dead before a word it likes; that is
    what makes a sentence sound performed. Only silence is ever shortened, so no sound is lost."""
    times, stops, k = word_times(text, heard, len(a) / sr), {}, 0
    for token in text.split():
        k += len(spoken(token))
        if token[-1] in ".?!":
            stops[k] = SENTENCE
        elif token[-1] in ",;:":
            stops[k] = COMMA
    hop = int(sr * 0.01)
    env = np.sqrt(np.convolve(a**2, np.ones(hop * 2) / (hop * 2), "same"))[::hop]
    quiet = env < max(0.003, np.percentile(env, 90) * 0.035)
    parts, last, i = [], 0, 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 12 and i > 4 and j < len(quiet) - 4:
            near = [n for n in stops if n < len(times) and abs(times[n][1] - j / 100) < 0.28]
            least, most = max((stops[n] for n in near), default=NOWHERE)
            keep = int(min(max((j - i) / 100, least), most) * sr)
            x0, x1 = i * hop, j * hop
            head = max(0, min(keep, x1 - x0) - ONSET * sr // 1000)  # the breath of sound before a word belongs to the word
            parts += [_faded(a[last : x0 + head], sr, 4), np.zeros(max(0, keep - (x1 - x0)), "f4")]
            last = x1 - (min(keep, x1 - x0) - head)
        i = max(j, i + 1)
    return np.concatenate([*parts, _faded(a[last:], sr, 4)])


def in_goes(said: Sequence[tuple[int, str]]) -> list[list[tuple[int, str]]]:
    """Sentences grouped into stretches that he can say in one go, cut in two where that leaves the halves most alike."""
    if sum(len(s) + 1 for _, s in said) <= AT_ONCE or len(said) == 1:
        return [list(said)]
    size = [len(s) for _, s in said]
    k = min(range(1, len(said)), key=lambda i: abs(sum(size[:i]) - sum(size[i:])))
    return [*in_goes(said[:k]), *in_goes(said[k:])]


def quiet_between(a: np.ndarray, sr: int, before: float, after: float) -> tuple[int, int]:
    """Where the pause between two words begins and ends, given when each of them starts."""
    hop = int(sr * 0.005)
    lo, hi = int((before + 0.08) * sr), max(int((after + 0.10) * sr), int((before + 0.20) * sr))
    env = np.sqrt(np.convolve(a**2, np.ones(hop * 4) / (hop * 4), "same"))
    seg = env[lo:hi:hop]
    quiet = seg < max(0.002, float(np.percentile(env, 90)) * 0.05, float(seg.min()) * 1.5)
    best, start = (int(np.argmin(seg)), int(np.argmin(seg))), None
    for i, q in enumerate([*quiet, False]):
        if q and start is None:
            start = i
        elif not q and start is not None:
            best, start = max(best, (start, i), key=lambda r: r[1] - r[0]), None
    return lo + best[0] * hop, lo + best[1] * hop


def unevenness(a: np.ndarray, sr: int, words: Sequence[Sequence]) -> float:
    """How much the stress jumps from word to word: the spread of their loudness in decibels. A calm reading has little."""
    n = int(0.28 * sr)
    level = [20 * math.log10(float(np.sqrt((a[int(t * sr) : int(t * sr) + n] ** 2).mean())) + 1e-4) for _, t in words if int(t * sr) + n < len(a)]
    return float(np.std(level)) if len(level) > 3 else 0.0


def _mono(path: Path) -> tuple[np.ndarray, int]:
    a, sr = sf.read(str(path), dtype="float32")
    return (a if a.ndim == 1 else a.mean(1)), sr


def pitch(a: np.ndarray, sr: int) -> float:
    """The middle pitch of a voice in hertz, from the frames that are clearly voiced; 0 if there are none. From 60 to 400: a deep man's
    voice lies around 80 to 100, and a search that ended at 110 gave him no pitch at all, or twice his own."""
    n, hop, found = int(0.06 * sr), int(0.02 * sr), []
    lo, hi, w = int(sr / 400), int(sr / 60), np.hanning(n)
    fade = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[: hi + 2]  # how much of itself the window still covers at each step
    for i in range(0, len(a) - n, hop):
        x = a[i : i + n] - a[i : i + n].mean()
        if np.sqrt((x**2).mean()) < 0.015:
            continue
        c = np.fft.irfft(np.abs(np.fft.rfft(x * w, 4 * n)) ** 2)[: hi + 2] / fade * fade[0]
        best = float(c[lo:hi].max())
        if best > 0.45 * c[0]:  # every multiple of the period fits as well, so the shortest one that fits nearly as well is the period
            k = next(k for k in range(lo, hi) if c[k] > 0.88 * best and c[k] >= c[k - 1] and c[k] >= c[k + 1] or k == hi - 1)
            found.append(sr / k)
    return float(np.median(found)) if len(found) > 10 else 0.0


def unhurried(a: np.ndarray, sr: int, words: int, pause: float, most: float = 3.25, semitones: float = 0.0) -> np.ndarray:
    """Slow a rushed take to `most` words a second, by 14 % at the most. Its pitch stays, unless `semitones` moves it a little."""
    rate = words / max(0.4, len(a) / sr - pause - 0.12)
    tempo = 1.0 if words <= 3 or rate <= most * 1.04 else max(0.86, most / rate)
    if tempo == 1.0 and abs(semitones) < 0.15:
        return a
    f = f"rubberband=tempo={tempo:.4f}:pitch={2 ** (semitones / 12):.5f}:pitchq=quality:formant=preserved"
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f, "-f", "f32le", "-"],
                       input=a.astype("<f4").tobytes(), capture_output=True)
    return np.frombuffer(p.stdout, np.float32).copy() if p.returncode == 0 and p.stdout else a  # an ffmpeg without rubberband: keep the take


# ------------------------------------------------------------------------------------------------ takes
class Narration:
    """Makes takes, keeps them, and knows what they cost."""

    def __init__(self, folder: Path, voices: Sequence[Voice], listen: Callable | None = None):
        self.folder, self.voices, self.listen = Path(folder), {v.name: v for v in voices}, listen
        self._home: dict[str, float] = {}

    def voice(self, name: str) -> Voice:
        if name not in self.voices:
            raise NarrationError(f"No voice called {name}. Known: {', '.join(self.voices)}")
        return self.voices[name]

    def path(self, line: Line, name: str) -> Path:
        key = hashlib.sha256(json.dumps([line.text, self.voice(name).settings(line), *([line.within] if line.within else []), *([line.names] if line.names else [])], sort_keys=True).encode()).hexdigest()[:16]
        return self.folder / name / f"{line.id}-{key}.wav"

    def recorded(self, line: Line, name: str) -> bool:
        """Whether this line is in the drawer already, said by this voice in the same words and the same passage."""
        out = self.path(line, name)
        return out.exists() and out.with_suffix(".json").exists()

    def take(self, line: Line, name: str) -> Take:
        voice, out = self.voice(name), self.path(line, name)
        meta = out.with_suffix(".json")
        if out.exists() and meta.exists():
            d = json.loads(meta.read_text())
            return Take(line, name, out, d["seconds"], d["words"], cached=True)
        if problem := voice.problem():
            raise NarrationError(f"{name}: {problem}")
        score, a, sr, heard = self.perform(voice, line)
        parts = sentences(line.text)
        if voice.takes > 1 and self.listen and score < 0.985 and len(parts) > 1:
            # It tends to swallow the first sound after a full stop: say each sentence by itself, then put them together.
            alone = [self.perform(voice, Line(line.id, p)) for p in parts]
            joined = np.concatenate([x for _, b, _, _ in alone for x in (b, np.zeros(int(0.42 * sr), "f4"))][:-1])
            again = self.listen(joined, sr)
            if (better := self.score(line, again, len(joined) / sr)) >= score:
                score, a, heard = better, joined, again
        if voice.hurries and self.listen:
            a, pause = breathe(a, sr, line.text, heard)
            a = unhurried(a, sr, len(spoken(line.text)), pause)
            heard = self.listen(a, sr)
        seconds = len(a) / sr
        words = word_times(line.text, heard, seconds)
        return self.keep(line, name, a, sr, words, score)

    def tell(self, lines: Sequence[Line], name: str) -> list[Take]:
        """A passage told in one go and only then cut into its lines.

        Measured against people who read books aloud for a living or for love (26 December 2026): their pauses run from two tenths of a second to
        well over one, their voice falls at the end of a thought and starts higher with the next one, and no two sentences have the
        same speed. Everything that used to even that out (the same gap after every sentence, the same pace, the same pitch and loudness)
        is left out here. What he does stays as he does it; a pause is only touched when it is far too short or too long."""
        if all(self.path(x, name).with_suffix(".json").exists() and self.path(x, name).exists() for x in lines):
            return [self.take(x, name) for x in lines]
        voice = self.voice(name)
        if problem := voice.problem():
            raise NarrationError(f"{name}: {problem}")
        said = [(k, s) for k, x in enumerate(lines) for s in sentences(x.text)]
        sound: list[list] = [[] for _ in lines]
        score, before = 1.0, 0  # samples of quiet owed to the start of the next piece
        for go in in_goes(said):
            text = " ".join(s for _, s in go)
            a, sr, well = self.told(voice, text, {k: v for x in lines for k, v in x.names})
            times, n, x0, score = word_times(text, self.listen(a, sr), len(a) / sr), 0, 0, min(score, well)
            for i, (k, s) in enumerate(go):
                n += len(spoken(s))
                if i == len(go) - 1:
                    x1, x2, extra = len(a), len(a), int(sum(AFTER_LINE) / 2 * sr)
                else:
                    q0, q1 = quiet_between(a, sr, times[n - 1][1], times[n][1])
                    least, most = WITHIN if go[i + 1][0] == k else AFTER_LINE
                    extra = int(float(np.clip((q1 - q0) / sr, least, most)) * sr) - (q1 - q0)
                    middle, less = (q0 + q1) // 2, max(0, -extra) // 2  # too long: taken from its middle. Too short: made longer there
                    x1, x2, extra = middle - less, middle + less, max(0, extra)
                sound[k] += [np.zeros(before, np.float32), _faded(a[x0:x1], sr, 4), np.zeros(extra // 2, np.float32)]
                x0, before = x2, extra // 2
        sound[-1].pop()  # after the last word the script's own pause begins
        found = []
        for x, mine in zip(lines, sound):
            a = np.concatenate(mine)
            found.append(self.keep(x, name, a, sr, word_times(x.text, self.listen(a, sr), len(a) / sr), score))
        return found

    def told(self, voice: Voice, text: str, names: dict[str, str]) -> tuple[np.ndarray, int, float]:
        """The first telling in which every word is there; if there is none, the one that lost the fewest."""
        as_heard, mine, best = text.lower(), [], None
        for written, sounds in names.items():
            if written.lower() in as_heard:
                as_heard, mine = as_heard.replace(written.lower(), sounds), [*mine, sounds]
        want = spoken(as_heard)
        spelled = {w for token in as_heard.split() if "-" in token for w in spoken(token)}
        for attempt in range(voice.takes):
            a, sr = voice.speak(Line("", text), attempt)
            a = trim(a, sr)
            a *= LEVEL / (float(np.sqrt((a[np.abs(a) > 0.01] ** 2).mean())) + 1e-6)  # passages alike; inside one, he may rise and fall
            got = spoken(" ".join(w for w, _ in self.listen(a, sr)))  # it writes "half-past" for "half past"
            wrong = [w for w in misheard(want, got) if w not in spelled and w != "+"]
            wrong += [n for n in mine if n not in wrong and not any(alike(n, w) for w in got)]
            if best is None or len(wrong) < best[3]:
                best = (a, sr, 1 - len(wrong) / len(want), len(wrong))
            if not wrong:
                break
        return best[:3]

    def read(self, lines: Sequence[Line], name: str) -> list[Take]:
        """A passage, sentence by sentence, each one said as the continuation of the one before.

        The voice engine cuts its text at every full stop and begins again from nothing: a new mood each time, and often the first
        sound is missing ("old rubber" for "cold rubber"). So a sentence is spoken with the last words of the previous one in
        front of it, joined by a semicolon, and those words are cut off again. It starts in the middle of a flow and still ends
        like a sentence."""
        voice, whole = self.voice(name), lines[0].within
        if all(self.path(x, name).with_suffix(".json").exists() and self.path(x, name).exists() for x in lines):
            return [self.take(x, name) for x in lines]
        if problem := voice.problem():
            raise NarrationError(f"{name}: {problem}")
        said, before = [], ""  # one entry a sentence: which line it is in, its sound, its words, its score
        for k, x in enumerate(lines):
            for s in sentences(x.text):
                a, sr, words, score = self.continued(voice, name, before, s, whole, dict(x.names))
                said.append((k, a, words, score))
                before = " ".join(re.sub(r"[.?!]+$", "", s).split()[-LEAD_IN:])
        level = [float(np.sqrt((a[np.abs(a) > 0.01] ** 2).mean())) + 1e-6 for _, a, _, _ in said]
        middle, gap = float(np.median(level)), np.zeros(int(BETWEEN * sr), np.float32)
        parts, starts, at = [], [], 0
        for (_, a, _, _), v in zip(said, level):
            starts.append(at)
            parts += [a * float(np.clip(middle / v, 0.75, 1.35)), gap]  # no sentence louder than its neighbours
            at += len(a) + len(gap)
        a = np.concatenate(parts[:-1])
        b = unhurried(a, sr, len(spoken(whole)), 0.0, 2.62, semitones=float(np.clip(-self.from_home(name, a, sr), -2.0, 2.0)))
        z = len(b) / len(a)
        found = []
        for k, x in enumerate(lines):
            mine = [j for j, y in enumerate(said) if y[0] == k]
            c0 = 0 if k == 0 else int(z * (starts[mine[0]] - len(gap) // 2))
            c1 = len(b) if k == len(lines) - 1 else int(z * (starts[mine[-1] + 1] - len(gap) // 2))
            words = [[w, round(max(0.0, (starts[j] / sr + u) * z - c0 / sr), 3)] for j in mine for w, u in said[j][2]]
            found.append(self.keep(x, name, _faded(b[c0:c1], sr, 4), sr, words, min(said[j][3] for j in mine)))
        return found

    def continued(self, voice: Voice, name: str, before: str, sentence: str, whole: str, names: dict[str, str] | None = None) -> tuple:
        """One sentence said after `before`. Tries until every word is there, and keeps the best.

        A person's name is the one word that must not come out wrong, and the voice says it differently each time. So a sentence with
        a name in it gets three times as many tries, and a take counts as right only if the recogniser wrote the name as expected."""
        lead, best = before or spoken(getattr(voice, "warm_up", "") or "okay")[0], None
        text = f"{lead}{';' if before else ','} {sentence}"
        as_heard, mine = sentence.lower(), []
        for written, sounds in (names or {}).items():
            if written.lower() in as_heard:
                as_heard, mine = as_heard.replace(written.lower(), sounds), [*mine, sounds]
        want = spoken(as_heard)
        spelled = {w for token in as_heard.split() if "-" in token for w in spoken(token)}  # no listener writes those as we do
        for attempt in range(max(1, min(4, voice.takes)) * (3 if mine else 1)):
            a, sr = voice.speak(Line("", text, within=whole), attempt)
            if len(a) / sr > 4 + 1.2 * len(spoken(text)):
                continue  # now and then the voice misses its own full stop and talks on for minutes, which the listener can't take in
            times, n = word_times(text, self.listen(a, sr), len(a) / sr), len(spoken(lead))
            env = np.sqrt(np.convolve(a**2, np.ones(480) / 480, "same"))
            lo, hi = int((times[n - 1][1] + 0.12) * sr), int((times[n][1] + 0.05) * sr)
            q = env[lo : max(hi, lo + int(0.08 * sr))]
            still = np.flatnonzero(q <= q.min() + 0.10 * max(0.0, float(np.percentile(env, 90)) - q.min()))
            a = trim(a[lo + int(still[-1]) :], sr)
            a = steady(a, sr, sentence, self.listen(a, sr))
            heard = self.listen(a, sr)
            got = [w for w, _ in heard]
            wrong = [w for w in misheard(want, got) if w not in spelled]
            wrong += [n for n in mine if n not in wrong and not any(alike(n, w) for w in got)]
            words = word_times(sentence, heard, len(a) / sr)
            off = abs(self.from_home(name, a, sr))
            score = 1 - len(wrong) / len(want) - 0.10 * (want[0] in wrong) - 0.008 * unevenness(a, sr, words) - 0.02 * max(0.0, off - 1.5)
            if best is None or score > best[3]:
                best = (a, sr, words, score)
            if not wrong and off < 3:
                break
        if best is None:
            raise NarrationError(f"{name} never came to an end: {sentence}")
        return best

    def from_home(self, name: str, a: np.ndarray, sr: int) -> float:
        """How many semitones this reading sits above the reference clip. Passages far apart sound like a narrator who has left the
        room and come back in another mood."""
        ref = getattr(self.voice(name), "reference", None)
        if not ref:
            return 0.0
        if name not in self._home:
            self._home[name] = pitch(*_mono(ref))
        here, home = pitch(a, sr), self._home[name]
        return 12 * math.log2(here / home) if here and home else 0.0

    def keep(self, line: Line, name: str, a: np.ndarray, sr: int, words: list, score: float) -> Take:
        out = self.path(line, name)
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.stem + ".part.wav")  # a stopped run must never leave half a take that looks finished
        sf.write(str(tmp), a, sr)
        os.replace(tmp, out)
        out.with_suffix(".json").write_text(json.dumps({"text": line.text, "seconds": len(a) / sr, "score": round(score, 3), "words": words}))
        log.info("take", extra={"data": {"line": line.id, "voice": name, "score": round(score, 3), "seconds": round(len(a) / sr, 2)}})
        return Take(line, name, out, len(a) / sr, words)

    def once_more(self, line: Line, name: str, first: Take) -> Take:
        """The same recording again, or a part of it. When a film says "listen again", it must not be another reading."""
        want, have = spoken(line.text), [w for w, _ in first.words]
        k = next((i for i in range(len(have) - len(want) + 1) if have[i : i + len(want)] == want), None)
        if k is None:
            raise NarrationError(f"{first.line.id} does not say: {line.text}")
        a, sr = _mono(first.audio)
        at = [t for _, t in first.words]
        i = sum(quiet_between(a, sr, at[k - 1], at[k])) // 2 if k else 0
        j = sum(quiet_between(a, sr, at[k + len(want) - 1], at[k + len(want)])) // 2 if k + len(want) < len(have) else len(a)
        return self.keep(line, name, _faded(a[i:j], sr, 6), sr, [[w, round(max(0.0, t - i / sr), 3)] for w, t in first.words[k : k + len(want)]], 1.0)

    def perform(self, voice: Voice, line: Line) -> tuple:
        """Up to voice.takes tries at a line. Returns the best: its score, the audio, the sample rate, the words heard."""
        best = None
        for attempt in range(max(1, voice.takes)):
            a, sr = voice.speak(line, attempt)
            if warm := getattr(voice, "warm_up", ""):
                a = cut_warm_up(a, sr, self.listen(a, sr) if self.listen else [], spoken(warm))
            a = trim(a, sr)
            heard = self.listen(a, sr) if self.listen else []
            score = self.score(line, heard, len(a) / sr) if self.listen else 1.0
            if best is None or score > best[0]:
                best = (score, a, sr, heard)
            if (attempt and best[0] > 0.955) or not self.listen:
                break
        return best

    @staticmethod
    def score(line: Line, heard: Sequence[tuple[str, float]], seconds: float) -> float:
        """Right words first; then nothing extra, and neither rushed nor dragging."""
        want, got = spoken(line.text), [w for w, _ in heard]
        pace = len(want) / max(0.3, seconds)
        return (difflib.SequenceMatcher(None, want, got, autojunk=False).ratio() - 0.05 * max(0, len(got) - len(want))
                - 0.05 * max(0.0, pace - 3.35) - 0.03 * max(0.0, 1.7 - pace))

    def takes(self, lines: Sequence[Line], default: str, swap: dict[str, str] | None = None) -> list[Take]:
        """All lines in the default voice, except those `swap` gives to another one ({"g8": "recorded"})."""
        swap = swap or {}
        if unknown := set(swap) - {x.id for x in lines}:
            raise NarrationError(f"No such line: {', '.join(sorted(unknown))}")
        found: list[Take] = []
        for (whole, name, again), group in itertools.groupby(lines, key=lambda x: (x.within, swap.get(x.id, x.by or default), bool(x.again))):
            some = list(group)
            if again:
                found += [self.once_more(x, name, next(t for t in found if t.line.id == x.again)) for x in some]
                continue
            if self.listen and getattr(self.voice(name), "tells", False):
                found += self.tell(some, name)
                continue
            together = whole and self.listen and getattr(self.voice(name), "reads_passages", False) and " ".join(x.text for x in some) == whole
            found += self.read(some, name) if together else [self.take(x, name) for x in some]
        return found

    def estimate(self, lines: Sequence[Line], default: str, swap: dict[str, str] | None = None) -> dict:
        """What takes() would still have to make, and what that would cost. Nothing is sent anywhere."""
        who = lambda x: (swap or {}).get(x.id, x.by or default)
        new = [(x, self.voice(who(x))) for x in lines if not x.again and not self.path(x, who(x)).exists()]
        usd = sum(v.usd(x) for x, v in new)
        return {"lines": len(lines), "to_make": len(new), "characters": sum(len(x.text) for x, _ in new), "usd": round(usd, 4),
                "inr": round(usd * INR_PER_USD, 2), "blocked": sorted({f"{v.name}: {p}" for _, v in new if (p := v.problem())})}


# ------------------------------------------------------------------------------------------------ time
def timeline(takes: Sequence[Take], lead: float = 0.35) -> dict:
    """Where every line starts and ends in the film, and when each of its words is said."""
    t, lines = lead, []
    for x in takes:
        together = x.line.over is not None and lines
        at = math.ceil((lines[-1]["start"] + x.line.over if together else t) * FPS - 1e-6) / FPS
        lines.append({"id": x.line.id, "start": round(at, 4), "end": round(at + x.seconds, 4), "caption": x.line.caption or x.line.text,
                      "words": x.words, "audio": str(x.audio), "voice": x.voice, **({"heard": x.line.heard} if x.line.heard else {})})
        after = at + x.seconds + x.line.pause * (BRISK.get(x.voice, 1.0) if x.line.pause < LONG else 1.0)
        t = max(t, after) if together else after  # two people talk at once: go on when both have finished
    return {"lines": lines, "total": round(t, 3)}


def subtitles(tl: dict, width: int = 42) -> str:
    """An .srt file: whole sentences, split at commas when they are long, two short rows at most. Where two people talk at once, both stand there."""
    def stamp(t: float) -> str:
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

    out: list[tuple[float, float, str]] = []
    for x in tl["lines"]:
        parts: list[str] = []
        for s in re.findall(r".+?[.?!।]+[”\"]?(?=\s|$)|.+$", x["caption"]):
            s = s.strip()
            while len(s) > 2 * width:
                comma = s.rfind(", ", 0, 2 * width)
                k = comma + 1 if comma > 0 else s.rfind(" ", 0, 2 * width)
                parts.append(s[:k].strip())
                s = s[k:].strip()
            parts.append(s)
        weight = [len(p) + 6 for p in parts]
        t, d = x["start"], x["end"] - x["start"]
        for p, w in zip(parts, weight):
            end = t + d * w / sum(weight)
            if len(p) > width:
                m = min((i for i, c in enumerate(p) if c == " "), key=lambda i: abs(i - len(p) / 2))
                p = p[:m] + "\n" + p[m + 1:]
            out.append((t, end, p))
            t = end
    return "\n".join(f"{n}\n{stamp(a)} --> {stamp(b)}\n{p}\n" for n, (a, b, p) in enumerate(sorted(out), 1))
