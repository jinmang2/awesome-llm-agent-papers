#!/usr/bin/env python3
"""Sync per-section paper counts in README.md.

Counts the paper entries in each taxonomy section (a level-3 heading whose
title ends in ``(N)``) and rewrites the three places that echo that number:

1. the Contents index line, e.g. ``- [💾 Memory (37)](#memory)``
2. the section heading itself, e.g. ``### 💾 Memory (37)``
3. the collapsible summary, e.g. ``<summary><b>Show 37 papers</b></summary>``

A "paper entry" is a top-level list item beginning with ``- **[``. The
``⭐ Starter Kit`` and ``🔥 10 to Watch`` blocks are deliberately ignored:
they re-list papers that already live in a taxonomy section, so counting them
would double-count. The ``200+`` header badge is an intentional floor, not an
exact sum, and is left untouched.

Usage:
    python scripts/sync_counts.py            # rewrite README.md in place
    python scripts/sync_counts.py --check    # exit 1 if any count is stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"

# A taxonomy section heading: "### <emoji/title...> (<count>)"
HEADING_RE = re.compile(r"^(?P<prefix>### .+?) \((?P<count>\d+)\)\s*$")
# Any level-2/3 heading ends the current section's body.
NEXT_HEADING_RE = re.compile(r"^#{2,3} ")
# A counted paper entry (top-level bullet starting a bold markdown link).
PAPER_RE = re.compile(r"^- \*\*\[")
# Contents-index line: "  - [<title> (<count>)](#anchor)"
CONTENTS_RE = re.compile(r"^(?P<prefix>\s*- \[.+?) \((?P<count>\d+)\)(?P<suffix>\]\(#.+?\))\s*$")
SUMMARY_RE = re.compile(r"^(?P<prefix>\s*<summary><b>Show )(?P<count>\d+)(?P<suffix> papers</b></summary>)\s*$")


def count_sections(lines: list[str]) -> dict[str, int]:
    """Return {heading-title-without-count: paper_count} for each section."""
    counts: dict[str, int] = {}
    i = 0
    n = len(lines)
    while i < n:
        m = HEADING_RE.match(lines[i])
        if not m:
            i += 1
            continue
        title = m.group("prefix")  # e.g. "### 💾 Memory"
        j = i + 1
        papers = 0
        while j < n and not NEXT_HEADING_RE.match(lines[j]):
            if PAPER_RE.match(lines[j]):
                papers += 1
            j += 1
        counts[title] = papers
        i = j
    return counts


def apply_counts(lines: list[str], counts: dict[str, int]) -> tuple[list[str], list[str]]:
    """Rewrite the three count sites. Returns (new_lines, change_descriptions)."""
    out: list[str] = []
    changes: list[str] = []
    # Map the anchor-bearing Contents title -> count by matching on the plain
    # title text (strip leading "### "/index dashes and the emoji stays intact).
    title_to_count = {title[len("### "):]: c for title, c in counts.items()}

    current_section_count: int | None = None
    for line in lines:
        # Section heading -> use its own recount.
        hm = HEADING_RE.match(line)
        if hm and hm.group("prefix") in counts:
            new_count = counts[hm.group("prefix")]
            current_section_count = new_count
            if int(hm.group("count")) != new_count:
                changes.append(f"{hm.group('prefix')}: {hm.group('count')} -> {new_count}")
            out.append(f"{hm.group('prefix')} ({new_count})\n")
            continue

        # Contents index line -> match by title text.
        cm = CONTENTS_RE.match(line)
        if cm:
            # Extract the plain title inside "[ ... ]" to look up its count.
            inner = cm.group("prefix").split("[", 1)[1]  # after the '['
            if inner in title_to_count:
                new_count = title_to_count[inner]
                if int(cm.group("count")) != new_count:
                    changes.append(f"contents[{inner}]: {cm.group('count')} -> {new_count}")
                out.append(f"{cm.group('prefix')} ({new_count}){cm.group('suffix')}\n")
                continue

        # Collapsible summary -> use the most recent section's count.
        sm = SUMMARY_RE.match(line)
        if sm and current_section_count is not None:
            if int(sm.group("count")) != current_section_count:
                changes.append(f"summary: {sm.group('count')} -> {current_section_count}")
            out.append(f"{sm.group('prefix')}{current_section_count}{sm.group('suffix')}\n")
            continue

        out.append(line)
    return out, changes


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync per-section paper counts in README.md")
    ap.add_argument("--check", action="store_true", help="exit 1 if counts are stale (no write)")
    args = ap.parse_args()

    lines = README.read_text(encoding="utf-8").splitlines(keepends=True)
    counts = count_sections(lines)
    new_lines, changes = apply_counts(lines, counts)

    if not changes:
        print("Paper counts are in sync.")
        return 0

    if args.check:
        print("Paper counts are STALE:", file=sys.stderr)
        for c in changes:
            print(f"  {c}", file=sys.stderr)
        print("\nRun: python scripts/sync_counts.py", file=sys.stderr)
        return 1

    README.write_text("".join(new_lines), encoding="utf-8")
    print("Updated paper counts:")
    for c in changes:
        print(f"  {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
