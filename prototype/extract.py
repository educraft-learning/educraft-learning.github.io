"""Minimal English curriculum image-to-JSON prototype."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps
import pytesseract

def extract(paths):
    if not 1 <= len(paths) <= 30:
        raise ValueError("Expected 1–30 images")
    pages = []
    for i, path in enumerate(paths, 1):
        path = Path(path)
        with Image.open(path) as image:
            if image.width * image.height > 25_000_000:
                raise ValueError("Image exceeds pixel limit")
            text = pytesseract.image_to_string(ImageOps.autocontrast(ImageOps.grayscale(ImageOps.exif_transpose(image))), lang="eng").strip()
        pages.append({"page": i, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "text": text, "review_required": True})
    return {"language": "en", "pages": pages}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("images", nargs="+")
    p.add_argument("--output", required=True)
    args = p.parse_args()
    Path(args.output).write_text(json.dumps(extract(args.images), indent=2), encoding="utf-8")
