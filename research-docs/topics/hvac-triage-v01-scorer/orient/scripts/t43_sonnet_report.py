"""T4-3's result for Sonnet 5.5 on judge prompt version 2 (ask 012 a: follow spec 19.1), through t43_haiku_report.py's
report_folder (t43.py's `report --model claude-sonnet-5-5`, every disagreement and flip with the judge's reason, the
unusable answers, the recount from the files, tokens and cost), at Sonnet's prices and its own worst-case reading.

The pass rule is the one written before any version 2 answer (Orient session 25) and used for Haiku: T4-3 passes when
the judge answers 192 of 192 cases as labelled on both passes with 0 flips (spec 25). If Sonnet does, it is the judge
(spec 19.1: "the first that answers every labeled case right on two passes is the judge"); if not, Opus 5.5 is next.

Also, Sonnet against Haiku on version 2, request by request, on the answer to the case's own decision: the request
bodies differ only by the model field (t43_sonnet_prepare.py), so a different answer is the models disagreeing. Each is
listed with its label; the counts are recounted straight from the response files. And JARVIS's quoted worst case
against the three figures t43_sonnet_prepare.py printed before the batch.
Reads the run folders; t43.py report writes report.json and report.md into the Sonnet folder (as for Haiku).
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 28); not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t43_haiku_report as HR  # noqa: E402

MODEL = "claude-sonnet-5-5"
RUN = HR.TOPIC / "runs" / f"t43-{MODEL}-p2"
HAIKU_RUN = HR.FOLDERS[2]
# t43_sonnet_prepare.py's saved figures, printed before the batch ran: (1) the reading, (2) its second route, (3)
# JARVIS's Haiku quote scaled
BEFORE = {"reading": 68.54, "second route": 68.71, "Haiku quote scaled": 69.91}


def main() -> int:
    HR.MODEL, HR.MINE = MODEL, BEFORE["reading"]
    name = MODEL.split("-")[1].capitalize()   # the model's short name in the lines below (Sonnet; Opus when reused)
    ok, r = HR.report_folder(2, RUN)
    if not r:
        print(f"result: the {MODEL} folder is not answered or its report failed")
        return 1
    o = r["report"]
    passes = o["passed"] == o["cases"] == 192 and not o["flips"] and not o["unusable"] and not o["missing"]
    print(f"\nresult: T4-3 on {MODEL}, prompt version 2, by the rule written before the answers (192 of 192 on both "
          f"passes, 0 flips): passes {passes} ({o['passed']} of {o['cases']}, flips {len(o['flips'])}, unusable "
          f"{len(o['unusable'])}, missing {len(o['missing'])})")
    emerg = o["case_results"].get("EMERG-2", {})
    print(f"  EMERG-2 (Haiku's flip on version 2): label {emerg.get('expect')}; {name} bundled "
          f"{emerg.get('bundled', {}).get('answer')}, single {emerg.get('single', {}).get('answer')}")

    print(f"\n== {MODEL} against claude-haiku-5-5 on prompt version 2, request by request (the case's own decision) ==")
    hk = json.loads((HAIKU_RUN / "report.json").read_text(encoding="utf-8"))["case_results"]
    differ, raw_ok, n = [], True, 0
    for rid in sorted(r["plan"]):
        cid, ps = rid.rsplit("--", 1)
        cs, ch = o["case_results"][cid], hk[cid]
        a_s, a_h = cs[ps].get("answer", cs[ps]["status"]), ch[ps].get("answer", ch[ps]["status"])
        raw_s, raw_h = HR.tool_answer(RUN, rid, cs["decision"]), HR.tool_answer(HAIKU_RUN, rid, cs["decision"])
        raw_ok &= (raw_s is None or raw_s == a_s) and (raw_h is None or raw_h == a_h)
        n += 1
        if a_s != a_h:
            differ.append((rid, cs["decision"], cs["expect"], a_h, a_s))
    print(f"result: requests compared {n}; {name} answering otherwise than Haiku: {len(differ)}")
    for rid, d, exp, a_h, a_s in differ:
        side = f"{name} as labelled" if a_s == exp else ("Haiku as labelled" if a_h == exp else "neither as labelled")
        print(f"  {rid} ({d}): label {exp}; Haiku {a_h}, {name} {a_s}: {side}")
    print(f"cross-check: every answer compared equals the one read straight from its response file: {raw_ok}")

    batch = json.loads((RUN / "batch.json").read_text(encoding="utf-8"))
    print(f"\nresult: JARVIS's quoted worst case USD {batch['worst_usd']} against the cap USD {batch['max_usd']}; the "
          f"figures printed before the batch: " + ", ".join(f"{k} USD {v}" for k, v in BEFORE.items())
          + f"; the scaled Haiku quote within USD 0.01 of JARVIS's: {abs(batch['worst_usd'] - BEFORE['Haiku quote scaled']) < 0.01}")
    print(f"result: spent USD {batch['cost_usd']}, {100 * batch['cost_usd'] / batch['worst_usd']:.2f} % of the quoted "
          f"worst case")
    ok &= raw_ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
