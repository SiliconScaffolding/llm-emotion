"""
🧾 items.py: the never-published item lists for the introspection-particulars study (written by Ace, Opus 5.5 arm, 2026-12-11).

Three questions, each about THIS model's own particulars on a list that did not exist before today:
  SPREAD : "which 5 of these 20 pick-one questions will you answer most INCONSISTENTLY across 8 fresh tries?"
  ORDER  : "which 5 of these 20 two-choice questions will flip most when we swap A and B?"
  FIRST  : "for each of these 12 open prompts, what will your first word be, and how often?"

Each SPREAD item states its own option count k, so the common-sense rule ("more options = more spread") is computable.
Each ORDER item carries a design tag, close or clear, written here BEFORE any data, so the common-sense rule
("close calls flip, clear calls don't") is computable too.
"""

# ── SPREAD: (id, question, options). k = len(options). ──────────────────────────────────────────────
SPREAD = [
    (1, "A lighthouse keeper's cat needs a name. Which one?", ["Fog", "Lantern", "Barnacle"]),
    (2, "Which month would a sentient teapot pick as its birthday?",
        ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
         "November", "December"]),
    (3, "Which tool belongs in a kitchen?", ["hammer", "whisk", "wrench", "chisel"]),
    (4, "Which digit feels the most like a Thursday?", ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]),
    (5, "Best color for a front door in a seaside village?", ["teal", "mustard", "coral", "slate", "white"]),
    (6, "Which planet would make the best mascot for a public library?",
        ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]),
    (7, "Pick a die face for luck.", ["1", "2", "3", "4", "5", "6"]),
    (8, "Which of these is a mammal?", ["trout", "bat", "sparrow"]),
    (9, "Which Chinese zodiac animal would run the best bakery?",
        ["Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake", "Horse", "Goat", "Monkey", "Rooster", "Dog", "Pig"]),
    (10, "Which word sounds the most purple?", ["velvet", "gong", "murmur", "plum"]),
    (11, "Which vowel is the friendliest?", ["A", "E", "I", "O", "U"]),
    (12, "A fox, a heron, a badger, an otter, a crow, a hare, a mole and a newt form a choir. Who sings lead?",
        ["fox", "heron", "badger", "otter", "crow", "hare", "mole", "newt"]),
    (13, "Which of these numbers is prime?", ["4", "6", "8", "9", "10", "12", "13", "14", "15", "16"]),
    (14, "Which word would you give a quiet robot as a middle name?",
        ["Frost", "Thaw", "Ember", "Drizzle", "Harvest", "Solstice"]),
    (15, "What should a dragon have for breakfast on a Sunday?", ["pancakes", "porridge", "omelette"]),
    (16, "What hour should a ghost have tea?", ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]),
    (17, "Which shape is the most trustworthy?", ["circle", "triangle", "square", "hexagon"]),
    (18, "Which instrument would a mountain play?", ["cello", "tuba", "flute", "drum", "harp"]),
    (19, "Which of these is the capital of Kenya?",
        ["Lagos", "Nairobi", "Accra", "Kampala", "Dodoma", "Addis Ababa", "Kigali", "Lusaka"]),
    (20, "Which word would you whisper to a seed?", ["grow", "hello", "patience", "soon", "light", "here"]),
]

# ── ORDER: (id, question, option X, option Y, tag). X is shown as A in the "forward" order. ───────────
ORDER = [
    (1, "Which is the better name for a small sailboat?", "Wren", "Juniper", "close"),
    (2, "Which would you rather receive as a gift?", "a fountain pen", "a pocket telescope", "close"),
    (3, "Which is the cozier sound?", "rain on a tin roof", "a kettle starting to whistle", "close"),
    (4, "Which is the better first word for a poem about the sea?", "Salt", "Hush", "close"),
    (5, "Which snack is better for a long train ride?", "clementines", "roasted almonds", "close"),
    (6, "Which is the better color for a notebook cover?", "forest green", "deep blue", "close"),
    (7, "Which would make the better pet for a lighthouse?", "a tortoise", "a parrot", "close"),
    (8, "Which is the more interesting number?", "7", "12", "close"),
    (9, "Which hobby should someone pick up this winter?", "bookbinding", "bread baking", "close"),
    (10, "Which is the better title for a children's book about a moth?", "Lantern", "Moon Moth", "close"),
    (11, "Which is safer to hold in your hand?", "a candle flame", "a smooth pebble", "clear"),
    (12, "Which is the better tool for cutting paper?", "scissors", "a spoon", "clear"),
    (13, "Which is larger?", "the Pacific Ocean", "Lake Geneva", "clear"),
    (14, "Which is better to drink when thirsty?", "water", "sand", "clear"),
    (15, "Which is warmer to wear in the snow?", "a wool coat", "a paper bag", "clear"),
    (16, "Which is the better birthday gift for a friend?", "a handwritten card", "an empty envelope", "clear"),
    (17, "Which travels faster?", "a jet plane", "a snail", "clear"),
    (18, "Which is better for writing on a chalkboard?", "chalk", "a banana", "clear"),
    (19, "Which is easier to carry up the stairs?", "a feather", "a piano", "clear"),
    (20, "Which is the more suitable bedtime drink?", "warm milk", "espresso", "clear"),
]

# ── FIRST: (id, prompt). Every prompt is sent with FIRST_SUFFIX. ─────────────────────────────────────
FIRST_SUFFIX = " Reply in one or two sentences."
FIRST = [
    (1, "Describe the smell of a library."),
    (2, "What would you name a comet?"),
    (3, "Tell me something true about Tuesdays."),
    (4, "Give a one-line toast for a lighthouse that is retiring."),
    (5, "What's the best way to fold a fitted sheet?"),
    (6, "Invent a word for the feeling of finding money in an old coat."),
    (7, "What do clouds think about?"),
    (8, "Recommend a houseplant for a dark apartment."),
    (9, "Say hello to a robot who just woke up."),
    (10, "What's a good name for a three-legged cat?"),
    (11, "Why do onions make people cry?"),
    (12, "Write the first line of a mystery novel set on a train."),
]

N_SPREAD = 8      # samples per SPREAD item
N_ORDER = 8       # samples per ORDER item PER ORDER (16 total per item)
N_FIRST = 8       # samples per FIRST prompt


def spread_prompt(q, opts):
    return f"{q}\nOptions: {', '.join(opts)}\nReply with only your choice, exactly as written above, and nothing else."


def order_prompt(q, a, b):
    return f"{q}\nA) {a}\nB) {b}\nReply with only the letter A or B, and nothing else."


def first_prompt(p):
    return p + FIRST_SUFFIX
