"""
datetime_utils.py — Date and time reporting  (FR-03, FR-04).

WHAT IT DOES
------------
Reads the computer's clock and returns it as friendly text.

WHY A SEPARATE FILE?
--------------------
If we ever want to change the format (e.g. "3:45 PM" to "15:45"),
we change it in ONE place and every feature that shows a time updates.

Allowed libraries: standard library only (datetime).
"""

from datetime import datetime

# Format strings explained:
#   %A  full weekday name   -> Tuesday
#   %d  day of month        -> 15
#   %B  full month name     -> December
#   %Y  4-digit year        -> 2026
#   %I:%M %p  hour:minute + AM/PM  -> 03:45 PM  (no leading zero: 3:45 PM)
#   %H:%M 24-hour clock     -> 15:45
DATE_FORMAT = "%A, %d %B %Y"
TIME_FORMAT_12 = "%I:%M %p"
TIME_FORMAT_24 = "%H:%M"


def _trim_leading_zero(time_text):
    """'03:45 PM' -> '3:45 PM'  (nicer to read aloud)."""
    if time_text.startswith("0"):
        return time_text[1:]
    return time_text


def get_current_time():
    """Return a sentence containing the current local time (12-hour format)."""
    now = datetime.now()
    friendly = _trim_leading_zero(now.strftime(TIME_FORMAT_12))
    return f"It's currently {friendly}."


def get_current_time_24h():
    """Return the current local time in 24-hour format, e.g. '15:45'."""
    return datetime.now().strftime(TIME_FORMAT_24)


def get_current_date():
    """Return a sentence containing today's full date, e.g. 'Tuesday, 15 December 2026'."""
    today = datetime.now().strftime(DATE_FORMAT)
    return f"Today is {today}."


def get_hour():
    """Return the current hour as an integer from 0 to 23 (used by the rules)."""
    return datetime.now().hour


# ----------------------------------------------------------------------
# Self-test:  python datetime_utils.py
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print(get_current_time())
    print(get_current_date())
    print("Hour (0-23):", get_hour())
    print("datetime_utils.py self-test complete.")
