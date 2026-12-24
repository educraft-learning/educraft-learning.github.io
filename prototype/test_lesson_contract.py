import unittest
from lesson_contract import prepare_lesson

class LessonContractTests(unittest.TestCase):
    def setUp(self):
        self.sources = {"p1": "Roots absorb water from soil."}
        self.draft = {"title": "Roots", "body": "Roots absorb water.", "review_status": "approved", "claims": [{"statement": "Roots absorb water.", "source_id": "p1", "source_quote": "Roots absorb water"}]}

    def test_pending_even_if_model_approves(self):
        result = prepare_lesson(self.draft, self.sources)
        self.assertEqual(result["review_status"], "pending")
        self.assertEqual(result["semantic_verification"], "not_run")

    def test_invented_quote(self):
        self.draft["claims"][0]["source_quote"] = "Roots absorb sunlight"
        with self.assertRaises(ValueError):
            prepare_lesson(self.draft, self.sources)

    def test_unknown_source(self):
        self.draft["claims"][0]["source_id"] = "p2"
        with self.assertRaises(ValueError):
            prepare_lesson(self.draft, self.sources)

    def test_missing_claims(self):
        self.draft["claims"] = []
        with self.assertRaises(ValueError):
            prepare_lesson(self.draft, self.sources)
