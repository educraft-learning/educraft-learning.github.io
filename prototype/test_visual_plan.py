import unittest
from visual_plan import build_visual_plan

class VisualPlanTests(unittest.TestCase):
    def setUp(self):
        self.story = {"review_status":"approved","scenes":[{"id":"scene-01","character":"robot","visual_brief":"Explore roots"}]}
        self.bible = {"style":"storybook","characters":{"robot":{"features":["round body","cyan face"]}}}

    def test_determinism(self):
        self.assertEqual(build_visual_plan(self.story,self.bible),build_visual_plan(self.story,self.bible))
        self.assertNotEqual(build_visual_plan(self.story,self.bible,1)["requests"][0]["seed"],build_visual_plan(self.story,self.bible,2)["requests"][0]["seed"])

    def test_identity(self):
        r = build_visual_plan(self.story,self.bible)
        self.assertIn("cyan face",r["requests"][0]["prompt"])
        self.assertEqual(r["generation_status"],"not_run")

    def test_review(self):
        self.story["review_status"] = "pending"
        with self.assertRaises(PermissionError):
            build_visual_plan(self.story,self.bible)

    def test_duplicate(self):
        self.story["scenes"] *= 2
        with self.assertRaises(ValueError):
            build_visual_plan(self.story,self.bible)

    def test_invalid_seed(self):
        with self.assertRaises(ValueError):
            build_visual_plan(self.story,self.bible,-1)
