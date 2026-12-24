"""Benchmark reviewed reference transcriptions and diagram labels; no model calls."""
import unicodedata

def tokens(text: str) -> list[str]:
    return unicodedata.normalize("NFC", text).casefold().split()

def edit_distance(a: list[str], b: list[str]) -> int:
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        next_row = [i]
        for j, y in enumerate(b, 1):
            next_row.append(min(next_row[-1] + 1, row[j] + 1, row[j-1] + (x != y)))
        row = next_row
    return row[-1]

def evaluate(reference: str, prediction: str, expected_labels: list[str], predicted_labels: list[str]) -> dict:
    a, b = tokens(reference), tokens(prediction)
    if not a:
        raise ValueError("Nonempty reviewed reference required")
    expected = {" ".join(tokens(x)) for x in expected_labels}
    predicted = {" ".join(tokens(x)) for x in predicted_labels}
    if "" in expected or "" in predicted:
        raise ValueError("Empty diagram label")
    errors = edit_distance(a, b)
    return {"reference_words": len(a), "word_errors": errors,
            "wer": errors / len(a),
            "missing_labels": sorted(expected - predicted),
            "unexpected_labels": sorted(predicted - expected),
            "label_recall": len(expected & predicted) / len(expected) if expected else None,
            "label_precision": len(expected & predicted) / len(predicted) if predicted else None}
