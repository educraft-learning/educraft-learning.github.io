"""Local review record validation; not reviewer authentication or automated safety detection."""
import hashlib

CRITERIA = ("character_consistency", "scientific_accuracy", "child_safety",
            "legibility", "originality_and_rights", "accessibility")

def review_image(image: bytes, expected_sha256: str, decisions: dict) -> dict:
    if not isinstance(image, bytes) or not image:
        raise ValueError("Image bytes required")
    digest = hashlib.sha256(image).hexdigest()
    if digest != expected_sha256:
        raise ValueError("Image changed since review")
    if set(decisions) != set(CRITERIA):
        raise ValueError("All review criteria required")
    if any(type(value) is not bool for value in decisions.values()):
        raise ValueError("Explicit boolean decisions required")
    failed = [key for key in CRITERIA if not decisions[key]]
    return {"schema":1,"image_sha256":digest,"criteria":dict(decisions),
            "review_status":"approved" if not failed else "rejected",
            "failed_criteria":failed,"reviewer_authentication":"not_implemented"}
