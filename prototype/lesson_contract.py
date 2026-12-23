"""Structural provenance checks; not a scientific or semantic evaluator."""
from copy import deepcopy

def prepare_lesson(draft: dict, sources: dict[str, str]) -> dict:
    if not isinstance(draft, dict) or not sources:
        raise ValueError("Draft and source passages required")
    for field in ("title", "body"):
        if not isinstance(draft.get(field), str) or not draft[field].strip():
            raise ValueError(f"Missing {field}")
    claims = draft.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError("At least one source-linked claim required")
    verified = []
    for claim in claims:
        statement = claim.get("statement")
        source_id = claim.get("source_id")
        quote = claim.get("source_quote")
        if not isinstance(statement, str) or not statement.strip():
            raise ValueError("Empty claim")
        if source_id not in sources or not isinstance(quote, str) or not quote.strip() or quote not in sources[source_id]:
            raise ValueError("Source quote not found")
        verified.append({"statement": statement, "source_id": source_id, "source_quote": quote})
    return {"title": draft["title"], "body": draft["body"], "claims": deepcopy(verified),
            "review_status": "pending", "scientific_review_hints": [],
            "semantic_verification": "not_run"}
