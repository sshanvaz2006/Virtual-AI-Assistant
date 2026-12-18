"""
test_suite.py — Automated acceptance tests for every functional requirement.

HOW TO RUN:
    python -m unittest test_suite -v

WHAT IT PROVES TO THE MENTOR
----------------------------
The PRD's Acceptance Criteria (section 30) list a test for all 14
requirements. This file turns each of them into an automated check, so
you can say: "I did not only test by hand — the tests are repeatable."

It uses the built-in `unittest` module (standard library only), so it
runs anywhere Python runs. No extra packages needed.

Note: tests call the SAME functions the real program uses; they only
replace keyboard input with scripted answers (via unittest.mock), so
what passes here is exactly what runs in the terminal.
"""

import io
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import calculator
import content
import game
import ai_concepts
import router
import safety
import greetings
import session_log
import main as app


def run_command(text):
    """
    Run one command through the real processor and capture printed output.

    IMPORTANT — tests must never wait for a human: some commands
    ('perceptron', 'game') call input(). We temporarily replace the real
    keyboard with an EMPTY text stream, so input() behaves like a closed
    stream (EOFError -> core.ask returns ""), and the command finishes
    instantly. Without this, running the tests in a real terminal would
    hang on those two commands.
    """
    buffer = io.StringIO()
    fake_keyboard = io.StringIO("")          # "closed" keyboard: reads return ""
    original_stdin = sys.stdin
    sys.stdin = fake_keyboard
    try:
        with redirect_stdout(buffer):
            result = app.process_command(text)
    finally:
        sys.stdin = original_stdin           # always restore the real keyboard
    printed = buffer.getvalue()
    return result, printed


class TestFR01_FR02_GreetingAndName(unittest.TestCase):
    """FR-01: greet and ask name. FR-02: remember and reuse the name."""

    def test_fr01_asks_for_name(self):
        buffer = io.StringIO()
        mock_ask = None
        with patch("greetings.ask", return_value="Priya") as mock_ask, redirect_stdout(buffer):
            name = greetings.get_user_name()
        self.assertEqual(name, "Priya")
        # The prompt shown to the user must literally ask for their name.
        self.assertIn("call you", mock_ask.call_args[0][0].lower())
        self.assertIn("nova", buffer.getvalue().lower())

    def test_fr02_name_used_in_later_responses(self):
        greetings.profile["name"] = "Priya"
        self.assertIn("Priya", greetings.build_greeting())
        self.assertIn("Priya", app.handle_thanks())
        self.assertIn("Priya", greetings.greet_back())

    def test_name_cleaning_handles_junk(self):
        self.assertEqual(greetings.clean_name("   PRIYA sharma  "), "Priya")
        self.assertEqual(greetings.clean_name("12345"), "friend")
        self.assertEqual(greetings.clean_name(""), "friend")


class TestFR03_FR04_DateTime(unittest.TestCase):
    """FR-03: show date. FR-04: show time."""

    def test_fr03_date_response(self):
        result, _ = run_command("date")
        self.assertIn("Today is", result)
        self.assertIn("202", result)          # a year is present

    def test_fr04_time_response(self):
        result, _ = run_command("what time is it")
        self.assertTrue("It's currently" in result)
        self.assertTrue(("AM" in result) or ("PM" in result))


class TestFR05_Calculator(unittest.TestCase):
    """FR-05: arithmetic + friendly errors for bad input."""

    def test_basic_operations(self):
        self.assertIn("20", calculator.calculate("calculate 12 + 8"))
        self.assertIn("7.5", calculator.calculate("calculate 10 - 2.5"))
        self.assertIn("24", calculator.calculate("calculate 6 * 4"))
        self.assertIn("3", calculator.calculate("calculate 9 / 3"))

    def test_operator_precedence(self):
        self.assertEqual(
            calculator.calculate("calculate 2 + 3 * 4"),
            "The result is 14."
        )
        self.assertEqual(
            calculator.calculate("calculate 2 * 3 ** 2"),
            "The result is 18."
        )
        self.assertEqual(
            calculator.calculate("calculate 2 ** 3 ** 2"),
            "The result is 512."
        )
        self.assertEqual(
            calculator.calculate("calculate 2 ** 3 * 4"),
            "The result is 32."
        )
        self.assertEqual(
            calculator.calculate("calculate 20 / 5 * 2"),
            "The result is 8."
        )

    def test_divide_by_zero_is_friendly(self):
        result = calculator.calculate("calculate 5 / 0")
        self.assertIn("divide by zero", result.lower())
        self.assertNotIn("Traceback", result)

    def test_non_numeric_is_friendly(self):
        result = calculator.calculate("calculate abc + 5")
        self.assertNotIn("Traceback", result)
        self.assertTrue(len(result) > 10)

    def test_missing_operator_is_friendly(self):
        result = calculator.calculate("calculate 12 8")
        self.assertIn("operator", result.lower())

    def test_negative_numbers(self):
        self.assertIn("-2", calculator.calculate("calculate -5 + 3"))


class TestFR06_FR07_FR08_RandomContent(unittest.TestCase):
    """FR-06/07/08: quote, joke, fact — random, at least 2 different in 5+ tries."""

    def setUp(self):
        content.reset_memory()

    def test_quotes_vary(self):
        results = {content.get_random_quote() for _ in range(6)}
        self.assertGreaterEqual(len(results), 2)

    def test_jokes_vary(self):
        results = {content.get_random_joke() for _ in range(6)}
        self.assertGreaterEqual(len(results), 2)

    def test_facts_vary(self):
        results = {content.get_random_fact() for _ in range(6)}
        self.assertGreaterEqual(len(results), 2)

    def test_no_immediate_repeat(self):
        """Our adaptive picker should never show the same joke twice in a row."""
        previous = content.get_random_joke()
        for _ in range(10):
            current = content.get_random_joke()
            self.assertNotEqual(current, previous)
            previous = current


class TestFR09_GuessingGame(unittest.TestCase):
    """FR-09: guessing game with higher/lower feedback and attempt limit."""

    def test_game_ends_within_attempt_limit(self):
        answers = iter(["999"] * 25)             # always invalid -> repeated, then quit
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            result = game.play_guessing_game(lambda prompt: next(answers, "quit"))
        self.assertIn("Game ended early", result)

    def test_game_can_be_won(self):
        # We cheat by making random.randint return our chosen secret.
        with patch("game.random.randint", return_value=7):
            answers = iter(["5", "10", "7"])     # 5 -> higher, 10 -> lower, 7 -> win
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                result = game.play_guessing_game(lambda prompt: next(answers, "7"))
        self.assertIn("Correct", result)

    def test_game_loses_within_limit(self):
        with patch("game.random.randint", return_value=20):
            answers = iter(["1", "2", "3", "4", "5"])   # all too low -> 5 attempts used
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                result = game.play_guessing_game(lambda prompt: next(answers, "1"))
        self.assertIn("Out of attempts", result)


class TestFR10_HelpMenu(unittest.TestCase):
    """FR-10: help lists every supported command."""

    def test_help_lists_all_core_commands(self):
        _, printed = run_command("help")
        for command in ("time", "date", "calculate", "joke", "quote",
                        "fact", "game", "concepts", "perceptron", "help", "exit"):
            self.assertIn(command, printed)


class TestFR11_Exit(unittest.TestCase):
    """FR-11: exit command returns the exit sentinel."""

    def test_exit_variants(self):
        for word in ("exit", "quit", "bye", "goodbye"):
            result, _ = run_command(word)
            self.assertEqual(result, "__EXIT__", f"{word!r} should exit")


class TestFR12_Fallback(unittest.TestCase):
    """FR-12: unrecognized input gets a friendly fallback, not a crash."""

    def test_gibberish_fallback(self):
        result, _ = run_command("asdkfj qwerty")
        self.assertIn("not sure I understood", result)

    def test_empty_input_is_safe(self):
        result, _ = run_command("")
        self.assertIn("didn't type anything", result)

    def test_symbols_do_not_crash(self):
        for junk in ("!!!", "???", "\\n\\t", "@@@ ###", "1234567890" * 10):
            result, _ = run_command(junk)
            self.assertIsInstance(result, str)


class TestFR13_RuleBasedRecommendation(unittest.TestCase):
    """FR-13: rule-based decision differs by time of day."""

    def test_different_hours_different_answers(self):
        morning = ai_concepts.recommend_activity(9)
        evening = ai_concepts.recommend_activity(19)
        night = ai_concepts.recommend_activity(23)
        self.assertNotEqual(morning, evening)
        self.assertNotEqual(evening, night)
        self.assertIn("hour = 9", morning)

    def test_all_24_hours_return_something(self):
        for hour in range(24):
            answer = ai_concepts.recommend_activity(hour)
            self.assertTrue(len(answer) > 10)


class TestFR14_Perceptron(unittest.TestCase):
    """FR-14: perceptron returns 0 or 1 from inputs, weights, bias."""

    def test_neurons_output_binary(self):
        for inputs in ([0, 0], [1, 0], [5, 1], [10, 1]):
            output, _weighted = ai_concepts.neuron(
                inputs, ai_concepts.PERCEPTRON_WEIGHTS, ai_concepts.PERCEPTRON_BIAS
            )
            self.assertIn(output, (0, 1))

    def test_strong_input_fires(self):
        output, _ = ai_concepts.neuron(
            [10, 1], ai_concepts.PERCEPTRON_WEIGHTS, ai_concepts.PERCEPTRON_BIAS
        )
        self.assertEqual(output, 1)

    def test_weak_input_does_not_fire(self):
        output, _ = ai_concepts.neuron(
            [0, 0], ai_concepts.PERCEPTRON_WEIGHTS, ai_concepts.PERCEPTRON_BIAS
        )
        self.assertEqual(output, 0)

    def test_two_layer_demo_works(self):
        self.assertIn("Layer 1", ai_concepts.two_layer_demo())


class TestExtra_RouterAndSafety(unittest.TestCase):
    """Beyond the PRD: intent scoring and destructive-command blocking."""

    def test_intents_are_detected(self):
        cases = {
            "what time is it": "time",
            "tell me something funny": "joke",
            "calculate 12 + 8": "calculate",
            "what should i do now": "recommend",
            "explain your ai concepts": "concepts",
            "run the perceptron": "perceptron",
            "asdkfj": "unknown",
        }
        for sentence, expected in cases.items():
            intent, _score, _all = router.detect_intent(sentence)
            self.assertEqual(intent, expected, f"{sentence!r} -> {intent}")

    def test_dangerous_commands_are_blocked(self):
        for bad in ("rm -rf /", "shutdown now", "format c: please", "del *.*"):
            result, _ = run_command(bad)
            self.assertIn("won't help", result.lower())

    def test_mini_alexa_line_is_never_hidden(self):
        """Every supported command must map to a handler, never 'unknown'."""
        for command in ("time", "date", "joke", "quote", "fact",
                        "concepts", "perceptron", "layers", "whoami",
                        "state", "tour", "help", "exit"):
            intent, _s, _a = router.detect_intent(command)
            self.assertNotEqual(intent, "unknown", f"{command!r} fell through")


class TestEndToEnd_NoCrash(unittest.TestCase):
    """The PRD requires: 20+ inputs including invalid ones, zero crashes."""

    def test_twenty_plus_inputs_never_crash(self):
        scripted = [
            "hello", "hi there", "time", "what's the date today",
            "calculate 12 + 8", "calc 5 / 0", "calculate abc + 5",
            "calc 2 ** 10", "joke", "joke", "quote", "fact", "fact",
            "recommend", "what should i do", "concepts", "model",
            "perceptron", "layers", "whoami", "state", "my name is Ravi",
            "who am i", "thanks", "how are you", "asdkfj", "", "!!!",
            "rm -rf /", "game", "quit", "exit",
        ]
        for text in scripted:
            try:
                result, printed = run_command(text)
                self.assertIsInstance(result, (str, type(None)))
            except Exception as err:      # noqa: BLE001
                self.fail(f"Command {text!r} crashed with {type(err).__name__}: {err}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
