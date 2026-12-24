"""Local synthetic speech baseline; voice quality and licensing require review."""
import hashlib
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

def synthesize(text: str, language: str) -> tuple[bytes, dict]:
    if language not in {"en","ar"}:
        raise ValueError("Unsupported language")
    if not isinstance(text,str) or not text.strip() or len(text)>5000 or "\x00" in text:
        raise ValueError("Invalid narration")
    executable = shutil.which("espeak-ng")
    if executable is None:
        raise RuntimeError("eSpeak NG not installed")
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)/"speech.wav"
        subprocess.run([executable,"-v",language,"-s","145","-w",str(path),"--stdin"],input=text.encode("utf-8"),capture_output=True,check=True,timeout=60)
        with wave.open(str(path),"rb") as audio:
            frames = audio.getnframes()
            rate = audio.getframerate()
            if frames <= 0 or rate <= 0:
                raise ValueError("Empty audio")
            duration = frames/rate
        data = path.read_bytes()
    return data, {"engine":"espeak-ng","language":language,"sha256":hashlib.sha256(data).hexdigest(),"duration_seconds":duration,"review_status":"pending"}
