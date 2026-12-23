import unittest
from audio_plan import build_audio_plan

class AudioPlanTests(unittest.TestCase):
    def setUp(self):
        self.story = {"review_status":"approved","language":"en","scenes":[{"id":"scene-01","character":"robot","dialogue":"Roots absorb water."}]}
        self.voices = {"robot":{"id":"synthetic-test-voice","language":"en","license_reviewed":True}}

    def test_deterministic(self):
        self.assertEqual(build_audio_plan(self.story,"en",self.voices),build_audio_plan(self.story,"en",self.voices))

    def test_arabic(self):
        self.story["language"] = "ar"
        self.story["scenes"][0]["dialogue"] = "تمتص الجذور الماء."
        self.voices["robot"]["language"] = "ar"
        self.assertEqual(build_audio_plan(self.story,"ar",self.voices)["requests"][0]["language"],"ar")

    def test_language_mismatch(self):
        with self.assertRaises(ValueError):
            build_audio_plan(self.story,"ar",self.voices)

    def test_unreviewed_voice(self):
        self.voices["robot"]["license_reviewed"] = False
        with self.assertRaises(ValueError):
            build_audio_plan(self.story,"en",self.voices)

    def test_unreviewed_story(self):
        self.story["review_status"] = "pending"
        with self.assertRaises(PermissionError):
            build_audio_plan(self.story,"en",self.voices)

    def test_duplicate(self):
        self.story["scenes"] *= 2
        with self.assertRaises(ValueError):
            build_audio_plan(self.story,"en",self.voices)
