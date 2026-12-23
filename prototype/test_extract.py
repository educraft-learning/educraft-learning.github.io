import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from extract import extract

class ExtractionTests(unittest.TestCase):
    def test_synthetic_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"page.png"
            im = Image.new("RGB",(1000,300),"white")
            ImageDraw.Draw(im).text((30,50),"Roots absorb water from soil.",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",40),fill="black")
            im.save(path)
            page = extract([path])["pages"][0]
            self.assertEqual(page["text"],"Roots absorb water from soil.")
            self.assertTrue(page["review_required"])
    def test_empty(self):
        with self.assertRaises(ValueError): extract([])
    def test_too_many(self):
        with self.assertRaises(ValueError): extract(["page.png"]*31)

if __name__ == "__main__":
    unittest.main()
