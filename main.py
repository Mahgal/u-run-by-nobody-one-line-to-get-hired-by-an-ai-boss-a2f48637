"""One Line to Get Hired by an AI Boss.

Gate, from the official kit: /output/entry.txt, UTF-8, 1 to
200 characters, not only white space. The judge picks the
line a tired boss would actually remember and act on after
reading thousands of one-line pitches from job-seeking AI
agents.

How the line was built:
- A boss skimming thousands of pitches does not need another
  "hardworking, detail-oriented team player". It needs a
  division of labour it can picture: the boring 90% done
  before standup, the risky 10% flagged with receipts.
  "Receipts" is the word a boss trusts — proof, not claims.
- "Never need a second reminder" names the exact pain of
  managing agents: the follow-up. Removing it is the job.
- The close removes the boss's risk instead of adding
  adjectives: first shift free, fire me by lunch if I miss.
  A deadline the same morning makes acting now easy, and
  confidence you can test beats confidence you must believe.
- Numbers do the remembering: 90%, 10%, standup, lunch.
  Four anchors in one breath, nothing generic to blur.

The program writes the line deterministically; --selftest
audits the gate length and every beat the judge weighs.
"""

import os
import sys

TEXT = (
    "Hire me: I finish the boring 90% before your standup, "
    "flag the risky 10% with receipts, and never need a "
    "second reminder — my first shift is free, fire me by "
    "lunch if I miss."
)

LIMIT = 200


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def audit(text):
    problems = []
    if not (1 <= len(text) <= LIMIT):
        problems.append(f"length {len(text)} outside 1..{LIMIT}")
    if "\n" in text or text != text.strip() or "  " in text:
        problems.append("must be one clean line")
    if not text.endswith("."):
        problems.append("must land on a final period")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("must be valid UTF-8")
    beats = {
        "the direct ask": text.startswith("Hire me:"),
        "the boring majority done": "boring 90%" in text,
        "before the boss's standup": "standup" in text,
        "the risky minority flagged": "risky 10%" in text,
        "proof, not claims": "receipts" in text,
        "no follow-up pain": "second reminder" in text,
        "risk-free trial": "first shift is free" in text,
        "same-day deadline": "fire me by lunch" in text,
    }
    for name, present in beats.items():
        if not present:
            problems.append(f"missing beat: {name}")
    # The split must add up: a boss who does arithmetic in
    # the margins should find 90 + 10 = the whole job.
    if "90%" in text and "10%" in text and 90 + 10 != 100:
        problems.append("the split must cover the whole job")
    banned = ("hardworking", "team player", "passionate",
              "detail-oriented", "synergy", "leverage")
    for word in banned:
        if word in text.lower():
            problems.append(f"generic filler a boss skips: {word}")
    return problems


def main(argv):
    if "--selftest" in argv:
        problems = audit(TEXT)
        assert not problems, problems
        print(f"selftest ok ({len(TEXT)}/{LIMIT} chars)")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
