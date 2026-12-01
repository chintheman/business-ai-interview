#!/usr/bin/env python3
"""Format check for REFERENCES.md (every design, doc and mockup made for this work).
Rules: claude-config docs/references.md. Usage: python3 .github/scripts/check_references.py [REFERENCES.md]"""
import re, sys

HEADER = "| Item | Type | Status | Updated | Link | Made in |"
SEP = "| --- | --- | --- | --- | --- | --- |"
TYPES = {"design", "design system", "doc", "workflow", "mockup", "page", "deck", "dashboard", "whiteboard", "data", "link"}
LINK = re.compile(r"https://claude\.ai/(?:code/)?artifact/[A-Za-z0-9_-]{16,}|https://claude\.ai/design/p/[A-Za-z0-9_-]{8,}")


def main(path):
    try:
        lines = open(path).read().splitlines()
    except OSError:
        print(f"FAIL - {path} is missing (every repo keeps one; it may hold only the header)"); return 1
    if HEADER not in lines:
        print(f"FAIL - {path}: the table header line is missing"); return 1
    bad, seen = 0, {}
    for i, line in enumerate(lines, 1):
        if not line.startswith("| ") or line in (HEADER, SEP):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        problems = []
        if len(cells) != 6:
            problems.append(f"needs 6 cells, has {len(cells)}")
        else:
            _, typ, status, upd, link, _ = cells
            if typ not in TYPES: problems.append(f"type '{typ}' is not one of {sorted(TYPES)}")
            if status not in ("current", "old"): problems.append("status must be current or old")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", upd): problems.append("date must be YYYY-MM-DD")
            if not LINK.fullmatch(link): problems.append("link must be a claude.ai artifact or design link")
            elif link in seen: problems.append(f"same link already on line {seen[link]}")
            else: seen[link] = i
        for p in problems:
            print(f"FAIL - {path}:{i}: {p}"); bad += 1
    print("ok" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "REFERENCES.md"))
