"""Each stage consumes the real output of the stage before it, not a hand-written fixture."""
import json
import unittest
from pathlib import Path

from audio_plan import build_audio_plan
from lesson_contract import prepare_lesson
from storyboard import CHARACTERS, prepare_storyboard
from visual_plan import build_visual_plan
from worksheet import build_worksheet

SOURCES = {"p1": "The roots absorb water and nutrients from the soil."}
DRAFT = {"title": "Roots", "body": "The roots absorb water.", "claims": [
    {"statement": "Roots absorb water.", "source_id": "p1", "source_quote": "roots absorb water"}]}
SCENES = [{"character": "scientist", "dialogue": "Look at the roots!", "visual_brief": "Roots", "claim_indices": [0]},
          {"character": "yoma", "dialogue": "Find the roots.", "visual_brief": "Soil", "claim_indices": [0]}]


def approve(item):
    """Stands in for the adult reviewer."""
    return {**item, "review_status": "approved"}


class ChainTests(unittest.TestCase):
    def setUp(self):
        self.lesson = approve(prepare_lesson(DRAFT, SOURCES))
        self.story = approve(prepare_storyboard(self.lesson, SCENES))

    def test_lesson_to_worksheet(self):
        sheet = build_worksheet(self.lesson, [{"kind": "true_false", "prompt": "Roots absorb water.",
                                               "answer": True, "claim_index": 0, "review_status": "approved"}])
        self.assertEqual(sheet["teacher_key"][0]["answer"], True)

    def test_story_to_pictures(self):
        bible = json.loads((Path(__file__).parent.parent / "research/character_bible.json").read_text(encoding="utf-8"))
        self.assertEqual(set(bible["characters"]), CHARACTERS)
        plan = build_visual_plan(self.story, bible)
        self.assertEqual([r["character_id"] for r in plan["requests"]], ["shosho", "yoma"])

    def test_story_to_audio_plan(self):
        voices = {c: {"id": "v", "language": "en", "license_reviewed": True} for c in CHARACTERS}
        self.assertEqual(len(build_audio_plan(self.story, "en", voices)["requests"]), 2)


class ReviewNoteTests(unittest.TestCase):
    def notes(self, **changes):
        draft = {**DRAFT, **changes}
        return prepare_lesson(draft, SOURCES)["review_notes"]

    def test_clean(self):
        self.assertEqual(self.notes(), [])

    def test_contradiction_is_flagged(self):
        claim = {**DRAFT["claims"][0], "statement": "Roots never absorb water."}
        self.assertIn("negation", self.notes(claims=[claim])[0])

    def test_unsupported_body_is_flagged(self):
        self.assertIn("moon rocks", self.notes(body="Roots eat sunlight and moon rocks.")[0])

    def test_one_word_quote_is_rejected(self):
        with self.assertRaises(ValueError):
            self.notes(claims=[{**DRAFT["claims"][0], "source_quote": "roots"}])
