"""Build a portable reviewed learning package; no AI generation or network calls."""
from html import escape
from consent import Consent, allowed
from site_renderer import render_site
from quiz import render_quiz
from games import build_matching
from offline_export import export_site

def build_package(title: str, lessons: list[dict], consent: Consent,
                  language: str = "en", questions: list[dict] | None = None,
                  pairs: list[dict] | None = None) -> bytes:
    if not allowed(consent, "generate"):
        raise PermissionError("Processing permission required")
    files = render_site(title, lessons, language)
    extras = []
    if questions is not None:
        extras.append(render_quiz(questions, language))
    if pairs is not None:
        game = build_matching(pairs)
        label = "التوصيل" if language == "ar" else "Matching activity"
        reveal = "عرض الحل" if language == "ar" else "Reveal matches"
        right = {x["id"]: x["text"] for x in game["right"]}
        rows = []
        for item in game["left"]:
            options = "".join(f'<option>{escape(x["text"])}</option>' for x in game["right"])
            rows.append(f'<p><label>{escape(item["text"])} <select><option value="">—</option>{options}</select></label></p>')
        solutions = "".join(f'<li>{escape(x["text"])} — {escape(right[game["answers"][x["id"]]])}</li>' for x in game["left"])
        extras.append(f'<section><h2>{label}</h2>{"".join(rows)}<details><summary>{reveal}</summary><ul>{solutions}</ul></details></section>')
    html = files["index.html"].decode("utf-8")
    if html.count("</main>") != 1:
        raise ValueError("Unexpected renderer structure")
    files["index.html"] = html.replace("</main>", "".join(extras) + "</main>").encode("utf-8")
    return export_site(files)
