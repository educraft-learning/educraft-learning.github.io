"""Strict fixture evaluator; no model or network required."""
import json
import sys

def evaluate(output, fixture):
    if not isinstance(output, dict):
        return False
    labels = output.get("labels")
    facts = output.get("facts")
    if not isinstance(labels, list) or not isinstance(facts, list):
        return False
    if not all(isinstance(x, str) for x in labels + facts):
        return False
    return (set(labels) == set(fixture["expected_labels"])
            and set(facts) == set(fixture["expected_facts"]))

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        output = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        fixture = json.load(f)
    passed = evaluate(output, fixture)
    print(json.dumps({"fixture_exact_match": passed}))
    sys.exit(0 if passed else 1)
