"""Build the six demo lessons. Original text, not copied from a textbook.

Run from the repository root:  python -m app.demos.make_demos
"""
import json
import re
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


def scene(heading, text, art):
    return {"heading": heading, "text": text, "art": art}


def pairs(*items):
    return [{"term": a, "match": b} for a, b in items]


LESSONS = [
    {"id": "plants", "title": "Plants", "art": "plants", "asker": "khokha", "question": "How does water reach a leaf?",
     "goal": "Name the roots, stem and leaves, and say what each one does.",
     "scenes": [
         scene("Alive and growing", "Hello, friend! This tomato plant is alive, just like you. It drinks, it grows, and it makes tasty tomatoes.", "demo-plants-1"),
         scene("Thirsty roots", "Roots hide under the ground. When we water a plant, its roots drink the water. Roots also hold the plant in place.", "demo-plants-2"),
         scene("The stem", "The stem stands on top of the roots. It lifts water up to every leaf, a bit like a drinking straw.", "demo-plants-3"),
         scene("Leaf kitchen", "Leaves are the kitchen of the plant. They use sunlight, air and water to cook up food.", "plants2"),
         scene("Tree or bush?", "A tree is tall and has one thick trunk. A bush is short and has many thin stems.", "demo-plants-5")],
     "pairs": pairs(("Roots", "Drink water underground"), ("Stem", "Lifts water to the leaves"), ("Leaves", "Make food with sunlight"), ("Trunk", "The thick stem of a tree"), ("Bush", "Short, with many stems")),
     "exercises": [
         mc(1, "Which part drinks water under the ground?", ["Stem", "Leaves", "Roots"], 2, "Roots hide under the ground and drink water."),
         mc(2, "What does the stem do?", ["Lifts water to the leaves", "Hides in the soil", "Makes seeds fly"], 0, "The stem lifts water up to every leaf."),
         mc(3, "What do leaves need to make food?", ["Sand and stones", "Sunlight, air and water", "Milk and sugar"], 1, "Leaves use sunlight, air and water."),
         tf(4, "A bush is shorter than a tall tree.", True, "A bush is short and has many thin stems."),
         tf(1, "Roots grow at the top of the plant.", False, "Roots hide under the ground."),
         mc(3, "You put a plant in a dark cupboard. Why does it get weak?", ["It has too many roots", "It cannot make enough food", "It drinks too fast"], 1, "Without light, leaves cannot make food."),
         mc(2, "What would happen first if the stem were cut?", ["The soil would dry", "The roots would turn green", "The leaves would get no water"], 2, "The stem lifts water up to every leaf."),
         mc(4, "What do we call the thick stem of a tree?", ["A trunk", "A root", "A leaf"], 0, "A tree has one thick trunk."),
         tf(0, "A tomato plant is alive.", True, "It drinks, grows and makes tomatoes."),
         tf(3, "Leaves make food at night in the dark.", False, "Leaves need sunlight to make food."),
         mc(1, "What else do roots do?", ["Hold the plant in place", "Catch butterflies", "Make shade"], 0, "Roots also hold the plant in place."),
         mc(0, "Which one is alive?", ["A stone", "A tomato plant", "A chair"], 1, "A plant drinks and grows."),
         mc(4, "Which plant is short and has many thin stems?", ["A tree", "A bush", "A leaf"], 1, "A bush is short and has many thin stems."),
         mc(3, "Which part is the kitchen of the plant?", ["The leaves", "The roots", "The trunk"], 0, "Leaves cook up food for the plant."),
         tf(2, "The stem works a bit like a drinking straw.", True, "It lifts water up to every leaf."),
         mc(1, "The wind blows hard. Which part holds the plant in place?", ["The leaves", "The tomatoes", "The roots"], 2, "Roots hold the plant in place."),
         tf(4, "A tree has many thin trunks and is very short.", False, "A tree is tall and has one thick trunk."),
         mc(2, "Water goes up a plant. Which way does it go?", ["Leaves, stem, roots", "Roots, stem, leaves", "Stem, roots, leaves"], 1, "Roots drink it, and the stem lifts it to the leaves."),
         fill(2, "The stem lifts ______ up to every leaf.", "water", "It works a bit like a drinking straw."),
         fill(1, "Roots hide under the ______.", "ground", "We cannot see most roots."),
         fill(4, "A tree has one thick ______.", "trunk", "The trunk is the stem of a tree."),
         fill(3, "Leaves use sunlight, air and water to make ______.", "food", "Leaves are the kitchen of the plant.")],
     "educator_notes": ["Try it: stand a white flower in coloured water and look again tomorrow."]},
    {"id": "animals", "title": "Animals", "art": "animals", "asker": "mody", "question": "Why is a dolphin not a fish?",
     "goal": "Sort animals into mammals, reptiles and amphibians using clues.",
     "scenes": [
         scene("Mammals", "A puppy and a dolphin are both mammals! They breathe air, and their babies drink milk from their mother.", "demo-animals-1"),
         scene("Reptiles", "Say hello to the tortoise. She is a reptile. Reptiles have dry skin with scales, and many of them lay eggs on land.", "demo-animals-2"),
         scene("Amphibians", "Frogs are amphibians. A baby frog is a tadpole and swims in water. When it grows up, it can live on land too.", "demo-animals-3"),
         scene("Frog skin", "A frog's skin is soft and damp. It has no fur and no scales. Its long back legs are great for jumping!", "demo-animals-4"),
         scene("Hide and seek", "Can you find both hiders? Some animals have the same colours as the place they live in. This is called camouflage.", "camouflage")],
     "pairs": pairs(("Mammals", "Babies drink milk"), ("Reptiles", "Dry skin with scales"), ("Tadpole", "A baby frog"), ("Camouflage", "Colours that help hiding")),
     "exercises": [
         mc(0, "Which clue tells you a dolphin is a mammal?", ["It lives in water", "Its babies drink milk", "It can swim fast"], 1, "Mammal babies drink milk from their mother."),
         mc(1, "What is a tortoise?", ["A mammal", "An amphibian", "A reptile"], 2, "A tortoise has dry skin with scales, like other reptiles."),
         mc(2, "Where does a tadpole live?", ["In water", "In a tree", "In a nest"], 0, "A baby frog swims in water."),
         tf(3, "A frog has fur.", False, "A frog has soft, damp skin with no fur."),
         tf(0, "Dolphins breathe air.", True, "Dolphins are mammals, and they come up to breathe."),
         mc(4, "Why is camouflage useful?", ["It helps an animal hide", "It makes an animal loud", "It keeps an animal full"], 0, "The colours match the place the animal lives in."),
         mc(3, "What are a frog's long back legs good for?", ["Digging", "Jumping", "Flying"], 1, "Long back legs are great for jumping."),
         tf(1, "Many reptiles lay eggs on land.", True, "Tortoises, for example, lay their eggs on land."),
         tf(2, "A puppy is a baby frog.", False, "A baby frog is called a tadpole."),
         mc(4, "A white fox lives in the snow. What helps it hide?", ["Its long tail", "Its white fur", "Its loud voice"], 1, "Its colour matches the snow."),
         mc(1, "An animal has scales and lays eggs on land. What could it be?", ["A lizard", "A puppy", "A dolphin"], 0, "Those are clues for a reptile."),
         mc(2, "Which animal can live in water and on land?", ["A dolphin", "A puppy", "A grown-up frog"], 2, "Grown-up frogs can live on land too."),
         mc(0, "Which two animals are both mammals?", ["A frog and a tortoise", "A tadpole and a lizard", "A puppy and a dolphin"], 2, "Their babies drink milk from their mother."),
         mc(3, "How does a frog's skin feel?", ["Soft and damp", "Dry with scales", "Furry"], 0, "A frog's skin is soft and damp."),
         tf(4, "Camouflage makes an animal easy to see.", False, "Camouflage helps an animal hide."),
         mc(1, "What covers a reptile's skin?", ["Fur", "Scales", "Feathers"], 1, "Reptiles have dry skin with scales."),
         tf(2, "A tadpole grows up to be a frog.", True, "A tadpole is a baby frog."),
         mc(4, "A green lizard wants to hide. Where is the best place?", ["On white snow", "On a red flower", "On green leaves"], 2, "Its colour matches the leaves."),
         fill(0, "Baby mammals drink ______ from their mother.", "milk", "All mammal mothers make milk."),
         fill(2, "A baby frog is called a ______.", "tadpole", "It swims in water."),
         fill(1, "Reptiles have dry skin with ______.", "scales", "Tortoises and lizards are reptiles."),
         fill(3, "A frog's skin is soft and ______.", "damp", "It has no fur and no scales.")],
     "educator_notes": ["Some snakes and lizards give birth instead of laying eggs.", "Watch wild animals from a distance and do not touch them."]},
    {"id": "day-and-night", "title": "Day and Night", "art": "earth", "asker": "yoma", "question": "Where does the Sun go at night?",
     "goal": "Explain day and night using the turning Earth.",
     "scenes": [
         scene("Our star", "The Sun is a star. It sends light and warmth to Earth all the time. It is very bright, so never look straight at it.", "demo-day-1"),
         scene("Earth turns", "Our Earth turns like a slow spinning top. One full turn takes one day.", "earth"),
         scene("Daytime", "Good morning! Our side of Earth is turned to the Sun now. The sky is bright, so we have daytime.", "demo-day-3"),
         scene("Night", "Now our side has turned away from the Sun. The sky is dark, so it is night. The Sun is shining on the other side!", "demo-day-4"),
         scene("The Moon", "The Moon has no light of its own. Sunlight bounces off it and comes to our eyes. That is why it glows.", "moon")],
     "pairs": pairs(("Sun", "A star that sends light"), ("One full turn", "Takes one day"), ("Daytime", "Our side is turned to the Sun"), ("Night", "Our side is turned away"), ("Moon", "Sunlight bounces off it")),
     "exercises": [
         mc(1, "What makes day and night?", ["Clouds cover the Sun", "The Sun switches off", "Earth turns"], 2, "As Earth turns, our side faces the Sun and then turns away."),
         mc(0, "What is the Sun?", ["A star", "A planet", "A lamp"], 0, "The Sun is a star."),
         mc(4, "Why does the Moon glow?", ["It is on fire", "Sunlight bounces off it", "It is a star"], 1, "The Moon has no light of its own."),
         tf(3, "The Sun is still shining when it is night for you.", True, "It is shining on the other side of Earth."),
         tf(1, "Earth takes one year to turn around once.", False, "One full turn takes one day."),
         mc(3, "It is daytime for you. What is it on the other side of Earth?", ["Night", "Daytime too", "Always summer"], 0, "The other side is turned away from the Sun."),
         mc(1, "How long is one full turn of Earth?", ["One hour", "One day", "One year"], 1, "One full turn takes one day."),
         mc(2, "Our side of Earth is turned to the Sun. What time is it?", ["Night", "Midnight", "Daytime"], 2, "The sky is bright, so we have daytime."),
         tf(4, "The Moon makes its own light.", False, "Sunlight bounces off the Moon."),
         tf(0, "We should never look straight at the Sun.", True, "It is so bright that it can hurt our eyes."),
         mc(0, "What does the Sun send to Earth?", ["Rain and snow", "Light and warmth", "Wind"], 1, "It sends light and warmth all the time."),
         mc(3, "Where is the Sun when it is night for us?", ["Shining on the other side of Earth", "Sleeping", "Inside the Moon"], 0, "Our side has turned away from it."),
         mc(1, "What does Earth turn like?", ["A spinning top", "A swing", "A slide"], 0, "Earth turns like a slow spinning top."),
         mc(3, "Why is the sky dark at night?", ["The Moon covers the sky", "Our side has turned away from the Sun", "The Sun is tired"], 1, "The Sun is shining on the other side."),
         tf(2, "In the daytime our side of Earth is turned to the Sun.", True, "That is why the sky is bright."),
         mc(4, "Where does the Moon's glow come from?", ["Street lamps", "A fire inside the Moon", "The Sun"], 2, "Sunlight bounces off the Moon."),
         tf(0, "The Sun is a planet.", False, "The Sun is a star."),
         mc(1, "What if Earth stopped turning? What would our side stop having?", ["A new day and night every day", "A Moon", "A sky"], 0, "Day and night come from the turning Earth."),
         fill(1, "One full turn of Earth takes one ______.", "day", "That is about 24 hours."),
         fill(0, "The Sun is a ______.", "star", "It is the nearest star to us."),
         fill(4, "The Moon has no ______ of its own.", "light", "Sunlight bounces off it."),
         fill(3, "At night, our side of Earth has turned away from the ______.", "Sun", "The Sun is shining on the other side.")],
     "educator_notes": ["The pictures are not to scale: the Sun is far bigger and much farther away.", "Never let children look straight at the Sun.", "The Moon can also be seen in the daytime."]},
    {"id": "states-of-matter", "title": "Solid, Liquid, Gas", "art": "states", "asker": "yaso", "question": "How can water change its shape?",
     "goal": "Name three states of matter and what makes water change.",
     "scenes": [
         scene("Solid", "Knock, knock! My desk, my pencil and my green book are solids. A solid keeps its own shape.", "demo-matter-1"),
         scene("Liquid", "Watch me pour! Water is a liquid. It flows, and it takes the shape of the bowl.", "demo-matter-2"),
         scene("Gas", "Air is a gas. I blow air into my balloon and it grows. The air spreads out and fills the whole balloon.", "demo-matter-3"),
         scene("Freezing", "Brr! When water gets very cold, it freezes. The liquid turns into a solid called ice.", "demo-matter-4"),
         scene("Melting", "Look, my ice cubes are getting warm. They melt! The solid turns back into liquid water.", "demo-matter-5"),
         scene("Drying up", "Splash! By tomorrow this puddle will be gone. The water slowly turns into a gas we cannot see, and it goes into the air.", "demo-matter-6")],
     "pairs": pairs(("Solid", "Keeps its own shape"), ("Liquid", "Flows into the shape of the bowl"), ("Gas", "Spreads out and fills a balloon"), ("Freeze", "Water turns into ice"), ("Melt", "Ice turns into water")),
     "exercises": [
         mc(0, "Which one is a solid?", ["Juice", "A pencil", "Air"], 1, "A pencil keeps its own shape."),
         mc(1, "You pour juice from a tall cup into a wide bowl. What changes?", ["Its shape", "Its taste", "Its colour"], 0, "A liquid takes the shape of the bowl."),
         mc(4, "You leave an ice cube in a warm room. What happens?", ["Nothing", "It gets bigger", "It melts"], 2, "Warm ice turns into liquid water."),
         tf(2, "Air is a gas.", True, "Air spreads out and fills the whole balloon."),
         tf(3, "Water turns into a gas when it freezes.", False, "Water that freezes turns into solid ice."),
         mc(5, "Where does the water of a puddle go when it dries?", ["Into the air", "Into the Moon", "Into the trees only"], 0, "It turns into a gas we cannot see and goes into the air."),
         mc(2, "What is inside a balloon that you blow up?", ["Water", "Air", "Sand"], 1, "You blow air into it, and air is a gas."),
         mc(3, "What do we call frozen water?", ["Steam", "Juice", "Ice"], 2, "Ice is solid water."),
         tf(1, "A liquid keeps its own shape.", False, "A liquid takes the shape of the bowl."),
         tf(4, "Ice turns into liquid water when it melts.", True, "Melting turns a solid into a liquid."),
         mc(0, "What does a solid do?", ["It keeps its own shape", "It flows", "It floats away"], 0, "A solid keeps its own shape."),
         mc(3, "How can you turn water into ice?", ["Shake it", "Make it very cold", "Leave it in the sun"], 1, "Very cold water freezes."),
         mc(1, "Which one is a liquid?", ["A stone", "Water", "Air"], 1, "Water flows."),
         mc(4, "What turns ice back into water?", ["Getting warm", "Getting colder", "Staying in the dark"], 0, "Warm ice melts."),
         tf(0, "A desk is a gas.", False, "A desk is a solid. It keeps its own shape."),
         mc(5, "A puddle is gone the next day. What did the water turn into?", ["Ice", "Sand", "A gas we cannot see"], 2, "The gas goes into the air."),
         tf(3, "Ice is a solid.", True, "Water freezes into a solid called ice."),
         mc(2, "Why does a balloon get bigger when you blow?", ["The balloon is hungry", "Air fills it", "Water fills it"], 1, "Air spreads out and fills the whole balloon."),
         fill(4, "Ice ______ when it gets warm.", "melts", "Melting changes a solid into a liquid."),
         fill(0, "A solid keeps its own ______.", "shape", "A desk and a pencil are solids."),
         fill(1, "Water is a ______.", "liquid", "It flows."),
         fill(2, "Air is a ______.", "gas", "It spreads out and fills the balloon.")],
     "educator_notes": ["Ice cubes can stick to dry skin for a moment: let a child hold them only briefly.", "Balloons and broken balloon pieces are not safe for very young children."]},
    {"id": "body", "title": "My Body", "art": "body", "asker": "anous", "question": "What works inside you all day?",
     "goal": "Say what the heart, lungs, liver and kidneys do, and how to look after them.",
     "scenes": [
         scene("Heart", "Meet the heart! It is a strong muscle that never stops working. It pushes blood to every part of you.", "demo-body-1"),
         scene("Lungs", "Take a big breath with me. Your two lungs fill with air. They pass oxygen from the air into your blood.", "demo-body-2"),
         scene("Liver", "High five, liver! This big helper cleans your blood and stores energy for later.", "demo-body-3"),
         scene("Kidneys", "These two friends are the kidneys. They take waste and extra water out of the blood. That is how your body makes urine.", "demo-body-4"),
         scene("Look after them", "Your body loves healthy food, water, sleep and play. Look after it every day!", "healthy")],
     "pairs": pairs(("Heart", "Pushes blood around"), ("Lungs", "Fill with air"), ("Liver", "Stores energy for later"), ("Kidneys", "Make urine"), ("Oxygen", "Goes from air to blood")),
     "exercises": [
         mc(0, "What does your heart do?", ["Makes food", "Pushes blood around", "Fills with air"], 1, "The heart pushes blood to every part of you."),
         mc(1, "Which part fills with air?", ["Lungs", "Heart", "Liver"], 0, "Your two lungs fill with air."),
         mc(3, "What do kidneys take out of the blood?", ["Air", "Bones", "Waste and extra water"], 2, "That is how your body makes urine."),
         tf(1, "You have two lungs.", True, "Most people have two lungs."),
         tf(0, "Your heart stops when you sleep.", False, "The heart never stops working."),
         mc(4, "Which one helps your body stay healthy?", ["Playing outside", "Never sleeping", "Only eating sweets"], 0, "Your body loves healthy food, water, sleep and play."),
         mc(2, "What does the liver store for later?", ["Water", "Energy", "Air"], 1, "The liver stores energy."),
         mc(0, "What is the heart?", ["A bone", "A tooth", "A strong muscle"], 2, "It squeezes to push blood."),
         tf(3, "Kidneys help your body make urine.", True, "They take waste and extra water out of the blood."),
         tf(2, "The liver helps you see.", False, "The liver cleans your blood and stores energy."),
         mc(1, "What do lungs pass into your blood?", ["Oxygen", "Milk", "Sand"], 0, "They pass oxygen from the air into your blood."),
         mc(4, "What should you drink when you are thirsty?", ["Paint", "Water", "Sea water"], 1, "Your body loves water."),
         mc(3, "How many kidneys are in the picture?", ["Two", "Four", "Six"], 0, "Most people have two kidneys."),
         mc(1, "What do your lungs fill with when you breathe in?", ["Water", "Air", "Food"], 1, "Your two lungs fill with air."),
         tf(2, "The liver cleans your blood.", True, "It also stores energy for later."),
         mc(0, "What does the heart push to every part of you?", ["Air", "Food", "Blood"], 2, "The heart pushes blood."),
         tf(4, "Sleep is bad for your body.", False, "Your body loves healthy food, water, sleep and play."),
         mc(4, "Which snack is best for your body?", ["Fresh vegetables", "Only sweets", "Only crisps"], 0, "Your body loves healthy food."),
         fill(0, "The heart is a strong ______.", "muscle", "It never stops working."),
         fill(1, "Lungs pass ______ from the air into your blood.", "oxygen", "Your body needs oxygen."),
         fill(3, "Kidneys take ______ and extra water out of the blood.", "waste", "That is how your body makes urine."),
         fill(2, "The liver cleans your ______.", "blood", "It also stores energy.")],
     "educator_notes": ["The organs are drawn as cartoon friends, not as they really look.", "Try it: count heartbeats for 30 seconds before and after ten jumps. Let any child who should not exercise count instead."]},
    {"id": "space", "title": "Outer Space", "art": "space", "asker": "younes", "question": "What are Saturn's rings made of?",
     "goal": "Describe Saturn, name an orbit and tell a planet from a star.",
     "scenes": [
         scene("Saturn", "Wow, a giant planet! This is Saturn. It is made mostly of gas, so there is no hard ground to stand on.", "demo-space-3"),
         scene("Shiny rings", "Saturn's rings are pieces of ice and rock. Some are tiny, and some are as big as a house.", "space"),
         scene("Eight planets", "Eight planets go around our Sun. The path of a planet is called an orbit.", "planets"),
         scene("Venus at sunset", "Can you see that bright dot? It looks like a star, but it is the planet Venus. We can often see it after sunset.", "evening")],
     "pairs": pairs(("Saturn", "A giant planet of gas"), ("Rings", "Pieces of ice and rock"), ("Orbit", "The path of a planet"), ("Venus", "A bright dot after sunset")),
     "exercises": [
         mc(1, "What are Saturn's rings made of?", ["Gold", "Ice and rock", "Clouds"], 1, "The rings are pieces of ice and rock."),
         mc(2, "How many planets go around our Sun?", ["Eight", "Five", "Twenty"], 0, "Eight planets go around our Sun."),
         mc(3, "Which planet can look like a bright star after sunset?", ["Saturn", "Earth", "Venus"], 2, "Venus is a planet that looks like a star."),
         tf(0, "You could stand on Saturn's hard ground.", False, "Saturn is made mostly of gas."),
         tf(2, "Planets go around the Sun.", True, "Each planet has its own orbit."),
         mc(2, "What do we call the path of a planet?", ["A ring", "An orbit", "A road"], 1, "The path of a planet is called an orbit."),
         mc(0, "What is Saturn made of, mostly?", ["Gas", "Wood", "Ice cream"], 0, "Saturn is a giant planet of gas."),
         mc(1, "How big are the pieces in Saturn's rings?", ["All as big as Earth", "All too big to count", "Some tiny, some as big as a house"], 2, "Some are tiny, and some are as big as a house."),
         tf(3, "Venus is a star.", False, "Venus looks like a star, but it is a planet."),
         tf(1, "There is ice in Saturn's rings.", True, "The rings are pieces of ice and rock."),
         mc(3, "When can we often see Venus?", ["At noon", "After sunset", "Never"], 1, "We can often see it after sunset."),
         mc(0, "Why can nobody stand on Saturn?", ["It has no hard ground", "It is too small", "It is made of glass"], 0, "It is made mostly of gas."),
         mc(3, "What is that bright dot in the sunset picture?", ["A rocket", "Venus", "The Sun"], 1, "It looks like a star, but it is the planet Venus."),
         mc(2, "What do the planets go around?", ["The Sun", "The Moon", "Saturn"], 0, "Eight planets go around our Sun."),
         tf(0, "Saturn is a giant planet.", True, "It is made mostly of gas."),
         mc(1, "Which planet has these big shiny rings?", ["Venus", "Earth", "Saturn"], 2, "Saturn's rings are pieces of ice and rock."),
         tf(2, "An orbit is a kind of star.", False, "An orbit is the path of a planet."),
         mc(1, "A piece of Saturn's rings can be as big as what?", ["The Sun", "A house", "Saturn"], 1, "Some are tiny, and some are as big as a house."),
         fill(2, "The path of a planet is called an ______.", "orbit", "Each planet has its own orbit."),
         fill(0, "Saturn is made mostly of ______.", "gas", "Saturn is a gas giant."),
         fill(1, "Saturn's rings are pieces of ______ and rock.", "ice", "The ice makes them shine."),
         fill(3, "Venus looks like a star, but it is a ______.", "planet", "We can often see it after sunset.")],
     "educator_notes": ["The pictures are not to scale, and the cartoon colours are brighter than a real photo.", "Venus can also be seen before sunrise at some times of the year."]},
]


def main():
    from factory.factory import spoken
    from narrator import VOICE_ID, narrate

    from app.builder import as_mp3
    engine, done = load_engine(), []
    for draft in LESSONS:
        lesson, audio = build_lesson({**draft, "approved_by_adult": True}, engine)
        folder = HERE / "audio" / draft["id"]
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.mp3"):
            old.unlink()
        for item, source in zip(lesson["scenes"], draft["scenes"]):
            item.update(audio=f"audio/{draft['id']}/{item['id']}.mp3", art=source["art"])
            (HERE / item["audio"]).write_bytes(audio[item["id"]])
        quiz = [{**{k: e[k] for k in ("kind", "prompt", "options", "answer", "explanation") if k in e}} for e in draft["exercises"] if e["kind"] != "fill_blank"]
        for n, question in enumerate(quiz, 1):
            question["audio"] = f"audio/{draft['id']}/quiz-{n:02}.mp3"
            request = {"language": "en", "voice_id": VOICE_ID, "request_sha256": "", "text": spoken(question)}
            (HERE / question["audio"]).write_bytes(as_mp3(narrate(request, engine)[0]))
        lesson.update(id=draft["id"], origin="demo", sheet_art=draft["art"], art=draft["scenes"][0]["art"], study_art=draft["scenes"][0]["art"],
                      sets=[quiz[i:i + 6] for i in range(0, len(quiz), 6)],
                      bank=[{**{k: e[k] for k in ("kind", "prompt", "options", "answer", "explanation") if k in e}, "scene": e["claim_index"], "fact": e["claim_index"]}
                            for e in draft["exercises"]],
                      sentences=[x for scene_ in draft["scenes"] for x in re.split(r"(?<=[.!?])\s+", scene_["text"]) if 5 <= len(x.split()) <= 14 and x.endswith(".")])
        done.append(lesson)
    (HERE / "lessons.json").write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"Built {len(done)} lessons")


if __name__ == "__main__":
    main()
