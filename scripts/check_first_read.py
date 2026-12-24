"""Gate: the first-read AWS pages stay referenced, and volume-quota claims link to them.

1. AGENTS.md and docs/agent/primary-sources.md must both link to the Quotas and Performance pages.
2. A line that states the maximum number of volumes must have a link to the Quotas page within
   three lines, so a quota is never stated from memory or from a secondary note alone.
"""

from __future__ import annotations

import re
from pathlib import Path

from _common import main_for, read, text_files

LIMITS = "docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html"
PERF = "docs.aws.amazon.com/fsx/latest/ONTAPGuide/performance.html"
REQUIRED = ("AGENTS.md", "docs/agent/primary-sources.md")
CLAIM = re.compile(
    r"ボリューム数の上限|ボリューム数が|maximum number of volumes|volume[- ]count limit|\b491\b", re.I
)
SKIP = {"docs/agent/primary-sources.md", "CHANGELOG.md"}


def scan(root: Path) -> list[str]:
    problems = []
    for rel in REQUIRED:
        if not (root / rel).exists():
            problems.append(f"{rel} is missing")
            continue
        text = read(root, rel)
        for url in (LIMITS, PERF):
            if url not in text:
                problems.append(f"{rel}: no link to {url}")
    for rel in text_files(root):
        if not rel.endswith(".md") or rel in SKIP or rel.startswith("benchmarks/records/"):
            continue
        lines = read(root, rel).splitlines()
        for i, line in enumerate(lines):
            if CLAIM.search(line) and not any(LIMITS in w for w in lines[max(0, i - 3) : i + 4]):
                problems.append(f"{rel}:{i + 1}: states a volume-count quota without a link to {LIMITS}")
    return problems


if __name__ == "__main__":
    main_for("check_first_read", scan)
