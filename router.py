"""
router.py — Intent detection: the "brain" that decides what the user wants.

THE BIG IDEA
------------
When the user types a sentence, Nova must answer ONE question first:

    "Which of my features is this sentence asking for?"

That question is *classification* — the same problem a spam filter
solves ("spam or not spam?") or an email app solves ("work, personal,
promotion?"). Nova's classes are its features:

    time | date | calculate | joke | quote | fact | game | help | ...

THE SIMPLE WAY (what most interns build)
----------------------------------------
    if "time" in text: ...
    elif "joke" in text: ...
This is brittle: "what's the time?" works, but "tell me something
funny" does not contain the word "joke".

NOVA'S WAY — SCORED INTENT MATCHING
-----------------------------------
Every intent has a list of trigger phrases with a weight:

    joke  ->  "joke" (3), "funny" (2), "laugh" (2), "make me smile" (2)

We add up the weights of every phrase found in the sentence, and the
intent with the HIGHEST SCORE wins. Ties go to the intent that appears
first in the list (a simple, explainable priority rule).

This is still 100% rule-based (no ML!), but it behaves much more like
a real intent classifier — and it is a great thing to explain to your
mentor: you built a tiny, explainable scoring classifier in pure Python.

Allowed libraries: standard library only (core helpers).
"""

import re

from core import normalize

# ----------------------------------------------------------------------
# The intent table.
# ----------------------------------------------------------------------
# Each entry: (intent_name, [(phrase, weight), ...])
# Higher weight = stronger signal. Phrases are lowercase.
INTENT_TABLE = [
    ("exit", [
        ("exit", 5), ("quit", 5), ("bye", 4), ("goodbye", 4),
        ("see you", 3), ("close", 2), ("stop", 1),
    ]),
    ("help", [
        ("help", 5), ("what can you do", 5), ("commands", 4),
        ("menu", 3), ("how do i use", 4),
    ]),
    ("tour", [
        ("tour", 5), ("demo", 4), ("show me around", 4), ("walkthrough", 4),
    ]),
    ("time", [
        ("time", 5), ("clock", 4), ("what hour", 4),
    ]),
    ("date", [
        ("date", 5), ("today", 3), ("what day", 4), ("day is it", 4),
    ]),
    ("calculate", [
        ("calculate", 5), ("calc", 5), ("compute", 5), ("solve", 3),
        ("what is", 2), ("how much", 2), ("plus", 2), ("minus", 2),
        ("times", 2), ("divided", 2), ("multiplied", 2),
    ]),
    ("recommend", [
        ("recommend", 5), ("suggest", 5), ("what should i do", 5),
        ("advice", 4), ("activity", 4), ("what to do", 4), ("plan my", 3),
    ]),
    ("joke", [
        ("joke", 5), ("funny", 4), ("laugh", 4), ("make me smile", 4),
        ("humour", 3), ("humor", 3),
    ]),
    ("quote", [
        ("quote", 5), ("motivate", 5), ("motivation", 5), ("inspire", 5),
        ("inspiration", 4), ("encourage", 3),
    ]),
    ("fact", [
        ("fact", 5), ("something interesting", 4), ("trivia", 4),
        ("did you know", 4), ("teach me something", 3),
    ]),
    ("game", [
        ("game", 5), ("play", 4), ("guess", 4), ("number game", 5),
        ("guessing", 4),
    ]),
    ("concepts", [
        ("concepts", 5), ("ai concepts", 5), ("explain ai", 5),
        ("how do you work", 4), ("teach me ai", 4), ("lesson", 3),
        ("artificial intelligence", 4),
    ]),
    ("model", [
        ("model", 5), ("machine learning", 5), ("deep learning", 4),
        ("rule-based", 4), ("rules vs", 4), ("ml vs", 4),
    ]),
    ("perceptron", [
        ("perceptron", 5), ("neuron", 5), ("neural", 4),
        ("activation", 3), ("weights", 2),
    ]),
    ("layers", [
        ("layers", 5), ("hidden layer", 5), ("deep network", 4), ("stack", 2),
    ]),
    ("whoami", [
        ("who am i", 5), ("whoami", 5), ("my name", 5), ("remember me", 4),
        ("what do you know about me", 5), ("profile", 3),
    ]),
    ("learn", [
        # Only explicit "rename me" phrases trigger a rename — plain words
        # like "i am" or "learn" would cause accidental renames.
        ("my name is", 6), ("call me", 5), ("change my name", 6),
        ("new name", 5), ("rename", 5), ("update my name", 5),
    ]),
    ("state", [
        ("state", 5), ("debug", 5), ("memory", 4), ("internal", 3),
        ("your brain", 4), ("show me your", 3),
    ]),
    ("feedback_good", [
        ("good one", 5), ("nice one", 5), ("loved it", 5), ("liked it", 5),
        ("that was good", 5), ("more like this", 4), ("awesome", 3),
    ]),
    ("feedback_bad", [
        ("boring", 5), ("not funny", 5), ("didn't like", 5), ("did not like", 5),
        ("that was bad", 4), ("less like this", 4),
    ]),
    ("greeting", [
        ("hello", 4), ("hi", 3), ("hey", 3), ("good morning", 4),
        ("good evening", 4), ("namaste", 4), ("greetings", 3),
    ]),
    ("thanks", [
        ("thanks", 5), ("thank you", 5), ("thx", 4), ("appreciate", 3),
    ]),
    ("smalltalk", [
        ("how are you", 5), ("how is it going", 5), ("whats up", 4),
        ("what's up", 4), ("how do you feel", 4), ("are you ok", 4),
    ]),
]


def phrase_position(text, phrase):
    """
    Find `phrase` in `text` as WHOLE WORDS and return its position,
    or -1 if it is not there.

    WHY WHOLE WORDS MATTER: "times" contains the substring "time".
    Plain `in` matching would route "5 times 3" to the clock command.
    Word-boundary matching (\b in a regex) prevents that class of bug
    — a great detail to mention in your review.
    """
    match = re.search(r"\b" + re.escape(phrase) + r"\b", text)
    return match.start() if match else -1


def score_intents(text):
    """
    Return a list of (score, intent_name) sorted from best to worst.

    Example:  "tell me something funny please"
        joke  -> "funny" matches (weight 4)                    -> score 4
        (no other intent matches)                              -> joke wins
    """
    scores = []
    for intent_name, triggers in INTENT_TABLE:
        score = 0
        earliest_position = len(text) + 1
        for phrase, weight in triggers:
            position = phrase_position(text, phrase)
            if position != -1:
                score += weight
                earliest_position = min(earliest_position, position)
        if score > 0:
            scores.append((score, earliest_position, intent_name))

    # Sort by score (high first); if two intents tie, the one whose
    # trigger word appeared EARLIER in the sentence wins — this mirrors
    # how a human reads a sentence left to right. E.g. "tell me a joke
    # about the time" -> 'joke' appears first, so the user wants a joke.
    scores.sort(key=lambda item: (-item[0], item[1]))
    return [(score, name) for score, _position, name in scores]


def detect_intent(raw_text):
    """
    Classify the user's sentence into one intent name.

    Returns (intent_name, score, all_scores).
    If nothing matches, intent_name is "unknown" (-> fallback response).

    AI CONCEPT — CLASSIFICATION WITH EXPLAINABILITY:
    We can show the mentor WHY an answer was chosen: every match lists
    its score. Modern AI often cannot explain itself; a scored rule
    table can — that is its biggest strength.
    """
    text = normalize(raw_text)
    scores = score_intents(text)
    if not scores:
        return "unknown", 0, []
    best_score, best_intent = scores[0]
    return best_intent, best_score, scores


def explain_routing(raw_text):
    """
    Return a human-readable explanation of how a sentence was routed.
    Used by the 'state' debug command — great for showing the mentor
    that intent detection is real, not magic.
    """
    intent, score, all_scores = detect_intent(raw_text)
    lines = [f"Input: {raw_text!r}", f"Chosen intent: {intent} (score {score})"]
    if all_scores:
        lines.append("All matching intents (score, name):")
        for s, name in all_scores[:5]:
            lines.append(f"   {s:>3}  {name}")
    else:
        lines.append("   (no intent matched)")
    return "\n".join(lines)


# ----------------------------------------------------------------------
# Self-test:  python router.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    samples = [
        "what time is it?",
        "tell me something funny",
        "calculate 12 + 8",
        "what should i do now",
        "explain your AI concepts",
        "my name is Priya",
        "asdkfj",
        "thanks a lot!",
        "good night then, bye",
        "run the perceptron please",
    ]
    for sentence in samples:
        intent, score, _ = detect_intent(sentence)
        print(f"{sentence!r:34} -> {intent:<12} (score {score})")
    print("router.py self-test complete.")
