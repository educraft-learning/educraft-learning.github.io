"""EduCraft factory: curriculum photos -> lessons with Shosho's pictures and voice.

Open models only, run one after another so each fits a free Kaggle GPU:
  read   RapidOCR             photos -> text
  write  Qwen3-VL-8B          text and photos -> lessons and quiz
  draw   FLUX.2 klein 4B      one picture per scene
  look   Qwen3-VL-8B          checks the pictures; doubtful ones are drawn again
  build  Kokoro (Shosho)      voice, then one HTML file for a phone
"""
import base64
import hashlib
import io
import json
import os
import re
import sys
import time
from difflib import SequenceMatcher
from pathlib import Path

ARGS = sys.argv if sys.argv[1:2] in (["read"], ["write"], ["draw"], ["look"], ["build"], ["x"]) else sys.argv[:1]
HOME = Path(__file__).resolve().parents[1]  # inside the site's repository, or the Kaggle folder
REPO = Path(ARGS[2] if len(ARGS) > 2 else os.environ.get("EDUCRAFT_SITE") or (HOME if (HOME / "app/static").is_dir() else "/kaggle/tmp/site"))
PHOTOS = Path(ARGS[3] if len(ARGS) > 3 else "/kaggle/input")
WORK = Path(ARGS[4] if len(ARGS) > 4 else "/kaggle/tmp/work")
OUT = Path(ARGS[5] if len(ARGS) > 5 else "/kaggle/working")
sys.path[:0] = [str(REPO), str(REPO / "prototype")]
MAX_PHOTOS, MAX_LESSONS, MAX_PER_LESSON, MAX_SENTENCES = 30, 10, 5, 30
WRITER, PAINTER = "Qwen/Qwen3-VL-8B-Instruct", "black-forest-labs/FLUX.2-klein-4B"

SHOSHO = ("the same girl as in the reference pictures: curly brown hair in two big puffs, yellow star hair clips, "
          "freckles, white lab coat, yellow shirt, denim overalls, no eyeglasses")
# What the painter must know. It invents these when the description only gives the name.
APPEARANCE = {
    "mercury": "Mercury is a small grey ball covered in craters, with no rings.",
    "venus": "Venus is a smooth pale yellow ball, with no rings.",
    "earth": "Earth is a blue ball with green land and white clouds, with no rings.",
    "mars": "Mars is a rusty red ball, with no rings.",
    "jupiter": "Jupiter is a huge ball with orange and cream stripes and one big red spot, with no rings.",
    "saturn": "Saturn is a pale gold ball with wide flat rings.",
    "uranus": "Uranus is a plain pale turquoise ball.",
    "neptune": "Neptune is a plain deep blue ball.",
    "evening star": "The evening star is one tiny bright white point of light low in the sky, not a ball.",
    "magnet": "The magnet is a thick red letter U with two silver tips.",
    "turtle": "The turtle has a round brown shell and a small rounded turtle head.",
    "heart": "The heart is a big smiling cartoon character with a clean red heart shape, arms, legs and sneakers, standing on the grass.",
    "liver": "The liver is a big smiling cartoon character, a smooth reddish-brown wedge with arms, legs and sneakers, standing on the grass.",
    "lungs": "The lungs are two smiling pink cartoon characters joined by one pipe at the top, with legs and sneakers, standing on the grass.",
    "kidneys": "The kidneys are two smiling reddish-brown bean-shaped cartoon characters with arms, legs and sneakers, standing on the grass.",
    "sun": "The sun is one bright yellow glowing ball high in the sky behind the girl. She looks at the flowers, never at the sun.",
    "moon": "There is only one moon, a grey ball with craters, high in the night sky.",
    "roots": "The ground is cut open like a slice of cake, and the roots spread down inside the brown soil below the grass.",
}
UNSAFE = re.compile(r"\b(blood|urine|toilets?|bathroom|stoves?|flames?|fires?|candles?|matchstick|lighter|burners?|boiling|hot (?:pot|pan|water)|kettle|knife|knives|"
                    r"scissors|chemicals?|flasks?|test tubes?|beakers?|medicine|pills?|sockets?|looks? at the sun|coloured gas|colored gas|"
                    r"colou?rful gas|colou?red smoke)\b", re.I)
NOT_ASKED = re.compile(r"\b(stoves?|flames?|fires?|candles?|matchstick|kettle|knife|knives)\b", re.I)
LOOK = ("The girl is the only person in the picture. Bright colourful 3D storybook cartoon for young children, soft light, rich details, happy mood. "
        "No text, no letters, no numbers.")


def load(name):
    return json.loads((WORK / name).read_text("utf-8"))


def dump(name, value):
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / name).write_text(json.dumps(value, ensure_ascii=False, indent=1), "utf-8")


# ---------- 1. read ----------
def natural(path):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", path.as_posix().casefold())]


def read():
    from ocr_photo import read_pages
    photos = sorted((p for p in PHOTOS.rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}), key=natural)
    if not 1 <= len(photos) <= MAX_PHOTOS:
        raise SystemExit(f"Found {len(photos)} photos. Add 1 to {MAX_PHOTOS} with Add Input > Upload, then run again.")
    pages = read_pages(photos)["pages"]
    dump("pages.json", [{"photo": str(p), "text": page["text"]} for p, page in zip(photos, pages)])
    for i, page in enumerate(pages, 1):
        print(f"Page {i}: {len(page['text'].split())} words, {photos[i - 1].name}")


# ---------- 2. write ----------
SORT = """Below is the text of {n} photographed pages from a primary school book, in upload order. The order may be wrong.
Group the pages into lessons by topic. Pages about the same topic belong together. Use every page exactly once.
At most {lessons} lessons and at most {each} pages in one lesson. Put the pages of a lesson in reading order. Name the topic, never a section label such as "Discover" or "A Closer Look". A page headed "A Closer Look" usually continues the lesson of the page before it.
Answer with JSON only: {{"lessons": [{{"title": "Plants", "pages": [1, 2]}}]}}

{pages}"""

FACTS = """These photos are pages from a child's school book. The child will be examined on exactly what they teach.
List every sentence that teaches something, in the book's order. Read the photos yourself: the machine text below may have missed whole lines, above all near the fold of the book. Read printed text only and skip pupils' handwriting.
Each "quote" is one whole printed sentence, copied word for word, with nothing changed, shortened or added. A child will learn it by heart.
Correct only the machine's reading mistakes, by looking at the photo. Leave out titles, picture labels and instructions such as "Look and answer".
"book_questions" are the exercises printed on the pages, if there are any.
{extra}
Text read from the pages by a machine, which may contain small reading mistakes:
{text}

Answer with JSON only: {{"facts": [{{"page": {first}, "quote": "..."}}], "book_questions": ["..."]}}"""

CONFIRM = """Look at the photos of these school book pages again. A machine did not find the sentences below.
{sentences}

For each one say whether it is really printed on a page, even if its edge is cut by the fold of the book. Copy it again exactly as printed.
Answer with JSON only: {{"sentences": [{{"number": 1, "printed": true, "quote": "..."}}]}}"""

WRITE = """You turn school book pages into an illustrated lesson for a child aged 6 to 8.
The child will be examined on the book's exact words, so the lesson text is the book's own sentences. You do not write any text for it.
You split the sentences into scenes, describe a picture for each scene, and write questions about the sentences.
Topic: {title}

Sentences from the book:
{facts}
{book_questions}
Answer with JSON only, in exactly this shape:
{{"title": "short title", "question": "one short question that the sentences answer", "goal": "what the child will be able to do",
"scenes": [{{"first_sentence": 1, "heading": "2 to 4 words", "picture": "what we see"}}],
"pairs": [{{"word": "Roots", "clue": "take in water"}}],
"quiz": [{{"fact": 1, "question": "...", "options": ["...", "...", "..."], "answer": "the correct option, copied exactly"}}],
"true_false": [{{"fact": 2, "statement": "...", "answer": true}}],
"fill": [{{"fact": 3, "sentence": "Roots take in ______.", "answer": "water"}}]}}

Rules:
- "first_sentence" is the number of the sentence where the scene starts. The scene runs until the next scene starts. The first scene starts at 1.
- 3 to 8 scenes, each with 1 to 3 sentences that belong together.
- "heading" is a natural phrase a child understands, such as "Healthy kidneys" or "The Moon shines", never loose words such as "Kidneys water".
- "title" is 1 to 4 words and names the topic, such as "The Moon". Never use a section label such as "Discover" or "A Closer Look".
- "picture": one or two sentences about real things a camera could see, showing the fact that the scene teaches. Say where things are and what shape they have, for example "a red magnet shaped like the letter U". Shosho is the only person in it, doing something with the subject. No writing, labels, arrows or numbers.
- The picture must be safe to copy at home and must not teach anything false. No stove, fire, boiling water, sharp tools, chemicals or laboratory glass. Air and most gases are invisible: show what they do, for example wind moving a kite or air inside a balloon. Show at most one planet in a picture, as an example, and name it. Show only one of the Sun, the Earth and the Moon.
- Body organs are friendly cartoon characters standing next to Shosho in a park. She never holds an organ. No blood, urine or toilet. Books and boxes are plain, without words.
- 4 to 6 pairs. Every word and every clue is taken from the sentences, and every clue fits only that word.
- 4 quiz questions with 3 options and one correct answer. The other two must be clearly wrong: never two names for the same thing, such as steam and water vapor.
- Every question tests one numbered sentence, given in "fact", and uses only the book's words. The correct answer is words copied from that sentence. Use as many different sentences as possible.
- A true statement is the book's sentence unchanged. A false one is the book's sentence with one important word changed. A fill sentence is the book's sentence with one important word taken out. Write questions like the ones a teacher would ask about these pages.
- 3 true_false, at least one of them false. 3 fill, each with ______ once. That word appears nowhere else in the sentence.
- No question about a stove or fire. No question or statement starts with It, This, They or Some: use the name of the thing. Ask real questions such as "What does the Moon reflect?", never "The Moon reflects what?".
"""

EXTRA = """A child aged 6 to 8 learns these scenes from a school book:
{scenes}

For each scene write "more": 1 or 2 very short sentences, at most 25 words together, that help the child understand it.
Explain a hard word in easy words, or give one example from home. Do not repeat the book's sentence. Do not teach a new topic.
Say only what every science teacher agrees is true. No numbers, no records, no stove, fire, medicine, or anything a child should not try alone.
Write them for at most 4 scenes, the ones with the hardest words, and never say the same thing twice. Leave the other scenes out.
Answer with JSON only: {{"extras": [{{"scene": 1, "more": "..."}}]}}"""

EXTRA_CHECK = """You are a strict science teacher. These short notes help children aged 6 to 8 understand a lesson:
{extras}

Answer with JSON only: {{"wrong": []}}
In "wrong" put the scene number of every note that is false, misleading, unsafe to try, too hard, or not about its scene. Leave it empty when all are good."""

PICTURES = """These are scenes of a lesson for a child aged 6 to 8, in the words of a school book:
{scenes}

Give each scene a natural heading of 2 to 4 words and describe one picture for it.
{rules}
Answer with JSON only: {{"scenes": [{{"scene": 1, "heading": "...", "picture": "..."}}]}}"""

BANK = """You write exam practice for a child aged 6 to 8 who must know these sentences from a school book word for word:
{facts}
{book_questions}
These questions already exist. Do not repeat them:
{old}

Write 9 new quiz questions and 5 new true_false statements. Answer with JSON only:
{{"quiz": [{{"fact": 1, "question": "...", "options": ["...", "...", "..."], "answer": "the correct option, copied exactly"}}],
"true_false": [{{"fact": 2, "statement": "...", "answer": true}}], "fill": []}}

Rules:
{rules}"""

CHECK = """You are a careful science teacher. Check this lesson for children aged 6 to 8 against the book pages in the photos.
The child is examined on this book, so the marked answers must agree with the book.
{lesson}

Answer with JSON only: {{"wrong_quiz": [], "wrong_true_false": [], "wrong_fill": [], "notes": []}}
In the first three lists put the numbers of items whose marked answer is wrong, that have two correct answers, or that put cause and effect the wrong way round (Venus is called the Evening Star because we see it after sunset, not the other way).
In "notes" write one short English sentence for each scientific mistake in the sentences. They are the book's own words, so a parent should know about it. Leave lists empty when all is well."""


def json_in(text):
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON in the answer")
    return json.loads(text[start:end + 1])


def in_book_order(numbers, pages):
    """In this book "Discover" opens a lesson and "A closer look" continues it."""
    def rank(p):
        text = plain(pages[p - 1]["text"])
        return 2 if "closer look" in text else 0 if "discover" in text.split() else 1
    return sorted(numbers, key=rank)


def check_groups(answer, n, pages=()):
    lessons = [{"title": str(x["title"]).strip()[:60], "pages": [int(p) for p in x["pages"]]} for x in answer["lessons"]]
    if sorted(p for x in lessons for p in x["pages"]) != list(range(1, n + 1)):
        raise ValueError("every page must be used exactly once")
    if not 1 <= len(lessons) <= MAX_LESSONS or any(not 1 <= len(x["pages"]) <= MAX_PER_LESSON or not x["title"] for x in lessons):
        raise ValueError(f"use at most {MAX_LESSONS} lessons and {MAX_PER_LESSON} pages in each")
    for x in lessons if pages else []:
        x["pages"] = in_book_order(x["pages"], pages)
    return lessons


PLANETS = re.compile(r"\b(mercury|venus|earth|mars|jupiter|saturn|uranus|neptune)\b", re.I)


def picture_fault(picture):
    if not isinstance(picture, str) or not 10 <= len(picture) <= 700:
        return "needs a picture description"
    unsafe = UNSAFE.search(picture)
    if unsafe:
        return f"must not show '{unsafe[0]}'; choose a safe, true picture"
    if len({x.casefold() for x in PLANETS.findall(picture)}) > 1 or re.search(r"\bplanets\b", picture, re.I):
        return "must show only one planet, by name; the painter mixes several up"
    return None


def plain(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))


def found_in(quote, text, share=0.75):
    """True when most of the quote is in the text, allowing for small reading mistakes."""
    quote, text = plain(quote), plain(text)
    same = sum(b.size for b in SequenceMatcher(None, quote, text, autojunk=False).get_matching_blocks() if b.size > 3)
    return len(quote) >= 8 and same >= share * len(quote)


def best_place(quote, page_text):
    """(likeness, position) of the words on the page that are most like the quote, so twin sentences stay apart."""
    words, said = plain(page_text).split(), plain(quote)
    size, best = len(said.split()), (0.0, 0)
    for i in range(max(1, len(words) - size + 1)):
        score = SequenceMatcher(None, " ".join(words[i:i + size]), said, autojunk=False).ratio()
        if score > best[0] + 1e-9:
            best = (score, i)
    return best


def check_facts(answer, texts):
    """Split the answer into single sentences and mark those that the page reader also saw. texts: {page number: text}."""
    facts, seen, last = [], set(), (next(iter(texts)), 0.0)
    for x in answer["facts"]:
        for quote in re.split(r"(?<=[.!?])\s+(?=[A-Z])", " ".join(str(x["quote"]).split())[:900]):
            if plain(quote) in seen or len(quote.split()) < 3:
                continue
            seen.add(plain(quote))
            seen_on = {p: best_place(quote, text) for p, text in texts.items() if found_in(quote, text, 0.8)}
            page = max(seen_on, key=lambda p: (round(seen_on[p][0], 3), p == x.get("page"))) if seen_on else None
            told = x.get("page") if x.get("page") in texts else last[0]
            # A sentence the reader missed keeps the place the model gave it: right after the one before.
            last = (page, float(seen_on[page][1])) if page else (told, last[1] + 0.01 if told == last[0] else 0.0)
            facts.append({"page": last[0], "quote": quote, "place": last[1], "read": page is not None})
    if sum(x["read"] for x in facts) < 2:
        raise ValueError("the quotes must be copied exactly from the pages")
    return facts, [str(q)[:200] for q in answer.get("book_questions", [])][:6]


def left_out(facts, texts):
    """Lines the page reader saw that are in no sentence of the lesson."""
    quotes = " ".join(x["quote"] for x in facts)
    return [line for text in texts.values() for line in text.splitlines()
            if len(line.split()) >= 4 and not found_in(line, quotes, 0.7)]


def confirmed(ask, facts, photos):
    """Sentences only the model saw need a second look at the photo before they enter the lesson."""
    doubtful = [x for x in facts if not x["read"]]
    if not doubtful:
        return facts, [], []
    listing = "\n".join(f"{i}. {x['quote']}" for i, x in enumerate(doubtful, 1))

    def accept(answer):
        return {int(x["number"]) for x in answer["sentences"]
                if x["printed"] is True and 1 <= int(x["number"]) <= len(doubtful)
                and SequenceMatcher(None, plain(doubtful[int(x["number"]) - 1]["quote"]), plain(str(x["quote"])), autojunk=False).ratio() >= 0.9}
    sure = ask_until_valid(ask, CONFIRM.format(sentences=listing), photos, accept, 2) or set()
    kept = [x for i, x in enumerate(doubtful, 1) if i in sure]
    notes = [f"The page reader could not see this sentence, so compare it word by word with photo {x['page']}: {x['quote']}" for x in kept]
    notes += [f"Is this sentence on photo {x['page']}? It was left out because it could not be confirmed: {x['quote']}" for x in doubtful if x not in kept]
    return [x for x in facts if x["read"] or x in kept], notes, [x["quote"] for x in doubtful if x not in kept]


def book_facts(ask, group, pages, photos):
    texts = {p: pages[p - 1]["text"] for p in group["pages"]}
    listing = "\n\n".join(f"PAGE {p}:\n{text[:3000]}" for p, text in texts.items())

    def request(extra=""):
        return ask_until_valid(ask, FACTS.format(text=listing, first=group["pages"][0], extra=extra), photos, lambda a: check_facts(a, texts))
    found = request()
    if found is None:
        return None
    facts, questions = found
    missed = left_out(facts, texts)
    if missed:
        again = request("An earlier list left out these lines. Include each one that is part of a teaching sentence, and write the whole sentence as printed in the photo:\n- "
                        + "\n- ".join(missed[:12]) + "\n")
        known = " ".join(x["quote"] for x in facts)
        facts += [x for x in (again[0] if again else []) if not found_in(x["quote"], known)]
    facts, notes, lost = confirmed(ask, facts, photos)
    facts.sort(key=lambda x: (group["pages"].index(x["page"]), x["place"]))
    facts = facts[:MAX_SENTENCES]
    return facts, questions, left_out(facts, texts), notes, lost


def is_heading(sentence):
    """A question or title of the book. It is read out, but it is not a fact to ask about."""
    return sentence.rstrip().endswith("?") or bool(re.match(r"how to\b", sentence, re.I))


def numbered(facts):
    return "\n".join(f"{i}. (page {x['page']}) {x['quote']}" for i, x in enumerate(facts, 1))


def fact_numbers(value, facts):
    numbers = [int(n) for n in (value if isinstance(value, list) else [value])]
    return [n for n in dict.fromkeys(numbers) if 1 <= n <= len(facts)]


MEETINGS = ["holds hands with", "waves happily to", "dances with", "gives a high five to", "plays with a ball next to", "sits on the grass next to"]


def steady_picture(scene, number):
    """Subjects where free descriptions went wrong (blood, tubes, a sun on a string) get a plain, tested scene."""
    text, shown = scene["text"].casefold(), scene["picture"].casefold()
    organs = [x for x in ("heart", "liver", "lungs", "kidneys") if x in shown] or [x for x in ("heart", "liver", "lungs", "kidneys") if x in text]
    if organs and organs[0] in text and not re.search(r"\b(exercise|breathe fresh|eat|drink|food)\b", text):
        return f"In a sunny park, Shosho {MEETINGS[number % len(MEETINGS)]} the {organs[0]}."
    if re.search(r"\bsun\b", shown) and not re.search(r"\b(earth|moon|planets?)\b", shown):
        return ["Shosho kneels in a garden and waters pink flowers. The sun shines in the blue sky behind her.",
                "Shosho wears a wide sun hat in a field of flowers. The sun shines in the blue sky behind her.",
                "Shosho flies a red kite on a green hill. The sun shines in the blue sky behind her."][number % 3]
    return scene["picture"]


def check_pictures(scenes):
    """Subjects the painter gets wrong use a picture from the site's own library instead."""
    from app.suggest import pick_art
    for number, x in enumerate(scenes):
        if not x["picture"]:
            continue  # plan_pictures comes later
        x["picture"] = steady_picture({**x, "picture": str(x["picture"])}, x["facts"][0] if x.get("facts") else number)
        x["picture"] = re.sub(r"\b(looks?|looking|gaz\w+|star(?:es|ing)|points?|pointing)( up)? (at|to|toward|towards) the (\w+ )?sun\b",
                              "smiles at the flowers in front of her while the sun shines behind her", str(x["picture"]), flags=re.I)
        text, shown = x["text"].casefold(), str(x["picture"]).casefold()
        bodies = {b for b in ("sun", "earth", "moon") if re.search(rf"\b{b}\b", shown)}
        if len(bodies) > 1 or re.search(r"\b(revolves?|orbits?|spins?|axis)\b", text):
            x["library"] = "moon" if "moon" in text + shown else "earth"
        elif picture_fault(x["picture"]):
            x["library"] = pick_art(x["text"])


def more_blanks(exercises, facts, scenes, wanted=3):
    """Plain gap sentences made by rule from the book, when the model gave too few."""
    used, words = {e["fact"] for e in exercises}, gap_words(facts)
    have = sum(e["kind"] == "fill_blank" for e in exercises)
    made = []
    for n, x in sorted(enumerate(facts, 1), key=lambda item: item[0] in used):
        word = words[n]
        if have + len(made) >= wanted:
            break
        if word and len(re.findall(rf"\b{word}\b", x["quote"], re.I)) == 1 and stands_alone(x["quote"]) and not NOT_ASKED.search(x["quote"]) and one_answer(re.sub(rf"\b{word}\b", "______", x["quote"]), facts):
            made.append({"kind": "fill_blank", "claim_index": next(i for i, scene in enumerate(scenes) if n in scene["facts"]), "fact": n,
                         "prompt": re.sub(rf"\b{word}\b", "______", x["quote"]), "answer": word, "explanation": f"Your book says: “{x['quote']}”"})
    return made


def stands_alone(sentence):
    """False for 'They crawl on the ground.', which nobody can answer without the sentence before it."""
    return sentence.split()[0].casefold() not in {"it", "they", "this", "these", "he", "she", "we", "their", "its", "some", "most", "other"}


def same_sentence(sentence, quote, known):
    """The book's sentence unchanged, or with only a leading It or They replaced by a name the lesson uses."""
    if plain(sentence) == plain(quote):
        return True
    said, rest = plain(sentence), plain(quote).split(" ", 1)[-1]
    name = said.removesuffix(rest).split()
    return not stands_alone(quote) and said.endswith(" " + rest) and 1 <= len(name) <= 3 and all(w in known for w in name)


def one_answer(prompt, facts):
    """False for "There are two ______ inside the body." when the book says it about two different things."""
    frame = re.compile(" ".join(r"\w+" if w == "gapgap" else w for w in plain(prompt.replace("______", " gapgap ")).split()))
    return sum(bool(frame.fullmatch(plain(x["quote"]))) for x in facts) <= 1


def gap_word(quote):
    from app.suggest import key_word
    word = None if is_heading(quote) else key_word(quote)
    return None if word and word.casefold() in {"inside", "function", "called", "different", "things", "little", "possible", "around", "together"} else word


def gap_words(facts):
    """One word to leave out of each sentence, a different one each time when the sentences allow it."""
    dull = set("the and are was were has have had for with from that this they them their its our you your can not but because into called than then there these those some very also each keep away turn turns made make inside function different around together like over every when what most many least".split())
    lines, taken, chosen = [plain(x["quote"]).split() for x in facts], set(), {}
    for n, x in enumerate(facts, 1):
        word = gap_word(x["quote"])
        if word and word.casefold() in taken:
            others = [w for w in lines[n - 1] if len(w) > 3 and w.isalpha() and w not in dull and w not in taken and lines[n - 1].count(w) == 1
                      and any(w in line for k, line in enumerate(lines, 1) if k != n)]
            if others:
                word = re.search(rf"\b{others[-1]}\b", x["quote"], re.I)[0]
        if word:
            taken.add(word.casefold())
        chosen[n] = word
    return chosen


def in_book_words(e, n, facts):
    if is_heading(facts[n - 1]["quote"]):
        return False
    quote, known = facts[n - 1]["quote"], {w for x in facts for w in plain(x["quote"]).split()}
    if e["kind"] == "multiple_choice":
        reply = plain(e["options"][e["answer"]]).split()
        return bool(reply) and sum(w in plain(quote).split() for w in reply) >= 0.6 * len(reply)
    if e["kind"] == "fill_blank":
        return same_sentence(e["prompt"].replace("______", e["answer"]), quote, known) and plain(e["answer"]) not in plain(e["prompt"]).split() and one_answer(e["prompt"], facts)
    if e["answer"] is True:
        return same_sentence(e["prompt"], quote, known)
    return n == e["fact"] and not any(same_sentence(e["prompt"], x["quote"], known) for x in facts)


def questions_from(answer, facts, scenes):
    """Read the model's questions and keep only the safe ones that are tied to a sentence of the book."""
    exercises = []

    def add(kind, item, prompt, reply, **more):
        number = (fact_numbers(item["fact"], facts) or [None])[0]
        if number is None:
            raise ValueError(f"'{prompt}' needs the number of a fact from the list")
        scene = next((i for i, x in enumerate(scenes) if number in x["facts"]), 0)
        exercises.append({"kind": kind, "claim_index": scene, "prompt": prompt, "answer": reply, "fact": number,
                          "explanation": f"Your book says: “{facts[number - 1]['quote']}”", **more})
    for x in answer["quiz"]:
        parts = re.split(r"(?<=[.!])\s+", str(x["question"]).strip())
        x["question"] = parts[-1] if parts[-1].endswith("?") else str(x["question"])
        options = [str(o).strip() for o in x["options"]]
        if str(x["answer"]).strip() not in options:
            raise ValueError(f"the answer of quiz question '{x['question']}' is not one of its options")
        right = options.index(str(x["answer"]).strip())
        move = len(exercises) % len(options)  # the writer tends to put the right answer first
        options = options[move:] + options[:move]
        add("multiple_choice", x, x["question"], (right - move) % len(options), options=options)
    for x in answer["true_false"]:
        add("true_false", x, x["statement"], x["answer"])
    for x in answer["fill"]:
        sentence = re.sub(r"_{2,}", "______", x["sentence"])
        if sentence.count("______") != 1:
            continue  # more_blanks fills the place
        add("fill_blank", x, sentence, str(x["answer"]))
    # Weak questions are dropped; a new answer is asked for only when too few are left.
    good = []
    for e in exercises:
        unsafe = NOT_ASKED.search(" ".join([e["prompt"], *e.get("options", [])]))
        home = next((n for n in [e["fact"], *range(1, len(facts) + 1)] if in_book_words(e, n, facts)), None)
        if home:  # the model sometimes writes the number of a neighbouring sentence
            e.update(fact=home, claim_index=next(i for i, x in enumerate(scenes) if home in x["facts"]),
                     explanation=f"Your book says: “{facts[home - 1]['quote']}”")
        linked = home is not None
        clumsy = e["kind"] == "multiple_choice" and re.search(r"\bwhat\b", e["prompt"][5:], re.I) and not re.match(r"what|which|how|why|when|where|who", e["prompt"], re.I)
        given = e["kind"] == "multiple_choice" and f" {plain(e['options'][e['answer']])} " in f" {plain(e['prompt'])} "
        if given or unsafe or clumsy or not linked or not stands_alone(e["prompt"]):
            print(f"  dropped a question that is unsafe or not in the book's words: {e['prompt']}")
        else:
            good.append(e)
    return fair_statements(good, facts)


def made_false(sentence):
    """A clearly false twin of a book sentence: another number, or a "not"."""
    numbers = {"two": "five", "eight": "two", "four": "nine", "three": "ten", "one": "ten", "six": "two"}
    for word, other in numbers.items():
        if re.search(rf"\b(there are|drink|takes|has|have) {word}\b", sentence, re.I):
            return re.sub(rf"\b{word}\b", other, sentence, count=1)
    if re.search(r"\bnot\b|n't", sentence):
        return re.sub(r"\bnot ", "", sentence, count=1) if re.search(r"\b(is|are) not\b", sentence) else None
    if len(re.findall(r"\b(is|are)\b", sentence)) == 1 and "," not in sentence:
        return re.sub(r"\b(is|are)\b", r"\1 not", sentence, count=1)
    return None


def fair_statements(exercises, facts):
    """At least a third of the statements must be false, or a child learns to press True."""
    said = [e for e in exercises if e["kind"] == "true_false"]
    lies = sum(e["answer"] is False for e in said)
    for e in reversed(said):
        if lies * 3 >= len(said):
            break
        twin = made_false(e["prompt"]) if e["answer"] is True else None
        if twin and plain(twin) not in {plain(x["quote"]) for x in facts}:
            e.update(prompt=twin, answer=False)
            lies += 1
    return exercises


def gap_choices(facts, scenes):
    """Book sentences with one word missing and three words to choose from. Made by rule, no model."""
    words = gap_words(facts)
    made = []
    for n, x in enumerate(facts, 1):
        word, printed = words[n], plain(x["quote"]).split()
        if not word or printed.count(word.casefold()) != 1 or not stands_alone(x["quote"]) or NOT_ASKED.search(x["quote"]) \
                or not one_answer(re.sub(rf"\b{word}\b", "______", x["quote"]), facts):
            continue
        others = [w for k, w in list(words.items())[n:] + list(words.items())[:n] if w and w.casefold() not in printed and not NOT_ASKED.search(w)]
        others = list({w.casefold(): w for w in sorted(others, key=lambda w: w.endswith("s") != word.endswith("s"), reverse=True)}.values())[::-1][:2]
        if len(others) == 2:
            options = [w.casefold() if word.islower() else w for w in others]
            options.insert(n % 3, word)
            made.append({"kind": "multiple_choice", "claim_index": next(i for i, scene in enumerate(scenes) if n in scene["facts"]), "fact": n,
                         "prompt": "Complete: " + re.sub(rf"\b{word}\b", "______", x["quote"]), "options": options, "answer": n % 3,
                         "explanation": f"Your book says: “{x['quote']}”"})
    return made


def make_sets(first, more, size=6, most=3):
    """Up to three quiz sets. The first questions are also on the worksheet; no question is repeated."""
    pool, seen = [], set()
    for e in [x for x in first if x["kind"] != "fill_blank"] + more:
        if e["kind"] != "fill_blank" and plain(e["prompt"]) not in seen:
            seen.add(plain(e["prompt"]))
            pool.append(e)
    # No answer is asked for more than twice, and the sentences take turns, so a set never repeats itself.
    turns, answers, fair, kept = {}, {}, [], []
    for e in pool:
        key = (e["fact"], re.sub(r"^(the|its|a|an) ", "", plain(e["options"][e["answer"]]))) if e["kind"] == "multiple_choice" else (e["fact"], e["answer"])
        answers[key] = answers.get(key, 0) + 1
        twin = any(a[0] == key and SequenceMatcher(None, plain(p), plain(e["prompt"]), autojunk=False).ratio() > 0.85 for a, p in kept)
        if answers[key] <= 2 and not twin:
            kept.append(((key,), e["prompt"]))
            turns[e["fact"]] = turns.get(e["fact"], 0) + 1
            fair.append((turns[e["fact"]], len(fair), e))
    pool = [e for _, _, e in sorted(fair, key=lambda x: x[:2])]
    sets = [pool[i:i + size] for i in range(0, min(len(pool), size * most), size)]
    return [x for i, x in enumerate(sets) if i == 0 or len(x) >= 4]


def split_scenes(facts, starts, most=3):
    groups = []
    for n, x in enumerate(facts, 1):
        now = groups[-1] if groups else []
        only_heading = bool(now) and all(is_heading(facts[k - 1]["quote"]) for k in now)
        follows = re.match(r"(this|these|that)\b", x["quote"], re.I) and now and facts[now[-1] - 1]["page"] == x["page"]
        full = len(now) >= most or sum(len(facts[k - 1]["quote"]) for k in now) + len(x["quote"]) > 420
        if not now or not only_heading and (full or not follows and (n in starts or is_heading(x["quote"]) or facts[now[-1] - 1]["page"] != x["page"])):
            groups.append([n])
        else:
            now.append(n)
    return groups


def plan_pictures(ask, scenes, photos):
    """Scenes that code had to split off get their own heading and picture."""
    empty = [i for i, x in enumerate(scenes, 1) if not x["picture"]]
    if not empty:
        return
    rules = WRITE[WRITE.index('- "picture": one or two'):WRITE.index("- 4 to 6 pairs")]
    shown = "\n".join(f"{i}. {scenes[i - 1]['text']}" for i in empty)

    def accept(answer):
        plans = answer["scenes"]
        if len(plans) != len(empty):
            raise ValueError(f"write exactly {len(empty)} scenes, in the same order")
        return {i: (str(x["heading"]).strip()[:60], str(x["picture"])) for i, x in zip(empty, plans)}  # by order: models renumber
    plans = ask_until_valid(ask, PICTURES.format(scenes=shown, rules=rules), photos, accept, 2) or {}
    for i, (heading, picture) in plans.items():
        scenes[i - 1].update(heading=heading, picture=picture)
    from app.suggest import pick_art
    for i in empty:
        if not scenes[i - 1]["picture"]:
            scenes[i - 1]["library"] = pick_art(scenes[i - 1]["text"])
    check_pictures([scenes[i - 1] for i in empty])


def to_draft(answer, facts):
    """Turn the writer's answer into the studio's draft and let the real builder check it."""
    from app import builder
    if re.fullmatch(r"\W*(a closer look|discover|explore|lesson( \d+)?|unit( \d+)?|science|this topic)\W*", str(answer["title"]), re.I):
        raise ValueError("the title must name the topic, such as The Moon, not a section label of the book")
    starts = {}
    for x in answer["scenes"]:
        starts.setdefault(int(x["first_sentence"]), x)
    if not any(1 <= n <= len(facts) for n in starts):
        raise ValueError("first_sentence must be a sentence number")
    scenes = []
    for numbers in split_scenes(facts, set(starts)):
        plan = next((starts[n] for n in numbers if n in starts), None)
        scenes.append({"heading": plan["heading"] if plan else answer["title"], "picture": plan["picture"] if plan else "", "facts": numbers,
                       "text": " ".join(facts[n - 1]["quote"] for n in numbers)})  # the book's words, never the model's
    if len(scenes) > 12:
        raise ValueError("write fewer scenes, each with 2 or 3 sentences")
    check_pictures(scenes)
    exercises = questions_from(answer, facts, scenes)
    exercises += more_blanks(exercises, facts, scenes)
    if sum(e["kind"] == "multiple_choice" for e in exercises) < 2 or len(exercises) < 4:
        raise ValueError("too many questions were not in the book's words; copy the correct answers from the numbered sentences")
    draft = {"title": answer["title"], "question": answer["question"], "goal": str(answer.get("goal", "")), "scenes": scenes,
             "pairs": [{"term": str(p["word"]), "match": str(p["clue"])} for p in answer["pairs"]], "exercises": exercises}
    speak, mp3 = builder.narrate, builder.as_mp3
    builder.narrate, builder.as_mp3 = lambda request, engine: (b"", {}), lambda wav: b""
    try:
        builder.build_lesson({**draft, "approved_by_adult": True}, None)  # a check only; nothing is kept
    finally:
        builder.narrate, builder.as_mp3 = speak, mp3
    return draft


def wording_notes(facts, text):
    """Words in the lesson that the page reader did not see: the likeliest places for a copying mistake."""
    printed = set(plain(text).split())
    notes = []
    for x in facts:
        new = [w for w in plain(x["quote"]).split() if w not in printed]
        if new and x.get("read", True):
            notes.append(f"Compare with photo {x['page']} of the book ({', '.join(new[:5])}): {x['quote']}")
    return notes


def book_notes(text):
    """Known places where the book's wording differs from the lesson, so a parent can prepare the child for school."""
    from app.suggest import review_hints
    flat = " ".join(text.split())
    notes = [f"{x['note']} {x['source']}".strip() for x in review_hints(flat)]
    return notes


def ask_until_valid(ask, prompt, photos, accept, tries=4):
    problem = ""
    for turn in range(tries):
        reply = ask(prompt + problem, photos, turn)
        try:
            return accept(json_in(reply))
        except (ValueError, KeyError, TypeError, AttributeError, PermissionError) as error:
            print(f"  asking again ({type(error).__name__}: {error})")
            problem = f"\n\nYour last answer was not usable: {error}. Answer again with correct JSON only."
    return None


def check_questions(ask, scenes, exercises, photos):
    """Return the questions the checker accepts, and notes for a parent."""
    kinds = {"wrong_quiz": "multiple_choice", "wrong_true_false": "true_false", "wrong_fill": "fill_blank"}
    by_kind = {k: [e for e in exercises if e["kind"] == k] for k in kinds.values()}
    shown = {"scenes": [x["text"] for x in scenes],
             "quiz": [{"number": n, "question": e["prompt"], "options": e["options"], "answer": e["options"][e["answer"]]} for n, e in enumerate(by_kind["multiple_choice"], 1)],
             "true_false": [{"number": n, "statement": e["prompt"], "answer": e["answer"]} for n, e in enumerate(by_kind["true_false"], 1)],
             "fill": [{"number": n, "sentence": e["prompt"], "answer": e["answer"]} for n, e in enumerate(by_kind["fill_blank"], 1)]}
    verdict = ask_until_valid(ask, CHECK.format(lesson=json.dumps(shown, ensure_ascii=False)), photos,
                              lambda a: {**{k: {int(n) for n in a.get(k, [])} for k in kinds}, "notes": [str(n) for n in a.get("notes", [])]}, 2)
    if verdict is None:
        return exercises, ["The automatic check of some questions did not finish. Read them with extra care."]
    notes = verdict["notes"]
    for key, kind in kinds.items():
        bad = [e for n, e in enumerate(by_kind[kind], 1) if n in verdict[key]]
        if bad and len(bad) == len(by_kind[kind]):
            notes.append(f"Check every {kind.replace('_', ' ')} question; the automatic check doubted them all.")
            continue
        exercises = [e for e in exercises if e not in bad]
    return exercises, notes


def check_extras(answer, scenes):
    extras = {}
    for x in answer["extras"]:
        text, n = " ".join(str(x["more"]).split()), int(x["scene"])
        if 1 <= n <= len(scenes) and 4 <= len(text.split()) <= 35 and not NOT_ASKED.search(text) and not found_in(text, scenes[n - 1]["text"], 0.9):
            extras[n] = text
    return dict(list(extras.items())[:4])


def add_extras(ask, scenes, photos):
    """An optional line under a scene. It is dropped unless a second reading accepts it, and it is never asked about."""
    shown = "\n".join(f"{i}. {x['text']}" for i, x in enumerate(scenes, 1))
    extras = ask_until_valid(ask, EXTRA.format(scenes=shown), photos, lambda a: check_extras(a, scenes), 2)
    if not extras:
        return
    listing = "\n".join(f"Scene {n}: {scenes[n - 1]['text']}\nNote {n}: {text}" for n, text in extras.items())
    wrong = ask_until_valid(ask, EXTRA_CHECK.format(extras=listing), photos, lambda a: {int(n) for n in a["wrong"]}, 2)
    for n, text in extras.items():
        if wrong is not None and n not in wrong:
            scenes[n - 1]["more"] = text


def sort_pages(pages, ask):
    listing = "\n\n".join(f"PAGE {i}:\n{p['text'][:1500]}" for i, p in enumerate(pages, 1))
    groups = [{"title": "", "pages": [1]}] if len(pages) == 1 else ask_until_valid(
        ask, SORT.format(n=len(pages), lessons=MAX_LESSONS, each=MAX_PER_LESSON, pages=listing), [],
        lambda a: check_groups(a, len(pages), pages))
    if groups is None:
        raise SystemExit("The pages could not be sorted into lessons. Send this output to Claude.")
    print("Sorted:", "; ".join(f"{g['title'] or 'Lesson'} = pages {g['pages']}" for g in groups))
    return groups


def write_lesson(group, pages, ask):
    """One finished draft, or None when its pages could not be turned into a lesson."""
    started = time.time()
    text = "\n\n".join(pages[p - 1]["text"] for p in group["pages"])
    photos = [pages[p - 1]["photo"] for p in group["pages"]]
    found = book_facts(ask, group, pages, photos)
    if found is None:
        print(f"SKIPPED {group['title']}: its facts could not be read. Retake the photos.")
        return None
    facts, questions, missed, reading, lost = found
    print(f"  {len(facts)} sentences from the book, {len(missed)} lines not used")
    prompt = WRITE.format(title=group["title"] or "this topic", facts=numbered(facts),
                          book_questions="\nQuestions printed in the book; ask about the same things:\n- " + "\n- ".join(questions) + "\n" if questions else "")
    draft = ask_until_valid(ask, prompt, photos, lambda a: to_draft(a, facts))
    if draft is None:
        print(f"SKIPPED {group['title']}: no usable lesson after 4 tries")
        return None
    notes = reading + wording_notes(facts, text) + book_notes(text)
    notes += [f"Printed on the page but not in the lesson text: {x}" for x in missed[:6]]
    draft["exercises"], doubts = check_questions(ask, draft["scenes"], draft["exercises"], photos)
    rules = WRITE[WRITE.index("- 4 quiz questions with 3 options"):].replace("- 4 quiz questions", "- Quiz questions").replace("- 3 true_false, at least one of them false. 3 fill, each with ______ once.", "- At least two true_false statements are false.").replace(" That word appears nowhere else in the sentence.", "")
    extra = ask_until_valid(ask, BANK.format(facts=numbered(facts), rules=rules, old="\n".join(f"- {e['prompt']}" for e in draft["exercises"]),
                                             book_questions="\nQuestions printed in the book:\n- " + "\n- ".join(questions) + "\n" if questions else ""),
                            photos, lambda a: questions_from(a, facts, draft["scenes"]), 3) or []
    more, more_doubts = check_questions(ask, draft["scenes"], extra + gap_choices(facts, draft["scenes"]), photos)
    draft["sets"] = make_sets(draft["exercises"], more)
    notes += list(dict.fromkeys(doubts + more_doubts))
    plan_pictures(ask, draft["scenes"], photos)
    add_extras(ask, draft["scenes"], photos)
    print(f"  {sum(map(len, draft['sets']))} quiz questions in {len(draft['sets'])} sets")
    printed = set(plain(text).split())
    for x in draft["scenes"]:  # the page reader missed a sentence here, or read a word differently
        x["check"] = any(not facts[n - 1].get("read", True) or set(plain(facts[n - 1]["quote"]).split()) - printed for n in x["facts"])
    draft["missing"] = (lost + missed)[:6]
    draft["educator_notes"], draft["pages"], draft["facts"] = notes, group["pages"], facts
    print(f"Wrote {draft['title']}: {len(draft['scenes'])} scenes, {len(draft['exercises'])} questions on {len({e['fact'] for e in draft['exercises']})} sentences, {time.time() - started:.0f} s")
    return draft


def write_lessons(pages, ask):
    drafts = [draft for draft in (write_lesson(group, pages, ask) for group in sort_pages(pages, ask)) if draft]
    if not drafts:
        raise SystemExit("No lesson could be written. Send this output to Claude.")
    return drafts


def writer():
    import torch
    from ocr_photo import load_photo
    from transformers import AutoProcessor, Qwen3VLForConditionalGeneration
    processor = AutoProcessor.from_pretrained(WRITER)
    model = Qwen3VLForConditionalGeneration.from_pretrained(WRITER, dtype=torch.float16, device_map="auto")

    def ask(prompt, photos, turn):
        images = []
        for path in photos:
            image = load_photo(path)
            image.thumbnail((1120, 1120))
            images.append({"type": "image", "image": image})
        messages = [{"role": "user", "content": images + [{"type": "text", "text": prompt}]}]
        inputs = processor.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_dict=True,
                                               return_tensors="pt").to(model.device)
        torch.manual_seed(turn)
        with torch.inference_mode():
            made = model.generate(**inputs, max_new_tokens=3000, do_sample=True, temperature=0.4 + 0.2 * turn, top_p=0.9)
        return processor.batch_decode(made[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
    return ask


def write():
    dump("drafts.json", write_lessons(load("pages.json"), writer()))


# ---------- 3. draw ----------
LOOKING = """This picture is for a science lesson for children aged 6 to 8. Shosho says: "{say}"
The painter was asked for: {picture}
{facts}
Look at the picture itself, not at the request. Answer with JSON only:
{{"seen": "what the picture really shows", "wrong": ["each thing that is scientifically wrong, missing, unsafe to copy, or badly drawn such as extra hands or fingers"], "redraw": true, "better": "a clearer picture description, two sentences"}}
Use "redraw": false and an empty "wrong" list when a teacher would accept the picture.
This is a cheerful cartoon on purpose: smiling organs with legs, a smiling moon and simplified shapes are fine and are never "wrong". Ask for a new drawing only when a child would learn something false, when something is dangerous to copy, or when a body is badly drawn. Keep each entry under 12 words."""


def facts_for(scene):
    text = f"{scene['heading']} {scene['text']} {scene['picture']}".casefold()
    shown = scene["picture"].casefold()
    evening = "evening star" in text
    return " ".join(fact for name, fact in APPEARANCE.items()
                    if (re.search(rf"\b{name}s?\b", shown) and (name != "earth" or "planet" in shown) or name == "evening star" and evening) and not (evening and name == "venus"))


def checked_picture(answer):
    better = str(answer.get("better", "")).strip()
    redraw = answer["redraw"] is True and picture_fault(better) is None
    return {"redraw": redraw, "better": better, "wrong": [str(x) for x in answer.get("wrong", [])]}


def look(ask=None):
    """Let the writer look at every picture; doubtful ones are drawn a second time and noted."""
    ask, drafts, redo = ask or writer(), load("drafts.json"), []
    for n, draft in enumerate(drafts, 1):
        for i, scene in enumerate(draft["scenes"], 1):
            name = f"new-{n}-{i}"
            if scene.get("library"):
                continue
            seen = ask_until_valid(ask, LOOKING.format(say=scene["text"], picture=scene["picture"], facts=facts_for(scene)),
                                   [WORK / f"art/{name}.webp"], checked_picture, 2)
            if seen is None:
                print(f"{name}: not checked")
            elif seen["wrong"] or seen["redraw"]:
                print(f"{name}: {'drawing again' if seen['redraw'] else 'noted'}: {'; '.join(seen['wrong'])}")
                if seen["redraw"]:
                    scene["picture"] = seen["better"]
                    redo.append(name)
    dump("drafts.json", drafts)
    dump("redo.json", redo)
    print(f"{len(redo)} pictures will be drawn again")


def reference_pictures():
    from PIL import Image
    references = []
    for name in ("hero", "shosho"):
        image = Image.open(REPO / f"app/static/art/{name}.webp").convert("RGBA")
        references.append(Image.alpha_composite(Image.new("RGBA", image.size, "white"), image).convert("RGB"))
    return references


def painting_jobs(drafts):
    return [(f"new-{n}-{i}", f"{SHOSHO[0].upper()}{SHOSHO[1:]}. {scene['picture'].replace('Shosho', 'The girl')} {facts_for(scene)} {LOOK}")
            for n, draft in enumerate(drafts, 1) for i, scene in enumerate(draft["scenes"], 1) if not scene.get("library")]


def draw():
    import torch
    from diffusers import Flux2KleinPipeline
    references = reference_pictures()
    jobs = painting_jobs(load("drafts.json"))
    again = (WORK / "redo.json").exists()
    if again:
        jobs = [job for job in jobs if job[0] in load("redo.json")]
        if not jobs:
            return print("Nothing to draw again")
    pipe = Flux2KleinPipeline.from_pretrained(PAINTER, torch_dtype=torch.bfloat16)
    # Read every description first, then free that memory, so the painter stays on the GPU.
    pipe.text_encoder.to("cuda")
    with torch.no_grad():
        ready = [(name, pipe.encode_prompt(prompt, device="cuda")[0].cpu()) for name, prompt in jobs]
    pipe.text_encoder = None
    torch.cuda.empty_cache()
    paint(pipe.to("cuda"), ready, references, seed=21 if again else 7)
    print("Peak GPU memory:", round(torch.cuda.max_memory_allocated() / 1e9, 1), "GB")


def paint(pipe, ready, references, width=1024, height=688, seed=7):
    import torch
    folder = WORK / "art"
    folder.mkdir(parents=True, exist_ok=True)
    for name, embeds in ready:
        started = time.time()
        image = pipe(image=references, prompt_embeds=embeds.to(pipe.device), width=width, height=height, num_inference_steps=4,
                     guidance_scale=1.0, generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        image.save(folder / f"{name}.webp", quality=88)
        print(f"{name}: {time.time() - started:.0f} s", flush=True)


# ---------- 4. voice and one file ----------
def swap(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"The site code changed; cannot find: {old[:60]}")
    return text.replace(old, new)


# Words a grown-up typed stand out; the rest is what Shosho's recording says.
MARKS = r"""
const sameWord = x => x.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
function compareWords(said, now) {
  const a = (said || "").split(/\s+/).filter(Boolean), b = (now || "").split(/\s+/).filter(Boolean), n = a.length, m = b.length;
  const t = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) t[i][j] = sameWord(a[i]) === sameWord(b[j]) ? t[i + 1][j + 1] + 1 : Math.max(t[i + 1][j], t[i][j + 1]);
  const words = [], gone = []; let i = 0, j = 0;
  while (i < n || j < m) {
    if (i < n && j < m && sameWord(a[i]) === sameWord(b[j])) { words.push([b[j++], false]); i++; }
    else if (j < m && (i === n || t[i][j + 1] >= t[i + 1][j])) words.push([b[j++], true]);
    else gone.push(a[i++]);
  }
  return { words, gone, all: n };
}
function marked(said, now) {
  if (said === undefined || said === now) return esc(now);
  const runs = []; for (const [w, mine] of compareWords(said, now).words) { const last = runs.at(-1); if (last && last[1] === mine) last[0].push(w); else runs.push([[w], mine]); }
  return runs.map(([w, mine]) => mine ? `<ins class="mine">${esc(w.join(" "))}</ins>` : esc(w.join(" "))).join(" ");
}
"""


def lesson_page(app):
    """The site's own page code with one picture per scene, repeat, stars and the parent check."""
    app = swap(app, "const art = n => `art/${esc(n)}.webp`;", "const art = n => window.FILES[`art/${n}.webp`] || window.FILES['art/hero.webp'];\n" + MARKS)
    app = swap(app, 'src="${art(l.study_art || l.art)}"', 'src="${art(s.art || l.study_art || l.art)}"')
    app = swap(app, '<div class="sign" style="background-image:url(${art(l.art)})">', '<div class="sign" style="background-image:url(${art(l.sheet_art || l.art)})">')
    app = swap(app, '<audio controls preload="metadata" src="${esc(s.audio)}" aria-label="Shosho reads this scene"></audio>',
               '${window.FILES[s.audio] ? `<audio class="main" controls preload="metadata" src="${window.FILES[s.audio]}" aria-label="Shosho reads this scene"></audio>${window.repeatBar?.(l, at) ?? ""}` : ""}')
    app = swap(app, '<h1 lang="en"><bdi>${esc(l.title)}</bdi></h1>', '<h1 lang="en"><bdi>${esc(l.title)}</bdi></h1>${window.starRow?.(l, true) ?? ""}')
    app = swap(app, '<div><h3 lang="en"><bdi>${esc(l.title)}</bdi></h3>', '<div><h3 lang="en"><bdi>${esc(l.title)}</bdi></h3>${window.starRow?.(l) ?? ""}')
    app = swap(app, '$("audio").play().catch(() => { });', '$("audio.main")?.play().catch(() => { });')
    app = swap(app, '<p>${esc(s.text)}</p>', '<p>${marked(s.said, s.text)}</p>${s.book ? `<small>${t("From your book")} · ${t("photo")} ${esc(s.book)}</small>` : ""}${s.more ? `<details class="more"><summary>💡 ${t("Want to know more?")}</summary><p>${marked(s.more_said, s.more)}</p>${window.FILES[s.more_audio] ? `<audio controls preload="none" src="${window.FILES[s.more_audio]}" aria-label="Shosho reads the extra line"></audio>` : ""}<p><small>${t("Just for fun. This is not in your book.")}</small></p></details>` : ""}')
    app = swap(app, 'body.innerHTML = `<div class="card study">', 'body.innerHTML = `${l.checked ? "" : `<div class="card row" style="margin-bottom:14px"><p style="margin:0;flex:1 1 220px"><b>${t("Grown-ups:")}</b> ${t("Nobody has checked this lesson yet.")}</p><button class="btn" type="button" data-review="${esc(l.id)}">${icon("pencil")}${t("Check it now")}</button></div>`}<div class="card study">')
    return app


def one_file(lessons, media):
    """The same EduCraft site as a single HTML file that opens on a phone without internet."""
    from app import site
    static = site.STATIC

    def link(kind, data):
        return f"data:{kind};base64,{base64.b64encode(data).decode()}"
    for name in ["hero", "anous", "khokha", "mody", "pip", "shosho", "yaso", "yoma", "younes"]:
        media[f"art/{name}.webp"] = (static / f"art/{name}.webp").read_bytes()
    files = {k: link("audio/mpeg" if k.endswith("mp3") else "image/webp", v) for k, v in media.items()}
    app = lesson_page((static / "app.js").read_text("utf-8"))
    css = re.sub(r"url\((fonts/[^)]+)\)", lambda m: f"url({link('font/woff2', (static / m[1]).read_bytes())})", (static / "style.css").read_text("utf-8"))
    page = (static / "index.html").read_text("utf-8")
    page = re.sub(r'<meta name="claude:search"[^>]*>\n', "", page)
    page = swap(page, '<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")
    page = swap(page, '<script src="data.js"></script>', f"<script id=\"lesson-data\">window.FILES={json.dumps(files)};\n{site.data_js(lessons, 'offline').decode()}</script>")
    extra = Path(__file__).with_name("extra.js").read_text("utf-8")
    for name, text in (("icons.js", None), ("app.js", app), ("studio.js", (static / "studio.js").read_text("utf-8") + "\n" + extra)):
        text = text or (static / name).read_text("utf-8")
        page = swap(page, f'<script src="{name}"></script>', "<script>" + text.replace("</script", "<\\/script") + "</script>")
    return page


def spoken(question):
    text = question["prompt"].replace("______", "blank")
    if question["kind"] == "true_false":
        return f"True or false? {text}"
    return f"{text} {', '.join(question['options'][:-1])}, or {question['options'][-1]}?"


def build(engine=None):
    from app.builder import as_mp3, build_lesson
    from app.site import STATIC
    from app.suggest import pick_art
    from narrator import VOICE_ID, load_engine, narrate
    engine = engine or load_engine()
    lessons, media = [], {}
    for n, draft in enumerate(load("drafts.json"), 1):
        # approved_by_adult only opens the builder; every page of the file says it is unchecked.
        lesson, audio = build_lesson({**draft, "approved_by_adult": True}, engine)
        own_id = "b" + hashlib.sha256("".join(x["text"] for x in draft["scenes"]).encode()).hexdigest()[:10]  # keeps each lesson's progress apart
        pictures = [x.get("library") or f"new-{n}-{i}" for i, x in enumerate(draft["scenes"], 1)]
        lesson.update(id=own_id, origin="created", art=pictures[0], study_art=pictures[0],
                      color=["green", "orange", "purple", "pink", "blue"][(n - 1) % 5])
        # The worksheet title would cover Shosho's face, so its banner uses a picture from the library.
        lesson["sheet_art"] = pick_art(" ".join([lesson["title"], *(x["text"] for x in lesson["scenes"])]))
        media[f"art/{lesson['sheet_art']}.webp"] = (STATIC / f"art/{lesson['sheet_art']}.webp").read_bytes()
        for i, scene in enumerate(lesson["scenes"], 1):
            scene["check"] = draft["scenes"][i - 1].get("check", False)
            scene["book"] = ", ".join(str(p) for p in dict.fromkeys(draft["facts"][f - 1]["page"] for f in draft["scenes"][i - 1]["facts"]))
            scene.update(art=pictures[i - 1], audio=f"audio/new-{n}/{scene['id']}.mp3")
            media[scene["audio"]] = audio[scene["id"]]
            more = draft["scenes"][i - 1].get("more")
            if more:
                scene.update(more=more, more_audio=f"audio/new-{n}/more-{i}.mp3")
                media[scene["more_audio"]] = as_mp3(narrate({"language": "en", "voice_id": VOICE_ID, "request_sha256": "", "text": more}, engine)[0])
            own = pictures[i - 1].startswith("new-")
            media[f"art/{pictures[i - 1]}.webp"] = ((WORK if own else STATIC) / f"art/{pictures[i - 1]}.webp").read_bytes()
        lesson["sentences"] = [x["quote"] for x in draft["facts"] if 4 <= len(x["quote"].split()) <= 16] or [draft["facts"][0]["quote"]]
        # Everything a printed model may ask, each with its book sentence and scene picture.
        scenes = draft["scenes"]
        bank = draft["exercises"] + [e for group in draft["sets"] for e in group] + more_blanks([], draft["facts"], scenes, 12)
        lesson["bank"] = [{**{k: e[k] for k in ("kind", "prompt", "options", "answer", "explanation", "fact") if k in e}, "scene": e["claim_index"]}
                          for e in {(e["kind"], plain(e["prompt"])): e for e in bank}.values()]
        lesson["missing"] = draft.get("missing", [])
        lesson["sets"] = []
        for a, group in enumerate(draft["sets"], 1):
            questions = []
            for b, e in enumerate(group, 1):
                name = f"audio/new-{n}/quiz-{a}-{b}.mp3"
                media[name] = as_mp3(narrate({"language": "en", "voice_id": VOICE_ID, "request_sha256": "", "text": spoken(e)}, engine)[0])
                questions.append({**{k: e[k] for k in ("kind", "prompt", "options", "answer", "explanation") if k in e}, "audio": name})
            lesson["sets"].append(questions)
        lessons.append(lesson)
        print(f"Voice ready: {lesson['title']}")
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "EduCraft-my-lessons.html"
    target.write_text(one_file(lessons, media), "utf-8")
    print(f"Done: {target.name}, {target.stat().st_size / 1e6:.1f} MB")


LESSON_DATA = re.compile(r'(<script id="lesson-data">)window\.FILES=(.*?);\nwindow\.EDUCRAFT\s*=\s*(.*?);?\s*(</script>)', re.S)


def refresh(source, target):
    """Give an older lesson file today's page. Its text, pictures and sound stay as they are."""
    found = LESSON_DATA.search(Path(source).read_text("utf-8"))
    if not found:
        raise ValueError("this is not an EduCraft lesson file")
    files, data = json.loads(found[2]), json.loads(found[3])
    media = {name: base64.b64decode(link.split(",", 1)[1]) for name, link in files.items()}
    Path(target).write_text(one_file(data["lessons"], media), "utf-8")


def revoice(source, target, engine):
    """Read a checked lesson file and let Shosho record every text a grown-up changed or added."""
    from app.builder import as_mp3
    from narrator import VOICE_ID, narrate
    page = Path(source).read_text("utf-8")
    found = LESSON_DATA.search(page)
    if not found:
        raise ValueError("this is not an EduCraft lesson file")
    files, data = json.loads(found[2]), json.loads(found[3])
    made = 0

    def record(name, text):
        nonlocal made
        text = " ".join(str(text or "").split())[:900]
        if not text or name in files or re.search(r"[\u0600-\u06ff]", text):  # Shosho's voice is English
            return
        sound = as_mp3(narrate({"language": "en", "voice_id": VOICE_ID, "request_sha256": "", "text": text}, engine)[0])
        files[name] = f"data:audio/mpeg;base64,{base64.b64encode(sound).decode()}"
        made += 1
    for lesson in data["lessons"][:MAX_LESSONS]:
        for i, scene in enumerate(lesson["scenes"][:12], 1):
            for text, said, sound in (("text", "said", "audio"), ("more", "more_said", "more_audio")):
                if said in scene and not re.search(r"[\u0600-\u06ff]", str(scene.get(text, ""))):
                    files.pop(scene.get(sound), None)  # the old recording lacks the new words
                    del scene[said]
            record(scene["audio"], scene["text"])
            if scene.get("more"):
                scene.setdefault("more_audio", f"audio/{lesson['id']}/more-{i}-new.mp3")
                record(scene["more_audio"], scene["more"])

    def safe(value):
        return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")
    page = page[:found.start()] + f"{found[1]}window.FILES={safe(files)};\nwindow.EDUCRAFT={safe(data)};{found[4]}" + page[found.end():]
    Path(target).write_text(page, "utf-8")
    return made


if __name__ == "__main__":
    {"read": read, "write": write, "draw": draw, "look": look, "build": build}[sys.argv[1]]()
