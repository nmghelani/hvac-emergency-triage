"""T4-3's result for Opus 5.5 on judge prompt version 2 (ask 013 a, cap USD 141), and the three models side by side.

Written in Orient session 29 (11/05/2026), before any Opus answer existed:
- T4-3 passes on Opus 5.5 by the rule used for Haiku and Sonnet: 192 of 192 cases as labelled on both passes, 0 flips,
  0 unusable (spec 25). If it passes, Opus 5.5 is the judge (spec 19.1: "the first that answers every labeled case
  right on two passes is the judge"). If not, no model has passed and spec 19.1 leaves the judge to Nevil ("if none
  does, Nevil decides"): the next session files that choice as an ask, with each model's misses.
- The three models are compared request by request on the answer to the case's own decision. Their bodies differ only
  by the model field (t43_sonnet_prepare.py, t43_opus_prepare.py), so a different answer is the models disagreeing.
  Per case: which models answered it as labelled on both passes. The cases no model got right on both passes are
  listed apart: a case every model misses points at the case or the prompt as much as at a model.
- The comparison is checked before use, on Haiku and Sonnet alone: it must list the 5 requests t43_sonnet_report.py
  listed, and an answer planted in a copy of Sonnet's report (in memory only) must be listed and caught by the read
  from the response files.
Opus's own report goes through t43_sonnet_report.py's main (t43_haiku_report.py's report_folder: counts, every miss
with the judge's reason, the recount from the files, tokens, cost) at Opus's prices and its worst-case figures printed
before the batch (t43_opus_prepare.py). t43.py report writes report.json and report.md into the Opus folder.
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 29); not yet reviewed by Nevil.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t43_sonnet_report as SR  # noqa: E402
import t43_haiku_report as HR  # noqa: E402

MODELS = ("claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5")
RUNS = {m: HR.TOPIC / "runs" / f"t43-{m}-p2" for m in MODELS}
# t43_opus_prepare.py's saved figures, printed before the batch ran
OPUS_BEFORE = {"reading": 137.09, "second route": 137.41, "Haiku quote scaled": 139.82}
SONNET_LISTED = ["BOOKQ-3--bundled", "DONTLIST-ES-2--single", "DONTLIST-HI-2--single", "EMERG-2--single",
                 "WAIT-ES-2--bundled"]   # t43_sonnet_report.py's saved output, the requests Sonnet and Haiku differ on


def case_results(model: str) -> dict:
    return json.loads((RUNS[model] / "report.json").read_text(encoding="utf-8"))["case_results"]


def compare(results: dict[str, dict]) -> tuple[list, dict, bool]:
    """Requests where the models' answers differ, cases by which models passed them, and whether every answer used
    equals the one read straight from its response file."""
    models = list(results)
    first = results[models[0]]
    plan = json.loads((RUNS[models[0]] / "plan.json").read_text(encoding="utf-8"))["requests"]
    differ, raw_ok = [], True
    for r in sorted(plan, key=lambda x: x["rid"]):
        rid = r["rid"]
        cid, ps = rid.rsplit("--", 1)
        d = first[cid]["decision"]
        ans = {}
        for m in models:
            c = results[m][cid][ps]
            ans[m] = c.get("answer", c["status"])
            raw = HR.tool_answer(RUNS[m], rid, d)
            raw_ok &= raw is None or raw == ans[m]
        if len(set(ans.values())) > 1:
            differ.append((rid, d, first[cid]["expect"], ans))
    by_case: dict[str, list] = {}
    for cid, c in first.items():
        ok_models = tuple(m for m in models if all(results[m][cid][ps].get("answer") == c["expect"]
                                                    for ps in ("bundled", "single")))
        by_case[cid] = list(ok_models)
    return differ, by_case, raw_ok


def show(differ: list, by_case: dict, models: list, label: str) -> None:
    print(f"result: {label}: requests where the models' answers differ: {len(differ)}")
    for rid, d, exp, ans in differ:
        print(f"  {rid} ({d}): label {exp}; " + ", ".join(f"{m.split('-')[1]} {a}" for m, a in ans.items()))
    for m in models:
        print(f"result: {label}: cases {m} answered as labelled on both passes: "
              f"{sum(m in v for v in by_case.values())} of {len(by_case)}")
    none = sorted(c for c, v in by_case.items() if not v)
    every = sum(len(v) == len(models) for v in by_case.values())
    print(f"result: {label}: cases every model got right on both passes {every}; cases no model got right: "
          f"{len(none)} {none}")


def checks() -> bool:
    print("== the comparison checked on Haiku and Sonnet (no Opus answer read) ==")
    two = {m: case_results(m) for m in MODELS[:2]}
    differ, by_case, raw_ok = compare(two)
    show(differ, by_case, list(two), "Haiku and Sonnet")
    same_as_saved = [x[0] for x in differ] == SONNET_LISTED
    print(f"cross-check: the differing requests equal t43_sonnet_report.py's 5: {same_as_saved}; every answer equals "
          f"the one read straight from its file: {raw_ok}")
    planted = {m: copy.deepcopy(v) for m, v in two.items()}
    cid = "APPOFF-1"
    c = planted[MODELS[1]][cid]["bundled"]
    old = c.get("answer")
    c["answer"] = "no" if old != "no" else "yes"
    d2, _bc, raw2 = compare(planted)
    caught = f"{cid}--bundled" in [x[0] for x in d2] and not raw2
    print(f"  planted: Sonnet's {cid}--bundled answer {old!r} changed to {c['answer']!r} in the report only")
    print(f"result: comparison checks: the 5 saved requests reproduced {same_as_saved} and read true from the files "
          f"{raw_ok}; the planted answer listed and caught by the read from the files {caught}")
    return same_as_saved and raw_ok and caught


def main() -> int:
    ok = checks()
    opus = MODELS[2]
    answered = sorted((RUNS[opus] / "responses").glob("*.json")) if (RUNS[opus] / "responses").is_dir() else []
    if not answered:
        print(f"\nresult: T4-3 on {opus}, prompt version 2: not yet answered (0 response files of "
              f"{len(list((RUNS[opus] / 'requests').glob('*.json')))} requests); nothing written into its folder")
        print("result: the three-model comparison waits for Opus's answers")
        return 0 if ok else 1
    SR.MODEL, SR.RUN, SR.BEFORE = opus, RUNS[opus], OPUS_BEFORE
    ok &= SR.main() == 0
    three = {m: case_results(m) for m in MODELS}
    differ, by_case, raw_ok = compare(three)
    print(f"\n== the three models on prompt version 2, request by request (the case's own decision) ==")
    show(differ, by_case, list(three), "three models")
    print(f"cross-check: every answer compared equals the one read straight from its response file: {raw_ok}")
    o = json.loads((RUNS[opus] / "report.json").read_text(encoding="utf-8"))
    passed = o["passed"] == o["cases"] == 192 and not o["flips"] and not o["unusable"] and not o["missing"]
    print(f"result: spec 19.1's outcome: {'Opus 5.5 is the judge' if passed else 'no model passed T4-3 on version 2; the judge is Nevil to decide'}")
    return 0 if ok and raw_ok else 1


if __name__ == "__main__":
    sys.exit(main())
