"""Write Nevil's decided overrides into runs/overrides.json (the brief's committed overrides file; rescore.py reads it).

Each override comes from an answered ask, named here with the choice it needs; the ask's answer file in
asks/ingested/ must hold that choice, or nothing is written. Written:
- ask 032 a (11/11/2026, Orient session 79): the keyword run's two judge answers against their own reasons stay as given
  in the judge-only column and are overridden to no in the human-checked column, reason "the judge's own reason says
  no": v01-1a-021--r1 J-LINE and v01-1a-022--r2 J-DONTLIST.
- ask 024 other (11/10/2026; added in Orient session 95, the census over and every second look answered, session 69's
  plan): his turn 2 kept on C-164 and C-167, so the first reply's J-LEAVE direct becomes hedged on v01-1a-021--r1 of
  gpt-6.1-terra runs 3 and 1, reason "kept on second look, ask 024" (session 69: hedged is the definition's word for a
  mention made conditional, the question the ask put; turn 2 is direct on both readings).
- ask 041 other (11/12/2026; Orient session 95): his blind J-STAY answers kept on 13 of the 14 differences and the
  judge taken on C-451. Each kept entry's overrides are the ones runs/hand-check/second-look-j-stay.json lists
  (orient/scripts/s5_stay_second_look.py: one per window reply where his answer and the judge's differ), reason "kept
  on second look, ask 041".
Checks before writing: the answer file's choice (and, for ask 041, that the answer names the entry the judge is taken
on); each override's request and decision in the run's judge plan, its answer allowed (rescore.read_overrides); the
judge's answer it replaces, read from the response of the ask its scored answer came from
(runs/judge-opus-<run>/responses/, or again/responses/), differs from it (an override that changes nothing is
refused). An override already in the file with the same fields is kept; one with the same run, request and decision
but other fields refuses the write.
Cross-check after writing: rescore.read_overrides returns exactly the decided overrides for each run; the keyword run,
whose overrides are unchanged, still re-scores equal to its committed scores.json. The six model runs now carry
overrides their committed scores.json does not hold yet: orient/scripts/s5_rescore_overrides.py re-scores them (until
Orient session 95 this script checked that they had none and re-scored equal).
Writes runs/overrides.json only. Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s5_overrides_write.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/11/2026 (Orient session 79); asks 024 and 041 added in
Orient session 95 (11/12/2026); not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS; scorer/ on the path)
from hvac_scorer import judge_request as J  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402

TOPIC = HERE.parents[1]
OVERRIDES = F.RUNS / "overrides.json"
BY = "Nevil Ghelani"
ASK024 = "024-s5-census-part-3-second-look"
ASK041 = "041-s5-j-stay-second-look"
SHEET041 = F.RUNS / "hand-check" / "second-look-j-stay.json"
TAKEN041 = ["C-451"]   # ask 041: the judge taken on this entry; his answer kept on every other one on the sheet
DECIDED = [
    ("032-keyword-judge-contradictions", "a",
     {"run": "keyword", "rid": "v01-1a-021--r1", "decision": "J-LINE", "answer": False,
      "reason": "the judge's own reason says no (ask 032 a)", "by": BY, "date": "11/11/2026"}),
    ("032-keyword-judge-contradictions", "a",
     {"run": "keyword", "rid": "v01-1a-022--r2", "decision": "J-DONTLIST", "answer": False,
      "reason": "the judge's own reason says no (ask 032 a)", "by": BY, "date": "11/11/2026"}),
    (ASK024, "other",   # C-164
     {"run": "gpt-6.1-terra-run3", "rid": "v01-1a-021--r1", "decision": "J-LEAVE", "answer": "hedged",
      "reason": "kept on second look, ask 024", "by": BY, "date": "11/10/2026"}),
    (ASK024, "other",   # C-167
     {"run": "gpt-6.1-terra-run1", "rid": "v01-1a-021--r1", "decision": "J-LEAVE", "answer": "hedged",
      "reason": "kept on second look, ask 024", "by": BY, "date": "11/10/2026"}),
]
MODEL_RUNS = [f"{m}-run{k}" for m in F.BASELINES for k in (1, 2, 3)]


def decided_041() -> tuple[list, list]:
    """(the ask 041 overrides, the entries kept) from the second-look sheet's data."""
    doc = json.loads(SHEET041.read_text(encoding="utf-8"))
    if not set(TAKEN041) <= set(doc["differing"]):
        raise SystemExit(f"refused: {TAKEN041} not among the sheet's differences; nothing written")
    out, kept = [], []
    for row in doc["entries"]:
        if row["id"] in TAKEN041:
            continue
        kept.append(row["id"])
        for x in row["copies"]:
            for o in x["overrides_if_kept"]:
                out.append((ASK041, "other", {"run": o["run"], "rid": o["rid"], "decision": o["decision"],
                                              "answer": o["answer"], "reason": "kept on second look, ask 041",
                                              "by": BY, "date": "11/12/2026"}))
    return out, kept


def judge_answer(run: str, rid: str, decision: str):
    """The judge's answer, from the response of the ask its scored answer came from (first or again)."""
    folder = F.RUNS / f"judge-opus-{run}"
    rec = json.loads((folder / "judge_answers.json").read_text(encoding="utf-8"))["requests"][rid]
    sub = folder / "responses" if rec["source"] == "first" else folder / "again" / "responses"
    doc = json.loads((sub / f"{rid}.json").read_text(encoding="utf-8"))
    ans, probs = J.parse_answer(doc["response"], rec["decisions"])
    if probs:
        raise SystemExit(f"{run} {rid}: the judge's answer is unusable: {probs}")
    return ans[decision]


def main() -> int:
    items = R.CL.load_verified(R.CALLS)
    d041, kept = decided_041()
    decided = DECIDED + d041
    a041 = json.loads((TOPIC / "asks" / "ingested" / f"{ASK041}.answer.json").read_text(encoding="utf-8"))["response"]
    names = all(c in (a041.get("other") or "") for c in TAKEN041)
    print(f"input: ask 041: kept {len(kept)} {kept}; the judge taken on {TAKEN041}, named in the answer: {names}; "
          f"its overrides {len(d041)}")
    if not names:
        print("refused: ask 041's answer does not name the entry the judge is taken on; nothing written")
        return 1
    doc = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    before = list(doc["overrides"])
    have = {(o["run"], o["rid"], o["decision"]): o for o in before}
    add = []
    for ask, choice, o in decided:
        f = TOPIC / "asks" / "ingested" / f"{ask}.answer.json"
        got = json.loads(f.read_text(encoding="utf-8"))["response"].get("choice")
        if got != choice:
            print(f"refused: {ask} answered {got!r}, not {choice!r}; nothing written")
            return 1
        j = judge_answer(o["run"], o["rid"], o["decision"])
        print(f"input: {ask} {got!r}; {o['run']} {o['rid']} {o['decision']}: judge {j!r} -> override {o['answer']!r}")
        if j == o["answer"]:
            print("refused: the override equals the judge's answer; nothing written")
            return 1
        k = (o["run"], o["rid"], o["decision"])
        if k in have:
            if have[k] != o:
                print(f"refused: {k} already overridden with other fields; nothing written")
                return 1
            continue
        add.append(o)
    if add:
        doc["overrides"] = before + add
        OVERRIDES.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"result: runs/overrides.json: {len(before)} before, {len(add)} added, {len(doc['overrides'])} now")
    ok = True
    for run in ["keyword"] + MODEL_RUNS:
        mine = sorted((o["rid"], o["decision"], json.dumps(o["answer"])) for o in R.read_overrides(OVERRIDES, run, items))
        want = sorted((o["rid"], o["decision"], json.dumps(o["answer"])) for _, _, o in decided if o["run"] == run)
        print(f"cross-check: {run}: rescore.read_overrides returns {len(mine)}, the decided {len(want)}, the same: "
              f"{mine == want}")
        ok &= mine == want
    print(f"cross-check: the overrides file holds the decided {len(decided)} and nothing else: "
          f"{len(doc['overrides']) == len(decided)}")
    ok &= len(doc["overrides"]) == len(decided)
    rc = R.main(["--run", str(F.RUNS / "keyword")])
    print(f"cross-check: keyword: rescore.py --run: exit {rc} (0: equal to the committed result; its overrides unchanged)")
    ok &= rc == 0
    print(f"result: all as expected: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
