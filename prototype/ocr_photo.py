"""Read phone photos of textbook pages locally; an adult must check every page.

Same page fields as extract.py, plus line boxes and an "attention" list.
Text that looks like the neighbouring page is listed under "set_aside" so that
a person can put it back. The engine can still miss a line without knowing it,
so compare every page with its photo.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

MAX_SIDE = 2048
MAX_PIXELS = 120_000_000
LOW_CONFIDENCE = 0.90


def load_photo(path) -> Image.Image:
    with Image.open(path) as image:
        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Image exceeds pixel limit")
        image = ImageOps.exif_transpose(image).convert("RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    return image


def rapid_engine():
    """Return a reader for RapidOCR (PP-OCRv6 models ship in its wheel; CPU, no network)."""
    from rapidocr import RapidOCR
    engine = RapidOCR()

    def read(image):
        found = engine(np.asarray(image)[:, :, ::-1])
        if found.txts is None:
            return []
        return [(text, float(score), box) for text, score, box in zip(found.txts, found.scores, found.boxes)]
    return read


def read_twice(engine, image):
    """Add lines that only a half-size second look finds (large text on tilted pages)."""
    found = [(text, score, box, False) for text, score, box in engine(image)]
    small = image.resize((max(1, image.width // 2), max(1, image.height // 2)))
    for text, score, box in engine(small):
        box = [[x * 2, y * 2] for x, y in box]
        x, y = (sum(point[i] for point in box) / 4 for i in (0, 1))
        covered = any(min(p[0] for p in b) <= x <= max(p[0] for p in b)
                      and min(p[1] for p in b) <= y <= max(p[1] for p in b) for _, _, b, _ in found)
        if not covered:
            found.append((text, score, box, True))
    if any(second for *_, second in found):
        found.sort(key=lambda item: min(point[1] for point in item[2]))
    return found


def split_lines(found, width):
    kept, aside = [], []
    for text, score, box, second in found:
        xs = [float(point[0]) for point in box]
        ys = [float(point[1]) for point in box]
        line = {"text": text, "confidence": round(score, 3),
                "box": [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))],
                "second_look": second}
        # A photo of an open book usually catches a narrow strip of the facing page.
        neighbour = max(xs) < 0.12 * width or min(xs) > 0.85 * width
        (aside if neighbour else kept).append(line)
    return kept, aside


def read_pages(paths, engine=None) -> dict:
    if not 1 <= len(paths) <= 30:
        raise ValueError("Expected 1–30 images")
    engine = engine or rapid_engine()
    pages = []
    for number, path in enumerate(paths, 1):
        image = load_photo(path)
        lines, aside = split_lines(read_twice(engine, image), image.width)
        attention = [f"Check: {line['text']}" for line in lines 
                     if line["confidence"] < LOW_CONFIDENCE or line["second_look"]]
        if aside:
            attention.append(f"{len(aside)} line(s) set aside as neighbouring page")
        if not lines:
            attention.append("No text found; retake the photo")
        pages.append({"page": number, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                      "text": "\n".join(line["text"] for line in lines), "review_required": True,
                      "lines": lines, "set_aside": aside, "size": list(image.size), "attention": attention})
    return {"language": "en", "pages": pages}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("images", nargs="+")
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    args.output.write_text(json.dumps(read_pages(args.images), ensure_ascii=False, indent=2), encoding="utf-8")
