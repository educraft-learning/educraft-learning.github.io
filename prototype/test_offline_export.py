import unittest
from io import BytesIO
from zipfile import ZipFile
from offline_export import export_site

class OfflineExportTests(unittest.TestCase):
    def test_roundtrip(self):
        files = {"index.html": b"<html>Lesson</html>", "assets/audio.ogg": b"fixture"}
        result = export_site(files)
        with ZipFile(BytesIO(result)) as z:
            self.assertEqual(set(z.namelist()), set(files))
            self.assertIsNone(z.testzip())
            for name, data in files.items():
                self.assertEqual(z.read(name), data)

    def test_determinism(self):
        a = {"index.html": b"lesson", "assets/a.txt": b"a"}
        self.assertEqual(export_site(a), export_site(dict(reversed(list(a.items())))))

    def test_unsafe_paths(self):
        for name in ("../outside", "/absolute", "assets/../outside", "assets//file", "a\\b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                export_site({"index.html": b"lesson", name: b"x"})

    def test_missing_index(self):
        for files in ({}, {"index.html": b""}):
            with self.assertRaises(ValueError):
                export_site(files)
