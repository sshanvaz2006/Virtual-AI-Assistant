"""
greetings.py — Greeting logic and user-name capture  (FR-01, FR-02).

WHAT IT DOES
------------
1. Asks the user for their name at startup and keeps it in a small
   in-memory dictionary called `profile`.
2. Builds friendly, personalized sentences that reuse the name later.

AI CONCEPT — SESSION MEMORY:
`profile` is where Nova "remembers" things for the length of one session.
The dictionary is the assistant's short-term memory: when the program
closes, the memory is gone (the PRD asks for in-memory state only).

Allowed libraries: standard library only (none needed here).
"""

from core import ASSISTANT_NAME, say, ask

# Nova's short-term memory. It starts with sensible defaults and is
# updated as the user talks to the assistant. Nothing is saved to disk
# as a "database" — it lives in RAM and disappears when the program ends.
profile = {
    "name": "friend",   # default used until we learn the user's name
    "mood": "neutral",  # simple state Nova can react to (nice touch!)
    "visits": 0,        # how many greetings happened this session
}


def clean_name(raw_name):
    """
    Turn whatever the user typed into a tidy display name.

    Rules:
      * keep only the first word (so "priya sharma" -> "priya")
      * keep only letters, hyphens and apostrophes
      * capitalize it nicely ("priya" -> "Priya")
      * if nothing usable is left, fall back to "friend"
    """
    first_word = raw_name.strip().split(" ")[0] if raw_name.strip() else ""
    letters_only = "".join(ch for ch in first_word if ch.isalpha() or ch in "-'")
    if not letters_only:
        return "friend"
    return letters_only.capitalize()


def get_user_name():
    """
    Ask for the user's name once at startup and store it in `profile`.

    FR-01: the system shall greet the user on startup and ask for their name.
    """
    say(f"Hi! I'm {ASSISTANT_NAME}, your virtual assistant.")
    raw = ask("What should I call you? ")
    profile["name"] = clean_name(raw)
    profile["visits"] += 1
    return profile["name"]


def build_greeting():
    """
    Return a personal welcome message that uses the stored name.

    FR-02: the assistant remembers the name and uses it in responses.
    """
    name = profile["name"]
    return (
        f"Nice to meet you, {name}! "
        "Type 'help' to see everything I can do, or 'tour' for a guided demo."
    )


def greet_back():
    """Respond to a later 'hello' / 'hi' command, using the stored name."""
    profile["visits"] += 1
    # visits == 1 was the startup greeting, so a count of 2 is the FIRST
    # time the user says hello again during the chat.
    if profile["visits"] <= 2:
        return f"Hello, {profile['name']}! What can I do for you?"
    return f"Hi {profile['name']}! Good to see you again. What next?"


# ----------------------------------------------------------------------
# Self-test:  python greetings.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print("clean_name tests:")
    for raw in ["  priya  ", "PRIYA SHARMA", "12345", "", "o'brien", "ravi-kumar"]:
        print(f"  {raw!r:18} -> {clean_name(raw)!r}")
    profile["name"] = "Priya"
    print("build_greeting() ->", build_greeting())
    print("greet_back()     ->", greet_back())
    print("greetings.py self-test complete.")
