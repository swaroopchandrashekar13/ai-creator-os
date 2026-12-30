"""The narrators and the listener: models that run on an ordinary CPU, fetched once.

    creator-os photo-doc --get-models

The man who tells the films since 26 December 2026 is Supertonic, two of its voices blended. The young woman before him is Pocket. She
copies the pace of a reference clip. The one in seed/voices was made with this same model from a VCTK
speaker, slowed to a storyteller's pace; replace it with a clean minute of your own voice to be the narrator yourself."""
from __future__ import annotations

import shutil
import tarfile
import tempfile
from pathlib import Path

import httpx

from ..config import get_settings

RELEASES = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
MODELS = {  # folder in backend/models: (archive, the file that proves it is there)
    "supertonic": ("tts-models/sherpa-onnx-supertonic-tts-int8-2026-03-06.tar.bz2", "voice.bin"),
    "supertonic-3": ("tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2", "voice.bin"),  # 31 languages, Hindi among them
    "pocket-tts": ("tts-models/sherpa-onnx-pocket-tts-2026-01-26.tar.bz2", "lm_main.onnx"),
    "listener-hi": ("asr-models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12.tar.bz2", "tokens.txt"),
    "listener": ("asr-models/sherpa-onnx-zipformer-gigaspeech-2023-12-12.tar.bz2", "tokens.txt"),
}
NARRATOR_BLEND = {"M2": 1.0, "M5": 1.0}  # "deep, composed" and "warm, soothing" in the maker's words: together a man of about 91 Hz
NARRATOR = Path(__file__).resolve().parents[3] / "seed" / "voices" / "narrator.flac"
CREDIT = "Voice: Kyutai Pocket TTS (CC BY 4.0). Reference speaker from the CSTR VCTK Corpus, University of Edinburgh (CC BY 4.0)."


def folder() -> Path:
    return get_settings().kokoro_model_path.parent


def missing() -> list[str]:
    return [n for n, (_, proof) in MODELS.items() if not (folder() / n / proof).exists()]


def fetch(say=print) -> None:
    """Download what isn't there yet. An archive is unpacked beside its place and moved in when it is complete."""
    for name in missing():
        url = RELEASES + MODELS[name][0]
        say(f"{name}: downloading {url}")
        with tempfile.TemporaryDirectory(dir=_ready(folder())) as tmp:
            archive = Path(tmp) / "model.tar.bz2"
            with httpx.stream("GET", url, follow_redirects=True, timeout=60) as r, archive.open("wb") as f:
                r.raise_for_status()
                for block in r.iter_bytes(1 << 20):
                    f.write(block)
            with tarfile.open(archive) as t:
                t.extractall(Path(tmp) / "out", filter="data")
            unpacked = next((Path(tmp) / "out").iterdir())
            shutil.rmtree(folder() / name, ignore_errors=True)
            shutil.move(str(unpacked), folder() / name)
        say(f"{name}: ready")


def _ready(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p
