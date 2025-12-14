#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_PATTERNS = {
    "ERROR": r"\bERROR\b",
    "WARN": r"\bWARN(ING)?\b",
    "TIMEOUT": r"\bTIMEOUT\b",
    "EXCEPTION": r"\bException\b",
}


@dataclass(frozen=True)
class MatchResult:
    counts: Counter
    matched_lines: list[str]


def read_lines(path: Path) -> Iterable[str]:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Not a file: {path}")
    # tolerate different encodings/log weirdness
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            yield line.rstrip("\n")


def analyze(lines: Iterable[str], patterns: dict[str, str], keyword: str | None, ignore_case: bool) -> MatchResult:
    flags = re.IGNORECASE if ignore_case else 0
    compiled = {name: re.compile(rx, flags) for name, rx in patterns.items()}

    counts: Counter = Counter()
    matched_lines: list[str] = []

    for line in lines:
        if keyword:
            if (keyword.lower() not in line.lower()) if ignore_case else (keyword not in line):
                continue

        matched_any = False
        for name, rx in compiled.items():
            if rx.search(line):
                counts[name] += 1
                matched_any = True

        if matched_any:
            matched_lines.append(line)

    return MatchResult(counts=counts, matched_lines=matched_lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Analyze log files for common error patterns and return counts + matching lines."
    )
    parser.add_argument("path", help="Path to a .log/.txt file")
    parser.add_argument("--keyword", help="Only include lines containing this keyword", default=None)
    parser.add_argument("--ignore-case", action="store_true", help="Case-insensitive matching")
    parser.add_argument("--out", help="Write matching lines to this file (optional)", default=None)
    args = parser.parse_args()

    path = Path(args.path)
    lines = read_lines(path)
    result = analyze(lines, DEFAULT_PATTERNS, args.keyword, args.ignore_case)

    print(f"\nAnalyzed: {path}")
    print("Counts:")
    if not result.counts:
        print("  (no matches)")
    else:
        for k, v in result.counts.most_common():
            print(f"  {k:10s} {v}")

    print(f"\nMatched lines: {len(result.matched_lines)}")
    if args.out:
        out_path = Path(args.out)
        out_path.write_text("\n".join(result.matched_lines) + ("\n" if result.matched_lines else ""), encoding="utf-8")
        print(f"Saved matched lines to: {out_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
