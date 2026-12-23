import tempfile
import unittest
from artifact_store import ArtifactStore

class StoreTests(unittest.TestCase):
    def test_reuse_and_history(self):
        with tempfile.TemporaryDirectory() as root:
            s = ArtifactStore(root)
            art = s.put(b'art')
            self.assertEqual(art, s.put(b'art'))
            old = s.save_manifest({'art': art, 'audio': s.put(b'voice1')})
            new = s.save_manifest({'art': art, 'audio': s.put(b'voice2')}, old)
            self.assertNotEqual(old, new)
            self.assertEqual(s.get(art), b'art')
            self.assertIn(old.encode(), s.get(new))
    def test_invalid_identifier(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                ArtifactStore(root).get('../secret')

if __name__ == '__main__':
    unittest.main()
