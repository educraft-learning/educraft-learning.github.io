import unittest
from io import BytesIO
from zipfile import ZipFile
from consent import Consent, POLICY_VERSION
from pipeline import build_package

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.consent = Consent(POLICY_VERSION, adult_confirmed=True, upload_permission=True)
        self.lessons = [{"title": "Plants", "body": "Roots absorb water.", "review_status": "approved"}]
        self.questions = [{"prompt": "Which part absorbs water?", "options": ["Roots", "Flowers"], "answer": 0, "explanation": "Roots absorb water.", "review_status": "approved"}]
        self.pairs = [{"term": "Roots", "match": "Absorb water", "review_status": "approved"}, {"term": "Leaves", "match": "Make food", "review_status": "approved"}]

    def test_package(self):
        data = build_package("Science", self.lessons, self.consent, questions=self.questions, pairs=self.pairs)
        with ZipFile(BytesIO(data)) as archive:
            self.assertIsNone(archive.testzip())
            page = archive.read("index.html").decode()
            self.assertIn("Roots absorb water.", page)
            self.assertIn("Which part absorbs water?", page)
            self.assertIn("Matching activity", page)
            self.assertIn("assets/style.css", archive.namelist())

    def test_consent(self):
        with self.assertRaises(PermissionError):
            build_package("Science", self.lessons, Consent(POLICY_VERSION))

    def test_unreviewed(self):
        with self.assertRaises(PermissionError):
            build_package("Science", [{**self.lessons[0], "review_status": "pending"}], self.consent)

    def test_arabic(self):
        data = build_package("علوم", self.lessons, self.consent, language="ar")
        with ZipFile(BytesIO(data)) as archive:
            self.assertIn('lang="ar" dir="rtl"', archive.read("index.html").decode())
