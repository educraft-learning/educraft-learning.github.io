"""Collect the learner site: static files that work from a web host or a double-click."""
import json
from pathlib import Path

from offline_export import export_site

from .builder import load

HERE = Path(__file__).parent
STATIC, DEMOS = HERE / "static", HERE / "demos"


def demos() -> tuple[list[dict], dict[str, bytes]]:
    lessons = json.loads((DEMOS / "lessons.json").read_text("utf-8"))
    files = {}
    for lesson in lessons:
        for scene in lesson["scenes"]:
            files[scene["audio"]] = (DEMOS / scene["audio"]).read_bytes()
    return lessons, files


def data_js(lessons: list[dict], mode: str) -> bytes:
    text = json.dumps({"mode": mode, "lessons": lessons}, ensure_ascii=False)
    text = text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return f"window.EDUCRAFT = {text};\n".encode()


def collect(history, mode="offline", only: str | None = None) -> dict[str, bytes]:
    lessons, files = demos()
    for lesson_id in history.projects() if history else []:
        lesson, audio = load(history, lesson_id)
        lessons.append(lesson)
        files.update({f"audio/{lesson_id}/{name}.mp3": data for name, data in audio.items()})
    if only:
        lessons = [x for x in lessons if x["id"] == only]
        if not lessons:
            raise KeyError(only)
        files = {k: v for k, v in files.items() if k.startswith(f"audio/{only}/")}
    for path in STATIC.rglob("*"):
        if path.is_file():
            files[path.relative_to(STATIC).as_posix()] = path.read_bytes()
    files["data.js"] = data_js(lessons, mode)
    return files


def as_zip(history, only=None) -> bytes:
    return export_site(collect(history, "offline", only))
