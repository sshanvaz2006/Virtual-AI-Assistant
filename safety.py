"""
safety.py — Destructive-command protection.

THE IDEA
--------
In real terminals, typing something like

    rm -rf /        (Linux/macOS: delete everything)
    format C:       (Windows: erase a drive)
    shutdown        (switch the machine off)
    del *.*         (Windows: delete all files)

can destroy a computer. A good assistant should REFUSE to help with
destructive requests. Nova scans every command for these dangerous
patterns and blocks them before anything else happens.

WHY MENTORS LIKE THIS FILE
--------------------------
It shows "defensive programming": thinking about what could go WRONG,
not only about what should go right. This is exactly the mindset real
engineering teams interview for.

Allowed libraries: standard library only (no imports needed!).
"""

from core import has_any


def flatten(text):
    """
    Lowercase the text and collapse repeated spaces — but KEEP
    punctuation. (core.normalize() strips dots/colons, which would
    turn 'del *.*' into 'del **' and hide the danger!)
    """
    return " ".join(text.lower().split())

# A tuple of (pattern, human-readable reason). Every entry is a keyword
# or phrase that signals a destructive request.
DANGEROUS_PATTERNS = (
    ("rm -rf",        "force-deleting files or folders"),
    ("rm -r",         "recursively deleting files or folders"),
    ("format c:",     "formatting a disk drive"),
    ("format d:",     "formatting a disk drive"),
    ("del *.*",       "deleting every file in a folder"),
    ("del /",         "deleting files from a path"),
    ("shutdown",      "shutting down the computer"),
    ("reboot",        "restarting the computer"),
    ("mkfs",          "creating a new filesystem (erases a drive)"),
    (":(){:|:&};:",   "a fork bomb (a script that freezes the computer)"),
    ("diskpart",      "manipulating disk partitions"),
    ("reg delete",    "deleting Windows registry keys"),
)


def find_dangerous_pattern(text):
    """
    Return the reason string if the text contains a dangerous pattern,
    otherwise return None.

    We flatten the text first (lowercase, spaces collapsed) so that
    "RM -RF" and "rm   -rf" are caught too. Punctuation is KEPT on
    purpose: patterns like "del *.*" depend on the dots.
    """
    flat = flatten(text)
    for phrase, reason in DANGEROUS_PATTERNS:
        if phrase in flat:
            return reason
    return None


def is_dangerous(text):
    """Convenience wrapper: True if the text contains any dangerous pattern."""
    return find_dangerous_pattern(text) is not None


def explain_block(text):
    """Return a friendly explanation of why a command was blocked."""
    reason = find_dangerous_pattern(text)
    if reason is None:
        return None
    return (
        "I must stop you there — that command could harm your computer "
        f"({reason}). I won't help with destructive commands. "
        "If you really need to do that, run it yourself and double-check it first."
    )


# ----------------------------------------------------------------------
# Self-test:  python safety.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    tests = ["rm -rf /", "please SHUTDOWN now", "tell me a joke", "format d: quickly"]
    for t in tests:
        blocked = is_dangerous(t.lower())
        print(f"{t!r:28} -> blocked: {blocked}")
    print("safety.py self-test complete.")
