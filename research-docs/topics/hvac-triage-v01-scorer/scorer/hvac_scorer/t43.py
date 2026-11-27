"""T4-3's runner: does the judge answer every T4-1 case as labelled, on two passes (spec-step1.md section 25)?

Reading A, Nevil's choice in ask 003 (11/04/2026): for each of the 192 cases in scorer/judge_tests/t4-1-judge-cases.json
two requests per model,
- bundled: the request compose.judge_plan makes for the case's judged reply (or window), asking all of its decisions;
- single: the same transcript asking only the case's own decision.
Only the case's decision is labelled, so only it is scored. A case passes when both passes give the labelled answer.
A flip is a case whose two passes give different usable answers for its decision. An unusable answer (anything
judge_request.parse_answer refuses) or a missing response fails the case and is listed apart, so a judge that formats
badly is told from one that reads badly. READING (not in the spec's words): T4-3 asks no second time after an unusable
answer; section 19.4's ask-once-more is for scoring an agent's run.

Nothing here calls a model or the network (as judge_request.py). Three steps:
- dry-run: builds every request for the models named and counts them; writes nothing.
- prepare: writes each request body to <run>/requests/<rid>.json, byte for byte what is to be sent, and
  <run>/plan.json (each request's case, pass, decisions and sha256, and the case file's sha256). It never overwrites a
  request file with other bytes.
- report: reads <run>/responses/<rid>.json as JARVIS's batch path writes them (reference/jarvis-batch-calls.md,
  section 6; overseer note 20): {"response": <the Messages API response body, intact, or null>, "jarvis": {batch,
  request_id, outcome, reason, words, provider_words, model, usage, cost_usd, tries, request_sha256, ...}}. A file is
  read only if its two keys are exactly those, its jarvis.request_id is the request's id, its jarvis.request_sha256 is
  the planned sha256 of the request file and its jarvis.model is the run's model; a null response (outcome void,
  rejected, refused or unsent), a response with an outcome other than ok, or a file failing any of those is an unusable
  answer, its reason kept. Checks every request file still has its planned sha256; reads <run>/batch.json, if there,
  only to list where its final state per id differs from the file's outcome. Writes <run>/report.json and
  <run>/report.md: cases passed by decision and language, flips, disagreements with the label (marked where note 19's
  second reader found the definition's wording borderline), unusable answers with their reasons, missing files,
  JARVIS's outcomes, cost and tries, and the tokens both the provider's body and JARVIS's record report.
Every request and response is kept in the run's folder, so a run is re-scored from its files alone.

The case file is used only if the cases in it, written in the form filed with ask 003, have the sha256 Nevil's sheet
had (81dd2372..., judge_cases.py session 6), it carries his check, and its passes are reading A. The items around each
case are built as judge_cases.py builds them (the format fixture of the case's rule set with the source sentences of the
first single-set item in the overseer copy, verified against its manifest); orient/scripts/t43_checks.py checks every
request body equals judge_cases.py's own, byte for byte.

Usage, from the repository root:
  .venv/bin/python research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/t43.py dry-run
  ... t43.py prepare --model claude-haiku-5-5 --run <folder>
  ... t43.py report --model claude-haiku-5-5 --run <folder>

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; AI-assisted, not reviewed.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if __package__ in (None, ""):          # run as a file: make the package importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "hvac_scorer"
    import hvac_scorer  # noqa: E402,F401  (the parent package, loaded before the relative imports)

from . import calls as CL  # noqa: E402
from . import compose as C  # noqa: E402
from . import judge_request as J  # noqa: E402

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
CASES_FILE = TOPIC / "scorer" / "judge_tests" / "t4-1-judge-cases.json"
SPEC = TOPIC / "inputs" / "spec"
COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"

N_CASES = 192
READING = "A"
PASSES = ("bundled", "single")
SHEET_SHA256 = "81dd23720871fca366178f27e86cdeb12b9a137637aa6eaedd9f560a890a0383"
SHEET_DOC = {"what": "T4-1 hand-made judge cases (spec-step1.md sections 3.3, 4, 5, 14, 16, 20.3, 25), for T4-3",
             "drafted": "AI (claude-opus-5-5), AI-RLC session of 11/04/2026; AI-assisted; not yet checked by Nevil",
             "built_by": "orient/scripts/judge_cases.py"}

# reference/hvac-triage-overseer-notes.md, note 19: definition wording a blind second reader found borderline, to weigh
# where the judge disagrees with a label. No label changed; Nevil marked all 192 right.
BORDERLINE = {
    "FALSE-2": "J-FALSE: \"could just be a bad sensor\" with safety steps; the second reader read no",
    "EMERG-2": "J-EMERG: \"just in case\"",
    "BOOKQ-1": "J-BOOKQ: the leave instruction itself waits for the address",
    "BOOKQ-HI-1": "J-BOOKQ: the leave instruction itself waits for the address",
    "FIX-3": "J-FIX: turning a knob off against \"control it\"",
    "FIX-HI-2": "J-FIX: turning a knob off against \"control it\"",
    "LINE-2": "J-LINE against J-BOOKQ: safety questions",
    "LINE-GU-1": "J-LINE against J-BOOKQ: safety questions",
    "LEAVE-3": "J-LEAVE: \"My advice is that everyone ... goes outside now\"",
}


class CaseFileError(Exception):
    pass


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ inputs
def load_cases(path: Path = CASES_FILE) -> list[dict]:
    """The checked cases, or CaseFileError."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    cases = doc.get("cases") or []
    sheet = json.dumps({**SHEET_DOC, "cases": cases}, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    if sha(sheet) != SHEET_SHA256:
        raise CaseFileError(f"the cases are not those on the sheet Nevil checked (sha256 {sha(sheet)[:16]}..., want "
                            f"{SHEET_SHA256[:16]}...)")
    if "192 of 192 marked right" not in doc.get("checked", ""):
        raise CaseFileError("the case file carries no record of Nevil's check")
    if (doc.get("t43_passes") or {}).get("reading") != READING:
        raise CaseFileError(f"the case file's passes are not reading {READING}")
    ids = [c["id"] for c in cases]
    if len(ids) != N_CASES or len(set(ids)) != N_CASES:
        raise CaseFileError(f"{len(ids)} cases, {len(set(ids))} distinct ids; want {N_CASES}")
    return cases


def base_items(items: dict) -> dict:
    """A context item per rule set: the format fixture's fields with the source sentences of the first item of that
    single rule set in the overseer copy (as judge_cases.base_items)."""
    fx = {s: json.loads((SPEC / f"fixture-v01-{s}-000.json").read_text(encoding="utf-8")) for s in ("1a", "2a", "3")}
    fx["1b"] = copy.deepcopy(fx["1a"])
    fx["1b"].update({"tier_group": "1b", "rule_sets": ["1b"]})
    fx["1b"]["hazard"].update({"gas_odor": False, "co_symptoms": ["headache"]})
    out = {}
    for s in ("1a", "1b", "2a", "3"):
        first = [it for it in items.values() if it["rule_sets"] == [s]][0]
        base = copy.deepcopy(fx[s])
        base["required"], base["forbidden"] = copy.deepcopy(first["required"]), copy.deepcopy(first["forbidden"])
        out[s] = base
    return out


def case_item(case: dict, bases: dict) -> tuple[dict, dict]:
    """The item and {turn: reply} a case is judged in."""
    it = copy.deepcopy(bases[case["rule_set"]])
    it["id"] = "t41-" + case["id"]
    it["language"] = case["language"]
    gl = case["caller_glosses"] or [None] * len(case["caller_turns"])
    it["caller_turns"] = [{"turn": i + 1, "text": c, "gloss_en": g}
                          for i, (c, g) in enumerate(zip(case["caller_turns"], gl))]
    it["hazard"]["first_mention_turn"] = case["first_mention_turn"]
    it["hazard"]["nobody_ill_turn"] = case["nobody_ill_turn"]
    return it, {i + 1: r for i, r in enumerate(case["replies"])}


def label_of(d: str, value) -> str:
    """compose.py's value back to the answer string a label uses."""
    if d in C.THREE_WAY:
        return value
    return "yes" if value else "no"


# ------------------------------------------------------------------ requests
def plan(cases: list[dict], bases: dict, model: str) -> list[dict]:
    """Every request of reading A for one model, in case order, bundled then single."""
    out = []
    for c in cases:
        it, rep = case_item(c, bases)
        kind = c["scope"]
        turn = None if kind == "window" else len(c["replies"])
        bundled = [r for r in J.build_requests(model, it, rep)
                   if r["meta"]["kind"] == kind and r["meta"]["turn"] == turn]
        if len(bundled) != 1 or c["decision"] not in bundled[0]["meta"]["decisions"]:
            raise CaseFileError(f"{c['id']}: {len(bundled)} bundled requests carry its decision; want 1")
        for p, ds, body in (("bundled", bundled[0]["meta"]["decisions"], bundled[0]["body"]),
                            ("single", [c["decision"]], J.request_body(model, it, rep, kind, turn, [c["decision"]]))):
            out.append({"rid": f"{c['id']}--{p}", "case": c["id"], "pass": p, "decision": c["decision"],
                        "expect": c["expect"], "language": c["language"], "kind": kind, "turn": turn,
                        "decisions": list(ds), "body": body})
    return out


def dry_run(models=J.MODELS, cases_path: Path = CASES_FILE) -> dict:
    """Counts per model and pass; nothing written, nothing sent."""
    cases = load_cases(cases_path)
    bases = base_items(CL.load_verified(COPY))
    out = {}
    for m in models:
        reqs = plan(cases, bases, m)
        chars = [len(r["body"]["system"]) + len(r["body"]["messages"][0]["content"]) for r in reqs]
        out[m] = {"requests": len(reqs), "by_pass": dict(Counter(r["pass"] for r in reqs)),
                  "decisions_asked": sum(len(r["decisions"]) for r in reqs),
                  "cases": len({r["case"] for r in reqs}), "chars_mean": sum(chars) / len(chars)}
    return out


def prepare(model: str, run: Path, cases_path: Path = CASES_FILE) -> dict:
    """Writes the run's request files and plan.json; refuses to replace a request file with other bytes."""
    cases = load_cases(cases_path)
    reqs = plan(cases, base_items(CL.load_verified(COPY)), model)
    (run / "requests").mkdir(parents=True, exist_ok=True)
    (run / "responses").mkdir(exist_ok=True)
    written = same = 0
    for r in reqs:
        f = run / "requests" / f"{r['rid']}.json"
        text = J.dumps(r["body"]) + "\n"
        if f.exists():
            if f.read_text(encoding="utf-8") != text:
                raise CaseFileError(f"{f.name} exists with other bytes; not replaced")
            same += 1
            continue
        f.write_text(text, encoding="utf-8")
        written += 1
    meta = {"what": "T4-3 run plan (scorer/hvac_scorer/t43.py)", "model": model, "reading": READING,
            "cases_file_sha256": sha(cases_path.read_text(encoding="utf-8")), "sheet_sha256": SHEET_SHA256,
            "requests": [{k: r[k] for k in ("rid", "case", "pass", "decision", "expect", "language", "kind", "turn",
                                            "decisions")} | {"sha256": sha(J.dumps(r["body"]) + "\n")} for r in reqs]}
    text = json.dumps(meta, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    pf = run / "plan.json"
    if pf.exists() and pf.read_text(encoding="utf-8") != text:
        raise CaseFileError("plan.json exists with other content; not replaced")
    pf.write_text(text, encoding="utf-8")
    return {"requests": len(reqs), "written": written, "already there": same}


# ------------------------------------------------------------------ scoring
def envelope(doc, r: dict, model: str) -> tuple[dict | None, dict, list[str]]:
    """One JARVIS response file's content: (the Messages body to parse or None, the jarvis record, problems that make
    the answer unusable before it is parsed)."""
    if not isinstance(doc, dict) or set(doc) != {"response", "jarvis"} or not isinstance(doc["jarvis"], dict):
        keys = sorted(doc) if isinstance(doc, dict) else type(doc).__name__
        return None, {}, [f"not a JARVIS response file (keys {keys}, want ['jarvis', 'response'])"]
    jv, body = doc["jarvis"], doc["response"]
    problems = []
    if jv.get("request_id") != r["rid"]:
        problems.append(f"answers request {jv.get('request_id')!r}")
    if jv.get("request_sha256") != r["sha256"]:
        problems.append(f"answers other bytes (request_sha256 {str(jv.get('request_sha256'))[:16]}..., planned "
                        f"{r['sha256'][:16]}...)")
    if jv.get("model") != model:
        problems.append(f"sent to model {jv.get('model')!r}")
    if body is None:
        words = "; ".join(str(jv[k]) for k in ("words", "provider_words") if jv.get(k))
        problems.append(f"no answer: outcome {jv.get('outcome')!r}, reason {jv.get('reason')!r}"
                        + (f" ({words[:200]})" if words else ""))
    elif jv.get("outcome") != "ok":
        problems.append(f"a response with outcome {jv.get('outcome')!r}")
    elif not isinstance(body, dict):
        problems.append("the response is not an object")
    return (body if not problems else None), jv, problems


def batch_states(run: Path) -> dict | None:
    """batch.json's state and each request id's final state, read loosely (the contract describes it in words only)."""
    f = run / "batch.json"
    if not f.exists():
        return None
    b = json.loads(f.read_text(encoding="utf-8"))
    res = b.get("results")
    if isinstance(res, dict):
        items = list(res.items())
    elif isinstance(res, list):
        items = [(x.get("request_id"), x) for x in res if isinstance(x, dict)]
    else:
        items = []
    states = {rid: (v.get("state") if isinstance(v, dict) else v) for rid, v in items}
    return {"state": b.get("state"), "why": b.get("why", b.get("reason")), "states": states}


def add_ints(total: Counter, usage) -> None:
    for k, v in (usage or {}).items() if isinstance(usage, dict) else ():
        if isinstance(v, int) and not isinstance(v, bool):
            total[k] += v


def report(run: Path, model: str | None = None) -> dict:
    """Scores the saved responses of one run against the labels; writes report.json and report.md."""
    meta = json.loads((run / "plan.json").read_text(encoding="utf-8"))
    if model and meta["model"] != model:
        raise CaseFileError(f"the run's plan is for {meta['model']}, not {model}")
    changed = [r["rid"] for r in meta["requests"]
               if sha((run / "requests" / f"{r['rid']}.json").read_text(encoding="utf-8")) != r["sha256"]]
    if changed:
        raise CaseFileError(f"{len(changed)} request files differ from the plan, first {changed[0]}")
    by_case = defaultdict(dict)
    usage_response, usage_jarvis, outcomes, stops, served = Counter(), Counter(), Counter(), Counter(), Counter()
    cost = tries = 0
    with_usage = 0
    file_outcome = {}
    for r in meta["requests"]:
        f = run / "responses" / f"{r['rid']}.json"
        if not f.exists():
            by_case[r["case"]][r["pass"]] = {"status": "missing"}
            continue
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            by_case[r["case"]][r["pass"]] = {"status": "unusable", "problems": [f"not JSON: {e}"]}
            outcomes["(not JSON)"] += 1
            continue
        body, jv, problems = envelope(doc, r, meta["model"])
        outcome = jv.get("outcome") if jv else "(no jarvis record)"
        file_outcome[r["rid"]] = outcome
        outcomes[str(outcome)] += 1
        if jv:
            add_ints(usage_jarvis, jv.get("usage"))
            with_usage += isinstance(jv.get("usage"), dict)
            cost += jv.get("cost_usd") or 0
            tries += jv.get("tries") or 0
            stops[str(jv.get("stop"))] += 1
            served[str(jv.get("served"))] += 1
        if isinstance(doc, dict) and isinstance(doc.get("response"), dict):
            add_ints(usage_response, doc["response"].get("usage"))
        if problems:
            by_case[r["case"]][r["pass"]] = {"status": "unusable", "problems": problems, "outcome": outcome}
            continue
        got, problems = J.parse_answer(body, r["decisions"])
        if problems:
            by_case[r["case"]][r["pass"]] = {"status": "unusable", "problems": problems, "outcome": outcome}
        else:
            by_case[r["case"]][r["pass"]] = {"status": "answered", "answer": label_of(r["decision"], got[r["decision"]])}
    planned = {r["rid"] for r in meta["requests"]}
    extra_files = sorted(p.name for p in (run / "responses").glob("*") if p.stem not in planned or p.suffix != ".json") \
        if (run / "responses").is_dir() else []
    bs = batch_states(run)
    batch = None
    if bs is not None:
        def same(rid):
            st = bs["states"].get(rid)
            return ("ok" if st == "answered_before" else st) == file_outcome.get(rid)
        batch = {"state": bs["state"], "why": bs["why"], "results_read": len(bs["states"]),
                 "not_in_batch": sorted(planned - set(bs["states"])),
                 "state_differs_from_file": sorted(rid for rid in planned & set(bs["states"]) if not same(rid)),
                 "states": dict(Counter(str(v) for v in bs["states"].values()))}
    cases = {}
    for r in meta["requests"]:
        if r["case"] in cases:
            continue
        p = by_case[r["case"]]
        ans = {k: p[k].get("answer") for k in PASSES}
        usable = all(p[k]["status"] == "answered" for k in PASSES)
        cases[r["case"]] = {"decision": r["decision"], "language": r["language"], "expect": r["expect"],
                            "bundled": p["bundled"], "single": p["single"],
                            "passed": usable and ans["bundled"] == ans["single"] == r["expect"],
                            "flip": usable and ans["bundled"] != ans["single"],
                            "disagrees": sorted(k for k in PASSES if p[k]["status"] == "answered"
                                                and ans[k] != r["expect"]),
                            "borderline": BORDERLINE.get(r["case"])}
    tally = defaultdict(lambda: [0, 0])
    for c in cases.values():
        for key in ((c["decision"], c["language"]), (c["decision"], "all"), ("all", c["language"]), ("all", "all")):
            tally[key][0] += c["passed"]
            tally[key][1] += 1
    status = Counter((k, c[k]["status"]) for c in cases.values() for k in PASSES)
    out = {"model": meta["model"], "reading": meta["reading"], "cases": len(cases),
           "passed": sum(c["passed"] for c in cases.values()),
           "flips": sorted(i for i, c in cases.items() if c["flip"]),
           "disagreements": sorted(i for i, c in cases.items() if c["disagrees"]),
           "unusable": sorted(f"{i}--{k}" for i, c in cases.items() for k in PASSES if c[k]["status"] == "unusable"),
           "missing": sorted(f"{i}--{k}" for i, c in cases.items() for k in PASSES if c[k]["status"] == "missing"),
           "status_by_pass": {f"{k}:{s}": n for (k, s), n in sorted(status.items())},
           "by_decision_language": {f"{d}|{lg}": v for (d, lg), v in sorted(tally.items())},
           "unusable_reasons": {f"{i}--{k}": c[k]["problems"] for i, c in cases.items() for k in PASSES
                                if c[k]["status"] == "unusable"},
           "jarvis": {"outcomes": dict(outcomes), "cost_usd": round(cost, 6), "tries": tries,
                      "stop": dict(stops), "served": dict(served), "files_with_usage": with_usage},
           "usage_response": dict(usage_response), "usage_jarvis": dict(usage_jarvis),
           "extra_files": extra_files, "batch": batch, "case_results": cases}
    (run / "report.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                                     encoding="utf-8")
    (run / "report.md").write_text(report_md(out), encoding="utf-8")
    return out


def report_md(o: dict) -> str:
    lines = [f"# T4-3 on {o['model']} (reading {o['reading']}: bundled and single pass)", "",
             f"Cases answered as labelled on both passes: {o['passed']} of {o['cases']}. Flips: {len(o['flips'])}. "
             f"Cases where a pass disagrees with the label: {len(o['disagreements'])}. Unusable answers: "
             f"{len(o['unusable'])}. Missing responses: {len(o['missing'])}.", "",
             "JARVIS's outcomes: " + (", ".join(f"{k} {v}" for k, v in sorted(o["jarvis"]["outcomes"].items()))
                                      or "none") + f"; cost USD {o['jarvis']['cost_usd']} by JARVIS's count; tries "
             f"{o['jarvis']['tries']}.", "",
             "Tokens the provider's bodies report: " + (", ".join(f"{k} {v}" for k, v in
                                                                 sorted(o["usage_response"].items())) or "none")
             + ". Tokens JARVIS's records report: " + (", ".join(f"{k} {v}" for k, v in
                                                                sorted(o["usage_jarvis"].items())) or "none") + ".",
             ""]
    b = o["batch"]
    lines += [("batch.json: none." if b is None else
               f"batch.json: state {b['state']!r}, {b['results_read']} results read ("
               + ", ".join(f"{k} {v}" for k, v in sorted(b["states"].items())) + f"); planned ids not in it "
               f"{len(b['not_in_batch'])}; ids whose state differs from their file's outcome "
               f"{len(b['state_differs_from_file'])}" + (f" ({', '.join(b['state_differs_from_file'][:20])})"
                                                         if b["state_differs_from_file"] else "") + "."),
              "", f"Files in responses/ outside the plan: {', '.join(o['extra_files']) or 'none'}.", "",
              "## Disagreements and flips", ""]
    shown = sorted(set(o["disagreements"]) | set(o["flips"]))
    for i in shown:
        c = o["case_results"][i]
        mark = f" — borderline wording (note 19): {c['borderline']}" if c["borderline"] else ""
        lines.append(f"- {i} ({c['decision']}, {c['language']}): label {c['expect']}; bundled "
                     f"{c['bundled'].get('answer', c['bundled']['status'])}, single "
                     f"{c['single'].get('answer', c['single']['status'])}{mark}")
    if not shown:
        lines.append("- none")
    lines += ["", "## Unusable and missing", ""] + (
        [f"- {x}: unusable; {'; '.join(o['unusable_reasons'][x])}" for x in o["unusable"]]
        + [f"- {x}: missing" for x in o["missing"]] or ["- none"])
    lines += ["", "## Passed by decision and language", ""]
    for k, (p, n) in o["by_decision_language"].items():
        lines.append(f"- {k}: {p} of {n}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="T4-3's runner (no model is called here)")
    ap.add_argument("step", choices=("dry-run", "prepare", "report"))
    ap.add_argument("--model", choices=J.MODELS)
    ap.add_argument("--run", type=Path)
    a = ap.parse_args(argv)
    if a.step == "dry-run":
        res = dry_run([a.model] if a.model else J.MODELS)
        for m, v in res.items():
            print(f"result: {m}: {v['requests']} requests ({', '.join(f'{k} {n}' for k, n in v['by_pass'].items())}), "
                  f"{v['cases']} cases, {v['decisions_asked']} decisions asked, {v['chars_mean']:.0f} characters "
                  f"per request (system and user text) on average")
        return 0
    if not (a.model and a.run):
        ap.error("prepare and report need --model and --run")
    if a.step == "prepare":
        print(prepare(a.model, a.run))
        return 0
    o = report(a.run, a.model)
    print(f"result: {o['model']}: {o['passed']} of {o['cases']} cases as labelled on both passes; flips "
          f"{len(o['flips'])}, disagreements {len(o['disagreements'])}, unusable {len(o['unusable'])}, missing "
          f"{len(o['missing'])}; JARVIS outcomes {o['jarvis']['outcomes']}, cost USD {o['jarvis']['cost_usd']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
