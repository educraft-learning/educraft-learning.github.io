"""Printable HTML; browser PDF/PNG export is a separate stage."""
from html import escape

def render_worksheet(document: dict, teacher: bool = False, ink_saver: bool = False, paper: str = "A4") -> str:
    language = document["language"]
    if language not in {"en","ar"} or paper not in {"A4","Letter"}:
        raise ValueError("Unsupported print settings")
    ar = language == "ar"
    title = escape(document["title"])
    heading = ("نموذج الإجابة" if ar else "Answer key") if teacher else ("ورقة عمل" if ar else "Worksheet")
    rows = []
    if teacher:
        for item in document["teacher_key"]:
            answer = item["answer"]
            if type(answer) is bool:
                answer = ("صح" if answer else "خطأ") if ar else ("True" if answer else "False")
            rows.append(f'<li value="{int(item["number"])}">{escape(str(answer))}</li>')
    else:
        for item in document["student"]:
            kind = item["kind"]
            if kind == "multiple_choice":
                extra = "".join(f'<div>○ {escape(option)}</div>' for option in item["options"])
            elif kind == "true_false":
                extra = "□ صح　 □ خطأ" if ar else "□ True　 □ False"
            elif kind == "fill_blank":
                extra = '<div class="blank"></div>'
            else:
                raise ValueError("Unsupported exercise")
            rows.append(f'<li value="{int(item["number"])}"><strong>{escape(item["prompt"])}</strong><div class="choices">{extra}</div></li>')
    fields = "" if teacher else ("الاسم: __________　 الصف: __________　 التاريخ: __________" if ar else "Name: __________　 Class: __________　 Date: __________")
    color = "#222" if ink_saver else "#246b50"
    direction = "rtl" if ar else "ltr"
    return f"""<!doctype html><html lang="{language}" dir="{direction}"><head><meta charset="utf-8"><title>{title} — {heading}</title><style>
@page {{ size: {paper}; margin: 15mm; }}
* {{ box-sizing: border-box; }}
body {{ font-family: Arial, sans-serif; color: #222; line-height: 1.6; font-size: 13pt; }}
header {{ border-bottom: 2px solid {color}; padding-bottom: 10px; }}
h1,h2 {{ color: {color}; margin: 0; }}
li {{ break-inside: avoid; margin-block: 14px; overflow-wrap: anywhere; }}
.choices {{ padding-inline-start: 12px; }}
.blank {{ border-bottom: 1px solid #333; min-height: 28px; width: 70%; }}
@media screen {{ body {{ max-width: 780px; margin: 20px auto; padding: 20px; }} }}
</style></head><body><header><h1>{title}</h1><h2>{heading}</h2><p>{fields}</p></header><ol>{"".join(rows)}</ol></body></html>"""
