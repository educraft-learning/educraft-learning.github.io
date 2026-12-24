"""Evaluate recorded model predictions without uploading images or invoking APIs."""
import argparse
import json
from pathlib import Path
from vision_benchmark import evaluate

def run(reference: dict, predictions: dict) -> dict:
    if not reference or set(reference) != set(predictions):
        raise ValueError("Reference and prediction fixture IDs must match exactly")
    rows = []
    for key in sorted(reference):
        ref, pred = reference[key], predictions[key]
        if ref.get("review_status") != "approved":
            raise PermissionError("Reference requires review")
        rows.append({"fixture_id": key, **evaluate(ref["text"], pred["text"], ref["labels"], pred["labels"])})
    words = sum(row["reference_words"] for row in rows)
    errors = sum(row["word_errors"] for row in rows)
    return {"schema": 1, "fixtures": rows, "micro_wer": errors / words,
            "reference_words": words, "word_errors": errors}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference", type=Path)
    p.add_argument("predictions", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    report = run(json.loads(args.reference.read_text(encoding="utf-8")),
                 json.loads(args.predictions.read_text(encoding="utf-8")))
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
