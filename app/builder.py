"""Turn an adult-approved draft into a lesson: checks, Shosho's voice, worksheet."""
import io
import json
import re

from audio_plan import build_audio_plan
from games import build_matching
from narrator import narrate, narrator_voices
from worksheet import build_worksheet

COLORS = {"plants": "green", "plants2": "green", "cactus": "green", "animals": "orange", "animals2": "orange",
          "camouflage": "green", "body": "pink", "healthy": "pink", "space": "purple", "planets": "purple",
          "evening": "purple", "moon": "purple", "earth": "blue", "states": "blue", "ice": "blue", "hero": "green"}


def text_field(value, name, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{name}: write 1 to {limit} characters")
    return value.strip()


def as_mp3(wav: bytes) -> bytes:
    import soundfile
    samples, rate = soundfile.read(io.BytesIO(wav))
    out = io.BytesIO()
    soundfile.write(out, samples, rate, format="MP3")
    return out.getvalue()


def build_lesson(draft: dict, engine) -> tuple[dict, dict[str, bytes]]:
    """Return (lesson, audio files). Nothing is built unless an adult approved the draft."""
    if draft.get("approved_by_adult") is not True:
        raise PermissionError("An adult must approve the lesson")
    scenes = draft.get("scenes")
    if not isinstance(scenes, list) or not 2 <= len(scenes) <= 12:
        raise ValueError("Use 2 to 12 scenes")
    clean = []
    for i, scene in enumerate(scenes, 1):
        item = {"id": f"scene-{i:02}", "heading": text_field(scene.get("heading"), f"Scene {i} title", 80),
                "text": text_field(scene.get("text"), f"Scene {i} text", 600)}
        spot = scene.get("spot")
        if isinstance(spot, list) and len(spot) == 2 and all(type(v) in (int, float) and 0 <= v <= 100 for v in spot):
            item["spot"] = spot
        clean.append(item)
    title = text_field(draft.get("title"), "Title", 60)
    pairs = [{"term": p.get("term"), "match": p.get("match"), "review_status": "approved"} for p in draft.get("pairs", [])]
    if pairs:
        build_matching(pairs)
    exercises = [{**e, "review_status": "approved"} for e in draft.get("exercises", [])]
    if not any(e["kind"] in {"multiple_choice", "true_false"} for e in exercises):
        raise ValueError("Keep at least one quiz question")
    order_on_paper = ("multiple_choice", "fill_blank", "true_false")
    printable = sorted(exercises, key=lambda e: order_on_paper.index(e["kind"]))
    if len(pairs) >= 2:
        order = list(range(len(pairs)))[1:] + [0]  # shifted, so no answer sits opposite its term
        printable.append({"kind": "matching", "prompt": "Draw a line from each word to its clue.",
                          "left": [p["term"] for p in pairs], "right": [pairs[i]["match"] for i in order],
                          "answer": [order.index(i) for i in range(len(pairs))], "claim_index": 0,
                          "review_status": "approved"})
    approved = {"title": title, "language": "en", "review_status": "approved",
                "claims": [{"statement": s["text"]} for s in clean]}
    sheet = build_worksheet(approved, printable)
    story = {"review_status": "approved", "language": "en",
             "scenes": [{"id": s["id"], "character": "shosho", "dialogue": s["text"]} for s in clean]}
    audio = {}
    for scene, request in zip(clean, build_audio_plan(story, "en", narrator_voices())["requests"]):
        audio[scene["id"]] = as_mp3(narrate(request, engine)[0])
    art = draft.get("art") if draft.get("art") in COLORS else "hero"
    question = draft.get("question") or f"What will we discover about {title}?"
    study_art = draft.get("study_art") if draft.get("study_art") in COLORS else art
    lesson = {"schema": 1, "title": title, "language": "en", "art": art, "study_art": study_art, "color": COLORS[art],
              "question": text_field(question, "Question", 120), "asker": draft.get("asker", "khokha"),
              "goal": str(draft.get("goal", ""))[:200], "scenes": clean,
              "pairs": [{"term": p["term"], "match": p["match"]} for p in pairs],
              "exercises": [{k: e[k] for k in ("kind", "prompt", "options", "answer", "explanation") if k in e}
                            for e in exercises],
              "worksheet": {"student": sheet["student"], "teacher_key": sheet["teacher_key"]},
              "educator_notes": [str(n)[:400] for n in draft.get("educator_notes", [])][:20]}
    return lesson, audio


def slug(title: str, taken) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")[:40] or "lesson"
    name, n = base, 2
    while name in taken:
        name, n = f"{base}-{n}", n + 1
    return name


def save(history, lesson_id: str, lesson: dict, audio: dict[str, bytes], draft: dict) -> str:
    """Every save is a new revision; older ones stay until the lesson is deleted."""
    updates = {"content": json.dumps(lesson, ensure_ascii=False, sort_keys=True).encode(),
               "draft": json.dumps(draft, ensure_ascii=False, sort_keys=True).encode(),
               **{f"audio-{name}": data for name, data in audio.items()}}
    return history.save(lesson_id, updates)


def load(history, lesson_id: str) -> tuple[dict, dict[str, bytes]]:
    parts = history.reopen(lesson_id)["components"]
    lesson = json.loads(history.store.get(parts["content"]))
    audio = {s["id"]: history.store.get(parts[f"audio-{s['id']}"]) for s in lesson["scenes"]}
    for scene in lesson["scenes"]:
        scene["audio"] = f"audio/{lesson_id}/{scene['id']}.mp3"
    return {**lesson, "id": lesson_id, "origin": "created"}, audio
