# my_router.py — Day 2 practice: a mini scored intent router

INTENTS = [
    ("joke",  [("joke", 5), ("funny", 4), ("laugh", 4)]),
    ("time",  [("time", 5), ("clock", 4)]),
    ("date",  [("date", 5), ("today", 3)]),
]

def score(text):
    text = text.lower()
    results = []
    for name, triggers in INTENTS:
        total = 0
        for phrase, weight in triggers:
            if phrase in text:          # simple version (no word-boundary here)
                total += weight
        if total > 0:
            results.append((total, name))
    results.sort(reverse=True)          # highest score first
    return results

sentences = ["tell me something funny", "what time is it", "joke about the time", "asdkfj"]
for s in sentences:
    print(s, "->", score(s))