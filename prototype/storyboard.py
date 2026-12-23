"""Validate storyboard structure; creative and scientific review remains mandatory."""
CHARACTERS = {"scientist", "robot"}

def prepare_storyboard(lesson: dict, scenes: list[dict]) -> dict:
    if lesson.get("review_status") != "approved":
        raise PermissionError("Approved lesson required")
    claims = lesson.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError("Source-linked claims required")
    if not isinstance(scenes, list) or not 2 <= len(scenes) <= 12:
        raise ValueError("Expected 2 to 12 scenes")
    covered = set()
    result = []
    for i, scene in enumerate(scenes):
        if scene.get("character") not in CHARACTERS:
            raise ValueError("Unknown character")
        for field in ("dialogue", "visual_brief"):
            if not isinstance(scene.get(field), str) or not scene[field].strip():
                raise ValueError(f"Missing {field}")
        refs = scene.get("claim_indices")
        if not isinstance(refs, list) or not refs or any(type(r) is not int or not 0 <= r < len(claims) for r in refs):
            raise ValueError("Invalid claim reference")
        covered.update(refs)
        result.append({"id": f"scene-{i+1:02}", "character": scene["character"], "dialogue": scene["dialogue"], "visual_brief": scene["visual_brief"], "claim_indices": sorted(set(refs))})
    if covered != set(range(len(claims))):
        raise ValueError("Storyboard omits lesson claims")
    return {"schema": 1, "title": lesson["title"], "scenes": result, "review_status": "pending", "semantic_verification": "not_run"}
