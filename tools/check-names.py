#!/usr/bin/env python3
"""Fail if a tracked file names something that does not belong in a Kokeb Labs repository.

Two checks, over every file git tracks (binary files skipped):

  * Retired names. Old product, project and organisation names that Kokeb Labs repositories must not
    carry. The list holds only the first 16 hex digits of each word's SHA-256, so the check does not
    itself spell out the names it keeps out. Every word of every file (letters and digits, lower case)
    is hashed and compared.
  * E-mail addresses. Only GitHub no-reply addresses and the documentation placeholders below may
    appear; a contact goes through GitHub (security advisories, discussions), not a mailbox.

    python3 tools/check-names.py              check the repository (what CI runs)
    python3 tools/check-names.py --hash WORD  print the entry to add to RETIRED for WORD

Standard library only.
"""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# sha256(word)[:16] of each retired word.
RETIRED = {
    "6e726ce57c469b02",
    "909f2f0f1b0df0a4",
    "8184752317fc8cb2",
    "d89b8caf7eb0bdaa",
    "c297c643116c5752",
    "07081f2a9aaaaf08",
    "eaa44713a93cc5f7",
}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EMAIL_OK = re.compile(r"(@users\.noreply\.github\.com|@noreply\.github\.com|@example\.(com|org|net))$", re.I)
WORD = re.compile(r"[a-z0-9]+")


def digest(word: str) -> str:
    return hashlib.sha256(word.encode()).hexdigest()[:16]


def tracked() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout
    return [ROOT / p for p in out.decode().split("\0") if p]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hash", metavar="WORD", help="print the RETIRED entry for WORD and exit")
    args = ap.parse_args()
    if args.hash:
        print(digest(args.hash.lower()))
        return 0

    problems = []
    for path in tracked():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue
        rel = path.relative_to(ROOT)
        for lineno, line in enumerate(text.splitlines(), 1):
            for word in set(WORD.findall(line.lower())):
                if digest(word) in RETIRED:
                    problems.append(f"{rel}:{lineno}: a retired name (word {word[:2]}…)")
            for addr in EMAIL.findall(line):
                if not EMAIL_OK.search(addr):
                    problems.append(f"{rel}:{lineno}: e-mail address {addr}")
    for p in problems:
        print(p)
    if problems:
        print(f"{len(problems)} problem(s). Remove them, or see the docstring of tools/check-names.py.")
        return 1
    print("names: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
