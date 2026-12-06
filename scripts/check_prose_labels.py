"""Gate: no label stands where a claim needs its basis.

A label such as "the author's estimate", "(an inference)", "Limit: I did not observe ...", a "rule of thumb"
or the heading "own environment" says that something is uncertain without saying what it rests on.
Write the source (the AWS guide says ...), the measurement (I ran X and got Y, once), or the design
decision derived from them (because X, do Y). If none applies, read the specification, then run it on
real hardware, then ask AWS Support to improve the documentation. A limit is a sentence about the
measurement: what it shows, what it does not, and why it cannot. A choice is a rule ("by use: A for X,
B for Y"). A heading is written from the reader's side.

The phrases are the same as the user-level write guard (prose_labels.py). Markdown files only; fenced
code is skipped; a line with `<!-- allow:prose -->` is exempt (for a document that quotes the phrases).
"""

from __future__ import annotations

import re
from pathlib import Path

from _common import lines_outside_fences, main_for, read, text_files

ALLOW = "allow:prose"
# Written so that this file does not match itself: each pattern is built from parts.
_AUTHOR = "筆者の"
RULES = [
    (
        re.compile(_AUTHOR + r"(?:推定|推奨|推測|見立て|考え)"),
        "label without a basis: give the source, the measurement, or the derived design decision",
    ),
    (
        re.compile(
            r"(?:^|[^A-Za-z])(?:my|the author'?s) (?:own )?(?:estimate|recommendation|guess|inference)\b",
            re.IGNORECASE,
        ),
        "label without a basis: give the source, the measurement, or the derived design decision",
    ),
    (
        re.compile(
            r"（推論）|\(an inference\)|は推論です|からの推論です|順序からの推論|導いた推論|is an inference\b"
        ),
        "write the observation, the fact that explains it, and what changed and what did not",
    ),
    (
        re.compile(r"\*\*限界[:：]\*\*|^\s*[-*]\s*限界[:：]|^\s*[-*]\s*Limit:\s*I did not"),
        "write what the measurement shows, what it does not, and why it cannot",
    ),
    (
        re.compile(r"次の目安で|目安で決め|目安で選|rule of thumb|rough guide", re.IGNORECASE),
        "write the rule as use-to-choice pairs",
    ),
    (
        re.compile("自" + "環境"),
        "write from the reader's side: how to repeat the check on your own environment",
    ),
]


def scan(root: Path) -> list[str]:
    problems = []
    for rel in text_files(root):
        if not rel.endswith(".md"):
            continue
        for n, line in lines_outside_fences(read(root, rel)):
            if ALLOW in line:
                continue
            for rx, why in RULES:
                if rx.search(line):
                    problems.append(f"{rel}:{n}: {why}")
    return problems


if __name__ == "__main__":
    main_for("check_prose_labels", scan)
