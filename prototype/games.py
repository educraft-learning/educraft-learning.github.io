"""Offline matching game data; no learner identifiers or persistence."""
from random import Random

def build_matching(pairs: list[dict], seed: int = 0) -> dict:
    if not 2 <= len(pairs) <= 12:
        raise ValueError("Two to twelve pairs required")
    left, right = [], []
    for i, pair in enumerate(pairs):
        if pair.get("review_status") != "approved":
            raise PermissionError("Pair requires educator review")
        a, b = pair["term"], pair["match"]
        if any(not isinstance(x, str) or not x.strip() for x in (a, b)):
            raise ValueError("Nonempty text required")
        left.append({"id": f"l{i}", "text": a})
        right.append({"id": f"r{i}", "text": b})
    for column in (left, right):
        if len({x["text"].strip().casefold() for x in column}) != len(column):
            raise ValueError("Ambiguous duplicate choices")
    Random(seed).shuffle(right)
    return {"schema": 1, "type": "matching", "left": left, "right": right,
            "answers": {f"l{i}": f"r{i}" for i in range(len(pairs))}}

def score_matching(game: dict, selections: dict[str, str]) -> dict:
    answers = game["answers"]
    if not selections.keys() <= answers.keys():
        raise ValueError("Unknown prompt")
    if not set(selections.values()) <= set(answers.values()):
        raise ValueError("Unknown choice")
    if len(set(selections.values())) != len(selections):
        raise ValueError("Choices may only be used once")
    correct = sum(answers[k] == v for k, v in selections.items())
    return {"correct": correct, "total": len(answers), "complete": len(selections) == len(answers)}
