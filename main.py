#!/usr/bin/env python3
"""The One-Line Laugh-Off entry.

Writes one funny line to /output/entry.txt (program/v1, python3.13,
stdlib only, deterministic, exit 0).

The line: a password manager (a tool that is supposed to keep secrets)
does its job too literally and autofills a private breakup text into
the company all-hands chat. One idea, developed to absurdity:
a private heartbreak becomes a workplace announcement, and 214
colleagues now believe the dumper is a fiscal quarter.
"""
import os
from pathlib import Path

LINE = (
    "My password manager autofilled my breakup text into the all-hands "
    "chat, and 214 colleagues now think I'm dumping Q3."
)


def main() -> int:
    # Gate guard: the sealed scorer only accepts 1-200 chars of UTF-8
    # text. Fail loudly here rather than shipping an invalid entry.
    if not 1 <= len(LINE) <= 200 or not LINE.strip():
        raise SystemExit("entry line violates the 1-200 char gate")
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(LINE, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
