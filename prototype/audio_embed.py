"""Build local audio markup and assets; caller must authenticate review records."""
import hashlib
import io
import re
import wave
from html import escape

def embed_audio(request: dict, data: bytes, review: dict) -> tuple[str, dict]:
    scene = request["scene_id"]
    if not re.fullmatch(r"scene-[0-9]{2}",scene):
        raise ValueError("Invalid scene ID")
    if request["language"] not in {"en","ar"}:
        raise ValueError("Unsupported language")
    if not isinstance(data,bytes) or not 0 < len(data) <= 20_000_000:
        raise ValueError("Invalid audio size")
    digest = hashlib.sha256(data).hexdigest()
    if review.get("review_status") != "approved" or review.get("audio_sha256") != digest or review.get("request_sha256") != request["request_sha256"]:
        raise PermissionError("Matching approved narration required")
    with wave.open(io.BytesIO(data),"rb") as wav:
        if wav.getnframes() <= 0 or wav.getframerate() <= 0:
            raise ValueError("Empty audio")
        if len(wav.readframes(wav.getnframes())) != wav.getnframes()*wav.getnchannels()*wav.getsampwidth():
            raise ValueError("Truncated audio")
    path = f"assets/audio/{scene}-{digest[:16]}.wav"
    label = "استمع إلى المشهد" if request["language"] == "ar" else "Listen to the scene"
    markup = f'<figure lang="{request["language"]}"><figcaption>{label}</figcaption><audio controls preload="none" aria-label="{label}" src="{path}"></audio><p>{escape(request["text"])}</p></figure>'
    return markup,{path:data}
