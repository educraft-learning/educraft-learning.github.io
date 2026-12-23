"""Minimal offline renderer. Does not generate or approve curriculum."""
from html import escape

def render_site(title: str, lessons: list[dict], language: str = "en") -> dict[str, bytes]:
    if language not in {"en", "ar"} or not isinstance(title, str) or not title.strip() or not lessons:
        raise ValueError("Title, lessons and supported language required")
    direction = "rtl" if language == "ar" else "ltr"
    sections = []
    links = []
    for i, lesson in enumerate(lessons, 1):
        if lesson.get("review_status") != "approved":
            raise PermissionError("Only reviewed lessons may be rendered")
        heading, body = lesson["title"], lesson["body"]
        if not isinstance(heading, str) or not isinstance(body, str):
            raise ValueError("Lesson text must be strings")
        links.append(f'<a href="#lesson-{i}">{escape(heading)}</a>')
        sections.append(f'<section id="lesson-{i}"><h2>{escape(heading)}</h2><p>{escape(body)}</p></section>')
    page = f'<!doctype html><html lang="{language}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><link rel="stylesheet" href="assets/style.css"></head><body><header><h1>{escape(title)}</h1></header><nav>{"".join(links)}</nav><main>{"".join(sections)}</main></body></html>'
    css = "body{font:1.1rem system-ui,sans-serif;margin:auto;max-width:64rem;padding:1rem;background:#fffaf0;color:#17324d}header,section{padding:1.5rem;border-radius:1rem;background:white;margin:1rem 0}nav{display:flex;flex-wrap:wrap;gap:1rem}nav a{padding:.75rem;background:#d9f5ed;border-radius:.5rem;color:#17324d}p{white-space:pre-wrap;line-height:1.7}a:focus-visible{outline:3px solid #17324d}"
    return {"index.html": page.encode("utf-8"), "assets/style.css": css.encode("utf-8")}
