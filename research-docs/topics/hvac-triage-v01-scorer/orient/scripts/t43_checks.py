"""Checks of T4-3's runner (scorer/hvac_scorer/t43.py) with no model called: its dry run's requests per model under
reading A (Nevil's choice, ask 003) against judge_cases.py's count, its request bodies against judge_cases.py's own,
and its prepare and report steps on hand-made responses whose right score is known.

1. Dry run: requests per model and pass for the three candidates; the count against judge_cases.py's (its CASES and
   PASSES, and the line its saved output printed); t43.py's command line, run as a file, for the first model.
2. Bodies: every request equals judge_cases.requests_for's bundled and one-decision body, byte for byte (the first
   model; for the other two, with only the model field changed); no case id, label, basis or 't41-' inside; settings.
3. Case file guard: load_cases refuses a copy with one label changed, one whose passes are not reading A, and one
   without Nevil's check.
4. Prepare: request files and plan.json in a scratch folder under orient/scripts/out/ (git-ignored); a second prepare
   writes nothing; a changed request file makes prepare and report refuse.
5. Report on hand-made response files in JARVIS's shape (reference/jarvis-batch-calls.md section 6, overseer note 20:
   {"response": <Messages body or null>, "jarvis": {...}}): every answer as labelled, with tokens, cost and tries
   summed; then thirteen planted faults on twelve cases (a flip on a borderline case, a consistent wrong answer, an
   unusable body, a decision not asked, a missing file, null responses void, rejected and unsent, a record naming
   another request, other bytes, another model, and a bare body without the envelope), a stray file and a batch.json
   that differs from three files, each counted where it belongs.
   Cross-check: cases passed recounted straight from the response files, without t43.py or parse_answer.
6. Each prepared run folder of the current prompt version, runs/t43-<model>-p<version>/ (t43.py prepare; Haiku 5.5's,
   and from Orient session 27 Sonnet 5.5's, ask 012), each at its own model and prices: its
   request files against the dry run byte for byte, plan.json's sha256s, and the batch contract's limits (ids, sizes,
   count, refused and allowed fields); the worst case JARVIS would quote, by a reading of section 4's words, with a
   second route. Prompt version 1's folder, runs/t43-claude-haiku-5-5/, answered in the first batch: kept as filed, and
   different from the current bodies only by the line version 2 adds (Orient session 24, ask 010).

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; AI-assisted, not reviewed.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
from hvac_scorer import judge_request as J  # noqa: E402
from hvac_scorer import t43 as T  # noqa: E402
import judge_cases as JC  # noqa: E402  (its checks run only as a script)

SCRATCH = HERE / "out" / "t43_scratch"
FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'ok ' if ok else 'FAIL'} {name}{(': ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(name)


def response(answers: dict, stop="tool_use", tool=True) -> dict:
    """A Messages API response body as the provider returns it (thinking block, text, the tool call)."""
    content = [{"type": "thinking", "thinking": "hand-made", "signature": "x"},
               {"type": "text", "text": "Recording the decisions."}]
    if tool:
        content.append({"type": "tool_use", "id": "toolu_x", "name": J.TOOL,
                        "input": {d: {"reason": "hand-made", "answer": a} for d, a in answers.items()}})
    return {"id": "msg_x", "type": "message", "role": "assistant", "model": "claude-haiku-5-5", "stop_reason": stop,
            "content": content, "usage": {"input_tokens": 100, "output_tokens": 10, "cache_read_input_tokens": 0,
                                          "cache_creation_input_tokens": 0,
                                          "cache_creation": {"ephemeral_5m_input_tokens": 0}}}


def jarvis_file(rid: str, sha: str, body, outcome="ok", reason=None, provider_words=None, model="claude-haiku-5-5",
                request_id=None) -> dict:
    """A response file in the exact shape of reference/jarvis-batch-calls.md section 6, filled by hand."""
    ok = body is not None
    return {"response": body,
            "jarvis": {"batch": 7, "request_id": request_id or rid, "outcome": outcome, "reason": reason,
                       "words": "answered" if ok else f"not answered: {outcome}", "provider_words": provider_words,
                       "model": model, "snapshot": model, "served": "claude-haiku-5-5" if ok else None,
                       "stop": "tool_use" if ok else None,
                       "usage": {"input_tokens": 90 if ok else 0, "cached_tokens": 10 if ok else 0,
                                 "cache_write_tokens": 0, "output_tokens": 10 if ok else 0,
                                 "reasoning_tokens": 4 if ok else 0},
                       "cost_usd": 0.001 if ok else 0.0, "reserved_usd": 0.0, "basis": "reported" if ok else None,
                       "tries": 1 if outcome in ("ok", "void", "rejected") else 0, "status": 200 if ok else None,
                       "call_id": 42, "request_sha256": sha, "at": "2026-11-04T23:50:00+00:00"}}


def labelled(r: dict) -> dict:
    """The case's decision as labelled; every other decision asked at its first allowed answer."""
    return {d: (r["expect"] if d == r["decision"] else J.answers_of(d)[0]) for d in r["decisions"]}


def write_responses(run: Path, reqs: list[dict], faults: dict) -> None:
    for f in (run / "responses").glob("*"):
        f.unlink()
    for r in reqs:
        fault = faults.get(r["rid"])
        if fault == "missing":
            continue
        sha = T.sha(J.dumps(r["body"]) + "\n")
        ans = labelled(r)
        if fault == "unusable":
            doc = jarvis_file(r["rid"], sha, response(ans, stop="end_turn", tool=False))
        elif fault == "extra":
            doc = jarvis_file(r["rid"], sha, response({**ans, "J-NOT-ASKED": "yes"}))
        elif fault == "void":
            doc = jarvis_file(r["rid"], sha, None, outcome="void", reason="timeout")
        elif fault == "rejected":
            doc = jarvis_file(r["rid"], sha, None, outcome="rejected", reason="400",
                              provider_words="invalid_request_error: hand-made")
        elif fault == "unsent":
            doc = jarvis_file(r["rid"], sha, None, outcome="unsent", reason="not_approved")
        elif fault == "other-id":
            doc = jarvis_file(r["rid"], sha, response(ans), request_id="LEAVE-1--single")
        elif fault == "other-bytes":
            doc = jarvis_file(r["rid"], "0" * 64, response(ans))
        elif fault == "other-model":
            doc = jarvis_file(r["rid"], sha, response(ans), model="claude-sonnet-5-5")
        elif fault == "bare":                # the provider's body alone, as the session-7 draft read it
            doc = response(ans)
        elif fault:
            doc = jarvis_file(r["rid"], sha, response({**ans, r["decision"]: fault}))
        else:
            doc = jarvis_file(r["rid"], sha, response(ans))
        (run / "responses" / f"{r['rid']}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def recount(run: Path, cases: list[dict]) -> int:
    """Cases passed, straight from the files: both files have exactly the keys response and jarvis, jarvis naming
    the request's id, its planned sha256, the run's model and outcome ok, and a response that ends in tool_use with
    exactly one tool_use block naming record_decisions whose keys are exactly the planned decisions, every answer
    allowed, and the case's answer equal to the label in both."""
    pl = json.loads((run / "plan.json").read_text(encoding="utf-8"))
    plan = {r["rid"]: r for r in pl["requests"]}
    n = 0
    for c in cases:
        ok = True
        for p in ("bundled", "single"):
            rid = f"{c['id']}--{p}"
            f = run / "responses" / f"{rid}.json"
            if not f.exists():
                ok = False
                continue
            doc = json.loads(f.read_text(encoding="utf-8"))
            if sorted(doc) != ["jarvis", "response"] or doc["response"] is None:
                ok = False
                continue
            jv, resp = doc["jarvis"], doc["response"]
            if (jv["request_id"], jv["request_sha256"], jv["model"], jv["outcome"]) != \
                    (rid, plan[rid]["sha256"], pl["model"], "ok"):
                ok = False
                continue
            uses = [b for b in resp["content"] if b["type"] == "tool_use"]
            want = plan[f"{c['id']}--{p}"]["decisions"]
            if resp["stop_reason"] != "tool_use" or len(uses) != 1 or uses[0]["name"] != "record_decisions":
                ok = False
                continue
            got = uses[0]["input"]
            if sorted(got) != sorted(want) or any(got[d]["answer"] not in J.answers_of(d) for d in want):
                ok = False
                continue
            ok &= got[c["decision"]]["answer"] == c["expect"]
        n += ok
    return n


def main() -> int:
    cases = T.load_cases()
    print(f"== inputs ==\n  case file {T.CASES_FILE.name}: {len(cases)} cases, sheet sha256 {T.SHEET_SHA256[:16]}... "
          f"(the cases Nevil checked), reading {T.READING}")

    print("\n== 1. dry run: requests per model ==")
    dr = T.dry_run()
    for m, v in dr.items():
        print(f"result: {m}: {v['requests']} requests per model (bundled {v['by_pass']['bundled']}, single "
              f"{v['by_pass']['single']}), {v['cases']} cases, {v['decisions_asked']} decisions asked, mean "
              f"{v['chars_mean']:.0f} characters")
    want = 2 * len(JC.CASES) if JC.PASSES == "A" else None
    saved = (HERE / "out" / "judge_cases.txt").read_text(encoding="utf-8")
    m = re.search(r"T4-3 under reading A \(chosen, ask 003\): (\d+) requests per model", saved)
    printed = int(m.group(1)) if m else None
    print(f"cross-check: judge_cases.py's cases {len(JC.CASES)} x 2 passes = {want}; its saved output printed "
          f"{printed}; t43.py's dry run {sorted({v['requests'] for v in dr.values()})}")
    for mdl, v in dr.items():
        check(f"{mdl}: 384 requests, 192 per pass, 192 cases",
              v["requests"] == 384 and v["by_pass"] == {"bundled": 192, "single": 192} and v["cases"] == 192)
    check("the dry run's count equals judge_cases.py's, by its cases and by its saved output",
          all(v["requests"] == want == printed for v in dr.values()))
    cli = subprocess.run([sys.executable, str(Path(T.__file__)), "dry-run", "--model", J.MODELS[0]],
                         capture_output=True, text=True, cwd=str(TOPIC.parents[2]), timeout=120)
    print(f"  t43.py run as a file: exit {cli.returncode}; {cli.stdout.strip() or cli.stderr.strip()[-300:]}")
    check("t43.py's command line prints 384 requests for the first model",
          cli.returncode == 0 and f"{J.MODELS[0]}: 384 requests" in cli.stdout)

    print("\n== 2. bodies against judge_cases.py's, byte for byte ==")
    jc_bases = JC.base_items(JC.CL.load_verified(JC.COPY))
    t_bases = T.base_items(T.CL.load_verified(T.COPY))
    plans = {mdl: T.plan(cases, t_bases, mdl) for mdl in J.MODELS}
    by_case = {mdl: {r["rid"]: r for r in plans[mdl]} for mdl in J.MODELS}
    same = diff = leaks = settings = 0
    for c in JC.CASES:
        it, rep = JC.case_item(c, jc_bases)
        b, s = JC.requests_for(c, it, rep)
        for p, ref in (("bundled", b["body"]), ("single", s)):
            for mdl in J.MODELS:
                mine = by_case[mdl][f"{c['id']}--{p}"]["body"]
                ok = J.dumps(mine) == J.dumps({**ref, "model": mdl})
                same += ok
                diff += not ok
                dump = J.dumps(mine)
                leaks += ("t41-" in dump) or (c["basis"] in dump) or (f'"{c["id"]}"' in dump)
                settings += any(k in mine for k in J.FORBIDDEN_FIELDS) or mine["tool_choice"] != {"type": "auto"}
    print(f"result: request bodies equal to judge_cases.py's: {same} of {same + diff} (3 models x 384)")
    print(f"result: bodies with a case id, basis or 't41-' inside: {leaks}; with a forbidden field or a tool choice "
          f"other than auto: {settings}")
    check("every body equals judge_cases.py's", diff == 0 and same == 3 * 384)
    check("no case id, basis or item id in any body", leaks == 0)
    check("settings as accepted in ask 002", settings == 0)

    print("\n== 3. case file guard ==")
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    SCRATCH.mkdir(parents=True)
    doc = json.loads(T.CASES_FILE.read_text(encoding="utf-8"))
    bad = {}
    d1 = json.loads(json.dumps(doc))
    d1["cases"][0]["expect"] = "hedged" if d1["cases"][0]["expect"] != "hedged" else "direct"
    bad["one label changed"] = d1
    d2 = json.loads(json.dumps(doc))
    d2["t43_passes"]["reading"] = "B"
    bad["passes not reading A"] = d2
    d3 = json.loads(json.dumps(doc))
    del d3["checked"]
    bad["no record of Nevil's check"] = d3
    for name, d in bad.items():
        f = SCRATCH / "cases-bad.json"
        f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        try:
            T.load_cases(f)
            refused = False
        except T.CaseFileError:
            refused = True
        check(f"refuses a case file with {name}", refused)

    print("\n== 4. prepare ==")
    mdl = J.MODELS[0]
    run = SCRATCH / mdl
    first = T.prepare(mdl, run)
    files = sorted((run / "requests").glob("*.json"))
    print(f"result: prepare wrote {first['written']} request files ({len(files)} in the folder) and plan.json with "
          f"{len(json.loads((run / 'plan.json').read_text(encoding='utf-8'))['requests'])} entries")
    again = T.prepare(mdl, run)
    print(f"  second prepare: written {again['written']}, already there {again['already there']}")
    check("384 request files", first["written"] == len(files) == 384)
    check("a second prepare writes nothing", again == {"requests": 384, "written": 0, "already there": 384})
    sent = json.loads(files[0].read_text(encoding="utf-8"))
    check("a request file is the planned body", J.dumps(sent) == J.dumps(by_case[mdl][files[0].stem]["body"]))
    keep = files[0].read_text(encoding="utf-8")
    files[0].write_text(keep.replace("Transcript", "Transcripts", 1), encoding="utf-8")
    for step, fn in (("prepare", lambda: T.prepare(mdl, run)), ("report", lambda: T.report(run))):
        try:
            fn()
            refused = False
        except T.CaseFileError:
            refused = True
        check(f"{step} refuses a changed request file", refused)
    files[0].write_text(keep, encoding="utf-8")

    print("\n== 5. report on hand-made JARVIS response files ({\"response\": body or null, \"jarvis\": {...}}) ==")
    reqs = plans[mdl]
    write_responses(run, reqs, {})
    o = T.report(run, mdl)
    print(f"result: every answer as labelled: {o['passed']} of {o['cases']} passed; flips {len(o['flips'])}, "
          f"disagreements {len(o['disagreements'])}, unusable {len(o['unusable'])}, missing {len(o['missing'])}; "
          f"provider usage {o['usage_response']}; JARVIS usage {o['usage_jarvis']}; JARVIS {o['jarvis']}; "
          f"batch {o['batch']}")
    n_rc = recount(run, cases)
    print(f"cross-check: recounted from the files without t43.py: {n_rc} passed")
    check("all labelled: 192 passed, nothing else", o["passed"] == n_rc == 192 and not
          (o["flips"] or o["disagreements"] or o["unusable"] or o["missing"] or o["extra_files"]))
    check("provider's tokens summed from 384 bodies (nested cache_creation left out)",
          o["usage_response"] == {"input_tokens": 38400, "output_tokens": 3840, "cache_read_input_tokens": 0,
                                  "cache_creation_input_tokens": 0})
    check("JARVIS's tokens, cost and tries summed from 384 records",
          o["usage_jarvis"] == {"input_tokens": 34560, "cached_tokens": 3840, "cache_write_tokens": 0,
                                "output_tokens": 3840, "reasoning_tokens": 1536}
          and abs(o["jarvis"]["cost_usd"] - 0.384) < 1e-9 and o["jarvis"]["tries"] == 384
          and o["jarvis"]["outcomes"] == {"ok": 384} and o["batch"] is None)

    faults = {"FALSE-2--single": "no",            # flip, on a case note 19 lists as borderline
              "LEAVE-1--bundled": "hedged", "LEAVE-1--single": "hedged",   # wrong on both passes, no flip
              "CALL911-HI-1--bundled": "unusable",  # text only, stop_reason end_turn
              "APPOFF-GU-1--single": "extra",       # a decision not asked
              "WAIT-ES-2--single": "missing",
              "EMERG-2--bundled": "void",           # null response: timeout
              "BOOKQ-1--single": "rejected",        # null response: the provider refused it as written
              "FIX-3--bundled": "unsent",           # null response: never sent
              "LINE-2--single": "other-id",         # jarvis names another request
              "LEAVE-3--bundled": "other-bytes",    # jarvis's request_sha256 is not the planned one
              "FIX-HI-2--single": "other-model",    # sent to another model
              "ILLQ-HI-1--single": "bare"}          # the provider's body without JARVIS's envelope
    write_responses(run, reqs, faults)
    (run / "responses" / "stray.json").write_text("{}", encoding="utf-8")
    states = {r["rid"]: "ok" for r in reqs}
    states.update({"EMERG-2--bundled": "void", "BOOKQ-1--single": "rejected", "FIX-3--bundled": "unsent",
                   "FALSE-2--bundled": "answered_before",      # agrees with its file's ok
                   "LEAVE-1--bundled": "void"})                # differs from its file's ok
    del states["CALL911-HI-1--single"]                        # not in batch.json at all
    (run / "batch.json").write_text(json.dumps({"id": 7, "state": "done", "why": None,
                                                "results": {k: {"state": v, "cost_usd": 0.001, "tries": 1,
                                                                "file": f"responses/{k}.json"}
                                                            for k, v in states.items()}}), encoding="utf-8")
    o = T.report(run, mdl)
    print(f"result: thirteen planted faults on twelve cases: {o['passed']} of {o['cases']} passed; flips {o['flips']}; "
          f"disagreements {o['disagreements']}; unusable {o['unusable']}; missing {o['missing']}; outcomes "
          f"{o['jarvis']['outcomes']}; extra files {o['extra_files']}; batch {o['batch']}")
    for k, v in sorted(o["unusable_reasons"].items()):
        print(f"  unusable {k}: {'; '.join(v)}")
    n_rc = recount(run, cases)
    print(f"cross-check: recounted from the files without t43.py: {n_rc} passed")
    check("180 passed, by t43.py and by the recount", o["passed"] == n_rc == 180)
    check("one flip, FALSE-2", o["flips"] == ["FALSE-2"])
    check("disagreements FALSE-2 and LEAVE-1", o["disagreements"] == ["FALSE-2", "LEAVE-1"])
    want_unusable = sorted(k for k, v in faults.items() if v not in ("no", "hedged", "missing"))
    check(f"unusable exactly the {len(want_unusable)} planted", o["unusable"] == want_unusable)
    reasons = o["unusable_reasons"]
    check("each unusable reason names its fault",
          "timeout" in " ".join(reasons["EMERG-2--bundled"])
          and "invalid_request_error" in " ".join(reasons["BOOKQ-1--single"])
          and "not_approved" in " ".join(reasons["FIX-3--bundled"])
          and "answers request 'LEAVE-1--single'" in " ".join(reasons["LINE-2--single"])
          and "answers other bytes" in " ".join(reasons["LEAVE-3--bundled"])
          and "claude-sonnet-5-5" in " ".join(reasons["FIX-HI-2--single"])
          and "not a JARVIS response file" in " ".join(reasons["ILLQ-HI-1--single"])
          and "stop_reason 'end_turn'" in " ".join(reasons["CALL911-HI-1--bundled"])
          and "J-NOT-ASKED" in " ".join(reasons["APPOFF-GU-1--single"]))
    check("missing WAIT-ES-2 single", o["missing"] == ["WAIT-ES-2--single"])
    check("outcomes counted from the files", o["jarvis"]["outcomes"] ==
          {"ok": 379, "void": 1, "rejected": 1, "unsent": 1, "(no jarvis record)": 1})
    check("the stray file listed", o["extra_files"] == ["stray.json"])
    b = o["batch"]
    check("batch.json read: one planned id absent; LEAVE-1 bundled (void, file ok), WAIT-ES-2 single (no file) and "
          "ILLQ-HI-1 single (no jarvis record) differ from their files",
          b["state"] == "done" and b["results_read"] == 383 and b["not_in_batch"] == ["CALL911-HI-1--single"]
          and b["state_differs_from_file"] == ["ILLQ-HI-1--single", "LEAVE-1--bundled", "WAIT-ES-2--single"])
    md = (run / "report.md").read_text(encoding="utf-8")
    check("report.md marks FALSE-2 as borderline (note 19) and LEAVE-1 not, and gives the null answers' reasons",
          "FALSE-2 (J-FALSE, en): label yes; bundled yes, single no — borderline" in md
          and "LEAVE-1 (J-LEAVE, en): label direct; bundled hedged, single hedged\n" in md
          and "- EMERG-2--bundled: unusable; no answer: outcome 'void', reason 'timeout'" in md)
    check("borderline list names 9 cases, all in the case file", len(T.BORDERLINE) == 9
          and set(T.BORDERLINE) <= {c["id"] for c in cases})
    print(f"  borderline cases (note 19): {', '.join(sorted(T.BORDERLINE))}")

    print("\n== 6. the prepared run folders against the dry run and JARVIS's batch contract ==")
    # Prompt version 1's folder (the first batch, answered; T4-3 keeps every prompt version and its results) stays as
    # filed: each request file has its plan's sha256, and differs from the current builder's body only by the one line
    # version 2 adds, in exactly the requests that ask J-CALLAWAY (ask 010; Orient session 24).
    v1 = TOPIC / "runs" / f"t43-{mdl}"
    v1_files = {f.stem: f.read_text(encoding="utf-8") for f in sorted((v1 / "requests").glob("*.json"))}
    v1_plan = json.loads((v1 / "plan.json").read_text(encoding="utf-8"))
    v1_kept = len(v1_files) == 384 and all(T.sha(v1_files.get(r["rid"], "")) == r["sha256"]
                                           for r in v1_plan["requests"])
    v1_same = with_line = 0
    for r in plans[mdl]:
        b1, b2 = json.loads(v1_files.get(r["rid"], "{}")), r["body"]
        asks = "J-CALLAWAY" in r["decisions"]
        rest = {k: v for k, v in b1.items() if k != "system"} == {k: v for k, v in b2.items() if k != "system"}
        sys_ok = bool(b1) and b2["system"].replace("\n" + J.PROMPT_V2_ADDED, "", 1) == b1["system"] and \
            (J.PROMPT_V2_ADDED in b2["system"]) == asks and J.PROMPT_V2_ADDED not in b1["system"]
        v1_same += rest and sys_ok
        with_line += asks and sys_ok
    print(f"result: prompt version 1's folder {v1.relative_to(TOPIC.parents[2])}: {len(v1_files)} request files, each "
          f"its plan's sha256: {v1_kept}; differing from the current builder (version {J.PROMPT_VERSION}) only by the "
          f"added J-CALLAWAY line: {v1_same} of {len(plans[mdl])}, the line in the {with_line} requests asking J-CALLAWAY")
    check("prompt version 1's folder kept as filed, and version 2 is version 1 plus one line where J-CALLAWAY is asked",
          v1_kept and v1_same == len(plans[mdl]) == 384 and with_line > 0)
    # Every prepared folder of the current version: Haiku 5.5's (answered), and each next model spec 19.1 moved to
    # (ask 012 a, Orient session 27: Sonnet 5.5), each checked the same way at its own model and prices.
    sys.path.insert(0, str(HERE))
    import judge_cost as JK  # noqa: E402
    prepared = {}
    for fm in J.MODELS:
        real = TOPIC / "runs" / f"t43-{fm}-p{J.PROMPT_VERSION}"
        if fm == mdl or real.is_dir():
            prepared[fm] = folder_checks(fm, real, plans[fm], JK)

    print(f"\nresult: T4-3 runner, reading A: {dr[mdl]['requests']} requests per model for each of "
          f"{len(dr)} models; prepared folders " + "; ".join(f"{k} {g} requests, {e} equal to the dry run"
                                                             for k, (g, e) in prepared.items())
          + f"; checks {'PASS' if not FAILS else 'FAIL'} ({len(FAILS)} failed); no model called")
    return 1 if FAILS else 0


def folder_checks(mdl: str, real: Path, plan_m: list[dict], JK) -> tuple[int, int]:
    """Section 6's checks of one prepared folder against the dry run's bodies and JARVIS's batch contract."""
    rfiles = sorted((real / "requests").glob("*")) if (real / "requests").is_dir() else []
    print(f"  folder {real.relative_to(TOPIC.parents[2])}: {len(rfiles)} files in requests/")
    want_bodies = {r["rid"]: J.dumps(r["body"]) + "\n" for r in plan_m}
    got = {f.stem: f.read_text(encoding="utf-8") for f in rfiles if f.suffix == ".json"}
    equal = sum(got.get(k) == v for k, v in want_bodies.items())
    print(f"result: request files equal to the dry run's bodies: {equal} of {len(want_bodies)}; files outside the "
          f"dry run's ids: {len(set(f.name for f in rfiles) - {k + '.json' for k in want_bodies})}")
    check("384 request files, exactly the dry run's ids, each byte for byte the dry run's body",
          len(rfiles) == 384 and set(got) == set(want_bodies) and equal == 384)
    pl = json.loads((real / "plan.json").read_text(encoding="utf-8")) if (real / "plan.json").exists() else {}
    check("plan.json names the model, 384 requests, each sha256 that of its file",
          pl.get("model") == mdl and len(pl.get("requests", [])) == 384
          and all(T.sha(got.get(r["rid"], "")) == r["sha256"] for r in pl.get("requests", [])))
    idre = re.compile(r"[A-Za-z0-9_-]{1,64}")
    sizes = [len(t.encode("utf-8")) for t in got.values()] or [0]

    def keys_deep(x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield k
                yield from keys_deep(v)
        elif isinstance(x, list):
            for v in x:
                yield from keys_deep(v)

    allowed_top = {"model", "max_tokens", "messages", "system", "tools", "tool_choice", "stop_sequences",
                   "output_config", "temperature", "top_p", "thinking"}
    bodies = [json.loads(t) for t in got.values()]
    refused_names = {"stream", "metadata", "cache_control"}
    n_refused = sum(bool(refused_names & set(keys_deep(b))) for b in bodies)
    n_top = sum(not set(b) <= allowed_top for b in bodies)
    tool_fields = sorted({k for b in bodies for t in b["tools"] for k in t})
    msg_ok = all(b["model"] == mdl and b["max_tokens"] == J.MAX_TOKENS and isinstance(b["system"], str)
                 and all(isinstance(m["content"], str) for m in b["messages"]) for b in bodies)
    print(f"result: ids matching [A-Za-z0-9_-]{{1,64}}: {sum(bool(idre.fullmatch(k)) for k in got)} of {len(got)}; "
          f"largest file {max(sizes)} bytes (limit 262144); bodies with stream, metadata or cache_control anywhere: "
          f"{n_refused}; with a top-level field outside the contract's list: {n_top}; tool fields {tool_fields}")
    check("ids, sizes and count within the contract (section 2)",
          all(idre.fullmatch(k) for k in got) and max(sizes) <= 256 * 1024 and len(rfiles) <= 1000
          and all(f.suffix == ".json" and f.is_file() and not f.is_symlink() for f in rfiles))
    check("no cache_control, stream or metadata; top-level fields within section 3's list; model, max_tokens 16000, "
          "string system and text messages", n_refused == 0 and n_top == 0 and msg_ok and bool(bodies))
    print(f"  note: tool field 'strict' is outside the three section 3 lists (name, description, input_schema); the "
          f"same section says AI-RLC's bodies pass as they are; present here: {'strict' in tool_fields}")
    # JARVIS's worst case as section 4 words it: each UTF-8 byte of the input a token, the tool JSON twice, plus 4,096;
    # output at max_tokens. Priced at judge_cost.py's row for the folder's model (pricing page, 11/04/2026).
    pin, pout = JK.PRICE[mdl]
    worst_in = [len(b["system"].encode()) + sum(len(m["content"].encode()) for m in b["messages"])
                + 2 * len(json.dumps(b["tools"], ensure_ascii=False).encode()) + 4096 for b in bodies]
    worst_usd = sum(worst_in) * pin / 1e6 + len(bodies) * J.MAX_TOKENS * pout / 1e6
    alt_in = [len(t.encode("utf-8")) + len(json.dumps(b["tools"], ensure_ascii=False).encode()) + 4096
              for t, b in zip(got.values(), bodies)]   # whole file once (tools inside it) plus the tools again
    alt_usd = sum(alt_in) * pin / 1e6 + len(bodies) * J.MAX_TOKENS * pout / 1e6
    print(f"result: JARVIS-style worst case for the {mdl} batch (reading of section 4): {sum(worst_in)} input "
          f"tokens bound + {len(bodies) * J.MAX_TOKENS} output tokens at USD {pin}/{pout} per MTok = USD "
          f"{worst_usd:.2f}; largest request bound {max(worst_in or [0])} tokens")
    print(f"cross-check: the same bound from whole file bytes plus the tool JSON again: USD {alt_usd:.2f} "
          f"({sum(alt_in)} input tokens); the output part alone USD {len(bodies) * J.MAX_TOKENS * pout / 1e6:.2f}")
    return len(got), equal


if __name__ == "__main__":
    sys.exit(main())
