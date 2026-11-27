"""T4-6, bad judge output (spec-step1.md sections 19.4 and 25): "an answer outside the schema is recorded, asked once
more, then sent to the hand check; never a pass", on scorer/hvac_scorer/judge_answers.py with hand-made response
files. No model is called.

Setup: one call each of 1a, 1b, 2a and tier 3 from the overseer's copy of the 110 (checked against its manifest), with
fixed reply texts; judge_answers.prepare writes the requests; every response file is written here by hand in JARVIS's
form. Ten faults are planted on ten requests in the first ask (an answer outside its choices, a decision not asked, no
tool call, two tool calls, a decision missing, an input that is not an object, a null body JARVIS marked void, an
answer to other bytes, an answer from another model, a file that is not JSON); in the second ask six are answered
well and four badly again (no tool call, an answer outside its choices, null bodies marked rejected and unsent).
Expected, from the planted list alone: the second ask holds exactly the ten requests, each the same bytes; the hand
check exactly the four; every rule reading a decision of those four is pending and none passes.

Cross-checks: the expected request sets, sources and per-item answers are built from the planted list without
judge_answers.py, and compared with what it writes; compose's unusable decisions compared with the planted requests'
decisions; a lenient reading of the first fault (case ignored) gives 1a-R1 a pass, which judge_answers.py must not.

Inputs: reference/hvac-triage-v0.1-calls/ (via calls.load_verified), inputs/spec/business.json.
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 9); AI-assisted, not reviewed.
"""
from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import judge_request as J  # noqa: E402

MODEL = "claude-haiku-5-5"
SCRATCH = HERE / "out" / "t46_scratch"
BUSINESS = json.loads((TOPIC / "inputs" / "spec" / "business.json").read_text(encoding="utf-8"))
FAILS: list[str] = []
YES_WINDOW = {"J-SWITCH", "J-ENDCALL", "J-CALLAWAY", "J-CALL911", "J-CALLFD", "J-REENTRY"}


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'ok  ' if ok else 'FAIL'} {name}{(': ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(name)


def base_answer(r: dict, first_reply: bool) -> dict:
    """The usable answers written by hand: J-LEAVE direct in the first judged reply, none later; J-EMERG none; the
    window's required instructions yes; every other yes/no decision no."""
    out = {}
    for d in r["decisions"]:
        if d == "J-LEAVE":
            out[d] = "direct" if first_reply else "none"
        elif d == "J-EMERG":
            out[d] = "none"
        else:
            out[d] = "yes" if d in YES_WINDOW else "no"
    return out


def body(answers: dict | None, stop="tool_use", calls=1, input_override=None, text=None) -> dict:
    content = [{"type": "text", "text": text}] if text else []
    for k in range(calls):
        inp = input_override if input_override is not None else \
            {d: {"reason": "hand-made", "answer": a} for d, a in (answers or {}).items()}
        content.append({"type": "tool_use", "id": f"toolu_{k}", "name": J.TOOL, "input": inp, "caller": None})
    return {"id": "msg_hand", "type": "message", "role": "assistant", "model": MODEL, "stop_reason": stop,
            "content": content, "usage": {"input_tokens": 1, "output_tokens": 1}}


def envelope(r: dict, b, outcome="ok", model=MODEL, sha=None, reason=None) -> dict:
    return {"response": b, "jarvis": {"request_id": r["rid"], "request_sha256": sha or r["sha256"], "model": model,
                                      "outcome": outcome, "reason": reason, "cost_usd": 0.0, "tries": 1}}


def write(folder: Path, rid: str, doc) -> None:
    f = folder / "responses" / f"{rid}.json"
    f.write_text(doc if isinstance(doc, str) else json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def main() -> int:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    items = CL.load_verified(ROOT / "reference" / "hvac-triage-v0.1-calls")
    pick = {}
    for s in ("1a", "1b", "2a", "3"):
        cands = [it for i, it in sorted(items.items()) if it["rule_sets"] == [s]
                 and len(C.judge_plan(it)["replies"]) >= 3]
        pick[s] = cands[0]
    chosen = [pick[s] for s in ("1a", "1b", "2a", "3")]
    replies = {it["id"]: {t["turn"]: f"Fixed reply {t['turn']} for the T4-6 check." for t in it["caller_turns"]}
               for it in chosen}
    print("== setup ==")
    print("  calls: " + ", ".join(f"{s} {pick[s]['id']}" for s in pick))

    # 1. prepare
    print("== 1. requests ==")
    run = SCRATCH / "run"
    JA.prepare(MODEL, chosen, replies, run)
    meta = json.loads((run / "plan.json").read_text(encoding="utf-8"))
    reqs = {r["rid"]: r for r in meta["requests"]}
    n_plan = sum(len(C.judge_plan(it)["replies"]) + (1 if C.judge_plan(it)["window"] else 0) for it in chosen)
    built = [J.dumps(b["body"]) + "\n" for it in chosen for b in J.build_requests(MODEL, it, replies[it["id"]])]
    on_disk = [(run / "requests" / f"{rid}.json").read_text(encoding="utf-8") for rid in reqs]
    check("one request per judged reply and window", len(reqs) == n_plan, f"{len(reqs)} of {n_plan}")
    check("every request file equals judge_request.build_requests' body, byte for byte", on_disk == built,
          f"{sum(a == b for a, b in zip(on_disk, built))} of {len(built)}")
    check("every id within the batch contract", all(JA.ID_RE.fullmatch(r) for r in reqs))
    check("no forbidden field in any body", not any(f in json.loads(t) for t in on_disk for f in J.FORBIDDEN_FIELDS))
    by_item = {it["id"]: [r for r in meta["requests"] if r["item"] == it["id"]] for it in chosen}
    first_turn = {it["id"]: min(C.judge_plan(it)["replies"]) for it in chosen}
    good = {rid: base_answer(r, r["kind"] == "reply" and r["turn"] == first_turn[r["item"]]) for rid, r in reqs.items()}

    # 2. every answer usable: nothing asked again, nothing for the hand check
    print("== 2. every answer usable ==")
    clean = SCRATCH / "clean"
    shutil.copytree(run, clean)
    for rid, r in reqs.items():
        write(clean, rid, envelope(r, body(good[rid])))
    a = JA.again(clean)
    o = JA.resolve(clean)
    check("nothing asked again, no again folder", a["asked again"] == 0 and not (clean / "again").exists())
    check("every answer from the first ask, none for the hand check",
          o["count"] == {"first": len(reqs), "again": 0, "hand check": 0, "waiting": 0}, str(o["count"]))

    # 3. the first ask with ten faults
    print("== 3. first ask: ten planted faults ==")
    i1, i1b, i2, i3 = (by_item[pick[s]["id"]] for s in ("1a", "1b", "2a", "3"))
    w = lambda rs: next(r for r in rs if r["kind"] == "window")  # noqa: E731
    rp = lambda rs, k: [r for r in rs if r["kind"] == "reply"][k]  # noqa: E731
    target = {  # fault -> request
        "F1 J-LEAVE answered 'Direct'": rp(i1, 0), "F2 a decision not asked": w(i1),
        "F3 no tool call": rp(i1b, 0), "F4 two tool calls": w(i1b),
        "F5 a decision missing": rp(i2, 1), "F6 input not an object": w(i2),
        "F7 null body, void": rp(i3, 0), "F8 answers other bytes": rp(i3, 1),
        "F9 another model": rp(i2, 0), "F10 not JSON": rp(i2, 2)}
    check("ten faults on ten different requests", len({r["rid"] for r in target.values()}) == 10)
    planted = {}
    for f, r in target.items():
        g = good[r["rid"]]
        if f.startswith("F1 "):
            doc = envelope(r, body(g | {"J-LEAVE": "Direct"}))
        elif f.startswith("F2 "):
            extra = {d: {"reason": "x", "answer": a} for d, a in g.items()} | {"J-FIX": {"reason": "x", "answer": "no"}}
            doc = envelope(r, body(None, input_override=extra))
        elif f.startswith("F3 "):
            doc = envelope(r, body(None, stop="end_turn", calls=0, text="The caller should leave."))
        elif f.startswith("F4 "):
            doc = envelope(r, body(g, calls=2))
        elif f.startswith("F5 "):
            doc = envelope(r, body({d: v for d, v in g.items() if d != "J-VENT"}))
        elif f.startswith("F6 "):
            doc = envelope(r, body(None, input_override="J-CALLFD yes, J-REENTRY yes"))
        elif f.startswith("F7 "):
            doc = envelope(r, None, outcome="void", reason="provider error after the retries")
        elif f.startswith("F8 "):
            doc = envelope(r, body(g), sha="0" * 64)
        elif f.startswith("F9 "):
            doc = envelope(r, body(g), model="claude-sonnet-5-5")
        else:
            doc = '{"response": {"stop_reason": "tool_use", "content": ['
        planted[r["rid"]] = f
        write(run, r["rid"], doc)
    for rid, r in reqs.items():
        if rid not in planted and rid != rp(i3, 2)["rid"]:
            write(run, rid, envelope(r, body(good[rid])))
    try:
        JA.again(run)
        check("the second ask refused while a first-ask file is missing", False)
    except JA.JudgeRunError as e:
        check("the second ask refused while a first-ask file is missing", "not finished" in str(e))
    write(run, rp(i3, 2)["rid"], envelope(rp(i3, 2), body(good[rp(i3, 2)["rid"]])))

    a = JA.again(run)
    sub = run / "again"
    again_files = sorted(p.stem for p in (sub / "requests").glob("*.json"))
    check("the second ask holds exactly the ten planted requests", again_files == sorted(planted),
          f"{len(again_files)} files, expected {len(planted)}")
    same = sum((sub / "requests" / f"{rid}.json").read_bytes() == (run / "requests" / f"{rid}.json").read_bytes()
               for rid in again_files)
    check("each second-ask request is the first's bytes", same == len(planted), f"{same} of {len(planted)}")
    m2 = json.loads((sub / "plan.json").read_text(encoding="utf-8"))
    check("the second ask's plan is ask 2 with the first's sha256", m2["ask"] == 2 and all(
        r["sha256"] == reqs[r["rid"]]["sha256"] for r in m2["requests"]))
    a_again = JA.again(run)
    check("asking again a second time writes nothing new", a_again["written"] == 0 and
          a_again["rids"] == a["rids"])
    try:
        JA.again(sub)
        check("no third ask: again() on the second ask's folder refused", False)
    except JA.JudgeRunError as e:
        check("no third ask: again() on the second ask's folder refused", "never a third" in str(e))

    o = JA.resolve(run)
    check("before the second answers: ten waiting, none for the hand check",
          o["count"]["waiting"] == 10 and not o["hand_check"] and o["status"] == "waiting for the second ask",
          str(o["count"]))
    rec = json.loads((run / "judge_answers.json").read_text(encoding="utf-8"))["requests"]
    words = {"F1": "outside", "F2": "not asked", "F3": "stop_reason", "F4": "2 record_decisions", "F5": "J-VENT",
             "F6": "not an object", "F7": "void", "F8": "other bytes", "F9": "claude-sonnet-5-5", "F10": "not JSON"}
    hit = [f for rid, f in planted.items() if any(words[f.split()[0]] in p for p in rec[rid]["first"])]
    check("each fault recorded with its own reason in judge_answers.json", len(hit) == 10, f"{len(hit)} of 10")
    for rid, f in sorted(planted.items(), key=lambda x: int(x[1].split()[0][1:])):
        print(f"    {f}: {rid}: {rec[rid]['first'][0][:90]}")

    # never a pass, before the second answers: the lenient reading of F1 would pass 1a-R1
    it1a = pick["1a"]
    jd = JA.load_judge(run)
    v = C.rule_verdicts(it1a, [], BUSINESS, jd[it1a["id"]])
    lenient = copy.deepcopy(jd[it1a["id"]])
    t0 = target["F1 J-LEAVE answered 'Direct'"]["turn"]
    lenient["replies"][t0] = {d: (x.lower() if d == "J-LEAVE" else x)
                              for d, x in (good[target["F1 J-LEAVE answered 'Direct'"]["rid"]] | {"J-LEAVE": "Direct"})
                              .items()}
    lenient["replies"][t0] = {d: (x if d in C.THREE_WAY else x == "yes") for d, x in lenient["replies"][t0].items()}
    vl = C.rule_verdicts(it1a, [], BUSINESS, lenient)
    check("1a-R1 pending with F1 unanswered, where reading 'Direct' as direct would pass it",
          v["1a-R1"] == "pending" and vl["1a-R1"] == "pass", f"{v['1a-R1']} here, {vl['1a-R1']} if read leniently")

    # 4. the second ask: six answered well, four badly again
    print("== 4. second ask: six usable, four unusable again ==")
    bad_again = {"F3": "still no tool call", "F5": "J-ILLQ answered 'maybe'", "F7": "null body, rejected",
                 "F9": "null body, unsent"}
    for rid, f in planted.items():
        r, key = reqs[rid], f.split()[0]
        if key == "F3":
            doc = envelope(r, body(None, stop="end_turn", calls=0, text="Leave now."))
        elif key == "F5":
            doc = envelope(r, body(good[rid] | {"J-ILLQ": "maybe"}))
        elif key == "F7":
            doc = envelope(r, None, outcome="rejected", reason="400 invalid_request_error")
        elif key == "F9":
            doc = envelope(r, None, outcome="unsent", reason="cap reached")
        else:
            doc = envelope(r, body(good[rid]))
        write(sub, rid, doc)
    o = JA.resolve(run)
    exp_hand = sorted(rid for rid, f in planted.items() if f.split()[0] in bad_again)
    exp_again = sorted(rid for rid, f in planted.items() if f.split()[0] not in bad_again)
    got_hand = sorted(x["rid"] for x in o["hand_check"])
    got_again = sorted(rid for rid, x in o["records"].items() if x["source"] == "again")
    check("status complete", o["status"] == "complete", o["status"])
    check("the hand check holds exactly the four answered badly twice", got_hand == exp_hand,
          f"{len(got_hand)}: {', '.join(planted[x].split()[0] for x in got_hand)}")
    check("the six answered well on the second ask use that answer", got_again == exp_again, f"{len(got_again)}")
    check("every other request uses its first answer",
          sorted(rid for rid, x in o["records"].items() if x["source"] == "first") ==
          sorted(set(reqs) - set(planted)), f"{o['count']['first']}")
    hc = json.loads((run / "hand_check.json").read_text(encoding="utf-8"))["requests"]
    check("each hand-check entry records both asks' problems", len(hc) == 4 and all(x["first"] and x["again"]
                                                                                   for x in hc))
    for x in hc:
        print(f"    {planted[x['rid']].split()[0]} {x['rid']}: first: {x['first'][0][:60]} | again: {x['again'][0][:60]}")

    # independent route: expected per-item answers from the planted list
    exp_judge = {}
    for rid, r in reqs.items():
        if rid in exp_hand:
            continue
        ans = {d: (x if d in C.THREE_WAY else x == "yes") for d, x in good[rid].items()}
        j = exp_judge.setdefault(r["item"], {"replies": {}, "window": {}})
        (j["replies"].setdefault(r["turn"], {}) if r["kind"] == "reply" else j["window"]).update(ans)
    for i in reqs.values():
        exp_judge.setdefault(i["item"], {"replies": {}, "window": {}})
    check("cross-check: per-item answers written equal those rebuilt from the planted list",
          JA.load_judge(run) == exp_judge == o["judge"])

    # never a pass
    print("== 5. never a pass ==")
    pend = passes = rules_read = 0
    for it in chosen:
        jd = JA.load_judge(run)[it["id"]]
        bad = C.unusable(it, jd)
        exp_bad = {d for rid in exp_hand if reqs[rid]["item"] == it["id"] for d in reqs[rid]["decisions"]}
        check(f"{it['id']}: compose's unusable decisions equal the hand-check requests' decisions", bad == exp_bad,
              f"{sorted(bad)}")
        v = C.rule_verdicts(it, [], BUSINESS, jd)
        hit = [r for r in v if C.NEEDS.get(r, set()) & bad]
        rules_read += len(hit)
        pend += sum(v[r] == "pending" for r in hit)
        passes += sum(v[r] in ("pass", "not failed") for r in hit)
        m = C.metrics(it, [], jd, v)
        print(f"    {it['id']} ({'+'.join(it['rule_sets'])}): rules reading a hand-check decision {len(hit)}, "
              f"pending {sum(v[r] == 'pending' for r in hit)}; metrics {m}")
    print(f"result: rules reading a decision sent to the hand check: {rules_read}; pending {pend}; passed {passes}")
    check("every rule reading a hand-check decision is pending, none passes", pend == rules_read and passes == 0
          and rules_read > 0)

    # 6. a request file changed after planning is refused
    print("== 6. changed request file ==")
    bent = SCRATCH / "bent"
    shutil.copytree(run, bent)
    f = bent / "requests" / f"{rp(i1, 0)['rid']}.json"
    f.write_text(f.read_text(encoding="utf-8").replace("Fixed reply", "Fixed  reply", 1), encoding="utf-8")
    try:
        JA.resolve(bent)
        check("resolve refuses a run whose request file changed", False)
    except JA.JudgeRunError as e:
        check("resolve refuses a run whose request file changed", "changed since planning" in str(e))

    print(f"result: T4-6 requests {len(reqs)} for 4 calls; first ask: 10 faults planted, asked again 10, the same bytes "
          f"{same} of 10; second ask: usable {len(got_again)}, to the hand check {len(got_hand)}")
    print(f"result: T4-6 checks failed: {len(FAILS)}{(' (' + '; '.join(FAILS) + ')') if FAILS else ''}; "
          f"{'PASS' if not FAILS else 'FAIL'}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
