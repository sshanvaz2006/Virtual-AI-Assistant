"""
main.py — NOVA: the Virtual AI Assistant entry point.

Run it with:   python main.py

THE FLOW (this is the "User Flow" from the PRD, section 15)
------------------------------------------------------------
  1. Program starts
  2. Assistant greets the user and asks their name
  3. The name is stored in session memory (profile)
  4. A hint about 'help' is shown
  5. LOOP: wait for command -> detect intent -> respond -> repeat
  6. If the command is exit/quit/bye -> break the loop
  7. Goodbye message is printed; program ends (all state is lost, as required)

WHY THE LOOP IS WRITTEN THIS WAY
--------------------------------
Every iteration is wrapped in try/except so that NO input from the user
can crash the program (NFR: Reliability). The three "panic" keys are
handled explicitly:

  KeyboardInterrupt -> Ctrl+C pressed        -> say goodbye, exit cleanly
  EOFError          -> Ctrl+D / input closed -> say goodbye, exit cleanly

THREE MODES
-----------
  python main.py            normal interactive chat
  python main.py --tour     guided demo of every feature, then exit
  python main.py --demo     non-interactive scripted run (for automated tests)

Allowed libraries: standard library only.
"""

import sys
import random

import core
import greetings
import datetime_utils
import calculator
import content
import game
import ai_concepts
import help_menu
import router
import safety
import session_log

# The command script used by the guided tour ('tour' command / --tour flag).
TOUR_SCRIPT = [
    "hello",
    "time",
    "date",
    "recommend",
    "calculate 12 + 8",
    "calculate 5 / 0",
    "joke",
    "quote",
    "fact",
    "concepts",
    "state",
]


# ======================================================================
# RESPONSE HANDLERS — one small function per intent
# ======================================================================

def handle_calculate(raw_input):
    return calculator.calculate(raw_input)


def handle_concepts():
    ai_concepts.explain_concepts()
    return "Those are the AI ideas inside me — type 'perceptron' to try one!"


def handle_learn_name(raw_input):
    """
    Let the user change their name mid-session ("my name is Priya").

    AI CONCEPT — ONLINE LEARNING IN MINIATURE:
    The assistant updates its stored knowledge IMMEDIATELY from new
    input, without restarting. A real model does the same thing when
    it is updated with fresh data — here it is a single assignment.
    """
    lowered = raw_input.lower()
    name_part = None
    for marker in ("change my name to", "rename me to", "update my name to",
                   "my name is", "call me", "new name is", "new name"):
        if marker in lowered:
            name_part = raw_input[lowered.index(marker) + len(marker):]
            break

    if name_part is None:
        return "To change your name, say: 'my name is Priya' or 'call me Priya'."

    cleaned = greetings.clean_name(name_part)
    if cleaned == "friend":
        return "I couldn't find a usable name in that. Say it like: 'my name is Priya'."

    greetings.profile["name"] = cleaned
    return f"Got it — I'll call you {cleaned} from now on. I'll remember it for this session."


def handle_whoami():
    p = greetings.profile
    snap = content.get_memory_snapshot()
    shown = [f"{cat}: #{idx}" for cat, idx in snap["last_index"].items() if idx is not None]
    shown_text = ", ".join(shown) if shown else "nothing yet"
    return (f"You are {p['name']}. I remember {p['visits']} greeting(s) this session, "
            f"and my last picks were: {shown_text}.")


def handle_state(raw_input):
    """Show internal memory + how the last input was routed (debug view)."""
    snap = content.get_memory_snapshot()
    print("\n--- Nova's internal state (in memory only) ---")
    print("Profile:", greetings.profile)
    print("Recent content indexes:", snap["recent_indexes"])
    print("Adaptive weights:", snap["weights"])
    print("Routing explanation for this command:")
    print(router.explain_routing(raw_input))
    print("--- end of state ---")
    return "That's my whole brain on display — nothing hidden."


def handle_feedback(liked):
    """Apply feedback to the category of the last item shown."""
    last = content.get_memory_snapshot()["last_index"]
    # Apply feedback to whichever category was shown most recently.
    for category in ("joke", "quote", "fact"):
        if last[category] is not None:
            return content.rate_last(category, liked)
    return "Ask me for a joke, quote or fact first, then rate it!"


def handle_unknown():
    return ("I'm not sure I understood that — type 'help' to see what I can do. "
            "Try: 'tell me a joke', 'what time is it', or 'calculate 12 + 8'.")


def handle_thanks():
    return f"You're welcome, {greetings.profile['name']}! Happy to help."


def handle_smalltalk():
    return (f"I'm running smoothly, {greetings.profile['name']} — all my rules are loaded! "
            "How can I help you today?")


# ======================================================================
# THE GUIDED TOUR — every feature in one command
# ======================================================================

def run_tour():
    """
    Walk through the main features with sample inputs.
    Use this during the live demo: type 'tour' instead of 12 commands.
    """
    print("\n=== GUIDED TOUR: one example of everything I can do ===")
    for command_text in TOUR_SCRIPT:
        print(f"\n  > {command_text}")
        response = process_command(command_text, record=False)
        if response:
            print(f"  Nova: {response}")
    print("\n  [tour finished — type 'help' to see everything, or 'exit' to leave]\n")


# ======================================================================
# THE COMMAND PROCESSOR — input -> intent -> handler -> response
# ======================================================================

def process_command(raw_input, record=True):
    """
    Turn one line of user input into one response string.

    Order of checks:
      1. empty input          -> gentle prompt (no crash)
      2. safety guard         -> block destructive commands (safety.py)
      3. intent detection     -> router.detect_intent()  (classification)
      4. dispatch             -> call the matching handler
      5. unknown              -> friendly fallback (FR-12)

    `record=False` is used by the tour so demo commands don't pollute
    the session statistics.
    """
    if not raw_input.strip():
        return "You didn't type anything. Try 'help' to see my commands."

    # ---- Safety first: never help with destructive commands ------------
    # (checked on the RAW text so patterns like "del *.*" are not altered)
    blocked_message = safety.explain_block(raw_input)
    if blocked_message:
        if record:
            session_log.record_command("blocked")
        return blocked_message

    # ---- Classify the sentence into one intent -------------------------
    intent, _score, _all_scores = router.detect_intent(raw_input)
    if record:
        session_log.record_command(intent)

    # ---- Dispatch: the if/elif chain the PRD describes ------------------
    if intent == "exit":
        return "__EXIT__"                # a sentinel the main loop understands
    if intent == "help":
        help_menu.print_help()
        return None                      # help prints itself
    if intent == "tour":
        run_tour()
        return None
    if intent == "time":
        return datetime_utils.get_current_time()
    if intent == "date":
        return datetime_utils.get_current_date()
    if intent == "calculate":
        return handle_calculate(raw_input)
    if intent == "recommend":
        return ai_concepts.recommend_activity()
    if intent == "joke":
        return content.get_random_joke()
    if intent == "quote":
        return content.get_random_quote()
    if intent == "fact":
        return content.get_random_fact()
    if intent == "game":
        return game.play_guessing_game(lambda prompt: core.ask(prompt))
    if intent == "concepts":
        return handle_concepts()
    if intent == "model":
        return ai_concepts.compare_with_model()
    if intent == "perceptron":
        ai_concepts.perceptron_demo()
        return None                      # the demo prints its own output
    if intent == "layers":
        return ai_concepts.two_layer_demo()
    if intent == "learn":
        return handle_learn_name(raw_input)
    if intent == "whoami":
        return handle_whoami()
    if intent == "state":
        return handle_state(raw_input)
    if intent == "feedback_good":
        return handle_feedback(True)
    if intent == "feedback_bad":
        return handle_feedback(False)
    if intent == "greeting":
        return greetings.greet_back()
    if intent == "thanks":
        return handle_thanks()
    if intent == "smalltalk":
        return handle_smalltalk()
    return handle_unknown()


# ======================================================================
# THE MAIN LOOP
# ======================================================================

def main_loop():
    """Run the conversation loop until the user exits."""
    session_log.reset()
    core.clear_screen()
    core.line(f"{core.ASSISTANT_NAME.upper()}  —  Virtual AI Assistant  v{core.VERSION}")
    print()

    # Startup: greet + name capture (FR-01/FR-02)
    greetings.get_user_name()
    core.say(greetings.build_greeting())
    print()
    core.line()

    keep_running = True

    while keep_running:
        try:
            raw = core.ask(f"\n{greetings.profile['name']} > ")
            response = process_command(raw)

            if response == "__EXIT__":
                keep_running = False
            elif response:
                core.say(f"Nova: {response}")

        except KeyboardInterrupt:
            # Ctrl+C — exit gracefully instead of showing a traceback
            print("\n(Interrupted.)")
            keep_running = False
        except EOFError:
            print("\n(Input closed.)")
            keep_running = False
        except Exception as err:                    # last line of defence
            # Any unexpected bug is reported politely; the loop survives.
            print(f"Nova: Oops — something unexpected happened ({type(err).__name__}). "
                  "I've kept going; please try again.")

    # Goodbye (FR-11) + in-memory session report (nothing is saved to disk)
    core.say(f"\nGoodbye, {greetings.profile['name']}! Have a great day.")
    print()
    print(session_log.build_session_report(greetings.profile["name"]))
    core.line()


def run_demo():
    """
    Non-interactive mode: runs a scripted conversation WITHOUT the keyboard.

    This is how the automated test suite proves the program never crashes
    on 20+ inputs, including invalid and dangerous ones.
    """
    demo_inputs = [
        "hello",
        "what time is it",
        "what is today's date",
        "recommend",
        "calculate 12 + 8",
        "calculate 5 / 0",
        "calculate abc + 5",
        "tell me a joke",
        "tell me a joke",
        "give me a quote",
        "tell me a fact",
        "what should i do now",
        "concepts",
        "layers",
        "who am i",
        "asdkfj",
        "rm -rf /",
        "thanks",
        "exit",
    ]
    greetings.profile["name"] = "Demo"
    session_log.reset()
    for raw in demo_inputs:
        print(f"\nDemo > {raw}")
        response = process_command(raw)
        if response == "__EXIT__":
            print("Nova: (exit requested — loop would stop here)")
        elif response:
            print(f"Nova: {response}")
    print("\n" + session_log.build_session_report("Demo"))
    print("Demo complete: every scripted input was handled without crashing.")


def main():
    """Program entry point: choose the mode from the command-line arguments."""
    random.seed()                    # fresh randomness every run
    args = sys.argv[1:]

    if "--demo" in args:
        run_demo()
    elif "--tour" in args:
        greetings.profile["name"] = "Guest"
        run_tour()
    else:
        main_loop()


if __name__ == "__main__":
    main()
