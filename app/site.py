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
        for spoken in lesson["scenes"] + [q for one in lesson.get("sets", []) for q in one]:
            files[spoken["audio"]] = (DEMOS / spoken["audio"]).read_bytes()
    return lessons, files


def data_js(lessons: list[dict], mode: str) -> bytes:
    text = json.dumps({"mode": mode, "lessons": lessons}, ensure_ascii=False)
    text = text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return f"window.EDUCRAFT = {text};\n".encode()


def upgrade(files: dict[str, bytes], lessons: list[dict], mode: str) -> dict[str, bytes]:
    """Give the exported site what the lesson factory's files have: repeat, stars, quiz sets, games and four models.

    app/static stays as it is, because Kaggle notebooks already handed out build on it.
    """
    from factory.factory import lesson_page
    for lesson in lessons:
        lesson["checked"] = True  # demos are ours, and the studio only stores lessons an adult approved
        lesson.setdefault("sentences", [x["text"].split(". ")[0].rstrip(".") + "." for x in lesson["scenes"]])
        lesson.setdefault("bank", [{**x, "scene": x.get("claim_index", 0), "fact": n} for n, x in enumerate(lesson["exercises"])])
        for scene in lesson["scenes"]:
            scene.setdefault("art", lesson.get("study_art") or lesson["art"])
    known = {name: name for name in files if name.startswith(("audio/", "art/"))}
    files["data.js"] = data_js(lessons, mode)
    files["files.js"] = f"window.FILES = {json.dumps(known)};\n".encode()
    files["app.js"] = lesson_page(files["app.js"].decode("utf-8")).encode()
    files["extra.js"] = (HERE.parent / "factory" / "extra.js").read_bytes()
    page = files["index.html"].decode("utf-8")
    for tag, with_new in (('<script src="data.js"></script>', '<script src="files.js"></script><script src="data.js"></script>'),
                          ('<script src="studio.js"></script>', '<script src="studio.js"></script><script src="extra.js"></script>')):
        if page.count(tag) != 1:
            raise ValueError("index.html has changed")
        page = page.replace(tag, with_new)
    files["index.html"] = page.encode()
    return files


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
    return upgrade(files, lessons, mode)


def as_zip(history, only=None) -> bytes:
    return export_site(collect(history, "offline", only))
