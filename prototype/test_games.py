import unittest
from games import build_matching, score_matching

class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.pairs = [{"term": "Heart", "match": "Pumps blood", "review_status": "approved"}, {"term": "Lungs", "match": "Gas exchange", "review_status": "approved"}]

    def test_determinism(self):
        self.assertEqual(build_matching(self.pairs, 7), build_matching(self.pairs, 7))

    def test_scores(self):
        g = build_matching(self.pairs)
        self.assertEqual(score_matching(g, {"l0": "r0"}), {"correct": 1, "total": 2, "complete": False})
        self.assertEqual(score_matching(g, g["answers"])["correct"], 2)
        self.assertEqual(score_matching(g, {"l0": "r1", "l1": "r0"})["correct"], 0)

    def test_invalid_selections(self):
        g = build_matching(self.pairs)
        for selections in ({"unknown": "r0"}, {"l0": "unknown"}, {"l0": "r0", "l1": "r0"}):
            with self.assertRaises(ValueError):
                score_matching(g, selections)

    def test_review_and_duplicates(self):
        with self.assertRaises(PermissionError):
            build_matching([self.pairs[0], {**self.pairs[1], "review_status": "pending"}])
        with self.assertRaises(ValueError):
            build_matching([self.pairs[0], self.pairs[0]])
