"""Local learning from the adult's work. Nothing leaves the computer and no model is retrained.

* Corrections: a misread word fixed once is suggested the next time it appears.
* Ratings: stars and a problem type for each lesson, to decide what to improve.
"""
import json
import re
from datetime import date

COMPONENTS = ("content", "art", "audio", "games", "quiz", "print", "layout")


class Memory:
    def __init__(self, folder):
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / "corrections.json"
        self.ratings = folder / "ratings.jsonl"
        self.data = json.loads(self.path.read_text("utf-8")) if self.path.exists() else {"fixes": {}, "known": []}

    def learn(self, before: str, after: str):
        old, new = before.split(), after.split()
        known = set(self.data["known"]) | {w.strip(".,!?;:").casefold() for w in new}
        self.data["known"] = sorted(known)
        if len(old) == len(new):
            for a, b in zip(old, new):
                if a != b:
                    self.data["fixes"][a] = b
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), "utf-8")

    def suggest(self, line: str) -> str:
        known = set(self.data["known"])

        def fix(match):
            word = match.group()
            return word if word.strip(".,!?;:").casefold() in known else self.data["fixes"].get(word, word)
        return re.sub(r"\S+", fix, line)

    def rate(self, lesson_id: str, stars: int, component: str):
        if type(stars) is not int or not 1 <= stars <= 5 or component not in COMPONENTS:
            raise ValueError("Choose 1 to 5 stars and a listed part")
        with self.ratings.open("a", encoding="utf-8") as out:
            out.write(json.dumps({"lesson": lesson_id, "stars": stars, "component": component,
                                  "day": date.today().isoformat()}) + "\n")

    def summary(self) -> dict:
        totals = {}
        for line in self.ratings.read_text("utf-8").splitlines() if self.ratings.exists() else []:
            r = json.loads(line)
            totals.setdefault(r["lesson"], []).append(r["stars"])
        return {k: {"count": len(v), "average": round(sum(v) / len(v), 1)} for k, v in totals.items()}

    def forget_lesson(self, lesson_id: str):
        if self.ratings.exists():
            keep = [x for x in self.ratings.read_text("utf-8").splitlines() if json.loads(x)["lesson"] != lesson_id]
            self.ratings.write_text("".join(x + "\n" for x in keep), "utf-8")
