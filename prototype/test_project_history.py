import tempfile
import unittest
from project_history import ProjectHistory

class HistoryTests(unittest.TestCase):
    def test_reopen_and_update(self):
        with tempfile.TemporaryDirectory() as root:
            h = ProjectHistory(root)
            first = h.save('science', {'art': b'plant', 'audio': b'old'})
            h = ProjectHistory(root)
            self.assertEqual(h.current('science'), first)
            self.assertEqual(h.save('science', {'audio': b'old'}), first)
            old = h.reopen('science')
            second = h.save('science', {'audio': b'new'})
            self.assertNotEqual(first, second)
            new = h.reopen('science')
            self.assertEqual(new['previous'], first)
            self.assertEqual(new['components']['art'], old['components']['art'])
            self.assertEqual(h.store.get(new['components']['audio']), b'new')

if __name__ == '__main__':
    unittest.main()
