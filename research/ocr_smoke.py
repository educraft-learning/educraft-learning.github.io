"""Synthetic OCR smoke benchmark; no external AI API or private scans."""
import argparse
import json
import platform
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pytesseract

def distance(a, b):
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        nxt = [i]
        for j, y in enumerate(b, 1):
            nxt.append(min(nxt[-1]+1, row[j]+1, row[j-1]+(x!=y)))
        row = nxt
    return row[-1]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", default="ocr-results")
    p.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    args = p.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    samples = ["Plants need light and water.", "Roots absorb water from soil.", "Leaves help plants make food."]
    results = []
    for i, expected in enumerate(samples):
        image = Image.new("RGB", (1200, 220), "white")
        ImageDraw.Draw(image).text((30, 60), expected, font=ImageFont.truetype(args.font, 42), fill="black")
        image.save(out / f"sample-{i}.png")
        start = time.perf_counter()
        actual = pytesseract.image_to_string(image, lang="eng", config="--psm 7").strip()
        results.append(dict(expected=expected, actual=actual, cer=distance(expected,actual)/len(expected), seconds=time.perf_counter()-start))
    report = dict(platform=platform.platform(), tesseract=str(pytesseract.get_tesseract_version()), samples=results)
    (out/"report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
