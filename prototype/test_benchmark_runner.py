import unittest
from benchmark_runner import run

class RunnerTests(unittest.TestCase):
    def test_weighted_wer(self):
        refs = {"a": {"text": "one", "labels": [], "review_status": "approved"}, "b": {"text": "one two three", "labels": [], "review_status": "approved"}}
        preds = {"a": {"text": "wrong", "labels": []}, "b": {"text": "one two three", "labels": []}}
        report = run(refs, preds)
        self.assertEqual(report["micro_wer"], 0.25)
        self.assertEqual(report["reference_words"], 4)

    def test_mismatched_ids(self):
        with self.assertRaises(ValueError):
            run({"a": {}}, {"b": {}})

    def test_pending_reference(self):
        with self.assertRaises(PermissionError):
            run({"a": {"review_status": "pending"}}, {"a": {}})

    def test_empty(self):
        with self.assertRaises(ValueError):
            run({}, {})
