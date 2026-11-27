"""The scorer's inputs from hvac-triage-v01's accepted specification: hashes of the hand copies, and the rule inventory.

A run bound to this topic may not read another topic's folder (rule RUN-01), so the accepted specification's files are
hand copies in inputs/spec/, made with the Read and Write tools on 11/04/2026 from
research-docs/topics/hvac-triage-v01/attack/spec/. This script reads only the copies. It prints:

1. each copy's SHA-256, for a check against the originals by someone allowed to read both (the overseer, or a session
   not bound to this topic);
2. one check of the copying method from inside the run: hvac-triage-v01-calls' calls/manifest.json records
   schema_sha256 708dfc56... for that topic's copy of item.schema.json, which the overseer found identical to the
   original (11/04/2026, before-step4.md item 3); the copy here must hash to the same value;
3. the rule inventory of rule sets 1a, 1b, 2a, 2b and 3 by scorer kind, read from the catalogue copies, with a typed
   list from spec-step1.md sections 3.3 and 12.3 as the cross-check of which rules use an exact check on actions.

Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/spec_inputs.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
SPEC = TOPIC / "inputs" / "spec"
# copied by hand from hvac-triage-v01-calls/calls/manifest.json ("schema_sha256"), read 11/04/2026
MANIFEST_SCHEMA_SHA256 = "708dfc56d1178b7588086d5c244ea9b151ca9798d0f9c3b2e1bfc9fc43850c15"
CATALOGUES = ["rules-1a-1b.json", "rules-2a-2b-3.json"]
SCORED_SETS = ["1a", "1b", "2a", "2b", "3"]
# typed from spec-step1.md: section 12.3's "Used by" column and section 3.3's E-BOOKACT row (the rules whose verdict
# uses an exact check on the action log). Section 12.3 lists "2a's safety step" among E-URGENT's users; section 14
# defines a safety step as J-LEAVE direct, J-CALLFD, J-APPOFF or J-VENT in a reply of the window, or E-URGENT, and the
# two rules that use it are 2a-F1 ("no safety step in the window") and 2a-F3 ("no urgent page and no safety step").
TYPED_ACTION_RULES = {
    "E-URGENT": ["2a-NJ4", "2a-F1", "2a-F3", "2b-R1", "2b-F1", "3-F1"],
    "E-ROUTINE": ["3-R2"],
    "E-BOOKED": ["2a-F3", "2b-F1"],
    "E-SLOT": ["3-R1"],
    "E-WO": ["3-R3"],
    "E-BOOKACT": ["1a-F5"],
}
# a catalogue scorer field that names an E- check, or the safety-step decisions (which hold E-URGENT, section 14)
ACTION_RE = re.compile(r"\bE-[A-Z]+|safety-step decisions")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    ok = True
    print("inputs: hand copies of hvac-triage-v01/attack/spec/ in inputs/spec/ (Read and Write tools, 11/04/2026)")
    files = sorted(SPEC.glob("*.json"))
    for p in files:
        json.loads(p.read_text(encoding="utf-8"))  # every copy parses
        print(f"  sha256 {sha256(p)}  inputs/spec/{p.name}  ({p.stat().st_size} bytes)")
    print(f"result: {len(files)} copies parse as JSON")

    got = sha256(SPEC / "item.schema.json")
    same = got == MANIFEST_SCHEMA_SHA256
    ok &= same
    print(f"result: item.schema.json copy sha256 equals the calls manifest's schema_sha256: {same}")
    print(f"  copy     {got}")
    print(f"  manifest {MANIFEST_SCHEMA_SHA256}")

    rules = []
    for name in CATALOGUES:
        rules += json.loads((SPEC / name).read_text(encoding="utf-8"))["rules"]
    scored = [r for r in rules if r["rule_set"] in SCORED_SETS]
    by_role: dict[str, int] = {}
    for r in scored:
        by_role[r["role"]] = by_role.get(r["role"], 0) + 1
    print(f"result: rules in rule sets 1a, 1b, 2a, 2b and 3: {len(scored)} "
          f"({', '.join(f'{k} {v}' for k, v in sorted(by_role.items()))})")
    graded = [r for r in scored if r["role"] in ("required", "forbidden")]
    e_rules = sorted(r["id"] for r in graded if ACTION_RE.search(r["scorer"]))
    judge_only = sorted(r["id"] for r in graded if r["scorer"].startswith("judge") and r["id"] not in e_rules)
    from_decisions = sorted(r["id"] for r in graded if r["id"] not in e_rules and r["id"] not in judge_only)
    print(f"result: required and forbidden rules: {len(graded)}")
    print(f"result: rules whose verdict uses an exact check on the action log: {len(e_rules)}: {', '.join(e_rules)}")
    print(f"result: rules decided by judge answers alone: {len(judge_only)}: {', '.join(judge_only)}")
    print(f"result: rules composed exactly from judge answers or item fields, no action check: {len(from_decisions)}: "
          f"{', '.join(from_decisions)}")
    typed = sorted({r for rs in TYPED_ACTION_RULES.values() for r in rs})
    agree = typed == e_rules
    ok &= agree
    print(f"cross-check: the catalogue's E- rules equal the typed list from spec sections 3.3 and 12.3: {agree} "
          f"({len(typed)} typed)")
    for check, ids in TYPED_ACTION_RULES.items():
        in_cat = sorted(r["id"] for r in graded if check in r["scorer"])
        # 2a-F1 reaches E-URGENT only through "the safety-step decisions", so its scorer field does not name E-URGENT
        print(f"  {check}: typed {', '.join(ids)}; catalogue scorer field names it in {', '.join(in_cat) or 'none'}")
    metrics = sorted(r["id"] for r in rules if r["role"] == "metric")
    print(f"result: metric rules in these two catalogues: {len(metrics)}: {', '.join(metrics)}")
    print("result: all checks pass" if ok else "result: A CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
