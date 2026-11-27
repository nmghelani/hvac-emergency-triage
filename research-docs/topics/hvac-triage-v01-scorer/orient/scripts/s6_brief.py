"""The brief's three statements, read from the brief (Orient session 119).

One reader of the brief's statements (independence, conflict of interest, safety) for the document checks
(s6_datasheet_check.py, s6_readme_check.py and the two card checks, through s6_datasheet_check) and for the published
files' scan (s6_runs_scan.py). brief_statements() moved here from s6_datasheet_check.py unchanged (session 119), so that
the scan, which the release carries, imports no document check: those cannot be carried (they read the brief and the
drafts, and one holds the save-time field's name, which no carried file may hold).
The release does not carry the brief (ground rule 2). A run from the release tree has none, and the scan then takes the
conflict-of-interest statement from the tree's README.md and checks it against the sha256 it pins, the value this
script prints.
Run as a script: each statement's length and sha256 (never its text). Cross-check: the statements read a second way,
each line of the brief that starts with its bullet, cut at its first and last double quote, give the same text.
Reads only the brief. No model, no network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_brief.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/13/2026 (Orient session 119); not yet reviewed by Nevil.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
BRIEF = ROOT / "reference" / "hvac-triage-v0.1-brief.md"


def brief_statements() -> dict[str, str]:
    text = BRIEF.read_text(encoding="utf-8")
    found = {}
    for m in re.finditer(r'^- \*(Independence|Conflict of interest[^*]*|Safety):\* "(.+)"\s*$', text, re.M):
        found[m.group(1).split(",")[0]] = m.group(2)
    return found


def statement_sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main() -> int:
    if not BRIEF.is_file():
        print("result: no brief here (the release does not carry it, ground rule 2); nothing to read")
        print("result: all as expected: False")
        return 1
    st = brief_statements()
    print(f"input: {BRIEF.relative_to(ROOT)}; statements read {len(st)} {sorted(st)}")
    for k in sorted(st):
        print(f"result: {k}: {len(st[k])} characters, sha256 {statement_sha256(st[k])}")
    second = {}
    for line in BRIEF.read_text(encoding="utf-8").splitlines():
        for k in ("Independence", "Conflict of interest", "Safety"):
            if line.startswith(f"- *{k}") and line.count('"') >= 2:
                second[k] = line[line.index('"') + 1:line.rindex('"')]
    same = second == st
    print(f"cross-check: the statements cut from their lines at the first and last double quote equal the reader's: "
          f"{same} ({len(second)} read)")
    ok = same and len(st) == 3
    print(f"result: all as expected: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
