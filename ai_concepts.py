"""
ai_concepts.py — The AI / ML / DL concept demonstrations  (FR-13, FR-14).

THIS IS THE FILE YOUR MENTOR WILL ASK ABOUT MOST.
Read every docstring in this file before the review. Each function is a
tiny, honest demonstration of ONE idea, built with plain Python only.

    FR-13  rule-based decision  -> recommend_activity()   ("what should I do?")
    FR-14  perceptron           -> perceptron_demo()      ("perceptron")

Bonus demos:
    explain_concepts()  -> 'concepts'  : a printed mini-lesson
    compare_with_model() -> 'model'    : rule-based vs learned difference

Allowed libraries: standard library only.
"""

from datetime import datetime
from core import ask

# ======================================================================
# 1) RULE-BASED DECISION SYSTEM  (FR-13)
# ======================================================================

def recommend_activity(hour=None):
    """
    Recommend an activity based on the current hour, using a chain of
    if / elif / else rules.

    AI CONCEPT — RULE-BASED SYSTEM:
    The knowledge lives in hand-written rules ("if it is morning -> ...").
    The program does not "learn"; a human wrote every branch.
    This is exactly how expert systems from the 1980s worked.

    AI CONCEPT — RULE-BASED CLASSIFICATION:
    The hour is a *feature*. The activity is a *class* (label).
    The if/elif chain is the *decision boundary* between classes.
    """
    hour = datetime.now().hour if hour is None else hour

    if 0 <= hour < 5:
        activity, reason = "rest or plan your next day", "it's very late"
    elif 5 <= hour < 12:
        activity, reason = "study or exercise", "your mind is fresh in the morning"
    elif 12 <= hour < 15:
        activity, reason = "eat lunch, then take a short walk", "it's lunchtime and you need energy"
    elif 15 <= hour < 18:
        activity, reason = "practise coding on a small project", "it's a good focused-work window"
    elif 18 <= hour < 21:
        activity, reason = "review what you learned, then relax", "the day is winding down"
    else:
        activity, reason = "read a little, wind down, and sleep on time", "it's getting late"

    return f"Since {reason}, I suggest you {activity}. (Rule applied: hour = {hour})"


# ======================================================================
# 2) SIMPLIFIED PERCEPTRON  (FR-14)
# ======================================================================

# One artificial neuron has three parts:
#   inputs  x  : numbers we feed in            (e.g. hours studied, attendance)
#   weights w  : how much each input matters    (e.g. 0.6 and 0.3)
#   bias    b  : an extra nudge added to the sum (e.g. -0.5)
#
# weighted_sum = x1*w1 + x2*w2 + ... + b
# output       = 1 if weighted_sum > 0 else 0     (a "step" activation)

PERCEPTRON_WEIGHTS = (0.6, 0.3)
PERCEPTRON_BIAS = -0.5


def step_activation(value):
    """
    The activation function: turns any number into 0 or 1.

    AI CONCEPT — ACTIVATION FUNCTION:
    Without an activation function a neuron is just a calculator.
    The activation is what lets the neuron make a DECISION ("fire"
    or "not fire"), which is the foundation of every neural network.
    """
    return 1 if value > 0 else 0


def neuron(inputs, weights, bias):
    """
    One artificial neuron: multiply -> add -> activate.

    AI CONCEPT — FORWARD PROPAGATION:
    Information moves in one direction:
        inputs -> multiply by weights -> add bias -> activation -> output
    That one-directional flow is called forward propagation.
    """
    weighted_sum = bias                      # start with the bias
    for x, w in zip(inputs, weights):        # then add each input * weight
        weighted_sum += x * w
    return step_activation(weighted_sum), weighted_sum


def perceptron_demo():
    """
    FR-14 demo: ask for two simple inputs and report the neuron's output.

    THE STORY WE TELL THE USER (makes it meaningful, not just arithmetic):
    "Will you pass tomorrow's quiz?" — a tiny model:
        input 1 = hours studied        (weight 0.6 — matters a lot)
        input 2 = attended classes     (weight 0.3 — matters a bit)
        bias    = -0.5                 (you start with a small advantage)
    If the weighted sum is positive, the neuron outputs 1 = 'likely yes'.
    """
    print("\nLet's run a single artificial neuron (a perceptron).")
    print("Story: I will 'predict' if you'll pass a quiz.")
    print("  input 1 = hours you studied   (weight 0.6)")
    print("  input 2 = classes attended (0 or 1)  (weight 0.3)")
    print("  bias = -0.5\n")

    inputs = []
    for label in ("Hours studied (0-10): ", "Attended classes? (1 = yes, 0 = no): "):
        while True:
            raw = ask(label)
            if raw == "":
                # EOF (piped input ended) or empty answer: use 0 and move on
                # instead of crashing — keeps the demo safe in every mode.
                inputs.append(0.0)
                break
            try:
                inputs.append(float(raw))
                break
            except ValueError:
                print("  Please type a number, e.g. 4 or 0.")

    output, weighted_sum = neuron(inputs, PERCEPTRON_WEIGHTS, PERCEPTRON_BIAS)

    print(f"\n  weighted sum = {inputs[0]}*{PERCEPTRON_WEIGHTS[0]} + "
          f"{inputs[1]}*{PERCEPTRON_WEIGHTS[1]} + ({PERCEPTRON_BIAS}) = {weighted_sum:.2f}")
    print(f"  activation: {weighted_sum:.2f} > 0 ? -> {output}")
    verdict = "likely to pass" if output == 1 else "needs more preparation"
    print(f"  So the neuron predicts: {verdict}.\n")

    print("IMPORTANT: this is NOT a trained model. The weights were chosen")
    print("by hand — a real AI would LEARN its weights from data (that is")
    print("what 'training' means). This shows the neuron's *mechanics*.\n")

    return output


# ======================================================================
# 3) OPTIONAL HIDDEN LAYER — two neurons in a row  (concept only)
# ======================================================================

def two_layer_demo():
    """
    AI CONCEPT — HIDDEN LAYER / DEEP NETWORK:
    Feed the output of neuron 1 into neuron 2. Stacking neurons in
    layers is exactly what makes a network "deep". No library, no
    training — just two calls to the same neuron() function.
    """
    first_output, first_sum = neuron((2.0, 1.0), (0.6, 0.3), -0.5)
    second_output, second_sum = neuron((first_output,), (1.0,), -0.5)
    return (f"Layer 1 -> {first_output} (sum {first_sum:.2f});  "
            f"Layer 2 -> {second_output} (sum {second_sum:.2f}). "
            "Two stacked neurons = a tiny 'deep' network.")


# ======================================================================
# 4) RULES VS LEARNING  (a talking point for the review)
# ======================================================================

def compare_with_model():
    """
    Explain, in plain words, what a real trained model would do
    differently from our rule-based assistant. This is a favourite
    interview question: 'What is the difference between rule-based AI
    and machine learning?'
    """
    return (
        "Rule-based (what I am): a human writes the if/elif rules. "
        "I am predictable, explainable, and need no data.\n"
        "Machine learning: you show a model thousands of examples and it "
        "LEARNS weights/rules from data. It can handle messy inputs but "
        "is harder to explain.\n"
        "Deep learning: a neural network with many layers of neurons "
        "like our perceptron, trained on huge datasets."
    )


def explain_concepts():
    """A short printed mini-lesson, used by the 'concepts' command."""
    print("\n" + "=" * 52)
    print("  MINI LESSON — the AI ideas inside this assistant")
    print("=" * 52)
    print("""
1. RULE-BASED SYSTEM
   An assistant whose behaviour is written as explicit if/elif rules.
   In this project: the router in router.py + recommend_activity() here.

2. KEYWORD DETECTION / INTENT RECOGNITION
   Guessing WHAT the user wants from words in the sentence.
   In this project: score_intents() in router.py (weighted keywords).

3. CLASSIFICATION
   Sorting an input into one of several fixed categories.
   In this project: the hour -> "study time / lunch time / rest time".

4. ARTIFICIAL NEURON (PERCEPTRON)
   Multiplies inputs by weights, adds a bias, applies an activation.
   In this project: neuron() in ai_concepts.py.

5. ACTIVATION FUNCTION
   Decides whether a neuron "fires" (outputs 1) or not (outputs 0).
   In this project: step_activation().

6. FORWARD PROPAGATION
   The one-way flow: inputs -> weights -> bias -> activation -> output.

7. HIDDEN LAYER / DEEP NETWORK
   A neuron whose input is another neuron's output. Stacking them
   makes a network "deep". In this project: two_layer_demo().

8. TRAINING (what we do NOT do)
   A real model LEARNS weights from data. Our weights are fixed by a
   human. That is the difference between rule-based AI and ML.
""")
    print("=" * 52)


# ----------------------------------------------------------------------
# Self-test:  python ai_concepts.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print("recommend_activity(9)  ->", recommend_activity(9))
    print("recommend_activity(13) ->", recommend_activity(13))
    print("recommend_activity(22) ->", recommend_activity(22))
    print("neuron([4, 1], (0.6, 0.3), -0.5) ->", neuron([4, 1], PERCEPTRON_WEIGHTS, PERCEPTRON_BIAS))
    print("neuron([0, 0], (0.6, 0.3), -0.5) ->", neuron([0, 0], PERCEPTRON_WEIGHTS, PERCEPTRON_BIAS))
    print("two_layer_demo() ->", two_layer_demo())
    print("ai_concepts.py self-test complete.")
