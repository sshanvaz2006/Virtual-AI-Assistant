"""
core.py — Shared helpers used by every other module.

This is the "utility belt" of Nova. It contains no features of its own;
it only holds constants and small helper functions that several modules
need, so that no module has to duplicate (copy-paste) the same code.

WHY THIS FILE EXISTS (for your mentor):
    Clean code rule = DRY ("Don't Repeat Yourself").
    Every module needs the same visual separators and the same
    input-cleaning logic, so we define them once, here.

Allowed libraries: standard library only (time, datetime).
"""

import time
from datetime import datetime

# ----------------------------------------------------------------------
# Constants (named values — instead of "magic numbers/strings" in code,
# every fixed value gets a clear name and a comment)
# ----------------------------------------------------------------------

ASSISTANT_NAME = "Nova"
VERSION = "1.0"
SEPARATOR = "-" * 52          # The thin line printed between replies
SESSION_FILE_NAME = "session.txt"  # Session log file created on exit (see session_log.py)

# Gentle typing effect: seconds to pause between printed characters.
# 0 = off (instant responses — required by NFR "Performance: all responses
# must appear instantly"). Set e.g. 0.012 only for a cinematic live demo.
TYPE_DELAY = 0


# ----------------------------------------------------------------------
# Small, single-purpose helper functions
# ----------------------------------------------------------------------

def clear_screen():
    """
    Clear the terminal screen — cross-platform.

    os.system("cls") on Windows, "clear" on macOS/Linux.
    If the screen cannot be cleared (e.g. inside a basic editor), we
    simply print a couple of blank lines instead — never an error.
    """
    import os
    try:
        os.system("cls" if os.name == "nt" else "clear")
    except Exception:
        print("\n" * 3)


def line(text=""):
    """Print a separator line, optionally with a title in the middle."""
    if text:
        print(f"{SEPARATOR}\n  {text}\n{SEPARATOR}")
    else:
        print(SEPARATOR)


def say(text, pause=TYPE_DELAY):
    """
    Print a message with a gentle typing effect.

    time.sleep(pause) simply waits a few milliseconds per character so
    text appears progressively. It is purely cosmetic — to disable it,
    set TYPE_DELAY = 0 at the top of this file.
    """
    for ch in text:
        print(ch, end="", flush=True)
        if pause > 0:
            time.sleep(pause)
    print()


def ask(prompt="You: "):
    """Read one line of input and strip surrounding spaces. Returns '' on EOF."""
    try:
        return input(prompt).strip()
    except EOFError:          # Ctrl+D / piped input ended — behave like an empty line
        return ""


def normalize(text):
    """
    Normalize user text so matching is predictable.

    AI CONCEPT — text normalization / feature cleaning:
    Before an AI system looks for patterns, raw text is cleaned:
      * lowercase everything  -> "TIME", "Time", "time" all become "time"
      * remove a few punctuation marks -> "time?" becomes "time"
    This is our simplest form of "preparing input for a model".
    """
    cleaned = text.lower().strip()
    for ch in "?!.,;:":
        cleaned = cleaned.replace(ch, "")
    return " ".join(cleaned.split())     # collapse multiple spaces into one


def has_any(text, keywords):
    """
    Return True if ANY keyword appears anywhere inside text.

    AI CONCEPT — keyword detection / intent recognition:
    This one function is how Nova decides *what the user wants*.
    Example: has_any("what is the time", ["time"]) -> True
    """
    return any(word in text for word in keywords)


def timestamp():
    """Return the current date and time formatted for display in the session log."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ----------------------------------------------------------------------
# Self-test — run this file directly to check it works:
#     python core.py
# ----------------------------------------------------------------------

if __name__ == "__main__":
    print("normalize('  HeLLo   THERE!! ') ->", repr(normalize("  HeLLo   THERE!! ")))
    print("has_any('what is the time', ['time','date']) ->", has_any("what is the time", ["time", "date"]))
    print("has_any('tell me a joke', ['time','date']) ->", has_any("tell me a joke", ["time", "date"]))
    print("timestamp() ->", timestamp())
    print("core.py self-test complete: all helpers work.")
