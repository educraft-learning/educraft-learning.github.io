"""Structured printable exercises; rendering and semantic review are separate."""
from copy import deepcopy

def build_worksheet(lesson: dict, exercises: list[dict], language: str = "en") -> dict:
    if lesson.get("review_status") != "approved":
        raise PermissionError("Approved lesson required")
    if language not in {"en","ar"} or lesson.get("language") != language:
        raise ValueError("Reviewed lesson language required")
    if not 1 <= len(exercises) <= 50:
        raise ValueError("Expected 1 to 50 exercises")
    claims = lesson["claims"]
    student, answers = [], []
    for number, exercise in enumerate(exercises,1):
        if exercise.get("review_status") != "approved":
            raise PermissionError("Approved exercise required")
        prompt = exercise.get("prompt")
        if not isinstance(prompt,str) or not prompt.strip():
            raise ValueError("Missing prompt")
        ref = exercise.get("claim_index")
        if type(ref) is not int or not 0 <= ref < len(claims):
            raise ValueError("Invalid claim reference")
        kind = exercise.get("kind")
        answer = exercise.get("answer")
        item = {"number":number,"kind":kind,"prompt":prompt}
        if kind == "multiple_choice":
            options = exercise.get("options")
            if not isinstance(options,list) or not 2 <= len(options) <= 6 or any(not isinstance(o,str) or not o.strip() for o in options):
                raise ValueError("Invalid options")
            if len({o.strip().casefold() for o in options}) != len(options) or type(answer) is not int or not 0 <= answer < len(options):
                raise ValueError("Invalid choice answer")
            item["options"] = deepcopy(options)
            answer = options[answer]
        elif kind == "true_false":
            if type(answer) is not bool:
                raise ValueError("Boolean answer required")
        elif kind == "fill_blank":
            if not isinstance(answer,str) or not answer.strip():
                raise ValueError("Missing answer")
        else:
            raise ValueError("Unsupported exercise type")
        student.append(item)
        answers.append({"number":number,"answer":answer,"claim_index":ref})
    return {"schema":1,"title":lesson["title"],"language":language,"student":student,"teacher_key":answers,"render_status":"not_run"}
