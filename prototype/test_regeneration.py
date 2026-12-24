import unittest
from hashlib import sha256
from regeneration import plan_regeneration, validate_replacements

class RegenerationTests(unittest.TestCase):
    def setUp(self):
        self.revision = "a" * 64
        self.components = {"art": "b" * 64, "audio": "c" * 64, "quiz": "d" * 64}

    def test_preserve_unselected(self):
        plan = plan_regeneration(self.revision, self.components, {"audio"})
        self.assertEqual(plan.replace, ("audio",))
        self.assertEqual(plan.preserve, ("art", "quiz"))
        self.assertEqual(validate_replacements(plan, self.revision, {"audio": b"new"}), {"audio": sha256(b"new").hexdigest()})

    def test_stale(self):
        plan = plan_regeneration(self.revision, self.components, {"audio"})
        with self.assertRaises(ValueError):
            validate_replacements(plan, "f" * 64, {"audio": b"new"})

    def test_invalid_outputs(self):
        plan = plan_regeneration(self.revision, self.components, {"audio"})
        for outputs in ({}, {"audio": b""}, {"audio": b"new", "art": b"unexpected"}):
            with self.assertRaises(ValueError):
                validate_replacements(plan, self.revision, outputs)

    def test_invalid_requests(self):
        for requested in (set(), {"games"}, {"unknown"}):
            with self.assertRaises(ValueError):
                plan_regeneration(self.revision, self.components, requested)
