"""T4-3's result for Haiku 5.5, per judge prompt version: runs t43.py's command line, as a file, with
`report --model claude-haiku-5-5 --run <folder>` on the response files JARVIS's batch path wrote (overseer note 20), and
prints its counts, every disagreement and flip with the judge's own reason for the case's decision, the unusable
answers' reasons, and the tokens per request against spec 19.6's assumption (4,000 input and 1,500 output tokens per
judge request, judge_cost.py).

Folders: prompt version 1, runs/t43-claude-haiku-5-5/ (batch 1, answered 11/05/2026); prompt version 2 (ask 010),
runs/t43-claude-haiku-5-5-p2/ (prepared in Orient session 24, its batch approved in ask 011). A folder with no response
file yet is reported as not yet answered and nothing is written into it (t43.py report writes report.json there).
Version 1's lines are printed exactly as before; version 2's carry "prompt version 2".

Written in Orient session 25 (11/05/2026), before any version 2 answer existed:
- T4-3 passes on version 2 when the judge answers 192 of 192 cases as labelled on both passes with 0 flips (spec 25,
  T4-3), the same rule as version 1's.
- Version 2 is compared with version 1 request by request, on the answer to the case's own decision. The two versions'
  bodies are byte for byte equal except in the requests that ask J-CALLAWAY (t43_checks.py: 40 of 384), so:
  (a) among requests whose plan sha256 is the same in both, a different answer is a repeat of an identical request
      answering otherwise (the open question of how often a repeat flips; T4-3's two passes do not measure it);
  (b) among the requests that differ, a different answer is the change's effect or a repeat flip, not told apart.
  Each different answer is listed with its case, pass and both answers.

Inputs: each run folder (requests/, plan.json, responses/, batch.json), judge_cost.py's Haiku 5.5 prices [USD/MTok]
and spec 19.6's assumed tokens [tokens per request].
Cross-checks: cases passed recounted straight from the files without t43.py or parse_answer (t43_checks.recount);
JARVIS's input count per file against the provider's three input counts summed; JARVIS's cost summed from the files
against batch.json's cost; the case count of disagreements rebuilt from the files; the comparison's counts recounted
from the response files directly.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026 (its second turn, 11/05/2026); AI-assisted, not
reviewed. Per prompt version and the comparison: Orient session 25 (11/05/2026).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
import judge_cost as JK  # noqa: E402
import t43_checks as TC  # noqa: E402  (its checks run only as a script)
from hvac_scorer import t43 as T  # noqa: E402

T43 = TOPIC / "scorer" / "hvac_scorer" / "t43.py"
MODEL = "claude-haiku-5-5"
FOLDERS = {1: TOPIC / "runs" / f"t43-{MODEL}", 2: TOPIC / "runs" / f"t43-{MODEL}-p2"}
MINE = 3.43   # USD, t43_checks.py's reading of the contract's worst-case bound (its saved output; 3.43 for both versions)


def tool_answer(run: Path, rid: str, decision: str):
    """The answer to one decision straight from a response file, or None (the comparison's second route)."""
    f = run / "responses" / f"{rid}.json"
    if not f.is_file():
        return None
    doc = json.loads(f.read_text(encoding="utf-8"))
    body = doc.get("response") if isinstance(doc, dict) else None
    uses = [b for b in (body or {}).get("content", []) if b.get("type") == "tool_use"]
    if len(uses) != 1 or not isinstance(uses[0].get("input"), dict):
        return None
    return (uses[0]["input"].get(decision) or {}).get("answer")


def report_folder(version: int, run: Path) -> tuple[bool, dict | None]:
    tag = "" if version == 1 else f", prompt version {version}"
    pre = "" if version == 1 else f"prompt version {version}: "
    plan = {r["rid"]: r for r in json.loads((run / "plan.json").read_text(encoding="utf-8"))["requests"]}
    answered = sorted((run / "responses").glob("*.json")) if (run / "responses").is_dir() else []
    if not answered:
        print(f"\n== prompt version {version}: {run.relative_to(ROOT)} ==")
        print(f"result: T4-3 on {MODEL}{tag}: not yet answered ({len(plan)} requests planned, 0 response files); "
              f"nothing written into the folder")
        return True, None
    if version != 1:
        print(f"\n== prompt version {version}: {run.relative_to(ROOT)} ==")
    p = subprocess.run([sys.executable, str(T43), "report", "--model", MODEL, "--run", str(run.relative_to(ROOT))],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=100)
    if p.returncode != 0:
        print(p.stderr[-2000:])
        return False, None
    print(p.stdout.strip())
    o = json.loads((run / "report.json").read_text(encoding="utf-8"))
    batch = json.loads((run / "batch.json").read_text(encoding="utf-8"))

    print(f"\nresult: T4-3 on {MODEL}{tag}, reading A: {o['passed']} of {o['cases']} cases answered as labelled on both "
          f"passes; flips {len(o['flips'])}; cases where a pass disagrees with the label {len(o['disagreements'])}; "
          f"unusable answers {len(o['unusable'])}; missing files {len(o['missing'])}")
    print(f"  JARVIS: {o['jarvis']['outcomes']}, tries {o['jarvis']['tries']}, served {o['jarvis']['served']}, "
          f"stop {o['jarvis']['stop']}")
    print(f"  batch.json: state {batch['state']!r} ({batch.get('why')}), {o['batch']['results_read']} results, "
          f"planned ids not in it {len(o['batch']['not_in_batch'])}, states differing from files "
          f"{len(o['batch']['state_differs_from_file'])}; worst case quoted USD {batch.get('worst_usd')}, cap USD "
          f"{batch.get('max_usd')}; files outside the plan {o['extra_files']}")

    print("\n== disagreements and flips (the judge's reason for the case's decision) ==")
    rebuilt = set()
    for cid in sorted(set(o["disagreements"]) | set(o["flips"])):
        c = o["case_results"][cid]
        print(f"- {cid} ({c['decision']}, {c['language']}): label {c['expect']}; bundled "
              f"{c['bundled'].get('answer', c['bundled']['status'])}, single "
              f"{c['single'].get('answer', c['single']['status'])}"
              + (f"; borderline (note 19): {c['borderline']}" if c["borderline"] else "; not in note 19's list"))
        for ps in T.PASSES:
            if c[ps]["status"] != "answered":
                continue
            doc = json.loads((run / "responses" / f"{cid}--{ps}.json").read_text(encoding="utf-8"))
            use = [b for b in doc["response"]["content"] if b.get("type") == "tool_use"][0]["input"][c["decision"]]
            print(f"    {ps}: {use['answer']}: {use['reason']}")
            if use["answer"] != c["expect"]:
                rebuilt.add(cid)
    if not (o["disagreements"] or o["flips"]):
        print("- none")
    print(f"cross-check: {pre}cases with a pass disagreeing, rebuilt from the files: {len(rebuilt)}; t43.py "
          f"{len(o['disagreements'])}; equal {sorted(rebuilt) == o['disagreements']}")

    print("\n== unusable answers ==")
    for k, v in sorted(o["unusable_reasons"].items()):
        print(f"- {k}: {'; '.join(v)}")
    if not o["unusable_reasons"]:
        print("- none")

    print("\n== passed by decision (all languages), where not every case passed ==")
    for k, (n_ok, n) in o["by_decision_language"].items():
        d, lg = k.split("|")
        if lg == "all" and n_ok != n:
            print(f"  {d}: {n_ok} of {n}")
    for lg in ("en", "hi", "gu", "es"):
        n_ok, n = o["by_decision_language"][f"all|{lg}"]
        print(f"result: {pre}language {lg}: {n_ok} of {n} cases passed")

    cases = T.load_cases()
    n_rc = TC.recount(run, cases)
    print(f"cross-check: {pre}cases passed recounted from the files without t43.py: {n_rc}; t43.py {o['passed']}; "
          f"equal {n_rc == o['passed']}")

    print("\n== tokens per request against spec 19.6's assumption ==")
    tin, tout, think, uncached, cread, cwrite = [], [], [], [], [], []
    jarvis_in_equal = 0
    jcost = 0.0
    for rid in plan:
        f = run / "responses" / f"{rid}.json"
        if not f.is_file():
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))
        if not doc.get("response"):
            jcost += doc.get("jarvis", {}).get("cost_usd") or 0.0
            continue
        u = doc["response"]["usage"]
        total_in = u["input_tokens"] + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        tin.append(total_in)
        uncached.append(u["input_tokens"])
        cread.append(u.get("cache_read_input_tokens", 0))
        cwrite.append(u.get("cache_creation_input_tokens", 0))
        tout.append(u["output_tokens"])
        think.append((u.get("output_tokens_details") or {}).get("thinking_tokens", 0))
        jarvis_in_equal += doc["jarvis"]["usage"]["input_tokens"] == total_in
        jcost += doc["jarvis"]["cost_usd"]
    n = len(tin)
    mean = lambda xs: sum(xs) / len(xs)  # noqa: E731
    print(f"inputs: spec 19.6 assumes {JK.TOK_IN} input and {JK.TOK_OUT} output tokens per request; {MODEL} USD "
          f"{JK.PRICE[MODEL][0]} / {JK.PRICE[MODEL][1]} per MTok input / output (pricing page, 11/04/2026)")
    print(f"result: {pre}input tokens per request (uncached + cache read + cache write): mean {mean(tin):.0f}, max "
          f"{max(tin)}, min {min(tin)}, against {JK.TOK_IN} assumed ({mean(tin) / JK.TOK_IN:.2f} of it)")
    print(f"result: {pre}output tokens per request: mean {mean(tout):.0f}, max {max(tout)}, min {min(tout)}, against "
          f"{JK.TOK_OUT} assumed ({mean(tout) / JK.TOK_OUT:.2f} of it); of them thinking tokens mean {mean(think):.0f}, "
          f"max {max(think)}")
    print(f"  input split over {n} requests: uncached {sum(uncached)}, cache read {sum(cread)}, cache write "
          f"{sum(cwrite)} tokens")
    pin, pout = JK.PRICE[MODEL]
    at_list = sum(tin) * pin / 1e6 + sum(tout) * pout / 1e6
    assumed = n * JK.per_request(MODEL, JK.TOK_IN + JK.TOOL_PROMPT[MODEL], JK.TOK_OUT)
    print(f"result: {pre}cost by JARVIS's count USD {jcost:.6f}; the same tokens at list price with no cache discount "
          f"USD {at_list:.4f}; spec 19.6's assumption for {n} requests (with the tool prompt) USD {assumed:.4f}")
    print(f"cross-check: {pre}JARVIS's input count equals the provider's three input counts summed in {jarvis_in_equal} "
          f"of {n} files; JARVIS's cost summed from the files USD {jcost:.6f} against batch.json's USD "
          f"{batch['cost_usd']} (equal to 6 places {abs(jcost - batch['cost_usd']) < 5e-7})")
    print(f"result: {pre}spec 19.6's assumed cost over the real one: {assumed / jcost:.2f} times JARVIS's count, "
          f"{assumed / at_list:.2f} times the list-price figure")
    print(f"result: {pre}JARVIS's quoted worst case USD {batch['worst_usd']} against t43_checks.py's reading USD {MINE}: "
          f"the reading {100 * (batch['worst_usd'] - MINE) / batch['worst_usd']:.1f} percent below the quote")
    ok = n_rc == o["passed"] and sorted(rebuilt) == o["disagreements"]
    return ok, {"report": o, "plan": plan, "run": run}


def compare(v1: dict, v2: dict) -> bool:
    """The rule written before version 2's answers: request by request, the answer to the case's own decision."""
    print("\n== prompt version 2 against version 1, request by request (the case's own decision) ==")
    same_body, changed_body = [], []
    for rid, r2 in sorted(v2["plan"].items()):
        r1 = v1["plan"][rid]
        (same_body if r1["sha256"] == r2["sha256"] else changed_body).append(rid)
    rows, recount_ok = {"same": [], "changed": []}, True
    for kind, rids in (("same", same_body), ("changed", changed_body)):
        for rid in rids:
            cid, ps = rid.rsplit("--", 1)
            c1, c2 = v1["report"]["case_results"][cid], v2["report"]["case_results"][cid]
            a1, a2 = c1[ps].get("answer", c1[ps]["status"]), c2[ps].get("answer", c2[ps]["status"])
            d = c1["decision"]
            raw1, raw2 = tool_answer(v1["run"], rid, d), tool_answer(v2["run"], rid, d)
            recount_ok &= (raw1 is None or raw1 == a1) and (raw2 is None or raw2 == a2)
            if a1 != a2:
                rows[kind].append((rid, d, c1["expect"], a1, a2))
    print(f"result: requests byte for byte the same in both versions: {len(same_body)}; answering otherwise on version "
          f"2 (a repeat of an identical request): {len(rows['same'])}")
    print(f"result: requests that differ (asking J-CALLAWAY): {len(changed_body)}; answering otherwise on version 2: "
          f"{len(rows['changed'])}")
    for kind in ("same", "changed"):
        for rid, d, exp, a1, a2 in rows[kind]:
            print(f"  {kind}: {rid} ({d}): label {exp}; version 1 {a1}, version 2 {a2}")
    print(f"cross-check: every answer compared equals the one read straight from its response file: {recount_ok}")
    return recount_ok


def comparison_checks(r1: dict) -> bool:
    """The comparison run before version 2's answers exist: version 1 against itself must list nothing, and a report
    with one answer planted (in memory, not in any file) must be listed and caught by the read from the files."""
    import copy
    print("\n== the comparison checked on version 1 against itself (no version 2 answer read) ==")
    self_ok = compare(r1, r1)
    planted = copy.deepcopy(r1)
    cid = sorted(planted["report"]["case_results"])[0]
    c = planted["report"]["case_results"][cid]
    old = c["bundled"].get("answer")
    c["bundled"]["answer"] = "no" if old != "no" else "yes"
    print(f"  planted: {cid}--bundled's answer {old!r} changed to {c['bundled']['answer']!r} in the report only")
    caught = not compare(r1, planted)
    print(f"result: comparison checks: version 1 against itself lists nothing and reads true from the files: {self_ok}; "
          f"the planted answer is listed and the read from the files catches it: {caught}")
    return self_ok and caught


def main() -> int:
    ok1, r1 = report_folder(1, FOLDERS[1])
    ok2, r2 = report_folder(2, FOLDERS[2])
    ok = ok1 and ok2
    if r1:
        ok &= comparison_checks(r1)
    if r1 and r2:
        ok &= compare(r1, r2)
    else:
        print("\nresult: the version 2 against version 1 comparison waits for version 2's answers")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
