"""Prepare narration requests; no synthesis or voice cloning."""
import hashlib
import json

def build_audio_plan(storyboard: dict, language: str, voices: dict) -> dict:
    if storyboard.get("review_status") != "approved":
        raise PermissionError("Approved storyboard required")
    if language not in {"en", "ar"}:
        raise ValueError("Unsupported language")
    if storyboard.get("language") != language:
        raise ValueError("Storyboard language must be explicitly reviewed")
    requests = []
    seen = set()
    for scene in storyboard["scenes"]:
        scene_id = scene["id"]
        if scene_id in seen:
            raise ValueError("Duplicate scene")
        seen.add(scene_id)
        text = scene["dialogue"]
        if not isinstance(text,str) or not text.strip() or len(text)>5000:
            raise ValueError("Invalid narration")
        voice = voices.get(scene["character"])
        if not isinstance(voice,dict) or voice.get("language") != language or voice.get("license_reviewed") is not True:
            raise ValueError("Language-compatible reviewed voice required")
        if not isinstance(voice.get("id"),str) or not voice["id"].strip():
            raise ValueError("Voice ID required")
        payload = {"scene_id":scene_id,"text":text,"language":language,"voice_id":voice["id"]}
        digest = hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        requests.append({**payload,"request_sha256":digest,"review_status":"pending"})
    if not requests:
        raise ValueError("Empty storyboard")
    return {"schema":1,"requests":requests,"generation_status":"not_run"}
