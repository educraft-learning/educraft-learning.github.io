"""Structural provenance checks; not a scientific or semantic evaluator."""
from copy import deepcopy
import re

NEGATIONS = {"no", "not", "never", "none", "cannot", "without", "لا", "ليس", "ليست", "لن", "لم"}


def words(text: str) -> set[str]:
    return set(re.findall(r"\w+", re.sub(r"n['’]t\b", " not", text.casefold())))


def review_notes(body: str, claims: list[dict]) -> list[str]:
    """Point the adult reviewer at suspicious text. An empty list is not proof of accuracy."""
    notes = []
    for i, claim in enumerate(claims, 1):
        said, quoted = words(claim["statement"]), words(claim["source_quote"])
        if bool(said & NEGATIONS) != bool(quoted & NEGATIONS):
            notes.append(f"Claim {i}: negation differs from the source quote")
        elif len(said & quoted) * 2 < len(said):
            notes.append(f"Claim {i}: most words are not in the source quote")
    known = set().union(*(words(c["source_quote"]) for c in claims))
    for sentence in filter(str.strip, re.split(r"(?<=[.!?؟])\s+", body)):
        said = words(sentence)
        if said and len(said & known) * 2 < len(said):
            notes.append(f"Not clearly from the source: {sentence.strip()}")
    return notes


def prepare_lesson(draft: dict, sources: dict[str, str]) -> dict:
    if not isinstance(draft, dict) or not sources:
        raise ValueError("Draft and source passages required")
    for field in ("title", "body"):
        if not isinstance(draft.get(field), str) or not draft[field].strip():
            raise ValueError(f"Missing {field}")
    language = draft.get("language", "en")
    if language not in {"en", "ar"}:
        raise ValueError("Unsupported language")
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
        if len(quote.split()) < 2:
            raise ValueError("Source quote too short")
        verified.append({"statement": statement, "source_id": source_id, "source_quote": quote})
    return {"title": draft["title"], "body": draft["body"], "claims": deepcopy(verified),
            "language": language, "review_notes": review_notes(draft["body"], verified),
            "review_status": "pending", "scientific_review_hints": [],
            "semantic_verification": "not_run"}
