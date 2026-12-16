# NOVA — Virtual AI Assistant (Mini Alexa)

**A rule-based virtual assistant in your terminal — built with the Python standard library only.**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-none-success)
![Tests](https://img.shields.io/badge/tests-33%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

> **Project 1 of the Nexbridge Technologies AI Internship Program** (Project code `AI-INT-P1-VAA`)
> A text-based assistant that runs fully offline and demonstrates core AI, ML and DL ideas —
> rule-based decision making, intent classification, and a hand-built perceptron —
> without a single third-party library.

---

## ✨ What is Nova?

Nova is a console assistant you talk to like a mini Alexa. It remembers your name,
answers questions, does safe math, plays a number-guessing game, and — most
importantly — **shows how "AI-like" behaviour can be built from simple rules**.

```
You  > calculate 2 + 3 * 4
Nova > The result is 14.

You  > tell me something funny
Nova > Why do programmers prefer dark mode? Because light attracts bugs.

You  > what should i do now
Nova > Since your mind is fresh in the morning, I suggest you study or
       exercise. (Rule applied: hour = 11)

You  > perceptron
Nova > weighted sum = 3.0*0.6 + 1.0*0.3 + (-0.5) = 1.60
       activation: 1.60 > 0 ? -> 1
       So the neuron predicts: likely to pass.
```

**Zero setup beyond Python itself.** No pip installs. No API keys. No internet. No data files.

---

## 🚀 Quick start

```bash
# 1. Check you have Python 3.8+
python --version        # Windows
python3 --version       # macOS / Linux

# 2. Get the project
git clone https://github.com/sshanvaz2006/Virtual-AI-Assistant.git
cd Virtual-AI-Assistant

# 3. Run it
python main.py          # Windows
python3 main.py         # macOS / Linux
```

Type your name, then `help` to see every command.

### 🖱️ Run it like an application (no terminal needed)

On Windows, double-click **`Run_Nova.bat`** — it starts Nova in a window that
stays open. Double-click **`Run_Tests.bat`** to see the 33 automated tests run.
Both only need Python installed; nothing else. For a plain-English guide for complete
beginners, see [HOW_TO_RUN.txt](HOW_TO_RUN.txt).

### All run modes

| Command | What it does |
|---|---|
| `python main.py` | Interactive chat (normal use) |
| `python main.py --tour` | Guided demo of every feature, then exits |
| `python main.py --demo` | Scripted 19-input run, no keyboard needed |
| `python -m unittest test_suite` | Runs the **33 automated acceptance tests** |
| `python calculator.py` (or any module) | Each module has its own self-test |

---

## 🎬 Proof it works

Real run on the developer's machine — 33 tests passing, and a 19-command demo with zero crashes:

![demo and tests](docs/screenshots/demo-and-tests.png)

Self-tests for the game, content rotation, and the AI concept demos:

![self tests](docs/screenshots/selftests.png)

---

## 🧠 The AI, ML & DL concepts inside (and where exactly)

| Concept | Where in the code | In one line |
|---|---|---|
| Rule-based system | `main.py` dispatch + `ai_concepts.recommend_activity()` | A human writes every if/elif rule |
| Intent recognition (classification) | `router.detect_intent()` | Scores weighted keywords → picks the best intent |
| Text normalization | `core.normalize()` | Lowercase + clean input before matching |
| Classification | `recommend_activity()` | Feature (hour) → class (activity) via rule chain |
| Recommendation / explore-vs-exploit | `content._pick_index()` | Never repeats recent items; feedback shifts weights |
| Artificial neuron (perceptron) | `ai_concepts.neuron()` | `sum(inputs × weights) + bias → activation → 0/1` |
| Activation function | `step_activation()` | Fires (1) when the weighted sum is above 0 |
| Forward propagation | `neuron()` | The one-way flow: inputs → weights → bias → activation → output |
| Hidden layer / deep network | `two_layer_demo()` | One neuron's output becomes another's input |
| Training (and why we don't) | `compare_with_model()` | Weights are hand-set — a real model *learns* them from data |

Type `concepts` in the app to get the mini-lesson, `model` for rule-based vs ML.

---

## 🗣️ What Nova understands

| Intent | Example commands | PRD req. |
|---|---|---|
| Greeting + name memory | `hello`, `who am i`, `my name is Priya` | FR-01, FR-02 |
| Date / time | `what time is it`, `what's the date today` | FR-03, FR-04 |
| Safe calculator | `calculate 12 + 8`, `calc 2 + 3 * 4`, `what is 9 divided by 3` | FR-05 |
| Random content | `joke`, `quote`, `fact`, `tell me something funny` | FR-06, FR-07, FR-08 |
| Guessing game | `game` (5 attempts, higher/lower hints) | FR-09 |
| Help menu | `help` | FR-10 |
| Graceful exit | `exit`, `quit`, `bye` | FR-11 |
| Friendly fallback | anything unknown → helpful message, never a crash | FR-12 |
| Rule-based recommendation | `recommend`, `what should I do now` | FR-13 |
| Perceptron demo | `perceptron` (also `layers`) | FR-14 |
| Extras | `tour`, `concepts`, `model`, `state`, `whoami`, `good`/`boring` feedback | — |

**It also refuses destructive commands** — `rm -rf /`, `shutdown`, `format c:` etc. are blocked by a safety guard (`safety.py`).

---

## 🏗️ Architecture

```
                    ┌──────────────────────────────┐
                    │           main.py            │
                    │   input → normalize →        │
                    │   route → handler → print    │
                    └──────────────┬───────────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              ▼                    ▼                    ▼
         router.py            safety.py             core.py
      (intent scoring)      (danger guard)      (shared helpers)
              │
   ┌──────────┼──────────┬──────────┬──────────┐
   ▼          ▼          ▼          ▼          ▼
greetings  datetime  calculator  content    game        ai_concepts
 (name)    (time)     (parser)   (quotes/  (number     (rules +
                                  jokes)    game)      neuron)
```

Every module has **one responsibility** and never imports anything outside
the standard library.

| File | Responsibility |
|---|---|
| `main.py` | Entry point: main loop, command dispatch, three run modes |
| `router.py` | Intent detection — scored keyword matching with word boundaries |
| `safety.py` | Blocks destructive commands |
| `core.py` | Shared helpers: `normalize()`, `ask()`, `say()`, `line()` |
| `greetings.py` | Name capture + greeting (FR-01, FR-02) |
| `datetime_utils.py` | Date & time (FR-03, FR-04) |
| `calculator.py` | Hand-written expression parser (FR-05) |
| `content.py` | Quotes / jokes / facts + adaptive rotation (FR-06–08) |
| `game.py` | Number-guessing game (FR-09) |
| `ai_concepts.py` | Rule-based recommendation + perceptron (FR-13, FR-14) |
| `help_menu.py` | Help menu (FR-10) |
| `session_log.py` | In-memory session statistics + end report |
| `test_suite.py` | 33 automated acceptance tests |

---

## 🔧 Design decisions worth a look

1. **A hand-written math parser instead of `eval()`** — `eval()` executes *any*
   Python it is given (a security hole). `calculator.py` tokenizes the text,
   validates allowed tokens, then applies operator precedence in two passes —
   so `2 + 3 * 4` is correctly `14`, and nothing else can ever run.
2. **Word-boundary intent matching** — plain substring matching had a real bug:
   `"calculate 5 times 3"` contains the letters of `"time"`, so it routed to
   the clock. `router.phrase_position()` now matches whole words (`\b` regex).
3. **Scored routing with tie-breaks** — each intent has weighted triggers;
   highest score wins; equal scores go to whichever trigger appeared earlier
   in the sentence (left-to-right, like a human reads).
4. **Dependency injection in the game** — `play_guessing_game(ask_function)`
   runs on a real keyboard in the app and on scripted input in tests.
5. **Crash-proof loop** — `KeyboardInterrupt` (Ctrl+C), `EOFError` (Ctrl+D) and
   any unexpected exception are handled; the session always ends gracefully.
6. **No persistence by design** — per the PRD, all state is in memory and
   resets on restart. Nothing is written to disk.
7. **Stdlib only** — `random`, `datetime`, `re`, `time`, `sys`, `os`, `unittest`.
   Nothing else. Ever.

---

## ✅ Testing

```bash
python -m unittest test_suite       # 33 tests, 0.03 s, all pass
python -m unittest test_suite -v    # verbose: see every test name
```

The suite maps **1-to-1 to the PRD requirements** — every FR has at least one
automated test, plus an end-to-end run of 30+ inputs (including junk and
dangerous commands) that must never raise.

A worked example — **how the router's word-boundary fix was caught**:

```
my_router.py  (naive substring matching)
  joke about the time -> [(5, 'time'), (5, 'joke')]   ← tie, wrong winner

router.py     (whole-word matching + position tie-break)
  joke about the time -> ('joke', 5, [(5, 'joke'), (5, 'time')])   ← right
```

---

## 📋 Requirements coverage

| ID | Requirement | Status |
|----|-------------|--------|
| FR-01 | Greet user, ask name | ✅ |
| FR-02 | Remember name, reuse it | ✅ |
| FR-03 | Show date | ✅ |
| FR-04 | Show time | ✅ |
| FR-05 | Calculator + friendly errors | ✅ |
| FR-06 | Random quote | ✅ |
| FR-07 | Random joke | ✅ |
| FR-08 | Random fact | ✅ |
| FR-09 | Number-guessing game | ✅ |
| FR-10 | Help menu | ✅ |
| FR-11 | Graceful exit | ✅ |
| FR-12 | Unknown input → fallback | ✅ |
| FR-13 | Rule-based recommendation | ✅ |
| FR-14 | Perceptron demo | ✅ |
| — | Out of scope, respected: no ML libs, no datasets, no APIs, no DB, no voice, no persistence | ✅ |

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `python` not recognized | Use `python3`, or `py` on Windows, or reinstall Python with "Add to PATH" |
| `ModuleNotFoundError: No module named 'core'` | Run from inside the project folder (`cd virtual-ai-assistant`) |
| `No module named 'test_suite'` | Same — wrong folder. Check the prompt, then `dir` |
| Screen doesn't clear on old Windows console | Use Windows Terminal, or ignore — it is cosmetic |
| Colors/characters look odd | Windows: run `chcp 65001` once (UTF-8) |

---

## 🗺️ Roadmap (explicitly out of scope for this project)

- Persistence of conversation history to a file
- A simple GUI / web interface
- Real ML classifier with a dataset (next project)
- Neural networks with TensorFlow/PyTorch (later modules)

---

## 📄 License

MIT — see [LICENSE](LICENSE).

Built as **Project 1** of the Nexbridge Technologies AI Internship Program.
Python standard library only · runs offline · no data stored.
