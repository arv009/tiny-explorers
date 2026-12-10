"""Game content and question builders for Tiny Explorers (no Streamlit here)."""

import random

# ---------------------------------------------------------------------------
# Game content
# ---------------------------------------------------------------------------

# (emoji, name, sound) - ordered from easiest to hardest
ANIMALS = [
    ("🐶", "dog", "Woof woof"),
    ("🐱", "cat", "Meow"),
    ("🐮", "cow", "Moo"),
    ("🦆", "duck", "Quack quack"),
    ("🐷", "pig", "Oink oink"),
    ("🐑", "sheep", "Baa"),
    ("🐴", "horse", "Neigh"),
    ("🐔", "chicken", "Cluck cluck"),
    ("🦁", "lion", "Roar"),
    ("🐸", "frog", "Ribbit"),
    ("🐝", "bee", "Buzz"),
    ("🐍", "snake", "Hiss"),
    ("🦉", "owl", "Hoo hoo"),
    ("🐒", "monkey", "Ooh ooh ah ah"),
    ("🐻", "bear", "Grrrr"),
    ("🐭", "mouse", "Squeak"),
]

# (dot emoji, color name, real objects of that color)
# each object: (emoji, name, photo file in static/colors, "is"/"are")
COLORS = [
    ("🔴", "red", [("🍓", "strawberry", "strawberry", "is"), ("🍅", "tomato", "tomato", "is")]),
    ("🔵", "blue", [("🫐", "blueberries", "blueberries", "are"), ("🐦", "bird", "bird", "is")]),
    ("🟡", "yellow", [("🌻", "sunflower", "sunflower", "is"), ("🚌", "school bus", "schoolbus", "is")]),
    ("🟢", "green", [("🥦", "broccoli", "broccoli", "is"), ("🐸", "frog", "frog", "is")]),
    ("🟠", "orange", [("🍊", "orange", "orange", "is"), ("🎃", "pumpkin", "pumpkin", "is")]),
    ("🟣", "purple", [("🍆", "eggplant", "eggplant", "is"), ("🥬", "cabbage", "cabbage", "is")]),
    ("🟤", "brown", [("🧸", "teddy bear", "teddybear", "is"), ("🍪", "cookie", "cookie", "is")]),
    ("⚪", "white", [("⛄", "snowman", "snowman", "is"), ("🦢", "swan", "swan", "is")]),
    ("⚫", "black", [("🐈‍⬛", "cat", "cat", "is"), ("🐦‍⬛", "crow", "crow", "is")]),
]

SHAPES = [
    ("🔵", "circle"),
    ("🟩", "square"),
    ("🔺", "triangle"),
    ("⭐", "star"),
    ("❤️", "heart"),
    ("🔷", "diamond"),
    ("🌙", "moon"),
]

# letter -> (emoji, word) used for "starts with" questions
LETTER_WORDS = {
    "A": ("🍎", "apple"), "B": ("🏀", "ball"), "C": ("🐱", "cat"),
    "D": ("🐶", "dog"), "E": ("🥚", "egg"), "F": ("🐟", "fish"),
    "G": ("🍇", "grapes"), "H": ("🎩", "hat"), "I": ("🍦", "ice cream"),
    "J": ("🧃", "juice"), "K": ("🪁", "kite"), "L": ("🦁", "lion"),
    "M": ("🌙", "moon"), "N": ("👃", "nose"), "O": ("🍊", "orange"),
    "P": ("🐷", "pig"), "Q": ("👑", "queen"), "R": ("🌈", "rainbow"),
    "S": ("☀️", "sun"), "T": ("🌳", "tree"), "U": ("☂️", "umbrella"),
    "V": ("🎻", "violin"), "W": ("🐳", "whale"), "Y": ("🪀", "yo-yo"),
    "Z": ("🦓", "zebra"),
}
ALPHABET = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

# (emoji, one, many)
COUNT_THINGS = [("🍎", "apple", "apples"), ("⭐", "star", "stars"), ("🐟", "fish", "fish"),
                ("🎈", "balloon", "balloons"), ("🐥", "chick", "chicks"),
                ("🍪", "cookie", "cookies"), ("🚗", "car", "cars"), ("🌸", "flower", "flowers")]

TRY_AGAIN = "Oops! Try again!"
CHAMPION = "Wow! You're a champion!"


def level_up_phrase(level):
    return f"Hooray! You reached level {level}!"

PRAISE = ["Great job!", "Yay! You did it!", "Super!", "Awesome!", "Wonderful!", "You're so smart!"]

CATEGORIES = {
    "animals": "🐶 Animals",
    "colors": "🎨 Colors",
    "shapes": "🔺 Shapes",
    "letters": "🔤 Letters",
    "numbers": "🔢 Numbers",
}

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
    "letters": {1: "Letters A to F", 2: "Letters A to L", 3: "Letters A to R",
                4: "What letter does it start with?", 5: "Little letters"},
    "numbers": {1: "Count to 3", 2: "Count to 5", 3: "Count to 7",
                4: "Count to 10", 5: "Count to 10 (more choices)"},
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


# ---------------------------------------------------------------------------
# Question builders - each returns a dict describing one question
#   prompt:  big text shown to the child
#   picture: optional big emoji(s) shown under the prompt
#   speak:   what the browser reads out loud
#   answer:  the correct button label
#   choices: list of button labels
#   reveal:  text shown after a correct answer
#   photos:  optional {button label: photo path under static/}
#   picture_photo: optional photo path shown instead of the picture emoji
# ---------------------------------------------------------------------------

def animal_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = ANIMALS[: pool_size(level, len(ANIMALS), 4)]
    target = random.choice(pool)
    choices = pick(pool, target, n)
    emoji, name, sound = target
    if level >= 5:
        return dict(prompt=f"Who says “{sound}”?", picture=None,
                    speak=f"Who says {sound}?", answer=emoji,
                    choices=[c[0] for c in choices], reveal=f"The {name} says {sound}!",
                    photos={c[0]: f"animals/{c[1]}.jpg" for c in choices})
    return dict(prompt=f"Where is the {name}?", picture=None,
                speak=f"Where is the {name}?", answer=emoji,
                choices=[c[0] for c in choices], reveal=f"{sound}! That's the {name}!",
                photos={c[0]: f"animals/{c[1]}.jpg" for c in choices})


def color_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = COLORS[: pool_size(level, len(COLORS), 3)]
    target = random.choice(pool)
    choices = pick(pool, target, n)
    emoji, name, things = target
    if level >= 5:
        # show a real object, answer with the color dots
        thing_emoji, thing, photo, verb = random.choice(things)
        return dict(prompt=f"What color {verb} the {thing}?", picture=thing_emoji,
                    picture_photo=f"colors/{photo}.jpg",
                    speak=f"What color {verb} the {thing}?", answer=emoji,
                    choices=[c[0] for c in choices], reveal=f"The {thing} {verb} {name}!")
    # each color button shows a real object of that color
    shown = {c[0]: random.choice(c[2]) for c in choices}
    _, thing, _, verb = shown[emoji]
    return dict(prompt=f"Find {name}!", picture=None, speak=f"Can you find {name}?",
                answer=emoji, choices=[c[0] for c in choices], reveal=f"The {thing} {verb} {name}!",
                photos={dot: f"colors/{obj[2]}.jpg" for dot, obj in shown.items()})


def shape_question(level):
    n = CHOICES_PER_LEVEL[level]
    pool = SHAPES[: pool_size(level, len(SHAPES), 3)]
    target = random.choice(pool)
    choices = pick(pool, target, n)
    emoji, name = target
    return dict(prompt=f"Find the {name}!", picture=None, speak=f"Can you find the {name}?",
                answer=emoji, choices=[c[0] for c in choices], reveal=f"That's a {name}!")


def letter_question(level):
    n = CHOICES_PER_LEVEL[level]
    if level == 4:
        letters = list(LETTER_WORDS)
        letter = random.choice(letters)
        emoji, word = LETTER_WORDS[letter]
        return dict(prompt=f"{word.capitalize()} starts with…", picture=emoji,
                    speak=f"{word} starts with which letter?", answer=letter,
                    choices=pick(letters, letter, n), reveal=f"{letter} is for {word}!")
    if level >= 5:
        letter = random.choice(ALPHABET)
        lower = [c.lower() for c in ALPHABET]
        return dict(prompt=f"Find little {letter.lower()}", picture=None,
                    speak=f"Can you find little {letter}?", answer=letter.lower(),
                    choices=pick(lower, letter.lower(), n), reveal=f"That's little {letter}!")
    pool = ALPHABET[: {1: 6, 2: 12, 3: 18}[level]]
    letter = random.choice(pool)
    return dict(prompt=f"Find the letter {letter}", picture=None,
                speak=f"Can you find the letter {letter}?", answer=letter,
                choices=pick(pool, letter, n), reveal=f"That's the letter {letter}!")


def number_question(level):
    n = CHOICES_PER_LEVEL[level]
    top = {1: 3, 2: 5, 3: 7, 4: 10, 5: 10}[level]
    count = random.randint(1, top)
    emoji, one, many = random.choice(COUNT_THINGS)
    numbers = [str(i) for i in range(1, top + 1)]
    return dict(prompt=f"How many {many}?", picture=emoji * count,
                speak=f"How many {many}? Let's count!", answer=str(count),
                choices=pick(numbers, str(count), n), reveal=count_reveal(count, one, many))


def count_reveal(count, one, many):
    return f"{count}! You counted {count} {one if count == 1 else many}!"


BUILDERS = {
    "animals": animal_question,
    "colors": color_question,
    "shapes": shape_question,
    "letters": letter_question,
    "numbers": number_question,
}


# ---------------------------------------------------------------------------
# Every sentence the game can say. make_voice.py records one audio clip each.
# ---------------------------------------------------------------------------

def all_phrases():
    """Sentences the game speaks: the questions, "try again" and level-ups.
    (Nothing is spoken after a right answer - the next question just starts.)"""
    p = [TRY_AGAIN, CHAMPION]
    p += [level_up_phrase(n) for n in range(2, MAX_LEVEL + 1)]
    for _, name, sound in ANIMALS:
        p += [f"Where is the {name}?", f"Who says {sound}?"]
    for _, name, things in COLORS:
        p.append(f"Can you find {name}?")
        p += [f"What color {verb} the {thing}?" for _, thing, _, verb in things]
    for _, name in SHAPES:
        p.append(f"Can you find the {name}?")
    for letter in ALPHABET:
        p += [f"Can you find the letter {letter}?", f"Can you find little {letter}?"]
    for letter, (_, word) in LETTER_WORDS.items():
        p.append(f"{word} starts with which letter?")
    for _, _, many in COUNT_THINGS:
        p.append(f"How many {many}? Let's count!")
    return list(dict.fromkeys(p))  # unique, keep order


def clip_name(text):
    """File name of the recorded clip for a sentence."""
    import hashlib
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16] + ".mp3"
