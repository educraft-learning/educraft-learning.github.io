"""Local structured feedback; no free text, screenshots or learner identifiers."""
import re
from dataclasses import dataclass, asdict
from consent import Consent, allowed

COMPONENTS = frozenset({"content", "art", "audio", "games", "quiz", "print", "layout"})
ISSUES = frozenset({"accuracy", "clarity", "accessibility", "quality", "difficulty", "technical", "none"})

@dataclass(frozen=True)
class Feedback:
    revision: str
    component: str
    rating: int
    issue: str

def prepare_feedback(item: Feedback, consent: Consent, known_revisions: set[str]) -> dict:
    if not allowed(consent, "reuse"):
        raise PermissionError("Contribution permission required")
    if not isinstance(item.revision, str) or not re.fullmatch(r"[0-9a-f]{64}", item.revision):
        raise ValueError("Invalid revision")
    if item.revision not in known_revisions:
        raise ValueError("Unknown revision")
    if item.component not in COMPONENTS or item.issue not in ISSUES:
        raise ValueError("Unsupported feedback category")
    if type(item.rating) is not int or not 1 <= item.rating <= 5:
        raise ValueError("Rating must be an integer from 1 to 5")
    return {"schema": 1, **asdict(item), "review_status": "pending", "training_authorized": False}
