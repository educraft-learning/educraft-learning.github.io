"""Plan component replacement without invoking models or changing history."""
from dataclasses import dataclass
from hashlib import sha256

SUPPORTED = frozenset({"content", "art", "audio", "games", "quiz", "print", "layout"})

@dataclass(frozen=True)
class RegenerationPlan:
    base_revision: str
    replace: tuple[str, ...]
    preserve: tuple[str, ...]

def plan_regeneration(revision: str, components: dict[str, str], requested: set[str]) -> RegenerationPlan:
    if not requested or not requested <= SUPPORTED or not requested <= components.keys():
        raise ValueError("Select existing supported components")
    if not isinstance(revision, str) or len(revision) != 64 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Invalid revision")
    return RegenerationPlan(revision, tuple(sorted(requested)), tuple(sorted(components.keys() - requested)))

def validate_replacements(plan: RegenerationPlan, current_revision: str, outputs: dict[str, bytes]) -> dict[str, str]:
    if current_revision != plan.base_revision:
        raise ValueError("Stale regeneration plan")
    if set(outputs) != set(plan.replace):
        raise ValueError("Unexpected or missing replacement components")
    if any(type(data) is not bytes or not data for data in outputs.values()):
        raise ValueError("Nonempty byte outputs required")
    return {name: sha256(data).hexdigest() for name, data in outputs.items()}
