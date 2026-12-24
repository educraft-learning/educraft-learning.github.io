"""The app from photo to offline pack, over HTTP, with a fake camera reader and voice."""
import importlib.util
import json
import re
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
READY = all(importlib.util.find_spec(m) for m in ("numpy", "soundfile"))
if READY:
    import numpy as np
    from http.server import ThreadingHTTPServer
    from PIL import Image

    from app import site
    from app.server import Studio, handler
    from app.suggest import clause, review_hints, split_text, suggest_lesson

PAGE = ["DISCOVER", "The roots absorb water from the soi1.", "The stem carries water to the leaves.",
        "The leaves use light to make food.", "Flowers are colourful."]


def reader(image):
    return [(text, 0.99, [[150, 40 * i], [700, 40 * i], [700, 40 * i + 30], [150, 40 * i + 30]])
            for i, text in enumerate(PAGE)] if image.width == 1000 else []


class Voice:
    def create(self, text, voice, speed, lang):
        return np.sin(np.arange(12000) / 20), 24000


@unittest.skipUnless(READY, "optional packages unavailable")
class AppTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.studio = Studio(self.folder, reader, Voice())
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler(self.studio))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_address[1]
        photo = BytesIO()
        Image.new("RGB", (1000, 400), "white").save(photo, "PNG")
        self.photo = photo.getvalue()

    def call(self, method, path, body=None, **headers):
        c = HTTPConnection("127.0.0.1", self.port)
        raw = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
        c.request(method, path, raw, {"X-EduCraft": "studio", **headers})
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, data

    def post(self, path, body):
        status, data = self.call("POST", path, body)
        return status, json.loads(data)

    def draft(self):
        lines = self.post("/api/read", self.photo)[1]["lines"]
        text = "\n".join(x["text"] for x in lines).replace("soi1", "soil")
        fixes = [{"before": x["read"], "after": x["read"].replace("soi1", "soil")} for x in lines]
        return self.post("/api/suggest", {"title": "Plant parts", "text": text, "corrections": fixes})[1]

    def publish(self, draft, **extra):
        return self.post("/api/publish", {"adult": True, "permission": True, "draft": {**draft, "approved_by_adult": True}, **extra})

    def test_photo_to_offline_pack_to_deletion(self):
        draft = self.draft()
        status, made = self.publish(draft)
        self.assertEqual((status, made["id"], made["revisions"]), (200, "plant-parts", 1))
        draft["scenes"][0]["text"] += " Look!"
        self.assertEqual(self.publish(draft, id="plant-parts")[1]["revisions"], 2)
        status, pack = self.call("GET", "/pack/plant-parts.zip")
        with ZipFile(BytesIO(pack)) as z:
            data = json.loads(re.search(rb"= (.*);\n$", z.read("data.js"), re.S)[1])
            self.assertEqual([x["id"] for x in data["lessons"]], ["plant-parts"])
            for scene in data["lessons"][0]["scenes"]:
                self.assertGreater(len(z.read(scene["audio"])), 500)
            self.assertNotIn(self.photo, [z.read(n) for n in z.namelist()])
        self.assertEqual(self.post("/api/delete", {"id": "plant-parts"})[0], 200)
        self.assertEqual(list((self.folder / "library/artifacts").iterdir()), [])
        self.assertEqual(self.call("GET", "/pack/plant-parts.zip")[0], 404)

    def test_nothing_without_the_adult(self):
        draft = self.draft()
        self.assertEqual(self.post("/api/publish", {"adult": True, "permission": True, "draft": draft})[0], 400)
        self.assertEqual(self.publish(draft, adult=False)[0], 400)
        self.assertEqual(self.studio.history.projects(), [])

    def test_a_correction_is_remembered(self):
        self.assertIn("soi1", self.post("/api/read", self.photo)[1]["lines"][1]["text"])
        self.draft()
        line = self.post("/api/read", self.photo)[1]["lines"][1]
        self.assertIn("soil.", line["text"])
        self.assertTrue(line["check"])

    def test_other_sites_cannot_use_the_studio(self):
        self.assertEqual(self.call("GET", "/", Host="evil.example")[0], 403)
        self.assertEqual(self.call("POST", "/api/delete", {"id": "x"}, **{"X-EduCraft": ""})[0], 403)
        for path in ("/../server.py", "/%2e%2e/server.py", "/audio/../server.py"):
            self.assertEqual(self.call("GET", path)[0], 404)

    def test_ratings(self):
        self.assertEqual(self.post("/api/rate", {"id": "plants", "stars": 4, "component": "audio"})[0], 200)
        self.assertEqual(self.post("/api/rate", {"id": "plants", "stars": 9, "component": "audio"})[0], 400)
        rated = next(x for x in self.studio.lessons() if x["id"] == "plants")
        self.assertEqual(rated["rating"], {"count": 1, "average": 4.0})

    def test_lesson_text_cannot_break_out_of_the_data_file(self):
        self.assertNotIn(b"</script", site.data_js([{"title": "</script><script>x"}], "web"))


@unittest.skipUnless(READY, "optional packages unavailable")
class SuggestTests(unittest.TestCase):
    def test_everything_comes_from_the_page(self):
        sentences, leftovers = split_text("\n".join(PAGE).replace("soi1", "soil"))
        self.assertEqual(leftovers, ["DISCOVER"])
        lesson = suggest_lesson(sentences)
        source = " ".join(sentences)
        for scene in lesson["scenes"]:
            self.assertIn(scene["text"], source)
        for item in lesson["exercises"]:
            self.assertIn(item["explanation"], sentences)
            if item["kind"] == "multiple_choice":
                self.assertIn(item["options"][item["answer"]], item["explanation"])
            if item["kind"] == "fill_blank":
                self.assertEqual(item["prompt"].replace("______", item["answer"]), item["explanation"])
            if item["kind"] == "true_false":
                self.assertEqual(item["answer"], item["prompt"] in sentences)

    def test_clause(self):
        self.assertEqual(clause("The air we breathe is gas.", None), ("The air we breathe", "is gas"))
        self.assertEqual(clause("They crawl on the ground.", "Reptiles"), ("Reptiles", "crawl on the ground"))
        self.assertIsNone(clause("Some live in water.", None))

    def test_hints_reach_the_adult(self):
        self.assertIn("ice giants", review_hints("Uranus is a gas planet.")[0]["note"])
        self.assertEqual(review_hints("Roots absorb water."), [])


@unittest.skipUnless(READY, "optional packages unavailable")
class DemoTests(unittest.TestCase):
    def test_demo_lessons_are_complete(self):
        lessons, audio = site.demos()
        self.assertEqual(len(lessons), 6)
        for lesson in lessons:
            for scene in lesson["scenes"]:
                self.assertGreater(len(audio[scene["audio"]]), 5000)
            self.assertEqual([x["number"] for x in lesson["worksheet"]["student"]],
                             list(range(1, len(lesson["worksheet"]["student"]) + 1)))
            self.assertTrue(all("answer" not in x for x in lesson["worksheet"]["student"]))
