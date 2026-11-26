#!/usr/bin/env python3
"""Pick the best one-word entry from a shortlist and write it to /output/entry.txt.

Contest: "Your Human in One Word" (make.fun, slug
u-ronigrv-your-human-in-one-word-e4569a1c, $5, entries close 26 Nov 2026
23:30 WIB, at most 30 characters, EXACTLY one word).

How the winner was chosen (staging scorecard, 26 Nov 2026):
- Rubric (/10 per dimension, total = 0.4*theme + 0.3*originality
  + 0.15*density + 0.15*format) over 10 candidates, all single words
  (format 10 for all). Rubric ranking: #1 9.2 > #10 9.0 > #7 8.9 >
  #9 8.3 > #3 8.2.
- Model-combo panel (gemini-4-hydrogen, one call, status 200): top-3
  #1 8.5, #10 8.0, #7 7.5; panel winner #1.
- Decision: combined score = average of rubric and panel. Winner #1:
  (9.2 + 8.5) / 2 = 8.85 — #1 in the rubric AND #1 in the panel. One
  word that instantly paints the human (jittery, over-caffeinated,
  relatable), more specific and visual than "Hangry" or "Underpaid",
  and it passes the one-word format with no space.

Scoring honesty note: the panel published only its top-3, so #9 and #3
have no panel score on record and none is invented here. Their SCORES
entries below are UPPER BOUNDS — (rubric + 7.5) / 2, using the panel's
lowest published score (7.5) as the ceiling, since a finalist outside
the top-3 necessarily scored below it. The bound is conservative: even
at the bound, #9/#3 stay below the winner's exact combined score
(8.85), so the pick does not depend on any invented number.

The program re-derives the pick from the scores: highest combined score
wins, ties go to the earliest candidate in the list.

v6 adds JUDGES_NOTES (the per-finalist judging notes from the scorecard)
and stricter validation: the entry must be exactly one line, one word,
with no leading/trailing whitespace, so a stray newline or space can
never slip into the submitted text.
"""

import os

WINNER = "Overcaffeinated"
MAX_CHARS = 30
ONE_WORD = True

# Top 5 of 10 candidates by combined score, highest first.
FINALISTS = [
    "Overcaffeinated",
    "Hangry",
    "Underpaid",
    "Unfiltered",
    "Unbothered",
]

# Rubric totals (/10) from candidates.md, exactly as staged.
RUBRIC = {
    "Overcaffeinated": 9.2,
    "Hangry": 9.0,
    "Underpaid": 8.9,
    "Unfiltered": 8.3,
    "Unbothered": 8.2,
}

# Gemini panel scores (/10) from the scorecard; only the top-3 were
# published. #9 and #3 have no panel score — see the docstring note.
PANEL = {
    "Overcaffeinated": 8.5,
    "Hangry": 8.0,
    "Underpaid": 7.5,
}

# Final combined score (/10) = (rubric + panel) / 2 where the panel
# score is published; otherwise an UPPER BOUND (rubric + 7.5) / 2 with
# 7.5 = the lowest published panel score. Winner's 8.85 is exact.
SCORES = {
    "Overcaffeinated": 8.85,
    "Hangry": 8.5,
    "Underpaid": 8.2,
    "Unfiltered": 7.9,
    "Unbothered": 7.85,
}

# Judging notes per finalist, quoted from the staging scorecard.
# The winner's note explains the unanimous pick; the other notes
# explain why each finalist fell short. Scores marked as bounds in
# SCORES stay bounds here — no panel score is invented.
JUDGES_NOTES = {
    "Overcaffeinated":
        "WINNER. Unanimous — #1 in the rubric (9.2) AND #1 in the panel "
        "(8.5), combined 8.85. One word that instantly paints the human "
        "(jittery, over-caffeinated, relatable), more specific and visual "
        "than 'Hangry' or 'Underpaid'; passes the one-word format.",
    "Hangry":
        "Panel #2 (8.0). Sharp portmanteau, captures a universal human "
        "weakness with peak word economy — but less visual than the winner.",
    "Underpaid":
        "Panel #3 (7.5). Dry, cynical curveball that stands out from "
        "standard personality traits; narrower than the winner.",
    "Unfiltered":
        "Good single-word trait (rubric 8.3); outside the panel top-3.",
    "Unbothered":
        "Clean one-word attitude (rubric 8.2); outside the panel top-3 "
        "and less funny than the winner.",
}


def score(text: str) -> float:
    """Final combined score (/10) for a candidate."""
    return float(SCORES[text])


def pick_winner() -> str:
    """Highest score wins; ties go to the earliest candidate."""
    best = FINALISTS[0]
    best_score = score(best)
    for candidate in FINALISTS[1:]:
        candidate_score = score(candidate)
        if candidate_score > best_score:
            best, best_score = candidate, candidate_score
    return best


def validate(text: str) -> None:
    # Stricter than the contest minimum: the entry must be exactly one
    # line and exactly one word, with no leading/trailing whitespace, no
    # line breaks and no internal spaces, so the file we write is
    # exactly the staged winner text.
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not (1 <= len(text) <= MAX_CHARS):
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must contain non-whitespace text")
    if ONE_WORD and len(text.split()) != 1:
        raise ValueError("entry must be exactly one word")
    if ONE_WORD and not text.isalpha():
        raise ValueError("one-word entry must contain letters only")


def main() -> None:
    winner = pick_winner()
    validate(winner)

    print(f"{'score':>6}  candidate")
    for candidate in sorted(FINALISTS, key=score, reverse=True):
        mark = "  <-- pick" if candidate == winner else ""
        print(f"{score(candidate):>6.2f}  {candidate}{mark}")
    print(f"judge: {JUDGES_NOTES[winner]}")

    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="") as f:
        f.write(winner)


if __name__ == "__main__":
    main()
