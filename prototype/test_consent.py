import unittest
from dataclasses import replace
from consent import Consent, POLICY_VERSION, allowed

class ConsentTests(unittest.TestCase):
    def setUp(self):
        self.base = Consent(POLICY_VERSION, adult_confirmed=True, upload_permission=True)

    def test_generation_without_reuse(self):
        self.assertTrue(allowed(self.base, "generate"))
        self.assertFalse(allowed(self.base, "reuse"))
        self.assertFalse(allowed(self.base, "train"))

    def test_training_requires_separate_permission(self):
        c = replace(self.base, rights_cleared=True, reuse_permission=True)
        self.assertTrue(allowed(c, "reuse"))
        self.assertFalse(allowed(c, "train"))
        self.assertTrue(allowed(replace(c, training_permission=True), "train"))

    def test_withdrawal(self):
        c = replace(self.base, rights_cleared=True, reuse_permission=True, training_permission=True, withdrawn=True)
        self.assertFalse(allowed(c, "reuse"))
        self.assertFalse(allowed(c, "train"))

    def test_fail_closed(self):
        for c in [replace(self.base, policy_version="old"), replace(self.base, adult_confirmed=False), replace(self.base, upload_permission=False)]:
            self.assertFalse(allowed(c, "generate"))
        self.assertFalse(allowed(self.base, "unknown"))
        self.assertFalse(allowed(replace(self.base, reuse_permission=True), "reuse"))

if __name__ == "__main__":
    unittest.main()
