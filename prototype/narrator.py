"""Shosho, the only narrator (owner decision, 2026-12-24). English, local, offline.

Kokoro-82M through kokoro-onnx on CPU. The adult voice is resampled to sound
younger. No real child's voice is recorded or cloned. Arabic is not supported
here, and there is no silent fallback to another engine.
"""
import argparse
import hashlib
import io
import os
import wave
from pathlib import Path

import numpy as np

from storyboard import CHARACTERS

VOICE_ID = "shosho-en-1"
BASE_VOICE = "af_heart"
PITCH_RATIO = 1.18
TEMPO = 0.93
# https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
MODEL_FILES = {
    "kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def narrator_voices() -> dict:
    """Voice table for build_audio_plan: Shosho speaks every scene."""
    voice = {"id": VOICE_ID, "language": "en", "license_reviewed": True}
    return {character: dict(voice) for character in CHARACTERS}


def raise_pitch(samples, ratio: float):
    """Shorten the signal by `ratio`, band-limited; played at the same rate it sounds younger."""
    samples = np.asarray(samples, dtype=np.float64)
    size = int(len(samples) / ratio)
    spectrum = np.fft.rfft(samples)[:size // 2 + 1]
    return np.fft.irfft(spectrum, size) * size / len(samples)


def load_engine(folder=None):
    folder = Path(folder or os.environ.get("EDUCRAFT_VOICE_MODELS")
                  or Path(__file__).resolve().parent.parent / "private" / "voice-models")
    for name, expected in MODEL_FILES.items():
        path = folder / name
        if not path.exists():
            raise RuntimeError("Shosho's voice files are missing. Run: python -m app setup")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected voice model contents: {name}")
    from kokoro_onnx import Kokoro
    return Kokoro(*(str(folder / name) for name in MODEL_FILES))


def narrate(request: dict, engine) -> tuple[bytes, dict]:
    if request["language"] != "en":
        raise ValueError("Shosho has no approved voice in this language yet")
    if request["voice_id"] != VOICE_ID:
        raise ValueError("Only the approved narrator voice may be used")
    samples, rate = engine.create(request["text"], voice=BASE_VOICE, speed=TEMPO / PITCH_RATIO, lang="en-us")
    samples = raise_pitch(samples, PITCH_RATIO)
    peak = float(np.abs(samples).max()) if len(samples) else 0.0
    if peak == 0:
        raise ValueError("Empty audio")
    pcm = (samples / peak * 0.85 * 32767).astype("<i2")
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(pcm.tobytes())
    data = buffer.getvalue()
    return data, {"engine": "kokoro-82m", "voice_id": VOICE_ID, "language": "en",
                  "request_sha256": request["request_sha256"], "sha256": hashlib.sha256(data).hexdigest(),
                  "duration_seconds": len(pcm) / rate, "review_status": "pending"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text")
    p.add_argument("output", type=Path)
    args = p.parse_args()
    sample = {"language": "en", "voice_id": VOICE_ID, "text": args.text, "request_sha256": ""}
    args.output.write_bytes(narrate(sample, load_engine())[0])
