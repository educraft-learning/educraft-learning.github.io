"""Build the six demo lessons. Original text, not copied from a textbook.

Run from the repository root:  python -m app.demos.make_demos
"""
import json
from pathlib import Path

import app  # noqa: F401  (adds prototype/ to the path)
from app.builder import build_lesson
from narrator import load_engine

HERE = Path(__file__).parent


def mc(claim, prompt, options, answer, why):
    return {"kind": "multiple_choice", "claim_index": claim, "prompt": prompt, "options": options, "answer": answer, "explanation": why}


def tf(claim, prompt, answer, why):
    return {"kind": "true_false", "claim_index": claim, "prompt": prompt, "answer": answer, "explanation": why}


def fill(claim, prompt, answer, why):
    return {"kind": "fill_blank", "claim_index": claim, "prompt": prompt, "answer": answer, "explanation": why}


def scene(heading, text, spot):
    return {"heading": heading, "text": text, "spot": spot}


def pairs(*items):
    return [{"term": a, "match": b} for a, b in items]


LESSONS = [
    {"id": "plants", "title": "Plants", "art": "plants", "asker": "khokha", "question": "How does water reach a leaf?",
     "goal": "Name the roots, stem and leaves, and say what each one does.",
     "scenes": [
         scene("Roots", "Look at this thirsty seedling! Under the soil, its roots take in water and minerals. Can you find the roots?", [49, 82]),
         scene("Stem", "Now follow the water up. The stem is like a straw. It carries water from the roots to the leaves, and it holds the plant up.", [49, 53]),
         scene("Leaves", "We made it to the top! Green leaves use sunlight, air and water to make food for the plant.", [29, 24])],
     "pairs": pairs(("Roots", "Take in water"), ("Stem", "Carries water up"), ("Leaves", "Make food using light"), ("Soil", "Where roots grow")),
     "exercises": [
         mc(0, "Which part takes in water from the soil?", ["Stem", "Leaves", "Roots"], 2, "Roots grow in the soil and take in water."),
         mc(1, "What would happen first if the stem were cut?", ["The leaves would get no water", "The roots would turn green", "The soil would dry"], 0, "The stem carries water from the roots to the leaves."),
         tf(2, "Leaves need light to make food.", True, "Green leaves use sunlight, air and water to make food."),
         tf(0, "The roots of this seedling grow above its leaves.", False, "The roots grow down in the soil."),
         mc(2, "You put a plant in a dark cupboard. Why does it get weak?", ["It cannot make enough food", "It drinks too fast", "It has too many roots"], 0, "Without light, leaves cannot make food."),
         fill(1, "The stem carries water from the roots to the ______.", "leaves", "Water travels roots, stem, leaves."),
         fill(0, "Roots take in water and ______.", "minerals", "Minerals are in the soil.")],
     "educator_notes": ["Try it: stand a white flower in coloured water and look again tomorrow."]},
    {"id": "animals", "title": "Animals", "art": "animals", "study_art": "animals2", "asker": "mody", "question": "Who lives at the pond?",
     "goal": "Sort animals into mammals, reptiles and amphibians using clues.",
     "scenes": [
         scene("Mammals", "Meet our friend the puppy. He is a mammal. Mammals have hair or fur, and baby mammals drink their mother's milk.", [38, 66]),
         scene("Amphibians", "Listen, a frog! Frogs are amphibians. Baby frogs live in water. Grown-up frogs can live in water and on land.", [56, 78]),
         scene("Reptiles", "Turtles and lizards are reptiles. Reptiles have dry, scaly skin. Many of them lay eggs on land.", [92, 60])],
     "pairs": pairs(("Mammals", "Babies drink milk"), ("Amphibians", "Start life in water"), ("Reptiles", "Have dry, scaly skin")),
     "exercises": [
         mc(0, "Which clue tells you a puppy is a mammal?", ["It has fur", "It can jump", "It likes water"], 0, "Mammals have hair or fur."),
         mc(1, "Where does a baby frog live?", ["In a nest", "In water", "In a tree"], 1, "Baby frogs, called tadpoles, live in water."),
         tf(2, "A lizard has dry, scaly skin.", True, "Lizards are reptiles, and reptiles have dry, scaly skin."),
         tf(1, "A frog is a mammal.", False, "A frog is an amphibian."),
         mc(2, "An animal has scales and lays eggs on land. What could it be?", ["A turtle", "A puppy", "A cat"], 0, "Those are clues for a reptile, such as a turtle."),
         fill(0, "Baby mammals drink their mother's ______.", "milk", "All mammal mothers make milk."),
         fill(1, "Frogs are ______.", "amphibians", "Amphibians live in water and on land.")],
     "educator_notes": ["Whales and dolphins are mammals with very little hair.", "Some snakes and lizards give birth instead of laying eggs."]},
    {"id": "space", "title": "Outer Space", "art": "space", "asker": "younes", "question": "What makes Saturn sparkle?",
     "goal": "Describe Saturn and tell a planet from a star.",
     "scenes": [
         scene("Saturn", "Look through my telescope! Saturn is a giant planet made mostly of gas. Its golden stripes are bands of cloud.", [52, 72]),
         scene("Rings", "Those bright rings are made of pieces of ice and rock. The ice shines when sunlight hits it.", [88, 24]),
         scene("Planets", "Saturn is one of eight planets. Every planet travels around the Sun on a path called an orbit.", [90, 68])],
     "pairs": pairs(("Rings", "Pieces of ice and rock"), ("Orbit", "A path around the Sun"), ("Saturn", "A giant planet of gas"), ("Stripes", "Bands of cloud")),
     "exercises": [
         mc(1, "What are Saturn's rings made of?", ["Ice and rock", "Gold", "Clouds"], 0, "The rings are pieces of ice and rock."),
         mc(1, "Why do the rings look bright?", ["They are on fire", "Ice shines in sunlight", "They are lamps"], 1, "The ice sends sunlight back to our eyes."),
         tf(2, "Planets travel around the Sun.", True, "Each planet has its own orbit."),
         tf(0, "You could stand on Saturn's hard ground.", False, "Saturn is mostly gas, with no hard ground to stand on."),
         mc(2, "How many planets travel around our Sun?", ["Five", "Eight", "Twenty"], 1, "There are eight planets."),
         fill(2, "The path of a planet is called an ______.", "orbit", "An orbit is a path around the Sun."),
         fill(0, "Saturn is made mostly of ______.", "gas", "Saturn is a gas giant.")],
     "educator_notes": ["The cartoon colours are brighter than a real photo of Saturn."]},
    {"id": "body", "title": "My Body", "art": "body", "asker": "anous", "question": "What works inside you all day?",
     "goal": "Say what the heart and lungs do and how to look after them.",
     "scenes": [
         scene("Heart", "Put your hand on your chest. Can you feel it? Your heart is a strong muscle. It pumps blood all around your body.", [24, 72]),
         scene("Lungs", "Take a big breath. Your two lungs fill with air. They pass oxygen from the air into your blood.", [72, 74]),
         scene("Keep moving", "When you run and play, your heart beats faster. Moving every day helps your heart and lungs stay strong.", [41, 92])],
     "pairs": pairs(("Heart", "Pumps blood"), ("Lungs", "Fill with air"), ("Oxygen", "A gas your body needs"), ("Running", "Makes your heart beat faster")),
     "exercises": [
         mc(0, "What does your heart do?", ["Pumps blood", "Makes food", "Fills with air"], 0, "The heart pumps blood all around the body."),
         mc(1, "Which part fills with air?", ["Heart", "Lungs", "Hands"], 1, "Your lungs fill with air when you breathe in."),
         tf(2, "Your heart beats faster when you run.", True, "Moving muscles need more blood."),
         tf(1, "You have only one lung.", False, "Most people have two lungs."),
         mc(2, "Which one helps your heart stay strong?", ["Sitting all day", "Playing outside", "Staying up late"], 1, "Moving every day helps your heart."),
         fill(0, "The heart is a strong ______.", "muscle", "It squeezes to push blood."),
         fill(1, "Lungs pass ______ from the air into your blood.", "oxygen", "Your body needs oxygen.")],
     "educator_notes": ["Try it: count heartbeats for 30 seconds before and after ten jumps. Let any child who should not exercise count instead."]},
    {"id": "day-and-night", "title": "Day and Night", "art": "earth", "asker": "yoma", "question": "Where does the Sun go at night?",
     "goal": "Explain day and night using the turning Earth.",
     "scenes": [
         scene("The Sun", "The Sun does not go away at night. It is a star that gives us light and heat, and it is always shining.", [20, 50]),
         scene("Earth turns", "Our Earth spins like a slow top. One full turn takes one day. The side facing the Sun has daytime.", [52, 74]),
         scene("The Moon", "The other side is dark, so it has night. We may see the Moon there. It has no light of its own. It reflects sunlight.", [87, 54])],
     "pairs": pairs(("Sun", "A star that gives light"), ("One full turn", "One day"), ("Moon", "Reflects sunlight"), ("Night", "Our side faces away")),
     "exercises": [
         mc(1, "What makes day and night?", ["Earth spins", "The Sun switches off", "Clouds cover the Sun"], 0, "As Earth spins, our side faces the Sun and then turns away."),
         mc(2, "Why does the Moon shine?", ["It is on fire", "It reflects sunlight", "It is a star"], 1, "The Moon has no light of its own."),
         tf(0, "The Sun is still shining when it is night for you.", True, "Your side of Earth is just facing away."),
         tf(1, "Earth takes one year to spin around once.", False, "One spin takes one day."),
         mc(1, "It is daytime for you. What is it on the other side of Earth?", ["Night", "Daytime too", "Always summer"], 0, "The other side faces away from the Sun."),
         fill(1, "One full turn of Earth takes one ______.", "day", "That is about 24 hours."),
         fill(2, "The Moon ______ light from the Sun.", "reflects", "It works a little like a mirror.")],
     "educator_notes": ["The picture is not to scale: the Sun is far bigger and much farther away.", "Never let children look straight at the Sun.", "The Moon can also be seen in the daytime."]},
    {"id": "states-of-matter", "title": "Solid, Liquid, Gas", "art": "states", "asker": "yaso", "question": "How can water change its shape?",
     "goal": "Name three states of water and what makes it change.",
     "scenes": [
         scene("Solid", "This ice cube is a solid. A solid keeps its own shape, even when you move it to another cup.", [21, 80]),
         scene("Liquid", "When ice gets warm, it melts into water. Water is a liquid. It flows, and it takes the shape of its cup.", [48, 80]),
         scene("Gas", "When water gets hot, it can turn into a gas called water vapour. You cannot see it, and it spreads out in the air.", [88, 62])],
     "pairs": pairs(("Solid", "Keeps its own shape"), ("Liquid", "Takes the shape of its cup"), ("Gas", "Spreads out in the air"), ("Melt", "Change from ice to water")),
     "exercises": [
         mc(0, "Which one is a solid?", ["Juice", "A pencil", "Air"], 1, "A pencil keeps its own shape."),
         mc(1, "You leave an ice cube in the sunshine. What happens?", ["It melts", "It gets bigger", "Nothing"], 0, "Heat turns ice into water."),
         tf(1, "Water takes the shape of its cup.", True, "Water is a liquid."),
         tf(2, "Water vapour is a solid.", False, "Water vapour is a gas."),
         mc(1, "You pour juice from a tall cup into a wide bowl. What changes?", ["Its shape", "Its taste", "Its colour"], 0, "A liquid takes the shape of what it is in."),
         fill(1, "Ice ______ when it gets warm.", "melts", "Melting changes a solid into a liquid."),
         fill(0, "A solid keeps its own ______.", "shape", "It does not flow.")],
     "educator_notes": ["The cloud you see above a kettle is tiny water drops. Water vapour itself is invisible.", "Only an adult should heat water."]},
]


def main():
    engine, done = load_engine(), []
    for draft in LESSONS:
        lesson, audio = build_lesson({**draft, "approved_by_adult": True}, engine)
        for item in lesson["scenes"]:
            item["audio"] = f"audio/{draft['id']}/{item['id']}.mp3"
            target = HERE / item["audio"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(audio[item["id"]])
        done.append({**lesson, "id": draft["id"], "origin": "demo"})
    (HERE / "lessons.json").write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"Built {len(done)} lessons")


if __name__ == "__main__":
    main()
