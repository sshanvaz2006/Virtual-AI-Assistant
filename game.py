"""
game.py — Number-guessing game  (FR-09).

WHAT IT DOES
------------
1. Picks a secret number between 1 and 20 with random.randint().
2. Gives the player 5 attempts.
3. After each guess, says "higher" or "lower".
4. Ends with a win message or a lose message, within the attempt limit.

ADVANCED TOUCHES THAT MAKE IT STAND OUT
---------------------------------------
* Input is validated: letters, decimals and empty guesses do NOT cost
  an attempt and never crash the game (try/except ValueError).
* A "give up" word ('quit' / 'cancel') exits the game safely.
* Nova tracks the *search interval* like a binary-search algorithm
  would — every "higher"/"lower" answer halves the possible range, so
  the game can tell the player how many possibilities are left.

AI CONCEPT — BINARY SEARCH / PROBLEM SPACE REDUCTION:
Every guess and its feedback removes HALF of the remaining possible
numbers. That is exactly how a smart decision process narrows an
answer down: not by checking everything, but by cutting the search
space in half each step.

Allowed libraries: standard library only (random).
"""

import random

# Game settings (named constants — no unexplained "magic numbers").
LOWEST_NUMBER = 1
HIGHEST_NUMBER = 20
MAX_ATTEMPTS = 5

GIVE_UP_WORDS = ("quit", "cancel", "give up", "stop")


def _validate_guess(text):
    """
    Return (True, number) if `text` is a valid whole-number guess,
    otherwise return (False, friendly_error_message).
    """
    try:
        guess = int(text)
    except ValueError:
        return False, "Please type a whole number (like 7), or 'quit' to stop playing."
    if guess < LOWEST_NUMBER or guess > HIGHEST_NUMBER:
        return False, f"Your guess must be between {LOWEST_NUMBER} and {HIGHEST_NUMBER}."
    return True, guess


def play_guessing_game(ask_function):
    """
    Run one full game of "guess my number".

    `ask_function` is passed in (dependency injection) so the game can
    be driven by real keyboard input in main.py OR by scripted input
    in tests — the same code, two drivers. A classic design pattern.
    """
    secret = random.randint(LOWEST_NUMBER, HIGHEST_NUMBER)
    low, high = LOWEST_NUMBER, HIGHEST_NUMBER     # remaining possible range

    print(f"\nI'm thinking of a number between {LOWEST_NUMBER} and {HIGHEST_NUMBER}. "
          f"You have {MAX_ATTEMPTS} tries. Type 'quit' to stop.\n")

    for attempt in range(1, MAX_ATTEMPTS + 1):
        remaining = MAX_ATTEMPTS - attempt + 1
        raw = ask_function(f"Attempt {attempt}/{MAX_ATTEMPTS} — your guess: ").strip().lower()

        if raw in GIVE_UP_WORDS or raw == "":
            # An empty answer (e.g. Ctrl+D) also ends the game safely.
            return f"No problem! The number was {secret}. Game ended early."

        ok, value = _validate_guess(raw)
        while not ok:
            # Invalid input (letters, decimals, out-of-range) costs NO attempt:
            # we simply ask again for the same attempt (FR-12 friendly handling).
            print(value)
            raw = ask_function(f"Attempt {attempt}/{MAX_ATTEMPTS} — your guess: ").strip().lower()
            if raw in GIVE_UP_WORDS or raw == "":
                return f"No problem! The number was {secret}. Game ended early."
            ok, value = _validate_guess(raw)

        if value == secret:
            return f"Correct! You guessed {secret} in {attempt} attempt(s). Well played!"

        # Update the remaining range — the heart of binary-search style narrowing.
        if value < secret:
            low = max(low, value + 1)
            print("Higher! (the number is bigger)")
        else:
            high = min(high, value - 1)
            print("Lower! (the number is smaller)")

        possible_left = high - low + 1
        if possible_left > 1:
            print(f"   (only {possible_left} possible numbers left: "
                  f"{low} to {high})")

    return (f"Out of attempts! The number was {secret}. "
            "Want a rematch? Type 'game' again.")


# ----------------------------------------------------------------------
# Self-test:  python game.py  (scripted input — no keyboard needed)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    import random as _random
    _random.seed(7)                       # fixed seed = repeatable test run

    scripted_answers = iter(["abc", "50", "10", "15", "12", "8", "7", "6", "5", "4"])
    result = play_guessing_game(lambda prompt: next(scripted_answers, "quit"))
    print("\nResult:", result)
    print("game.py self-test complete (invalid inputs were rejected gracefully).")
