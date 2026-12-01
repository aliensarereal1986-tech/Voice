"""Kokoro-82M ONNX TTS engine: automatic model download and synthesis."""

from __future__ import annotations

import io
import os
import sys
import threading
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

from .languages import gender_for_voice, lang_for_voice, language_label

_RELEASE_BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1"
_MODEL_FILE = "kokoro-v1.0.onnx"
_VOICES_FILE = "voices-v1.0.bin"

_DEFAULT_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def models_dir() -> Path:
    return Path(os.environ.get("VOICE_MODELS_DIR", _DEFAULT_MODELS_DIR))


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")

    last = -5

    def hook(blocks: int, block_size: int, total: int) -> None:
        nonlocal last
        if total <= 0:
            return
        pct = min(100, blocks * block_size * 100 // total)
        if pct >= last + 5:
            last = pct
            sys.stdout.write(f"\r  downloading {dest.name}: {pct}%")
            sys.stdout.flush()

    try:
        urllib.request.urlretrieve(url, tmp, reporthook=hook)
    finally:
        sys.stdout.write("\n")
        sys.stdout.flush()
    tmp.replace(dest)


def ensure_model_files(base: Path | None = None) -> tuple[Path, Path]:
    base = base or models_dir()
    model_path = base / _MODEL_FILE
    voices_path = base / _VOICES_FILE
    for path in (model_path, voices_path):
        if not path.exists():
            _download(f"{_RELEASE_BASE}/{path.name}", path)
    return model_path, voices_path


class TextToSpeech:
    """Unlimited-length text-to-speech using Kokoro-82M, fully offline once downloaded."""

    def __init__(self, models_dir: Path | None = None):
        from kokoro_onnx import Kokoro

        model_path, voices_path = ensure_model_files(models_dir)
        self._kokoro = Kokoro(str(model_path), str(voices_path))
        self.sample_rate = 24000

    def voices(self) -> list[dict]:
        result = []
        for voice_id in self._kokoro.get_voices():
            lang = lang_for_voice(voice_id)
            result.append(
                {
                    "id": voice_id,
                    "gender": gender_for_voice(voice_id),
                    "lang": lang,
                    "language": language_label(lang),
                }
            )
        return result

    def languages(self) -> dict[str, str]:
        return {
            code: language_label(code)
            for code in sorted({v["lang"] for v in self.voices()})
        }

    def synthesize(
        self,
        text: str,
        voice: str = "af_heart",
        speed: float = 1.0,
        lang: str | None = None,
    ) -> tuple[np.ndarray, int]:
        text = text.strip()
        if not text:
            raise ValueError("Text is empty")
        lang = lang or lang_for_voice(voice)
        speed = float(speed)
        if not 0.5 <= speed <= 2.0:
            raise ValueError("speed must be between 0.5 and 2.0")
        audio, sample_rate = self._kokoro.create(
            text, voice=voice, speed=speed, lang=lang
        )
        return np.asarray(audio, dtype=np.float32), sample_rate

    def synthesize_to_wav(
        self,
        text: str,
        voice: str = "af_heart",
        speed: float = 1.0,
        lang: str | None = None,
    ) -> bytes:
        audio, sample_rate = self.synthesize(text, voice=voice, speed=speed, lang=lang)
        buf = io.BytesIO()
        sf.write(buf, audio, sample_rate, format="WAV")
        return buf.getvalue()


_engine: TextToSpeech | None = None
_engine_lock = threading.Lock()


def get_engine(models_dir: Path | None = None) -> TextToSpeech:
    global _engine
    if _engine is None:
        with _engine_lock:
            if _engine is None:
                _engine = TextToSpeech(models_dir)
    return _engine
