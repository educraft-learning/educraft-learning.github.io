import unittest
from worksheet import build_worksheet

class AdvancedWorksheetTests(unittest.TestCase):
    def setUp(self):
        self.lesson = {"title":"Plants","language":"en","review_status":"approved","claims":[{"statement":"Plant parts"}]}
        self.match = {"kind":"matching","prompt":"Match","left":["Roots","Leaves"],"right":["Make food","Absorb water"],"answer":[1,0],"claim_index":0,"review_status":"approved"}
        self.picture = {"kind":"picture_choice","prompt":"Name the picture","options":["Tree","Grass"],"answer":0,"image_sha256":"a"*64,"claim_index":0,"review_status":"approved"}

    def test_matching(self):
        result = build_worksheet(self.lesson,[self.match])
        self.assertNotIn("answer",result["student"][0])
        self.assertEqual(result["teacher_key"][0]["answer"][0],{"left":"Roots","right":"Absorb water"})

    def test_duplicate_matching_answer(self):
        self.match["answer"] = [0,0]
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,[self.match])

    def test_duplicate_label(self):
        self.match["left"] = ["Roots"," roots "]
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,[self.match])

    def test_picture(self):
        result = build_worksheet(self.lesson,[self.picture])
        self.assertEqual(result["student"][0]["image_sha256"],"a"*64)
        self.assertEqual(result["teacher_key"][0]["answer"],"Tree")

    def test_invalid_picture_digest(self):
        self.picture["image_sha256"] = "../image.png"
        with self.assertRaises(ValueError):
            build_worksheet(self.lesson,[self.picture])
