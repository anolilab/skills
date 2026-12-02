#!/usr/bin/env python3
"""Summarise a social posting log: the mix by job, and reach per job and format.

  log_review.py .agents/social-log.md

Reads the Markdown table the writing-social-posts skill keeps. Standard library only.
"""

from __future__ import annotations

import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

TARGET = {"growth": 40, "authority": 30, "conversion": 20, "personal": 10}


def number(cell: str) -> float | None:
    """Read 12.400, 12,400, 3.1k, 3,1k, 81%, or 8,5% as a number; None for anything else."""
    text = cell.replace(" ", "").lower()
    if match := re.fullmatch(r"(\d+(?:[.,]\d+)?)(%|k)", text):
        value = float(match.group(1).replace(",", "."))
        return value * 1000 if match.group(2) == "k" else value
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+|\d+", text):
        return float(text.replace(".", "").replace(",", ""))
    return None


def rows(text: str) -> list[dict[str, str]]:
    lines = [line.strip() for line in text.splitlines() if line.strip().startswith("|")]
    if len(lines) < 2:
        return []
    header = [h.strip().lower() for h in lines[0].strip("|").split("|")]
    out = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        out.append(dict(zip(header, cells, strict=False)))
    return out


def summarise(entries: list[dict[str, str]], key: str) -> list[str]:
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for entry in entries:
        groups[entry.get(key, "").strip().lower() or "(none)"].append(entry)
    lines = []
    for name, members in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        reach = [n for m in members if (n := number(m.get("impressions", ""))) is not None]
        network = [n for m in members if (n := number(m.get("out of network", ""))) is not None]
        parts = [f"{name}: {len(members)} post(s)"]
        if reach:
            parts.append(f"median {statistics.median(reach):.0f} impressions")
        if network:
            parts.append(f"median {statistics.median(network):.0f}% out of network")
        if len(members) < 5:
            parts.append("too few to judge")
        lines.append(", ".join(parts))
    return lines


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"{path}: no such file", file=sys.stderr)
        return 1
    entries = rows(path.read_text(encoding="utf-8"))
    if not entries:
        print(f"{path}: no table rows found")
        return 0

    jobs = Counter(e.get("job", "").strip().lower() for e in entries)
    total = sum(jobs.values())
    print(f"{total} post(s) in {path}\n\nMix (actual vs target):")
    for job, target in TARGET.items():
        print(f"  {job}: {100 * jobs.get(job, 0) / total:.0f}% vs {target}%")
    print("\nBy job:")
    for line in summarise(entries, "job"):
        print(f"  {line}")
    print("\nBy format:")
    for line in summarise(entries, "format"):
        print(f"  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
