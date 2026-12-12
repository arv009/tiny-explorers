"""Game content and question builders for Tiny Explorers (no Streamlit here).

Every question is a dict:
    id:       unique id for this question
    prompt:   big text shown to the child
    speak:    what the voice reads out loud
    answer:   the label of the right button (None for tracing)
    choices:  button labels
    art:      {label: {"photo": path} | {"shape": name} | {"dot": "#hex"}}
              buttons without art show their label as big text (letters, numbers)
    reveal:   text shown after a right answer
    picture_photo: optional big photo under the prompt
    count:    optional {"n": 3, "photo": path} - photos to count
    trace:    optional {"kind": "path"|"glyph", "target": ..., "level": n}
Photo paths are relative to the static/ folder.
"""

import random
import uuid

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

# (name, sound) - easiest first. Photos: static/animals/<name>.jpg
ANIMALS = [
    ("dog", "Woof woof"), ("cat", "Meow"), ("cow", "Moo"), ("duck", "Quack quack"),
    ("pig", "Oink oink"), ("sheep", "Baa"), ("horse", "Neigh"), ("chicken", "Cluck cluck"),
    ("lion", "Roar"), ("frog", "Ribbit"), ("bee", "Buzz"), ("snake", "Hiss"),
    ("owl", "Hoo hoo"), ("monkey", "Ooh ooh ah ah"), ("bear", "Grrrr"), ("mouse", "Squeak"),
]

# (color, paint color, [(thing, photo, "is"/"are")])
COLORS = [
    ("red", "#e63946", [("strawberry", "colors/strawberry.jpg", "is"), ("tomato", "colors/tomato.jpg", "is")]),
    ("blue", "#1d6fe0", [("blueberries", "colors/blueberries.jpg", "are"), ("bird", "colors/bird.jpg", "is")]),
    ("yellow", "#ffd60a", [("sunflower", "colors/sunflower.jpg", "is"), ("school bus", "colors/schoolbus.jpg", "is")]),
    ("green", "#2bb24c", [("broccoli", "colors/broccoli.jpg", "is"), ("frog", "colors/frog.jpg", "is")]),
    ("orange", "#ff8c1a", [("orange", "colors/orange.jpg", "is"), ("pumpkin", "colors/pumpkin.jpg", "is")]),
    ("purple", "#8e44ad", [("eggplant", "colors/eggplant.jpg", "is"), ("cabbage", "colors/cabbage.jpg", "is")]),
    ("brown", "#8b5a2b", [("teddy bear", "colors/teddybear.jpg", "is"), ("cookie", "colors/cookie.jpg", "is")]),
    ("white", "#ffffff", [("snowman", "colors/snowman.jpg", "is"), ("swan", "colors/swan.jpg", "is")]),
    ("black", "#222222", [("cat", "colors/cat.jpg", "is"), ("crow", "colors/crow.jpg", "is")]),
]

# Drawn shapes (see SHAPE_SVG in app.py)
SHAPES = ["circle", "square", "triangle", "star", "heart", "diamond", "moon"]

# (name, find question, use question, fact) - easiest first. Photos: static/objects/<name>.jpg
OBJECTS = [
    ("ball", "Where is the ball?", "Which one do we kick and throw?", "We play with a ball!"),
    ("cup", "Where is the cup?", "Which one do we drink from?", "We drink from a cup!"),
    ("shoes", "Where are the shoes?", "Which ones go on our feet?", "Shoes go on our feet!"),
    ("hat", "Where is the hat?", "Which one goes on our head?", "A hat goes on our head!"),
    ("spoon", "Where is the spoon?", "Which one do we eat with?", "We eat with a spoon!"),
    ("book", "Where is the book?", "Which one do we read?", "We read a book!"),
    ("car", "Where is the car?", "Which one do we ride in?", "We ride in a car!"),
    ("chair", "Where is the chair?", "Which one do we sit on?", "We sit on a chair!"),
    ("bed", "Where is the bed?", "Which one do we sleep in?", "We sleep in a bed!"),
    ("toothbrush", "Where is the toothbrush?", "Which one do we brush our teeth with?",
     "We brush our teeth with a toothbrush!"),
    ("umbrella", "Where is the umbrella?", "Which one keeps us dry in the rain?",
     "An umbrella keeps us dry!"),
    ("clock", "Where is the clock?", "Which one tells us the time?", "A clock tells the time!"),
]

ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

# letter -> (word, photo) for "starts with" questions
LETTER_WORDS = {
    "A": ("apple", "letters/apple.jpg"), "B": ("ball", "objects/ball.jpg"),
    "C": ("cat", "animals/cat.jpg"), "D": ("dog", "animals/dog.jpg"),
    "F": ("frog", "animals/frog.jpg"), "H": ("hat", "objects/hat.jpg"),
    "L": ("lion", "animals/lion.jpg"), "M": ("mouse", "animals/mouse.jpg"),
    "O": ("orange", "colors/orange.jpg"), "P": ("pig", "animals/pig.jpg"),
    "S": ("sheep", "animals/sheep.jpg"), "T": ("tomato", "colors/tomato.jpg"),
    "U": ("umbrella", "objects/umbrella.jpg"), "Z": ("zebra", "letters/zebra.jpg"),
}

# Things to count: (photo of ONE thing, one, many)
COUNT_THINGS = [
    ("colors/strawberry.jpg", "strawberry", "strawberries"),
    ("colors/sunflower.jpg", "sunflower", "sunflowers"),
    ("colors/teddybear.jpg", "teddy bear", "teddy bears"),
    ("animals/frog.jpg", "frog", "frogs"),
    ("animals/bee.jpg", "bee", "bees"),
    ("animals/owl.jpg", "owl", "owls"),
    ("objects/ball.jpg", "ball", "balls"),
    ("objects/car.jpg", "car", "cars"),
]

# Tracing lines and shapes: (key, how we say it) - drawn by the tracing canvas
TRACE_PATHS = [
    ("down", "a line going down"), ("across", "a line going across"),
    ("slant", "a slanted line"), ("circle", "a circle"), ("zigzag", "a zigzag"),
    ("square", "a square"), ("wave", "a wavy line"), ("triangle", "a triangle"),
    ("star", "a star"), ("heart", "a heart"),
]

PRAISE = ["Great job!", "Yay! You did it!", "Super!", "Awesome!", "Wonderful!", "You're so smart!"]
GOOD_JOB = "Good job!"
TRY_AGAIN = "Oops! Try again!"
CHAMPION = "Wow! You're a champion!"


def level_up_phrase(level):
    return f"Hooray! You reached level {level}!"


# Menu: what the child taps
CATEGORIES = {
    "animals": "Animals",
    "colors": "Colors",
    "shapes": "Shapes",
    "objects": "Objects",
    "letters": "Letters",
    "numbers": "Numbers",
    "tracing": "Tracing",
}
# Tracing has three sets, each with its own level
TRACE_SETS = {
    "trace_lines": "Lines & Shapes",
    "trace_numbers": "Numbers",
    "trace_letters": "Letters",
}
GAMES = [c for c in CATEGORIES if c != "tracing"] + list(TRACE_SETS)

MAX_LEVEL = 5
STARS_TO_LEVEL_UP = 5
# How many answer buttons to show at each level
CHOICES_PER_LEVEL = {1: 2, 2: 3, 3: 3, 4: 4, 5: 6}

LEVEL_INFO = {
    "animals": {1: "Find the animal", 2: "More animals", 3: "Even more animals",
                4: "All the animals", 5: "Who makes that sound?"},
    "colors": {1: "Find the color", 2: "More colors", 3: "Even more colors",
               4: "All the colors", 5: "What color is it?"},
    "shapes": {1: "Find the shape", 2: "More shapes", 3: "Even more shapes",
               4: "All the shapes", 5: "Lots of shapes"},
    "objects": {1: "Find the thing", 2: "More things", 3: "Even more things",
                4: "All the things", 5: "What do we use it for?"},
    "letters": {1: "Letters A to F", 2: "Letters A to L", 3: "Letters A to R",
                4: "What letter does it start with?", 5: "Little letters"},
    "numbers": {1: "Count to 3", 2: "Count to 5", 3: "Count to 7",
                4: "Count to 10", 5: "Count to 10 (more choices)"},
    "trace_lines": {1: "Straight lines", 2: "Slants and circles", 3: "Zigzags and squares",
                    4: "Waves and triangles", 5: "Stars and hearts"},
    "trace_numbers": {1: "Trace 1 to 3", 2: "Trace 1 to 5", 3: "Trace 1 to 7",
                      4: "Trace 1 to 10", 5: "Trace 0 to 10, neater"},
    "trace_letters": {1: "Trace A to F", 2: "Trace A to L", 3: "Trace A to R",
                      4: "Trace A to Z", 5: "Trace little letters"},
}


def pool_size(level: int, total: int, start: int) -> int:
    """How many items are unlocked at this level (grows with each level)."""
    return min(total, start + (level - 1) * 3)


def pick(items, answer, n):
    """Return n distinct choices that include the answer, shuffled."""
    others = [x for x in items if x != answer]
    choices = random.sample(others, min(n - 1, len(others))) + [answer]
    random.shuffle(choices)
    return choices


def make(**q):
    q.setdefault("id", uuid.uuid4().hex[:10])
    q.setdefault("art", {})
    q.setdefault("choices", [])
    q.setdefault("answer", None)
    return q


# ---------------------------------------------------------------------------
# Question builders
# ---------------------------------------------------------------------------

def animal_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = ANIMALS[: pool_size(level, len(ANIMALS), 4)]
    name, sound = random.choice(pool)
    choices = pick([a[0] for a in pool], name, n)
    art = {c: {"photo": f"animals/{c}.jpg"} for c in choices}
    if level >= 5:
        return make(prompt=f"Who says “{sound}”?", speak=f"Who says {sound}?", answer=name,
                    choices=choices, art=art, reveal=f"The {name} says {sound}!")
    return make(prompt=f"Where is the {name}?", speak=f"Where is the {name}?", answer=name,
                choices=choices, art=art, reveal=f"{sound}! That's the {name}!")


def color_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = COLORS[: pool_size(level, len(COLORS), 3)]
    target = random.choice(pool)
    name, _, things = target
    choices = pick(pool, target, n)
    if level >= 5:
        # show a real object, answer with paint dots
        thing, photo, verb = random.choice(things)
        return make(prompt=f"What color {verb} the {thing}?", speak=f"What color {verb} the {thing}?",
                    picture_photo=photo, answer=name, choices=[c[0] for c in choices],
                    art={c[0]: {"dot": c[1]} for c in choices}, reveal=f"The {thing} {verb} {name}!")
    # each color button shows a real object of that color
    shown = {c[0]: random.choice(c[2]) for c in choices}
    thing, _, verb = shown[name]
    return make(prompt=f"Find {name}!", speak=f"Can you find {name}?", answer=name,
                choices=list(shown), art={c: {"photo": obj[1]} for c, obj in shown.items()},
                reveal=f"The {thing} {verb} {name}!")


def shape_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = SHAPES[: pool_size(level, len(SHAPES), 3)]
    name = random.choice(pool)
    choices = pick(pool, name, n)
    return make(prompt=f"Find the {name}!", speak=f"Can you find the {name}?", answer=name,
                choices=choices, art={c: {"shape": c} for c in choices}, reveal=f"That's a {name}!")


def object_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = OBJECTS[: pool_size(level, len(OBJECTS), 4)]
    target = random.choice(pool)
    name, find_q, use_q, fact = target
    choices = pick([o[0] for o in pool], name, n)
    art = {c: {"photo": f"objects/{c}.jpg"} for c in choices}
    if level >= 5:
        return make(prompt=use_q, speak=use_q, answer=name, choices=choices, art=art, reveal=fact)
    return make(prompt=find_q, speak=find_q, answer=name, choices=choices, art=art,
                reveal=f"That's the {name}!")


def letter_question(level):
    n = CHOICES_PER_LEVEL[level]
    if level == 4:
        letter = random.choice(list(LETTER_WORDS))
        word, photo = LETTER_WORDS[letter]
        return make(prompt=f"{word.capitalize()} starts with…", picture_photo=photo,
                    speak=f"{word} starts with which letter?", answer=letter,
                    choices=pick(ALPHABET, letter, n), reveal=f"{letter} is for {word}!")
    if level >= 5:
        letter = random.choice(ALPHABET)
        lower = [c.lower() for c in ALPHABET]
        return make(prompt=f"Find little {letter.lower()}", speak=f"Can you find little {letter}?",
                    answer=letter.lower(), choices=pick(lower, letter.lower(), n),
                    reveal=f"That's little {letter.lower()}!")
    pool = ALPHABET[: {1: 6, 2: 12, 3: 18}[level]]
    letter = random.choice(pool)
    return make(prompt=f"Find the letter {letter}", speak=f"Can you find the letter {letter}?",
                answer=letter, choices=pick(pool, letter, n), reveal=f"That's the letter {letter}!")


def number_question(level):
    n = CHOICES_PER_LEVEL[level]
    top = {1: 3, 2: 5, 3: 7, 4: 10, 5: 10}[level]
    count = random.randint(1, top)
    photo, one, many = random.choice(COUNT_THINGS)
    numbers = [str(i) for i in range(1, top + 1)]
    return make(prompt=f"How many {many}?", speak=f"How many {many}? Let's count!",
                count={"n": count, "photo": photo}, answer=str(count),
                choices=pick(numbers, str(count), n),
                reveal=f"{count}! You counted {count} {one if count == 1 else many}!")


def trace_lines_question(level):
    pool = TRACE_PATHS[: pool_size(level, len(TRACE_PATHS), 2)]
    key, said = random.choice(pool)
    return make(prompt=f"Trace {said}", speak=f"Let's trace {said}!",
                trace={"kind": "path", "target": key, "level": level}, reveal="Beautiful tracing!")


def trace_numbers_question(level):
    top = {1: 3, 2: 5, 3: 7, 4: 10, 5: 10}[level]
    n = random.randint(0 if level == 5 else 1, top)
    return make(prompt=f"Trace the number {n}", speak=f"Let's trace the number {n}!",
                trace={"kind": "glyph", "target": str(n), "level": level},
                reveal=f"You traced the number {n}!")


def trace_letters_question(level):
    if level >= 5:
        letter = random.choice(ALPHABET)
        return make(prompt=f"Trace little {letter.lower()}", speak=f"Let's trace little {letter}!",
                    trace={"kind": "glyph", "target": letter.lower(), "level": level},
                    reveal=f"You traced little {letter.lower()}!")
    letter = random.choice(ALPHABET[: {1: 6, 2: 12, 3: 18, 4: 26}[level]])
    return make(prompt=f"Trace the letter {letter}", speak=f"Let's trace the letter {letter}!",
                trace={"kind": "glyph", "target": letter, "level": level},
                reveal=f"You traced the letter {letter}!")


BUILDERS = {
    "animals": animal_question,
    "colors": color_question,
    "shapes": shape_question,
    "objects": object_question,
    "letters": letter_question,
    "numbers": number_question,
    "trace_lines": trace_lines_question,
    "trace_numbers": trace_numbers_question,
    "trace_letters": trace_letters_question,
}


# ---------------------------------------------------------------------------
# Every sentence the game says out loud. make_voice.py records one clip each.
# (Questions, "Good job!", "try again" and level-ups.)
# ---------------------------------------------------------------------------

def all_phrases():
    p = [GOOD_JOB, TRY_AGAIN, CHAMPION]
    p += [level_up_phrase(n) for n in range(2, MAX_LEVEL + 1)]
    for name, sound in ANIMALS:
        p += [f"Where is the {name}?", f"Who says {sound}?"]
    for name, _, things in COLORS:
        p.append(f"Can you find {name}?")
        p += [f"What color {verb} the {thing}?" for thing, _, verb in things]
    p += [f"Can you find the {name}?" for name in SHAPES]
    for _, find_q, use_q, _ in OBJECTS:
        p += [find_q, use_q]
    for letter in ALPHABET:
        p += [f"Can you find the letter {letter}?", f"Can you find little {letter}?",
              f"Let's trace the letter {letter}!", f"Let's trace little {letter}!"]
    p += [f"{word} starts with which letter?" for word, _ in LETTER_WORDS.values()]
    p += [f"How many {many}? Let's count!" for _, _, many in COUNT_THINGS]
    p += [f"Let's trace the number {n}!" for n in range(0, 11)]
    p += [f"Let's trace {said}!" for _, said in TRACE_PATHS]
    return list(dict.fromkeys(p))  # unique, keep order


def clip_name(text):
    """File name of the recorded clip for a sentence."""
    import hashlib
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16] + ".mp3"
