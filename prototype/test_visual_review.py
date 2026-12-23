import hashlib
import unittest
from visual_review import review_image, CRITERIA

class VisualReviewTests(unittest.TestCase):
    def setUp(self):
        self.image = b"synthetic fixture"
        self.digest = hashlib.sha256(self.image).hexdigest()
        self.decisions = dict.fromkeys(CRITERIA, True)

    def test_approved(self):
        self.assertEqual(review_image(self.image,self.digest,self.decisions)["review_status"],"approved")

    def test_rejected(self):
        self.decisions["child_safety"] = False
        self.assertEqual(review_image(self.image,self.digest,self.decisions)["failed_criteria"],["child_safety"])

    def test_changed_bytes(self):
        with self.assertRaises(ValueError):
            review_image(b"changed",self.digest,self.decisions)

    def test_missing_criterion(self):
        del self.decisions["scientific_accuracy"]
        with self.assertRaises(ValueError):
            review_image(self.image,self.digest,self.decisions)

    def test_non_boolean(self):
        self.decisions["child_safety"] = "yes"
        with self.assertRaises(ValueError):
            review_image(self.image,self.digest,self.decisions)
