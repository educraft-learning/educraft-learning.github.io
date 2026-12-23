import json
import argparse
from pathlib import Path

def build(data):
    if data.get('language') != 'en':
        raise ValueError('English prototype only')
    pages = data['pages']
    if not 1 <= len(pages) <= 30:
        raise ValueError('Expected 1–30 pages')
    lessons = []
    for page in pages:
        text = page['text']
        if not isinstance(text, str):
            raise ValueError('Invalid source text')
        lessons.append({'id': f"page-{page['page']}", 'source': {'page': page['page'], 'sha256': page['sha256'], 'text': text}, 'review_status': 'pending', 'scientific_review_hints': [], 'approved_content': None})
    return {'language': 'en', 'lessons': lessons}

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('input')
    p.add_argument('output')
    a = p.parse_args()
    Path(a.output).write_text(json.dumps(build(json.loads(Path(a.input).read_text(encoding='utf-8'))), ensure_ascii=False, indent=2), encoding='utf-8')
