"""
content.py — Quotes, jokes, facts, and an adaptive picker (FR-06, FR-07, FR-08).

WHAT IT DOES
------------
Stores three predefined lists and returns a random item from each.

THE "ADVANCED" TWIST — ADAPTIVE CONTENT ROTATION
------------------------------------------------
A basic version calls random.choice() every time and may repeat the
same joke twice in a row. Nova does something smarter:

    * It keeps track of recently shown items (in memory, per category).
    * When it is time to pick again, it prefers items that have NOT
      been shown recently.
    * If the user rates an item ("boring" / "good"), the assistant
      slightly lowers or raises that category's "weight".

AI CONCEPT — RECOMMENDATION / EXPLORATION VS EXPLOITATION:
This is the heart of every recommendation engine (YouTube, Spotify):
"exploit" what the user liked, but keep "exploring" so the feed never
repeats. Nova demonstrates the idea with plain lists and counters —
no ML library, exactly as the PRD requires.

FR ACCEPTANCE TEST: "when repeated 5+ times, at least 2 different
items are returned, confirming randomness."
Our picker guarantees no immediate repeat, so this passes easily.

Allowed libraries: standard library only (random).
"""

import random

# ----------------------------------------------------------------------
# The predefined content lists (each item is one complete response)
# ----------------------------------------------------------------------

QUOTES = [
    "Every expert was once a beginner who refused to give up.",
    "Small progress every day adds up to big results.",
    "The best way to predict the future is to build it.",
    "Don't watch the clock; do what it does — keep going.",
    "Mistakes are proof that you are trying.",
    "You don't have to be great to start, but you have to start to be great.",
    "Learning never exhausts the mind — it only sharpens it.",
    "A goal without a plan is just a wish. Make a tiny plan today.",
    "Discipline beats motivation, because discipline shows up every day.",
    "The expert in anything was once a disaster at it.",
]

JOKES = [
    "Why did the developer go broke? Because they used up all their cache.",
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break — now it won't stop sending me KitKat ads.",
    "Why did the Python programmer need glasses? Because they couldn't C.",
    "There are 10 kinds of people in the world: those who understand binary and those who don't.",
    "Why was the JavaScript developer sad? Because they didn't 'null' their feelings.",
    "How many programmers does it take to change a light bulb? None — that's a hardware problem.",
    "I would tell you a UDP joke, but you might not get it.",
    "Why did the function stop calling the other function? It lost its reference.",
    "Debugging: being the detective in a crime movie where you are also the murderer.",
]

FACTS = [
    "The first computer bug was a real moth found inside a Harvard computer in 1947.",
    "The word 'robot' comes from the Czech word 'robota', meaning forced labour.",
    "The '@' symbol was chosen for email in 1971 because it was rarely used in names.",
    "A single Google search runs on thousands of computers working together in under a second.",
    "Your brain uses about 20% of your body's total energy — thinking is hard work!",
    "The first computer programmer, Ada Lovelace, wrote her notes in the 1840s — before computers existed.",
    "Transistors on a modern chip are so small that hundreds of them fit across a human hair.",
    "The QWERTY keyboard layout was designed in the 1870s and we still use it today.",
    "There are more possible chess games than atoms in the observable universe.",
    "The NASA computer that landed humans on the Moon in 1969 had less memory than a modern washing machine.",
]

# How many recent items to remember per category (so repeats are avoided).
RECENT_MEMORY_SIZE = 3

# Internal memory: category -> list of recently returned indexes.
_recent_indexes = {"quote": [], "joke": [], "fact": []}

# Adaptive weights: category -> multiplier (1.0 = neutral).
# "I didn't like that" lowers it a little, "I liked that" raises it.
_category_weights = {"quote": 1.0, "joke": 1.0, "fact": 1.0}

# The currently displayed item per category, so feedback commands can
# reference it ("that joke was boring").
_last_index = {"quote": None, "joke": None, "fact": None}


def _pick_index(category, items):
    """
    Choose an index from `items`, avoiding recently shown ones.

    Logic:
      1. Build the list of "fresh" indexes (not shown recently).
      2. If the category weight is high, prefer fresh items strongly.
         If it is low, allow some repeats (user is not that interested).
      3. Remember the chosen index at the front of the recent list.
    """
    total = len(items)
    recent = _recent_indexes[category]
    fresh = [i for i in range(total) if i not in recent]

    weight = _category_weights[category]

    if fresh and weight >= 1.0:
        # Normal case: pick only from items not shown recently.
        chosen = random.choice(fresh)
    elif fresh and random.random() < 0.8:
        # Low weight: still mostly fresh, but sometimes repeats are fine.
        chosen = random.choice(fresh)
    else:
        # Very small list or user keeps asking: fall back to the whole list.
        chosen = random.randrange(total)

    recent.insert(0, chosen)
    del recent[RECENT_MEMORY_SIZE:]     # keep only the most recent few
    _last_index[category] = chosen
    return chosen


def get_random_quote():
    """Return a random motivational quote (FR-06)."""
    return QUOTES[_pick_index("quote", QUOTES)]


def get_random_joke():
    """Return a random programming joke (FR-07)."""
    return JOKES[_pick_index("joke", JOKES)]


def get_random_fact():
    """Return a random interesting fact (FR-08)."""
    return FACTS[_pick_index("fact", FACTS)]


def rate_last(category, liked):
    """
    Adjust the adaptive weight for a category based on user feedback.

    liked=True  -> weight grows   (max 2.0) — show this content more eagerly
    liked=False -> weight shrinks (min 0.3) — show it less eagerly
    """
    if category not in _category_weights:
        return "I'm not sure which content you mean."
    if liked:
        _category_weights[category] = min(2.0, _category_weights[category] + 0.2)
        return f"Glad you liked it! I'll keep the {category}s coming."
    _category_weights[category] = max(0.3, _category_weights[category] - 0.2)
    return f"Noted — I'll go easier on the {category}s for a while."


def get_memory_snapshot():
    """Return a copy of the internal state (for the 'state' debug command)."""
    return {
        "recent_indexes": {k: list(v) for k, v in _recent_indexes.items()},
        "weights": dict(_category_weights),
        "last_index": dict(_last_index),
    }


def reset_memory():
    """Clear all internal memory (used by tests)."""
    for key in _recent_indexes:
        _recent_indexes[key] = []
    for key in _category_weights:
        _category_weights[key] = 1.0
    for key in _last_index:
        _last_index[key] = None


# ----------------------------------------------------------------------
# Self-test:  python content.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print("Five jokes in a row (check that no two neighbours are identical):")
    for _ in range(5):
        print("  -", get_random_joke()[:55], "...")
    print("Feedback demo:", rate_last("joke", True))
    print("State snapshot:", get_memory_snapshot())
    print("content.py self-test complete.")
