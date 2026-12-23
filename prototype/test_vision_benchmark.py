import unittest
from vision_benchmark import evaluate, edit_distance

class VisionBenchmarkTests(unittest.TestCase):
    def test_exact(self):
        r = evaluate("Roots absorb water", "roots absorb water", ["Roots"], ["roots"])
        self.assertEqual(r["wer"], 0)
        self.assertEqual(r["label_recall"], 1)
        self.assertEqual(r["label_precision"], 1)

    def test_missing_and_unexpected(self):
        r = evaluate("Roots absorb water", "Roots absorb light", ["Roots", "Stem", "Leaves"], ["Roots", "Stem", "Flower"])
        self.assertAlmostEqual(r["wer"], 1/3)
        self.assertAlmostEqual(r["label_recall"], 2/3)
        self.assertAlmostEqual(r["label_precision"], 2/3)
        self.assertEqual(r["missing_labels"], ["leaves"])
        self.assertEqual(r["unexpected_labels"], ["flower"])

    def test_insert_delete(self):
        self.assertEqual(edit_distance(["a"], ["a", "b"]), 1)
        self.assertEqual(edit_distance(["a", "b"], ["a"]), 1)

    def test_empty_prediction(self):
        r = evaluate("Roots absorb water", "", ["Roots"], [])
        self.assertEqual(r["wer"], 1)
        self.assertEqual(r["label_recall"], 0)
        self.assertIsNone(r["label_precision"])

    def test_invalid_reference(self):
        with self.assertRaises(ValueError):
            evaluate("", "text", [], [])
        with self.assertRaises(ValueError):
            evaluate("text", "text", [" "], [])
