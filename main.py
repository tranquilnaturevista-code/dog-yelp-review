#!/usr/bin/env python3
"""A Dog's One-Line Yelp Review - entry program.

Writes one plain-text line to /output/entry.txt
(or $OUTPUT_DIR/entry.txt for local testing).

Candidates considered, judged in the brief's order - (1) on-subject
dog Yelp review of an everyday subject, (2) thinks like a dog
(smells/snacks/doorbells drive the verdict), (3) last line lands
as a punchline re-reading the rest, (4) one line, no wasted
clauses, (5) the star rating is itself part of the joke. Fresh
subjects only: the brief's own examples (vet, vacuum, mailman,
bath time, dropped cheese) were avoided.

1. Treadmill, one star: human walks an hour, smells nothing,
   chases nothing, arrives nowhere, then calls the dog lazy.
   - Strong turn, but "lazy" is a human priority wearing a
     collar, and treadmill jokes are a familiar shape.
2. Automatic feeder, one star: knows exactly when dinner is,
   gives exactly dinner, never falls for the dog's eyes.
   - Pure snack logic, yet the punchline is the expected one:
     any reader sees the begging-eyes ending coming.
3. Dishwasher, five stars: plates go in smelling like chicken,
   come out clean, and the dog is still not allowed to help.
   - Smell-driven and specific, but five stars fights the
     complaint instead of completing it.
4. Chosen: the mirror dog, two stars. It barks when the dog
   barks and sits when the dog sits - company worth two stars -
   but after three years it still does not smell like anyone.
   Smell is how a dog knows who someone is, so the final clause
   re-reads the whole review: the loyal companion is, by the
   only evidence a dog trusts, nobody at all. The two stars are
   the joke's arithmetic, and the subject is fresh.

The program validates the line against the competition gate
before writing: UTF-8 text, 1-200 characters, not only
whitespace, a single line.
"""

import os
import sys

LINE = (
    "★★☆☆☆ Mirror dog: barks when I bark, sits when I sit, "
    "and after three years still doesn't smell like anyone."
)

GATE_MIN = 1
GATE_MAX = 200


def gate_problems(text):
    """Return a list of gate failures for text ([] means it passes)."""
    problems = []
    if not text.strip():
        problems.append("entry is blank or only whitespace")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if not GATE_MIN <= len(text) <= GATE_MAX:
        problems.append(
            "entry is %d characters, gate needs %d-%d"
            % (len(text), GATE_MIN, GATE_MAX)
        )
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if "  " in text:
        problems.append("entry must not contain double spaces")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        problems.append("entry contains control characters")
    # A Yelp review needs its star rating: exactly five star
    # glyphs (filled ★ or empty ☆) up front, so a line that
    # lost its rating in an edit cannot slip through the gate.
    stars = text[:5]
    if len(stars) != 5 or any(ch not in "★☆" for ch in stars):
        problems.append("entry must open with a five-star rating (★/☆)")
    elif not text[5:6] == " ":
        problems.append("star rating must be followed by a space")
    return problems


def main():
    problems = gate_problems(LINE)
    if problems:
        for problem in problems:
            print("gate failure: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    # Byte-exact read-back: compare the raw UTF-8 bytes on disk
    # against the chosen line, so a stray BOM or trailing
    # newline cannot hide behind text-mode translation.
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != LINE.encode("utf-8"):
        print("entry on disk differs from the chosen line", file=sys.stderr)
        return 1
    try:
        written = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        print("entry on disk is not valid UTF-8", file=sys.stderr)
        return 1
    problems = gate_problems(written)
    if problems:
        for problem in problems:
            print("gate failure on disk: %s" % problem, file=sys.stderr)
        return 1

    print(
        "Wrote entry.txt: %d characters (%d bytes)"
        % (len(written), len(written.encode("utf-8")))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
