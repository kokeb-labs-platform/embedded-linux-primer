#!/usr/bin/env python3
"""Check course.yml, the primer's reading order, and write it out as JSON for a site to publish.

course.yml lists the primer as modules of lessons, in the order to read them. This tool checks that:
  - every lesson path exists and is listed once;
  - every numbered chapter (docs/NN-*.md, boards/*/docs/NN-*.md) and every board README is in a module,
    so a new chapter cannot be left out of the course by accident;
  - every lesson has a first heading to take its title from, and a known kind.

With --json PATH it also writes the course with each lesson's title, word count and reading time, so a
site (the Kokeb Labs learning hub, for one) can build its pages without parsing Markdown itself.

Usage: tools/course.py [--json build/course.json]
"""
import argparse
import glob
import json
import math
import os
import re
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KINDS = {"lesson", "lab", "reference"}
LEVELS = {"core", "elective"}
WORDS_PER_MINUTE = 200


def first_heading(text):
    for line in text.splitlines():
        m = re.match(r"#\s+(.+?)\s*#*\s*$", line)
        if m:
            return m.group(1)
    return None


def prose_words(text):
    # Leave fenced code and HTML out: they are read differently from prose.
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.-]*", text))


def expected_lessons():
    found = set(glob.glob("docs/[0-9][0-9]-*.md", root_dir=ROOT))
    found |= set(glob.glob("boards/*/docs/[0-9][0-9]-*.md", root_dir=ROOT))
    found |= set(glob.glob("boards/*/README.md", root_dir=ROOT))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", metavar="PATH", help="write the course, with titles, to PATH")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "course.yml"), encoding="utf-8") as fh:
        course = yaml.safe_load(fh)

    errors = []
    seen = set()
    for module in course.get("modules", []):
        mid = module.get("id", "?")
        for key in ("id", "title", "summary", "level", "lessons"):
            if key not in module:
                errors.append(f"module {mid}: missing {key}")
        if module.get("level") not in LEVELS:
            errors.append(f"module {mid}: level must be one of {sorted(LEVELS)}")
        if "board" in module and not os.path.isdir(os.path.join(ROOT, module["board"])):
            errors.append(f"module {mid}: board directory {module['board']} does not exist")
        for lesson in module.get("lessons", []):
            path = lesson.get("path", "")
            if lesson.get("kind") not in KINDS:
                errors.append(f"{path}: kind must be one of {sorted(KINDS)}")
            if path in seen:
                errors.append(f"{path}: listed more than once")
            seen.add(path)
            full = os.path.join(ROOT, path)
            if not os.path.isfile(full):
                errors.append(f"{path}: no such file")
                continue
            with open(full, encoding="utf-8") as fh:
                text = fh.read()
            title = first_heading(text)
            if not title:
                errors.append(f"{path}: no first heading to take the title from")
            words = prose_words(text)
            lesson["title"] = title
            lesson["words"] = words
            lesson["minutes"] = max(1, math.ceil(words / WORDS_PER_MINUTE))

    for path in sorted(expected_lessons() - seen):
        errors.append(f"{path}: not in course.yml (add it to a module)")

    if errors:
        for e in errors:
            print(f"course.yml: {e}", file=sys.stderr)
        return 1

    lessons = [l for m in course["modules"] for l in m["lessons"]]
    hours = sum(l["minutes"] for l in lessons) / 60
    print(f"course: {len(course['modules'])} modules, {len(lessons)} lessons, about {hours:.0f} hours of reading")

    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(course, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
