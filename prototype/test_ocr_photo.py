import importlib.util
import tempfile
import unittest
from pathlib import Path

HAS_NUMPY = importlib.util.find_spec("numpy") is not None
if HAS_NUMPY:
    from PIL import Image, ImageDraw, ImageFont
    from ocr_photo import MAX_SIDE, load_photo, read_pages


def box(x0, x1):
    return [[x0, 0], [x1, 0], [x1, 20], [x0, 20]]


@unittest.skipUnless(HAS_NUMPY, "numpy unavailable")
class PhotoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "page.png"
        Image.new("RGB", (1000, 400), "white").save(self.path)

    def test_doubtful_and_neighbour_lines_are_reported(self):
        found = [("Roots absorb water.", 0.99, box(100, 600)), ("ston", 0.6, box(300, 400)), ("desk", 0.99, box(5, 90))]
        page = read_pages([self.path], lambda image: found if image.width == 1000 else [])["pages"][0]
        self.assertEqual(page["text"], "Roots absorb water.\nston")
        self.assertEqual([x["text"] for x in page["set_aside"]], ["desk"])
        self.assertEqual(page["attention"], ["Check: ston", "1 line(s) set aside as neighbouring page"])
        self.assertTrue(page["review_required"])

    def test_second_look_recovers_and_flags_a_missed_line(self):
        def engine(image):
            return [("Heart", 0.99, box(100, 300))] if image.width == 1000 else [("The heart pumps", 0.99, [[200, 100], [400, 100], [400, 120], [200, 120]])]
        page = read_pages([self.path], engine)["pages"][0]
        self.assertEqual(page["text"], "Heart\nThe heart pumps")
        self.assertEqual(page["attention"], ["Check: The heart pumps"])

    def test_empty_page_is_reported(self):
        self.assertIn("retake", read_pages([self.path], lambda image: [])["pages"][0]["attention"][0])

    def test_large_phone_photo_is_reduced(self):
        Image.new("L", (8000, 6000), 255).save(self.path)
        self.assertEqual(max(load_photo(self.path).size), MAX_SIDE)

    def test_count(self):
        for paths in ([], [self.path] * 31):
            with self.assertRaises(ValueError):
                read_pages(paths, lambda image: [])

    @unittest.skipUnless(importlib.util.find_spec("rapidocr"), "rapidocr unavailable")
    def test_real_engine(self):
        im = Image.new("RGB", (1000, 300), "white")
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
        ImageDraw.Draw(im).text((150, 100), "Roots absorb water from soil.", font=font, fill="black")
        im.save(self.path)
        self.assertEqual(read_pages([self.path])["pages"][0]["text"], "Roots absorb water from soil.")
