"""Create art requests, not images. Visual and scientific acceptance remain pending."""
import hashlib
import json

def build_visual_plan(storyboard: dict, bible: dict, seed: int = 42) -> dict:
    if storyboard.get("review_status") != "approved":
        raise PermissionError("Approved storyboard required")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Invalid seed")
    canonical = json.dumps(bible, sort_keys=True, ensure_ascii=False).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest()
    requests = []
    seen = set()
    for scene in storyboard["scenes"]:
        scene_id = scene["id"]
        if scene_id in seen:
            raise ValueError("Duplicate scene ID")
        seen.add(scene_id)
        character = bible["characters"][scene["character"]]
        identity = ", ".join(character["features"])
        if character.get("accessory"):
            identity += ", " + character["accessory"]
        requests.append({"scene_id":scene_id,"character_id":scene["character"],
                         "prompt":f"{bible['style']}. Character: {identity}. Scene: {scene['visual_brief']}. No embedded educational text.",
                         "seed":int.from_bytes(hashlib.sha256(f"{seed}:{scene_id}".encode()).digest()[:4],"big"),
                         "review_status":"pending"})
    if not requests:
        raise ValueError("Empty storyboard")
    return {"schema":1,"character_bible_sha256":digest,"requests":requests,"generation_status":"not_run"}
