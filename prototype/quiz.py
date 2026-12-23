"""Render reviewed multiple-choice questions without collecting learner data."""
from html import escape

def render_quiz(questions: list[dict], language: str = "en") -> str:
    if language not in {"en", "ar"} or not 1 <= len(questions) <= 50:
        raise ValueError("Unsupported quiz configuration")
    result = []
    for i, q in enumerate(questions, 1):
        if q.get("review_status") != "approved":
            raise PermissionError("Question requires review")
        prompt, options, answer, explanation = (q[k] for k in ("prompt", "options", "answer", "explanation"))
        if not isinstance(options, list) or not 2 <= len(options) <= 6:
            raise ValueError("Two to six options required")
        if any(not isinstance(x, str) or not x.strip() for x in [prompt, explanation, *options]):
            raise ValueError("Nonempty text required")
        if len({x.strip().casefold() for x in options}) != len(options):
            raise ValueError("Duplicate options")
        if type(answer) is not int or not 0 <= answer < len(options):
            raise ValueError("Invalid answer index")
        choices = "".join(f'<label><input type="radio" name="q{i}" value="{j}"> {escape(option)}</label><br>' for j, option in enumerate(options))
        label = "عرض الإجابة" if language == "ar" else "Reveal answer"
        result.append(f'<fieldset><legend>{i}. {escape(prompt)}</legend>{choices}<details><summary>{label}</summary><p>{escape(options[answer])}: {escape(explanation)}</p></details></fieldset>')
    return '<section class="quiz">' + "".join(result) + '</section>'
