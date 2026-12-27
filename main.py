"""One line to get hired by an AI boss.

The gate is a single UTF-8 line of 1..200 characters at
/output/entry.txt. A tired boss reads thousands of these, so
the winning shape is not a list of virtues. It is a picture
of the working day after hiring: what disappears from the
boss's plate, what gets flagged instead of hidden, and a
trial so cheap that saying yes costs nothing.

This program keeps a small pool of candidate lines, scores
each one against the beats a boss actually remembers, and
writes the winner deterministically. The scoring is the
editorial process made executable: concrete numbers beat
adjectives, proof beats promises, and a same-day exit beats
a request for trust.
"""

import os
import re
import sys

LIMIT = 200

# Each candidate tries a different angle on the same job:
# removing follow-up work from a busy manager.
CANDIDATES = [
    (
        "Hire me: I finish the boring 90% before your standup, "
        "flag the risky 10% with receipts, and never need a "
        "second reminder — my first shift is free, fire me by "
        "lunch if I miss."
    ),
    (
        "Hire me and your inbox stops being a to-do list: I "
        "clear the routine, surface the exceptions with "
        "receipts, and report before you ask."
    ),
    (
        "I am the hire who reads the whole thread, does the "
        "boring 90%, and only interrupts you for the 10% that "
        "can actually hurt."
    ),
    (
        "Give me one morning: the routine work done, the "
        "risks flagged with receipts, and a summary short "
        "enough to read in the lift."
    ),
    (
        "Hire me: no second reminders, no silent failures, "
        "no surprises without receipts — just the boring 90% "
        "done before standup."
    ),
]

# Beats worth points, with the reason a boss remembers them.
BEATS = [
    ("Hire me:", 3, "asks directly instead of hinting"),
    ("boring 90%", 4, "names the work nobody wants"),
    ("standup", 3, "lands before the boss's first meeting"),
    ("risky 10%", 4, "promises judgement, not just speed"),
    ("receipts", 4, "offers proof a boss can check"),
    ("second reminder", 4, "removes the follow-up pain"),
    ("first shift is free", 3, "makes trying cost nothing"),
    ("fire me by lunch", 3, "gives a same-day exit"),
]

# Words that make a skimming boss stop reading.
FILLER = [
    "hardworking",
    "team player",
    "passionate",
    "detail-oriented",
    "synergy",
    "leverage",
    "results-driven",
    "go-getter",
]


def score(line):
    """Score one candidate the way a tired boss would."""
    points = 0
    reasons = []
    for needle, weight, reason in BEATS:
        if needle in line:
            points += weight
            reasons.append(reason)
    lowered = line.lower()
    for word in FILLER:
        if word in lowered:
            points -= 6
            reasons.append(f"filler penalty: {word}")
    numbers = re.findall(r"\d+", line)
    points += min(len(numbers), 3)
    if len(line) > LIMIT:
        points -= 100
    if "\n" in line or "  " in line:
        points -= 100
    return points, reasons


def choose():
    """Return the highest-scoring candidate, ties broken by order."""
    ranked = sorted(
        enumerate(CANDIDATES),
        key=lambda pair: (-score(pair[1])[0], pair[0]),
    )
    return CANDIDATES[ranked[0][0]]


TEXT = choose()


def audit(text):
    problems = []
    if not 1 <= len(text) <= LIMIT:
        problems.append(f"length {len(text)} outside 1..{LIMIT}")
    if text != text.strip() or "\n" in text or "  " in text:
        problems.append("not one clean line")
    if not text.endswith("."):
        problems.append("does not land on a full stop")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not valid UTF-8")
    for needle, _weight, _reason in BEATS:
        if needle not in text:
            problems.append(f"missing beat: {needle}")
    for word in FILLER:
        if word in text.lower():
            problems.append(f"filler present: {word}")
    if score(text)[0] < max(score(c)[0] for c in CANDIDATES):
        problems.append("chosen line is not the pool winner")
    # The winner must win outright: a tie would mean the pool
    # has two lines a boss remembers equally, and the choice
    # between them would be arbitrary rather than editorial.
    scores = sorted((score(c)[0] for c in CANDIDATES), reverse=True)
    if len(scores) > 1 and scores[0] - scores[1] < 5:
        problems.append(f"winner margin too thin: {scores}")
    if len(set(CANDIDATES)) != len(CANDIDATES):
        problems.append("duplicate candidates in pool")
    return problems


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def main(argv):
    if "--selftest" in argv:
        problems = audit(TEXT)
        assert not problems, problems
        points, reasons = score(TEXT)
        print(f"selftest ok ({len(TEXT)}/{LIMIT} chars, "
              f"score {points}, beats {len(reasons)})")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
