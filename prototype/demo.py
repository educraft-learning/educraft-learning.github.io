"""Synthetic demonstration only; not extracted from a textbook."""
from pathlib import Path
import argparse
from consent import Consent, POLICY_VERSION
from pipeline import build_package

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    lessons = [{"title": "Plant explorers", "body": "Roots absorb water from soil. Leaves help plants make food using sunlight.", "review_status": "approved"}]
    questions = [{"prompt": "Which part absorbs water?", "options": ["Roots", "Flowers"], "answer": 0, "explanation": "Roots absorb water from soil.", "review_status": "approved"}]
    pairs = [{"term": "Roots", "match": "Absorb water", "review_status": "approved"}, {"term": "Leaves", "match": "Help make food", "review_status": "approved"}]
    # Synthetic fixture permission and review flags are not real user consent or educator approval.
    consent = Consent(POLICY_VERSION, adult_confirmed=True, upload_permission=True)
    data = build_package("EduCraft synthetic demo", lessons, consent, questions=questions, pairs=pairs)
    with args.output.open("xb") as output:
        output.write(data)
    print(f"Created {args.output} ({len(data)} bytes)")

if __name__ == "__main__":
    main()
