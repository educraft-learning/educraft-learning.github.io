# CP066 — Working app, and what to review

Builds on CP065. Date: 2026-12-24. Start with `app/README.md`.

## What works now

1. An adult adds 1–30 page photos in the studio.
2. The page text appears beside the photo. Doubtful lines are marked. The adult corrects it.
3. Rules suggest scenes, a matching game and questions from the page's own sentences.
4. The adult edits, approves, and Shosho records every scene.
5. The lesson has study, two games, a quiz with explanations, a one-page worksheet and a teacher key.
6. It can be downloaded as a ZIP that opens without internet, saved in several versions, rated, or deleted.

There are six demo lessons with original text. Menus are in English and Arabic; lessons are English only.

## Evidence

| Check | Status |
|---|---|
| Unit and HTTP tests with all packages, Python 3.13 | PASS 109, SKIPPED 0 |
| Three private textbook pages turned into two lessons in a browser, no code edits | PASS |
| Offline ZIP opened from a folder with the network off | PASS: 7 lessons, pictures and sound load |
| 7 lessons × worksheet and key × A4 and US Letter | PASS: 28 of 28 PDFs are one page |
| Phone width 390 px, English and Arabic, no sideways scrolling | PASS on the pages checked, Chromium only |
| Time on 2 CPU cores | about 7 s per photo, about 5 s of recording per scene |
| Memory while running | about 0.7 GB |
| Safari, Firefox, a real phone, a real printer, Windows, macOS | NOT RUN |
| Screen reader, teacher review, children | NOT RUN |

## Limits to be honest about

- The studio does not write stories. It reorganises the textbook's sentences.
- It picks the closest picture from 16. It does not draw new ones.
- "Learning" means remembered corrections and ratings. No model is trained.
- `hints.json` covers eight cases. An empty list does not mean the page is correct.
- A wrong answer option can be accidentally true. The adult must check.
- Reading can miss a line without a warning. The adult must compare the photo.
- The studio is for one computer. A public service would need accounts, storage rules, abuse limits and a legal review.

## For the reviewer (Codex)

Please review before changing anything. The look must stay as the owner approved it.

1. Commit your own Operation Dragon work first, on its own branch.
2. Run the tests and the studio on a clean machine. Report exact results.
3. Compare this app with yours, screen by screen. For each difference say which version to keep and why.
4. Try to break it: tilted photos, Arabic pages, 30 photos, empty pages, very long sentences.
5. Prefer one combined app. Do not keep two versions of the same feature.
