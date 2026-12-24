"""Structured printable exercises; rendering and semantic review are separate."""
from copy import deepcopy
import re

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
        if kind in {"multiple_choice", "picture_choice"}:
            options = exercise.get("options")
            if not isinstance(options,list) or not 2 <= len(options) <= 6 or any(not isinstance(o,str) or not o.strip() for o in options):
                raise ValueError("Invalid options")
            if len({o.strip().casefold() for o in options}) != len(options) or type(answer) is not int or not 0 <= answer < len(options):
                raise ValueError("Invalid choice answer")
            item["options"] = deepcopy(options)
            answer = options[answer]
            if kind == "picture_choice":
                image = exercise.get("image_sha256")
                if not isinstance(image,str) or not re.fullmatch(r"[0-9a-f]{64}",image):
                    raise ValueError("Reviewed image digest required")
                item["image_sha256"] = image
        elif kind == "matching":
            left, right = exercise.get("left"), exercise.get("right")
            if not isinstance(left,list) or not isinstance(right,list) or not 2 <= len(left) == len(right) <= 12:
                raise ValueError("Invalid matching columns")
            for column in (left,right):
                if any(not isinstance(x,str) or not x.strip() for x in column) or len({x.strip().casefold() for x in column}) != len(column):
                    raise ValueError("Invalid matching labels")
            if not isinstance(answer,list) or any(type(x) is not int for x in answer) or sorted(answer) != list(range(len(right))):
                raise ValueError("Matching answers must be a permutation")
            item.update(left=deepcopy(left),right=deepcopy(right))
            answer = [{"left":x,"right":right[j]} for x,j in zip(left,answer)]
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
