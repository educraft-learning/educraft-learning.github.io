"""Suggest a lesson from page text with plain rules. No AI, no network.

Everything returned is a suggestion made from the textbook's own sentences.
An adult keeps, edits or removes each item before a child sees it.
"""
import json
import re
from pathlib import Path

HINTS = json.loads((Path(__file__).parent / "hints.json").read_text("utf-8"))
VERBS = set("""is are was were has have had can absorb absorbs carry carries use uses make makes grow grows live lives
lay lays give gives feed feeds crawl crawls walk walks jump jumps pump pumps clean cleans take takes turn turns move
moves revolve revolves reflect reflects spin spins need needs eat eats drink drinks keep keeps help helps blend blends
damage damages send sends protect protects contain contains produce produces become becomes flow flows melt melts
freeze freezes boil boils evaporate evaporates orbit orbits shine shines breathe breathes store stores hold holds
cover covers change changes hide hides swim swims fly flies hunt hunts build builds form forms fall falls rise rises
attract attracts push pushes pull pulls travel travels connect connects digest digests control controls""".split())
PRONOUNS = {"it", "they", "this", "these", "he", "she", "we", "you", "there"}
VAGUE = {"how", "what", "why", "when", "if", "as", "some", "most", "other", "others", "many", "all", "each", "both"}
STOP = set("""the a an of to in on at and or but for with from by as into than then that this their its our your his
her they it is are was were has have had can will not very some most many all each like because so when who which
what where also""".split())
ART = {  # library picture: words that point to it
    "cactus": "cactus desert", "camouflage": "camouflage blend colour color hide lizards surroundings",
    "healthy": "healthy exercise food vegetables drink", "moon": "moon reflects",
    "evening": "venus evening sunset star", "ice": "ice freeze melt",
    "body": "heart lungs liver kidneys blood organs body", "earth": "earth sun daytime nighttime axis day night",
    "planets": "planets planet jupiter saturn mars solar orbit neptune", "states": "solid solids liquid liquids gas water",
    "animals2": "animals mammals reptiles amphibians frogs fur eggs", "plants2": "plants plant roots stem leaves flower soil",
}


def tidy(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"([,;:])(?=[A-Za-z])", r"\1 ", text)
    return re.sub(r"\s+([,.!?;:])", r"\1", text).strip()


def split_text(text: str) -> tuple[list[str], list[str]]:
    """Return complete sentences and the leftovers a person should look at."""
    lines, leftovers = [], []
    for line in filter(None, (part.strip() for part in text.splitlines())):
        letters = re.sub(r"[^A-Za-z]", "", line)
        # A lone word after a finished sentence is usually a picture label or handwriting.
        label = len(line.split()) == 1 and line[-1] not in ".!?" and (not lines or lines[-1][-1] in ".!?")
        if not letters or (letters.isupper() and len(letters) > 1) or label:
            leftovers.append(line)
        else:
            lines.append(line)
    sentences = []
    for part in re.split(r"(?<=[.!?])\s*(?=[A-Z“\"])", tidy(" ".join(lines))):
        good = len(part.split()) >= 3 and part[:1].isupper() and part[-1:] in ".!?"
        (sentences if good else leftovers).append(part)
    return sentences, [item for item in leftovers if item]


def clause(sentence: str, previous: str | None):
    """Split 'The roots absorb water.' into ('The roots', 'absorb water')."""
    if not sentence.endswith("."):
        return None
    words = sentence[:-1].split()
    for i, word in enumerate(words[:6]):
        if i and word.casefold() in VERBS and words[i - 1].casefold() not in PRONOUNS - {"it", "they"} | {"that", "which"}:
            subject, rest = " ".join(words[:i]), " ".join(words[i:])
            if subject.casefold() in {"it", "they"} and previous:
                subject = previous
            first = subject.split()[0].casefold()
            if first in PRONOUNS or first in VAGUE or "," in subject or len(words) - i < 2:
                return None
            return subject, rest
    return None


def key_word(sentence: str, subject: str = "") -> str | None:
    skip = {w.casefold() for w in subject.split() + sentence.split()[:1]}
    words = [w for w in re.findall(r"[A-Za-z]+", sentence) if len(w) > 3 and w.casefold() not in STOP | VERBS | skip]
    return max(reversed(words), key=len) if words else None


def pick_art(text: str) -> str:
    words = re.findall(r"[a-z]+", text.casefold())
    scores = {name: sum(words.count(w) for w in keys.split()) for name, keys in ART.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "hero"


def review_hints(text: str) -> list[dict]:
    """Notes for the educator. The curriculum text itself is never changed."""
    text = text.casefold()
    return [{"note": h["note"], "source": h["source"]} for h in HINTS if all(part in text for part in h["all"])]


def plural(predicate: str) -> bool:
    verb = predicate.split()[0].casefold()
    return verb in {"are", "were", "have"} or (verb not in {"is", "was", "has", "can"} and not verb.endswith("s"))


def shorten(text: str, limit=70) -> str:
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def suggest_lesson(sentences: list[str], title: str = "") -> dict:
    sentences = [tidy(s) for s in sentences if s.strip()]
    if len(sentences) < 2:
        raise ValueError("Keep at least two sentences")
    facts, scenes, subject = [], [], None
    for index, sentence in enumerate(sentences):
        found = clause(sentence, subject)
        if found:
            facts.append((index, *found))
        heading = found[0] if found else None
        same = heading and heading == subject
        pronoun = sentence.split()[0].casefold() in PRONOUNS
        if scenes and (same or pronoun or not heading) and len(scenes[-1]["sentences"]) < 2:
            scenes[-1]["sentences"].append(index)
        else:
            scenes.append({"heading": heading or subject or title or "Discover", "sentences": [index]})
        subject = heading or subject
    while len(scenes) > 12:
        shortest = min(range(len(scenes) - 1), key=lambda i: len(scenes[i]["sentences"]) + len(scenes[i + 1]["sentences"]))
        scenes[shortest]["sentences"] += scenes.pop(shortest + 1)["sentences"]
    where = {i: n for n, scene in enumerate(scenes) for i in scene["sentences"]}
    pairs, used = [], set()
    for index, who, does in sorted(facts, key=lambda f: (f[2].split()[0] in {"is", "are", "has", "have"}, f[0])):
        if who.casefold() not in used and does.casefold() not in {p["match"].casefold() for p in pairs}:
            used.add(who.casefold())
            pairs.append({"term": who, "match": shorten(does), "claim_index": where[index]})
    said = {(who.casefold(), does.casefold()) for _, who, does in facts}
    exercises = []

    def add(kind, index, **fields):
        exercises.append({"kind": kind, "claim_index": where[index], "explanation": sentences[index], **fields})

    for turn, (index, who, does) in enumerate(facts):
        others = []
        for _, other, rest in facts[turn + 1:] + facts[:turn]:
            # "can ..." endings are often true of the other subject as well.
            if (not rest.startswith("can ") and other.casefold() != who.casefold() and plural(rest) == plural(does) and rest not in others
                    and (who.casefold(), rest.casefold()) not in said):
                others.append(rest)
        if others and turn % 2 == 0:
            options = others[:2]
            options.insert(turn // 2 % (len(options) + 1), does)
            add("multiple_choice", index, prompt=f"Choose the right ending: {who} …", options=options, answer=options.index(does))
        elif turn % 4 == 1 or not others:
            add("true_false", index, prompt=f"{who} {does}.", answer=True)
        else:
            add("true_false", index, prompt=f"{who} {others[0]}.", answer=False)
    for index, sentence in enumerate(sentences):
        found = clause(sentence, None)
        word = key_word(sentence, found[0] if found else "")
        if word and sentence.endswith(".") and sentence.split()[0].casefold() not in PRONOUNS and len(re.findall(rf"\b{word}\b", sentence)) == 1:
            add("fill_blank", index, prompt=re.sub(rf"\b{word}\b", "______", sentence), answer=word)
    limited = [e for kind, n in (("multiple_choice", 4), ("true_false", 4), ("fill_blank", 4))
               for e in [x for x in exercises if x["kind"] == kind][:n]]
    subjects = [who for _, who, _ in facts]
    title = title.strip() or (max(subjects, key=subjects.count) if subjects else "My lesson")
    return {"title": title, "art": pick_art(" ".join(sentences)),
            "scenes": [{"heading": s["heading"], "text": " ".join(sentences[i] for i in s["sentences"]),
                        "source": " ".join(sentences[i] for i in s["sentences"])} for s in scenes],
            "pairs": pairs[:5], "exercises": limited, "hints": review_hints(" ".join(sentences))}
