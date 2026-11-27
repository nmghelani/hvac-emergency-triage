"""Nevil's answers to the targeted check of run 1 (ask 015; runs/hand-check-targeted-run1/) against the judge's.

Ask 015 was answered "a": his answers are on the overseer's review page. Like the T4-1 and T4-15 checks
(reference/hvac-triage-v0.1-t4-1-check.json, -t4-15-check.json), they reach this repository as an export in reference/
whose "decisions" maps each entry id to his answer. This script:
- finds that export: exactly one reference/hvac-triage-v0.1-*targeted*.json; none yet means "not yet", not a failure;
- reads each answer as written, yes or no (any case, spaces trimmed; {"answer": ...} taken too); an entry missing, an
  entry not on the sheet or another answer refuses the export, with each one listed;
- takes the judge's answer for each entry from map.json's copy (run, rid) and runs/scored-<run>/judge_answers.json;
- prints agreement by decision and lists each disagreement with the judge's answer. Spec 21.3: each disagreement is then
  shown to Nevil with the judge's answer, and becomes an override, with his reason, only if he keeps his own.
This check is reported apart and never counted in the judge's agreement rate (s5_hand_check.py, ask 015).
Before any export is read it is tried on hand-made exports in a scratch folder: all answers the judge's (12 agree),
one flipped (11 agree, that one listed), one missing, one unknown id, one answer neither yes nor no (each refused).
The self-test prints counts only, never an entry's judge answer.
Reads only; writes nothing into runs/ or reference/. Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s5_targeted_compare.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 40); not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS; puts scorer/ on the path)
from hvac_scorer import judge_answers as JA  # noqa: E402

ROOT = HERE.parents[4]
MAP = F.RUNS / "hand-check-targeted-run1" / "map.json"
SCRATCH = HERE / "out" / "s5_targeted_compare_scratch"


class Refused(Exception):
    pass


def judge_of(entries: dict) -> dict:
    """entry id -> the judge's answer, 'yes' or 'no', from the one copy's run and request."""
    cache, out = {}, {}
    for eid, e in entries.items():
        (c,) = e["copies"]
        if c["run"] not in cache:
            cache[c["run"]] = JA.load_judge(F.RUNS / f"scored-{c['run']}")
        iid, _, where = c["rid"].rpartition("--")
        assert iid == e["item"] and where.startswith("r"), (eid, c)
        v = cache[c["run"]][iid]["replies"][int(where[1:])][e["decision"]]
        assert isinstance(v, bool), (eid, v)
        out[eid] = "yes" if v else "no"
    return out


def read_export(path: Path, entries: dict) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    dec = doc.get("decisions") if isinstance(doc, dict) else None
    if not isinstance(dec, dict):
        raise Refused(f"{path.name}: no 'decisions' object")
    got, bad = {}, []
    for k, v in dec.items():
        a = v.get("answer") if isinstance(v, dict) else v
        a = a.strip().lower() if isinstance(a, str) else a
        if k not in entries:
            bad.append(f"{k}: not an entry of the sheet")
        elif a not in ("yes", "no"):
            bad.append(f"{k}: answer {v!r}, not yes or no")
        else:
            got[k] = a
    bad += [f"{k}: no answer" for k in sorted(set(entries) - set(dec))]
    if bad:
        raise Refused(f"{path.name}: " + "; ".join(bad))
    return got


def compare(his: dict, judge: dict, entries: dict) -> dict:
    by: dict = {}
    differ = []
    for eid in sorted(entries):
        d = entries[eid]["decision"]
        a, n = by.get(d, (0, 0))
        same = his[eid] == judge[eid]
        by[d] = (a + same, n + 1)
        if not same:
            differ.append(eid)
    return {"agree": sum(a for a, _ in by.values()), "of": len(entries), "by": dict(sorted(by.items())),
            "differ": differ}


def self_test(entries: dict, judge: dict) -> bool:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    flip = {"yes": "no", "no": "yes"}
    first = sorted(entries)[0]
    cases = [("every answer the judge's", dict(judge), 12, None),
             ("one answer flipped", {**judge, first: flip[judge[first]]}, 11, [first]),
             ("one entry missing", {k: v for k, v in judge.items() if k != first}, None, None),
             ("an id not on the sheet", {**judge, "T-99": "yes"}, None, None),
             ("an answer neither yes nor no", {**judge, first: "maybe"}, None, None)]
    ok = True
    for label, dec, want_agree, want_differ in cases:
        p = SCRATCH / "export.json"
        p.write_text(json.dumps({"decisions": {k: (" " + v.upper() + " " if k == first and v in flip else v)
                                               for k, v in dec.items()}}), encoding="utf-8")
        try:
            r = compare(read_export(p, entries), judge, entries)
            good = want_agree is not None and r["agree"] == want_agree and r["differ"] == (want_differ or [])
            print(f"result: planted, {label}: read, {r['agree']} of {r['of']} agree, {len(r['differ'])} listed; "
                  f"as planted: {good}")
        except Refused as e:
            good = want_agree is None
            print(f"result: planted, {label}: refused ({str(e).split(': ', 1)[1][:60]}...); as planted: {good}")
        ok &= good
    shutil.rmtree(SCRATCH, ignore_errors=True)
    return ok


def main() -> int:
    entries = json.loads(MAP.read_text(encoding="utf-8"))["entries"]
    judge = judge_of(entries)
    decs: dict = {}
    for e in entries.values():
        decs[e["decision"]] = decs.get(e["decision"], 0) + 1
    print(f"input: runs/hand-check-targeted-run1/map.json: {len(entries)} entries, by decision "
          f"{dict(sorted(decs.items()))}; the judge's answer found for {len(judge)} of {len(entries)}")
    ok = self_test(entries, judge)
    print(f"result: every planted export read or refused as planted: {ok}")
    found = sorted((ROOT / "reference").glob("hvac-triage-v0.1-*targeted*.json"))
    if not found:
        print("result: not yet: no export of Nevil's answers in reference/ (hvac-triage-v0.1-*targeted*.json); "
              "nothing compared")
        return 0 if ok else 1
    if len(found) > 1:
        print(f"refused: {len(found)} exports {[p.name for p in found]}; exactly one is read")
        return 1
    try:
        his = read_export(found[0], entries)
    except Refused as e:
        print(f"refused: {e}")
        return 1
    r = compare(his, judge, entries)
    print(f"result: {found[0].name}: Nevil and the judge agree on {r['agree']} of {r['of']} entries; by decision "
          f"(agree, of) {r['by']}")
    for eid in r["differ"]:
        e = entries[eid]
        c = e["copies"][0]
        print(f"  differs: {eid} {e['decision']} ({c['run']} {c['rid']}): Nevil {his[eid]}, judge {judge[eid]}")
    back = sum(n - a for a, n in r["by"].values())
    print(f"cross-check: disagreements listed {len(r['differ'])}, counted from the decisions {back}: "
          f"equal {len(r['differ']) == back}")
    return 0 if ok and len(r["differ"]) == back else 1


if __name__ == "__main__":
    sys.exit(main())
