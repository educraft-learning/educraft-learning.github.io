import unittest
from quiz import render_quiz

class QuizTests(unittest.TestCase):
    def setUp(self):
        self.q = {"review_status": "approved", "prompt": "Which part?", "options": ["Roots", "Flowers"], "answer": 0, "explanation": "Roots absorb water."}

    def test_render(self):
        html = render_quiz([self.q])
        self.assertIn('name="q1"', html)
        self.assertIn("Roots absorb water.", html)
        self.assertIn("عرض الإجابة", render_quiz([self.q], "ar"))

    def test_unreviewed(self):
        with self.assertRaises(PermissionError):
            render_quiz([{**self.q, "review_status": "pending"}])

    def test_invalid(self):
        for changes in ({"answer": True}, {"answer": 2}, {"options": ["Roots", " roots "]}, {"options": [""]}):
            with self.assertRaises(ValueError):
                render_quiz([{**self.q, **changes}])

    def test_escape(self):
        html = render_quiz([{**self.q, "prompt": "<script>alert(1)</script>"}])
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
