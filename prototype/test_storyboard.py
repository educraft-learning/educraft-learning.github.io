import unittest
from storyboard import prepare_storyboard

class StoryboardTests(unittest.TestCase):
    def setUp(self):
        self.lesson = {"title":"Plants","review_status":"approved","claims":[{"statement":"Roots absorb water"},{"statement":"Leaves help make food"}]}
        self.scenes = [{"character":"scientist","dialogue":"Look at the roots!","visual_brief":"Roots in soil","claim_indices":[0]},{"character":"robot","dialogue":"Look at the leaves!","visual_brief":"Leaves in sunlight","claim_indices":[1]}]

    def test_valid_pending(self):
        result = prepare_storyboard(self.lesson,self.scenes)
        self.assertEqual(result["review_status"],"pending")
        self.assertEqual(result["scenes"][1]["id"],"scene-02")

    def test_omitted_claim(self):
        self.scenes[1]["claim_indices"] = [0]
        with self.assertRaises(ValueError):
            prepare_storyboard(self.lesson,self.scenes)

    def test_unknown_character(self):
        self.scenes[0]["character"] = "unknown"
        with self.assertRaises(ValueError):
            prepare_storyboard(self.lesson,self.scenes)

    def test_unreviewed(self):
        self.lesson["review_status"] = "pending"
        with self.assertRaises(PermissionError):
            prepare_storyboard(self.lesson,self.scenes)

    def test_invalid_index(self):
        self.scenes[0]["claim_indices"] = [-1]
        with self.assertRaises(ValueError):
            prepare_storyboard(self.lesson,self.scenes)
