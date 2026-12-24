# CP065 — Work done by Claude, and what comes next

Base: `prototype/artifact-memory` at `e001e5c`. Date: 2026-12-24.

## Owner decisions recorded here

1. The current website look, characters and layout are frozen.
2. **Shosho is the only narrator and explains every lesson.** The other seven characters are visual and text only. They may sing later.
3. No dependence on Claude, Gemini or any other external AI API. Open models running locally are fine.

## What was added

| File | Purpose |
|---|---|
| `prototype/narrator.py` | Shosho's voice: Kokoro-82M, CPU, offline. Output is a WAV that `audio_embed.py` already accepts |
| `prototype/ocr_photo.py` | Reads phone photos. Reports doubtful lines and sets the neighbouring page aside |
| `prototype/lesson_contract.py` | Now carries `language`. Adds `review_notes` for contradictions and unsupported sentences |
| `prototype/storyboard.py` | Now carries `language`. Accepts all eight characters; old names `scientist` and `robot` still work |
| `research/character_bible.json` | All eight characters and the owner's rules |
| `prototype/test_chain.py` | Feeds each stage the real output of the previous one |
| `research/requirements-local-ai.txt` | Pinned optional dependencies |

## Evidence

| Check | Status |
|---|---|
| Full suite with models installed, Python 3.13 | PASS 99, SKIPPED 0 |
| Same suite with today's CI dependencies, Python 3.11 | PASS 89, SKIPPED 10 (optional models absent) |
| 12 real textbook photos, private, not committed | word error rate 6.7%, recall 97%. `extract.py` scored 41.3% and 79% |
| Photo reading cost | about 6 s per page, 0.86 GB RAM, 2 CPU cores, no GPU |
| GitHub Actions on this branch | NOT RUN |
| Playback on a phone or in the website | NOT RUN |

The 12 pages come from one book, one person wrote the reference text, and the
neighbouring-page rule was tuned on the same pages. Expect worse results on a new book.

## Known gaps

- **A line can still be missed without a warning.** One line on the page about organs is. An adult must compare every page with its photo.
- `review_notes` compares words, not meaning. An empty list does not prove accuracy.
- Arabic: no Shosho voice yet, and photo reading is English only.
- Audio is WAV, about 2.9 MB per minute. Compress it before offline packaging.
- No module writes a lesson or questions from the text yet.
- `worksheet_render.py` still cannot print matching or picture questions. Left alone because Codex was editing it.
- Roles for Mody and Anous need the owner's confirmation.

## Run it

```
pip install -r research/requirements-local-ai.txt Pillow==13.0.0
# Put the two files named in narrator.py (MODEL_FILES) in private/voice-models
python prototype/ocr_photo.py page1.jpg page2.jpg --output private/pages.json
python prototype/narrator.py "How does water reach a leaf?" private/line.wav
EDUCRAFT_VOICE_MODELS=private/voice-models python -m unittest discover -s prototype -p "test_*.py"
```

## Next, in order

**Codex**
1. Commit and push all unpushed Operation Dragon work to its own branch and open a draft PR. No redesign.
2. After review, combine it with this branch. Use `ocr_photo.read_pages` in the create flow and show `attention` and `set_aside` beside the photo.
3. Replace the eSpeak audio in Plants, Animals and Outer Space with `narrator.narrate`. Keep the player as it is.
4. Fix matching alignment on mobile in Print Studio.

**ChatGPT**
1. Define one `lesson.json` that covers scenes, questions, worksheet and audio.
2. Merge the policy documents that exist only on `main` into the development branch.

**Owner**
1. Choose the license. Apache-2.0 for code is suggested.
2. Keep textbook photos off the public preview and out of Git.
