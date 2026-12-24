"""Local studio: read photos, let an adult review, build and keep lessons.

Binds to this computer only. Photos are held in a temporary file while being read
and are never stored. Learners use the exported static site, not this server.
"""
import json
import re
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from consent import POLICY_VERSION, Consent, allowed
from project_history import ProjectHistory

from . import site
from .builder import build_lesson, load, save, slug
from .memory import Memory
from .suggest import split_text, suggest_lesson

MAX_PHOTO = 25_000_000
MAX_JSON = 2_000_000
TYPES = {"html": "text/html; charset=utf-8", "css": "text/css; charset=utf-8", "js": "text/javascript; charset=utf-8",
         "webp": "image/webp", "svg": "image/svg+xml", "woff2": "font/woff2", "mp3": "audio/mpeg", "txt": "text/plain"}


class Studio:
    def __init__(self, folder: Path, reader=None, voice=None):
        self.history = ProjectHistory(self._made(folder / "library"))
        self.memory = Memory(folder / "memory")
        self._reader, self._voice = reader, voice
        self.lock = threading.Lock()

    @staticmethod
    def _made(path):
        path.mkdir(parents=True, exist_ok=True)
        return path

    def read(self, photo: bytes) -> dict:
        from ocr_photo import rapid_engine, read_pages
        with self.lock, tempfile.TemporaryDirectory() as folder:
            self._reader = self._reader or rapid_engine()
            path = Path(folder) / "photo"
            path.write_bytes(photo)
            page = read_pages([path], self._reader)["pages"][0]
        lines = []
        for line in page["lines"]:
            better = self.memory.suggest(line["text"])
            lines.append({"read": line["text"], "text": better, "box": line["box"],
                          "check": line["confidence"] < 0.9 or line["second_look"] or better != line["text"],
                          "remembered": better != line["text"]})
        return {"lines": lines, "set_aside": [x["text"] for x in page["set_aside"]], "size": page["size"]}

    def suggest(self, body: dict) -> dict:
        for fix in body.get("corrections", [])[:500]:
            self.memory.learn(str(fix["before"]), str(fix["after"]))
        sentences, leftovers = split_text(str(body["text"]))
        return {**suggest_lesson(sentences, str(body.get("title", ""))), "leftovers": leftovers}

    def publish(self, body: dict) -> dict:
        consent = Consent(POLICY_VERSION, adult_confirmed=body.get("adult") is True,
                          upload_permission=body.get("permission") is True)
        if not allowed(consent, "generate"):
            raise PermissionError("Adult confirmation and permission are required")
        with self.lock:
            if self._voice is None:
                from narrator import load_engine
                self._voice = load_engine()
            draft = body["draft"]
            lesson, audio = build_lesson(draft, self._voice)
            taken = {x["id"] for x in site.demos()[0]} | set(self.history.projects())
            lesson_id = body.get("id")
            if lesson_id not in self.history.projects():
                lesson_id = slug(lesson["title"], taken)
            save(self.history, lesson_id, lesson, audio, draft)
        return {"id": lesson_id, "revisions": len(self.history.revisions(lesson_id))}

    def delete(self, lesson_id: str) -> dict:
        with self.lock:
            if lesson_id not in self.history.projects():
                raise KeyError(lesson_id)
            removed = self.history.delete(lesson_id)
            self.memory.forget_lesson(lesson_id)
        return {"removed_files": removed}

    def lessons(self) -> list[dict]:
        ratings = self.memory.summary()
        found = site.demos()[0] + [load(self.history, x)[0] for x in self.history.projects()]
        for lesson in found:
            lesson["rating"] = ratings.get(lesson["id"])
            if lesson.get("origin") == "created":
                lesson["revisions"] = len(self.history.revisions(lesson["id"]))
        return found


def handler(studio: Studio):
    class Handler(BaseHTTPRequestHandler):
        server_version = "EduCraft"

        def log_message(self, *args):
            pass

        def reply(self, status, data: bytes, kind: str, name=None):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob: data:; "
                                                        "style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
            if name:
                self.send_header("Content-Disposition", f'attachment; filename="{name}"')
            self.end_headers()
            self.wfile.write(data)

        def json(self, value, status=200):
            self.reply(status, json.dumps(value, ensure_ascii=False).encode(), "application/json")

        def local(self):
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if host in {"localhost", "127.0.0.1"}:
                return True
            self.json({"error": "Local use only"}, 403)
            return False

        def do_GET(self):
            if not self.local():
                return
            path = self.path.split("?")[0].lstrip("/") or "index.html"
            try:
                if path == "data.js":
                    return self.reply(200, site.data_js(studio.lessons(), "studio"), TYPES["js"])
                if path == "educraft-offline.zip":
                    return self.reply(200, site.as_zip(studio.history), "application/zip", path)
                pack = re.fullmatch(r"pack/([a-z0-9-]+)\.zip", path)
                if pack:
                    return self.reply(200, site.as_zip(studio.history, pack[1]), "application/zip", pack[1] + ".zip")
                files = site.collect(studio.history) if path.startswith("audio/") else None
                if files is not None:
                    data = files[path]
                else:
                    target = (site.STATIC / path).resolve()
                    if not target.is_relative_to(site.STATIC) or not target.is_file():
                        raise KeyError(path)
                    data = target.read_bytes()
                self.reply(200, data, TYPES.get(path.rsplit(".", 1)[-1], "application/octet-stream"))
            except KeyError:
                self.json({"error": "Not found"}, 404)

        def do_POST(self):
            # The custom header stops other websites from posting to this server.
            if not self.local():
                return
            if self.headers.get("X-EduCraft") != "studio":
                return self.json({"error": "Missing studio header"}, 403)
            size = int(self.headers.get("Content-Length") or 0)
            photo = self.path == "/api/read"
            if not 0 < size <= (MAX_PHOTO if photo else MAX_JSON):
                return self.json({"error": "File is empty or too large"}, 413)
            body = self.rfile.read(size)
            try:
                if photo:
                    return self.json(studio.read(body))
                data = json.loads(body)
                actions = {"/api/suggest": studio.suggest, "/api/publish": studio.publish,
                           "/api/delete": lambda d: studio.delete(d["id"]),
                           "/api/rate": lambda d: studio.memory.rate(d["id"], d["stars"], d["component"]) or {}}
                if self.path not in actions:
                    return self.json({"error": "Not found"}, 404)
                self.json(actions[self.path](data))
            except (ValueError, KeyError, TypeError, PermissionError, RuntimeError, OSError) as error:
                self.json({"error": str(error) or type(error).__name__}, 400)
    return Handler


def serve(folder: Path, port: int):
    server = ThreadingHTTPServer(("127.0.0.1", port), handler(Studio(folder)))
    print(f"EduCraft studio: http://localhost:{port}  (Ctrl+C to stop)")
    server.serve_forever()
