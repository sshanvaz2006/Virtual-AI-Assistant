"""
help_menu.py — The help menu  (FR-10).

WHAT IT DOES
------------
Prints every command Nova understands, grouped so a first-time user is
never overwhelmed. This file is also the "single source of truth" for
the command list: if you add a command to COMMANDS, it appears here
automatically.
"""

# Each entry: (command you type, one-line description, group)
# Keeping this as ONE list means we never forget to document a command.
COMMANDS = [
    ("time",        "show the current time",                 "Everyday"),
    ("date",        "show today's date",                     "Everyday"),
    ("calculate",   "do maths, e.g. calculate 12 + 8",       "Everyday"),
    ("recommend",   "get an activity suggestion for now",    "Everyday"),

    ("joke",        "tell a programming joke",               "Fun"),
    ("quote",       "share a motivational quote",            "Fun"),
    ("fact",        "share an interesting fact",             "Fun"),
    ("game",        "play the number-guessing game",         "Fun"),
    ("boring/good", "rate the last joke/quote/fact",         "Fun"),

    ("concepts",    "mini-lesson: the AI ideas in this app", "Learn"),
    ("model",       "rules vs machine learning explained",   "Learn"),
    ("perceptron",  "run one artificial neuron",             "Learn"),
    ("layers",      "see two neurons stacked (deep demo)",   "Learn"),

    ("rename",      "change my name to ..., or call me ...", "Profile"),
    ("whoami",      "show what Nova remembers about you",    "Profile"),
    ("state",       "show Nova's internal memory (debug)",   "Profile"),

    ("tour",        "guided demo of every feature",          "Help"),
    ("help",        "show this menu",                        "Help"),
    ("exit",        "say goodbye and quit (also: quit, bye)","Help"),
]

GROUP_ORDER = ["Everyday", "Fun", "Learn", "Profile", "Help"]


def print_help():
    """Print the grouped command list (FR-10)."""
    print("\nHere is everything I can do:\n")
    for group in GROUP_ORDER:
        print(f"  [{group}]")
        for command, description, item_group in COMMANDS:
            if item_group == group:
                print(f"    {command:<13} {description}")
        print()
    print("  Tip: you can also just talk naturally, e.g. 'what time is it?'")
    print("  or 'tell me something funny'. I look for keywords in your message.")


def list_command_names():
    """Return the plain list of command names (used by the router)."""
    return [name for name, _desc, _group in COMMANDS]


# ----------------------------------------------------------------------
# Self-test:  python help_menu.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print_help()
    print("help_menu.py self-test complete.")
