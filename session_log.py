"""
session_log.py — In-memory session statistics and the end-of-session report.

WHY NO FILE IS WRITTEN
----------------------
The PRD (section 9, "Out of Scope") says: "Persistent storage across
sessions — all state resets on restart."
So Nova keeps its session statistics in RAM only. When the program
closes, everything is gone — exactly as the specification requires.
(The report is printed to the screen, not saved to disk.)

WHAT IS TRACKED
---------------
* how many commands were typed this session
* how many were handled successfully vs. fell back to 'unknown'
* the most recent intents (a tiny usage history)

This gives us "observability": knowing what the assistant actually did.
Real production systems track the same kind of health metrics.

Allowed libraries: standard library only.
"""

# Session statistics — a single dictionary that lives in memory.
session_stats = {
    "total_commands": 0,
    "unknown_count": 0,
    "blocked_count": 0,
    "intent_history": [],       # last 20 intents, most recent last
}


def record_command(intent_name):
    """Update the counters after one command has been processed."""
    session_stats["total_commands"] += 1

    if intent_name == "unknown":
        session_stats["unknown_count"] += 1
    if intent_name == "blocked":
        session_stats["blocked_count"] += 1

    history = session_stats["intent_history"]
    history.append(intent_name)
    del history[:-20]                # keep only the last 20 entries


def build_session_report(user_name):
    """Return a short human-readable summary of the session (printed, not saved)."""
    s = session_stats
    handled = s["total_commands"] - s["unknown_count"] - s["blocked_count"]
    success_rate = 0.0
    if s["total_commands"] > 0:
        success_rate = 100.0 * handled / s["total_commands"]

    return (
        f"Session summary for {user_name}:\n"
        f"  commands processed : {s['total_commands']}\n"
        f"  understood         : {handled} ({success_rate:.0f}%)\n"
        f"  not understood     : {s['unknown_count']}\n"
        f"  blocked by safety  : {s['blocked_count']}\n"
        f"  last intents       : {', '.join(s['intent_history'][-8:]) or '(none)'}"
    )


def reset():
    """Clear all statistics (used at startup and by tests)."""
    session_stats["total_commands"] = 0
    session_stats["unknown_count"] = 0
    session_stats["blocked_count"] = 0
    session_stats["intent_history"].clear()


# ----------------------------------------------------------------------
# Self-test:  python session_log.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    for name in ("time", "joke", "unknown", "blocked", "calculate", "joke"):
        record_command(name)
    print(build_session_report("Priya"))
    print("session_log.py self-test complete.")
