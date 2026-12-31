"""Gate: the workload entry page lets a reader or an agent answer "what do I read" from the page alone.
1. Every workload row links something in each phase column (design, build, operate).
2. Every question maps to a workload row, every row is reached by at least one question, and the
   first page named for a question is one of the links in that row.
3. Relative links exist, every pinned Spoke is linked at least once, and the page is reachable from
   the README files, llms.txt, AGENTS.md, the agent navigation page and the Spoke relations pages.
4. The Japanese and English pages have the same number of rows and questions.
"""

from __future__ import annotations

import re
from pathlib import Path

from _common import OWNER_URL, main_for, pinned, read

ENTRY = {"ja": "docs/workload-entry.md", "en": "docs/workload-entry.en.md"}
HEADS = {"ja": ("ワークロード", "問い"), "en": ("Workload", "Question")}
REACHED_FROM = (
    "README.md",
    "README.en.md",
    "llms.txt",
    "AGENTS.md",
    "docs/agent/cross-spoke-navigation.md",
    "docs/spoke-relations.md",
    "docs/spoke-relations.en.md",
)
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")


def tables(text: str) -> list[list[list[str]]]:
    out, cur = [], []
    for line in text.splitlines():
        if line.startswith("|"):
            cur.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def scan_page(root: Path, lang: str, spokes: dict[str, str]) -> tuple[list[str], int, int]:
    rel = ENTRY[lang]
    if not (root / rel).exists():
        return [f"{rel} is missing"], 0, 0
    text = read(root, rel)
    problems: list[str] = []
    rows, questions = {}, []
    for t in tables(text):
        head = t[0][0]
        if head == HEADS[lang][0]:
            for r in t[2:]:
                rows[r[0]] = r
        elif head == HEADS[lang][1]:
            questions = t[2:]
    if not rows:
        problems.append(f"{rel}: no workload table (first header '{HEADS[lang][0]}')")
    for name, r in rows.items():
        if len(r) != 4:
            problems.append(f"{rel}: row '{name}' has {len(r)} columns, expected 4")
            continue
        for phase, c in zip(("design", "build", "operate"), r[1:], strict=True):
            if not LINK.search(c):
                problems.append(f"{rel}: row '{name}' has no link in the {phase} column")
    reached = set()
    for q in questions:
        if len(q) != 3:
            problems.append(f"{rel}: question row has {len(q)} columns, expected 3: {q[0][:40]}")
            continue
        if q[1] not in rows:
            problems.append(f"{rel}: question '{q[0][:40]}' names an unknown row '{q[1]}'")
            continue
        reached.add(q[1])
        target = LINK.search(q[2])
        row_links = {m for c in rows[q[1]][1:] for m in LINK.findall(c)}
        if not target or target.group(1) not in row_links:
            problems.append(f"{rel}: first page of question '{q[0][:40]}' is not a link in row '{q[1]}'")
    for name in rows:
        if name not in reached:
            problems.append(f"{rel}: no question reaches row '{name}'")
    for url in LINK.findall(text):
        if not url.startswith("http") and not (root / "docs" / url.split("#")[0]).exists():
            problems.append(f"{rel}: relative link '{url}' does not exist")
    for name in spokes:
        if f"{OWNER_URL}/{name}/blob/" not in text:
            problems.append(f"{rel}: pinned Spoke {name} is never linked (remove the pin or link it)")
    return problems, len(rows), len(questions)


def scan(root: Path) -> list[str]:
    try:
        spokes = pinned(root).spokes
    except (ValueError, FileNotFoundError) as exc:
        return [f"docs/reference-pins.md: {exc}"]
    problems, counts = [], {}
    for lang in ("ja", "en"):
        p, n_rows, n_q = scan_page(root, lang, spokes)
        problems += p
        counts[lang] = (n_rows, n_q)
    if counts["ja"] != counts["en"]:
        problems.append(
            f"ja and en entry pages differ in (rows, questions): {counts['ja']} vs {counts['en']}"
        )
    for rel in REACHED_FROM:
        if not (root / rel).exists() or "workload-entry" not in read(root, rel):
            problems.append(f"{rel}: does not link to the workload entry page")
    return problems


if __name__ == "__main__":
    main_for("check_workload_entry", scan)
