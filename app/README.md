# EduCraft app

Photos of textbook pages in, an adult-reviewed lesson out. No external AI service.

```
pip install -r research/requirements-local-ai.txt Pillow==13.0.0
python -m app setup        # once: downloads Shosho's voice, about 120 MB
python -m app studio       # then open http://localhost:8017
python -m app export site  # learner site for any static host
```

| Part | What it does |
|---|---|
| `server.py` | Local studio. Reads photos, keeps lessons, builds packs. Listens on this computer only |
| `suggest.py` | Turns page sentences into scenes, clues and questions with plain rules |
| `hints.json` | Scientific and safety notes shown to the adult, never to the child |
| `builder.py` | Checks an approved draft, records Shosho, builds the worksheet and its key |
| `memory.py` | Remembers corrected words and stores ratings, on this computer |
| `site.py` | Builds the learner site and the offline ZIP |
| `demos/` | Six original lessons. Rebuild with `python -m app.demos.make_demos` |
| `static/` | The learner site and the studio screens |

Every save keeps the older version. Delete removes the lesson, all its versions and its ratings.
Photos are never stored.

## Putting the learner site online

The site is published by GitHub Pages from the `educraft-learning` organization, at
`https://educraft-learning.github.io/educraft-ai/`. It is separate from the owner's portfolio and his other accounts.
Each merge into `main` runs the tests and then updates the site (`.github/workflows/site.yml`). If a test fails, the
live site stays as it was. The workflow does nothing while the repository is outside that organization.

For another host:

`python -m app export site` writes plain files. Upload the folder, or a ZIP of it, to any static host.
The studio is not part of it: lessons are created on your own computer, then exported again.
Character names chosen on the Friends page stay in each visitor's browser.

## Artwork

`static/art/` holds the owner's characters and pictures as WebP files, published here with the owner's approval on 2026-12-24. If they are missing, the site still
works without pictures. File names: `hero`, `plants`, `plants2`, `animals`, `animals2`, `space`, `body`, `earth`,
`states`, `cactus`, `camouflage`, `healthy`, `moon`, `evening`, `ice`, `planets`, and one per character
(`shosho`, `pip`, `khokha`, `mody`, `younes`, `anous`, `yaso`, `yoma`).
The pictures were cropped from the owner's screenshots; replace them with the originals when available.
