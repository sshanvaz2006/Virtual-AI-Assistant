"""
calculator.py — Safe arithmetic engine  (FR-05, plus FR-12 safety for bad input).

WHAT IT DOES
------------
Understands text like "calculate 12 + 8" or "calc 5 / 0" and returns
the correct answer — without EVER crashing, even for:
    * division by zero
    * letters instead of numbers   ("calc abc + 5")
    * a missing operator          ("calc 12 8")
    * chained operations          ("calc 2 + 3 * 4")
    * very large exponents        ("calc 9 ** 99999")

WHY THIS IS THE MOST "ENGINEERING" FILE IN THE PROJECT
-------------------------------------------------------
This is a tiny expression parser. Real calculators and programming
languages read expressions as a "stream of tokens" (numbers, operators)
— not by blindly calling eval() (which is a security risk: it runs any
Python code the user types). Building the parser by hand is a safe,
predictable alternative, and it is a classic interview discussion topic.

HOW IT WORKS (in 3 steps)
--------------------------
1. TOKENIZE: split the text into number tokens and operator tokens.
2. VALIDATE: reject anything that is not a number / (+ - * / **) — friendly error.
3. EVALUATE: apply operator precedence (* and / before + and -), left to right.

Uses the `re` module only (part of the standard library) to recognize
numbers like 12, 3.5 and -4.

AI CONCEPT — STRUCTURED PARSING:
Just like a language model splits a sentence into tokens before it can
work with it, this calculator splits "12 + 8" into ["12", "+", "8"]
before reasoning about meaning. Same idea, far simpler.

Allowed libraries: standard library only (re).
"""

import re

# One "token" is either:
#   - a number:  digits with an optional decimal part   -> 12, 3.5, 0.25
#   - an operator: ** * / + - %  (two-character ** must come first!)
TOKEN_PATTERN = re.compile(r"\d+(?:\.\d+)?|\*\*|\*|/|\+|-|%")

# Words we allow to appear in the expression and simply ignore,
# e.g. "what is 5 plus 3" -> "5 + 3".
WORD_REPLACEMENTS = {
    "plus": "+",
    "minus": "-",
    "times": "*",
    "multiplied by": "*",
    "multiply": "*",
    "divided by": "/",
    "divide": "/",
    "into": "*",
    "power": "**",
    "to the power of": "**",
    "mod": "%",
}

# Largest allowed exponent, to keep the numbers sensible.
MAX_EXPONENT = 100
# If a result grows bigger than this many digits, we refuse politely.
MAX_RESULT_DIGITS = 50


class CalculationError(Exception):
    """Raised when an expression cannot be calculated safely."""


def clean_expression(raw_text):
    """
    Remove the command words and turn English math words into symbols.

    "calculate 12 plus 8"  ->  "12 + 8"
    """
    text = raw_text.lower()
    for symbol in "?!=":
        text = text.replace(symbol, " ")
    # Longer phrases first, so "how much is" is removed before "how much".
    for word in ("the result of", "how much is", "how much", "equal to",
                 "equals", "calculate", "compute", "whats", "what's",
                 "what is", "calc", "solve", "please", "pls", "is"):
        text = text.replace(word, " ")
    # Replace longer phrases first so "divided by" is handled before "divide"
    for word in sorted(WORD_REPLACEMENTS, key=len, reverse=True):
        text = text.replace(word, WORD_REPLACEMENTS[word])
    return text.strip()


def fix_signs(expression):
    """
    Handle negative numbers in a simple way:
        "-5 + 3"   ->  "0 - 5 + 3"     (start with a zero)
        "12 + -5"  ->  "12 - 5"        (plus a negative = subtract)
        "12 - -5"  ->  "12 + 5"        (minus a negative = add)
    """
    text = " ".join(expression.split())
    text = text.replace("+ -", "- ").replace("- -", "+ ")
    if text.startswith("-"):
        text = "0 " + text
    return text


def tokenize(expression):
    """
    Split an expression into a list of tokens, e.g.:
        "12 + 8"      -> ['12', '+', '8']
        "2 + 3 * 4"   -> ['2', '+', '3', '*', '4']

    Anything between tokens must be plain spaces; any other character
    (letters, brackets, symbols) raises a CalculationError with a clear
    message instead of crashing.
    """
    expression = fix_signs(expression)
    tokens = TOKEN_PATTERN.findall(expression)
    if not tokens:
        raise CalculationError("I couldn't find any numbers in that expression.")

    # Remove the matched tokens; what's left should be only spaces.
    leftover = TOKEN_PATTERN.sub("", expression).strip()
    if leftover.replace(" ", "") != "":
        bad = leftover.replace(" ", "")
        raise CalculationError(
            f"I don't understand the part '{bad}'. Use numbers and one of + - * / ** "
            "(for example: calculate 12 + 8)."
        )

    # The expression must alternate number, operator, number, ...
    if not _looks_like_number(tokens[0]):
        raise CalculationError("An expression must start with a number, like: calculate 12 + 8.")
    for i, token in enumerate(tokens):
        if i % 2 == 0 and not _looks_like_number(token):
            raise CalculationError(
                f"I expected a number where I found '{token}'. Example: calculate 12 + 8."
            )
        if i % 2 == 1 and _looks_like_number(token):
            raise CalculationError(
                f"I expected an operator (+ - * /) where I found '{token}'. Example: calculate 12 + 8."
            )
    if len(tokens) % 2 == 0:
        raise CalculationError("That expression ends with an operator. Add a number after it.")
    return tokens


def _looks_like_number(token):
    """True if the token is made only of digits and dots (e.g. '12', '3.5')."""
    return token.replace(".", "", 1).isdigit()


def _apply_operator(left, operator, right):
    """Apply one arithmetic operator and return the result."""
    if operator == "+":
        return left + right
    if operator == "-":
        return left - right
    if operator == "*":
        return left * right
    if operator == "/":
        if right == 0:
            raise CalculationError("I can't divide by zero — try a different number.")
        return left / right
    if operator == "**":
        if abs(right) > MAX_EXPONENT:
            raise CalculationError(f"That exponent is too large for me (max {MAX_EXPONENT}).")
        return left ** right
    if operator == "%":
        if right == 0:
            raise CalculationError("I can't take a remainder by zero — try a different number.")
        return left % right
    raise CalculationError(f"I don't know the operator '{operator}'.")


def _evaluate_tokens(tokens):
    """
    Evaluate the token list with correct precedence (*, /, **, % before +, -).

    Step 1: walk left to right; whenever we find a high-precedence
            operator, compute it immediately and shrink the list.
    Step 2: the list is now only + and -; apply them left to right.
    """
    # Work on a copy as a flat list: [num, op, num, op, num, ...]
    work = list(tokens)

    # ---- Pass 1: high-precedence operators -------------------------------
    i = 1
    while i < len(work) - 1:
        operator = work[i]
        if operator in ("*", "/", "**", "%"):
            left = float(work[i - 1])
            right = float(work[i + 1])
            result = _apply_operator(left, operator, right)
            # Replace the three items (num op num) with the single result
            work[i - 1 : i + 2] = [str(result)]
            # The next operator is now at the same index i (list got shorter)
            # so we do NOT increase i.
        else:
            i += 2

    # ---- Pass 2: + and - left to right -----------------------------------
    i = 1
    while i < len(work) - 1:
        operator = work[i]
        left = float(work[i - 1])
        right = float(work[i + 1])
        result = _apply_operator(left, operator, right)
        work[i - 1 : i + 2] = [str(result)]
    return float(work[0])


def format_number(value):
    """
    Make a result look friendly:
       20.0   -> '20'
       3.5    -> '3.5'
       1.3333333333333333 -> '1.3333'
    """
    if value.is_integer():
        return str(int(value))
    rounded = round(value, 4)
    text = str(rounded).rstrip("0").rstrip(".")
    return text


def calculate(raw_text):
    """
    Full pipeline: clean -> tokenize -> evaluate -> format.

    Returns a friendly sentence with the answer, or a friendly error
    sentence. It never raises an unhandled exception to the caller —
    that is what keeps the whole program crash-proof (FR-12 / NFR Reliability).
    """
    try:
        expression = clean_expression(raw_text)
        tokens = tokenize(expression)
        result = _evaluate_tokens(tokens)

        # Guard against absurd numbers like 9 ** 99 (safety + readability)
        if len(format_number(result).replace("-", "").replace(".", "")) > MAX_RESULT_DIGITS:
            return "That result is too large for me to display comfortably. Try smaller numbers."

        return f"The result is {format_number(result)}."
    except CalculationError as err:
        return str(err)
    except (ValueError, OverflowError, ZeroDivisionError):
        # Any arithmetic edge case we did not anticipate becomes a polite message.
        return "That calculation went out of range — try smaller numbers."


# ----------------------------------------------------------------------
# Self-test:  python calculator.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    checks = [
        "calculate 12 + 8",          # 20
        "calculate 5 / 0",           # friendly error
        "calc 2 + 3 * 4",            # 14 (precedence)
        "calculate 10 - 2.5",        # 7.5
        "calculate abc + 5",         # friendly error
        "calculate 12",              # friendly error (no operator)
        "calculate 2 ** 10",         # 1024
        "what is 9 divided by 3",    # 3
        "calculate 12 +",            # friendly error
        "calculate 7 / 2",           # 3.5
    ]
    for text in checks:
        print(f"{text!r:30} -> {calculate(text)}")
    print("calculator.py self-test complete.")
