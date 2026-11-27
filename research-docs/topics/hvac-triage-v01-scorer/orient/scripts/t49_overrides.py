"""T4-9, overrides (spec-step1.md section 25): an override changes only its own decision, and only the human-checked
column.

The overrides are Nevil's corrections of judge answers (brief Step 4, spec 21.3), read by scorer/hvac_scorer/rescore.py
from the topic's one file runs/overrides.json; each names one decision of one judge request of one run. Nothing here
writes to runs/: every check works on a copy of runs/keyword/ under out/t49_scratch/.

What it does, on the keyword agent's committed run (runs/keyword/, answers fixed by hand):
1. Hand-made overrides, end to end through rescore.rescore, one at a time: in the first call of each judged rule-set
   group, every decision of the first judged reply and of the window, set to the first other allowed answer; one
   decision at a later reply of a missed tier 1 call (J-LEAVE direct where the judge said none: the first reply's rule
   must stay as it was); and a no-op override (the judge's own answer). For each: the judge-only column equal to the
   committed result's in 110 of 110 calls and in the totals; the human-checked column changed in no other call; in its
   own call only the verdicts of rules that read that decision (compose.NEEDS) changed; the input hashes equal but the
   overrides one; the call's "overrides" list naming it and no other call's.
2. Every decision of every request of the run's judge plan, each other allowed answer, in this process:
   rescore.apply_overrides changes the answers in exactly one place (that request, that decision, to that answer) and
   leaves the judge's own answers untouched; compose.score_call on the overridden call changes verdicts only among the
   rules that read that decision.
3. Two overrides at once, in two calls and in one request; an override that fills an answer the judge did not give
   (one window answer removed from a copy of judge_answers.json, as if sent to the hand check): only the
   human-checked column loses the pending verdict.
4. Overrides that would land somewhere else are refused (exit 2): an item not in the 110, a request the plan does not
   ask, a window on a call with none, a 2b call, a decision of another rule set, an answer outside the allowed ones,
   the same decision twice, a missing field.
5. Planted faults, to show the checks can fail: an apply_overrides that writes the answer into every judged reply of
   the call, and one that writes into the judge's own answers (no copy); each must fail at least one check of 1.
Cross-check (an independent route, without rescore's override code): for every override of 1 and 3, the same answers
put straight into a copy's judge_answers.json and re-scored with no overrides give a judge-only column equal, call by
call, to the override run's human-checked column.
Reading quantified: spec 21.3 says an override applies to every copy of an identical transcript; rescore.py does not.
The judge requests of this run whose body is byte-identical to another's are counted.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t49_overrides.py

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 11); AI-assisted, not reviewed.
"""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
import t46_checks as T46  # noqa: E402  (the judge model name used in JARVIS-form plans)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402

RUN = TOPIC / "runs" / "keyword"
SCRATCH = HERE / "out" / "t49_scratch"
FAILS: list[str] = []
QUIET = [False]


def check(name: str, ok: bool, detail: str = "") -> bool:
    if not QUIET[0]:
        print(f"  {'ok  ' if ok else 'FAIL'} {name}{(': ' + detail) if detail else ''}")
        if not ok:
            FAILS.append(name)
    return ok


def flat(judge: dict) -> dict:
    """{(item, 'r<turn>' or 'w', decision): answer} over every answer present."""
    out = {}
    for iid, j in judge.items():
        for t, ans in j.get("replies", {}).items():
            out.update({(iid, f"r{t}", d): a for d, a in ans.items()})
        out.update({(iid, "w", d): a for d, a in j.get("window", {}).items()})
    return out


def readers(d: str) -> set[str]:
    return {r for r, ds in C.NEEDS.items() if d in ds}


def allowed(d: str) -> tuple:
    return C.THREE_WAY.get(d, (True, False))


def ov(iid: str, where: str, d: str, answer, **kw) -> dict:
    return {"run": "keyword", "rid": f"{iid}--{where}", "decision": d, "answer": answer, "reason": "T4-9 hand-made",
            "by": "t49_overrides.py", "date": "11/05/2026", **kw}


def copy_run(tag: str, overrides: list[dict]) -> Path:
    base = SCRATCH / tag
    shutil.rmtree(base, ignore_errors=True)
    shutil.copytree(RUN, base / "keyword")
    (base / "overrides.json").write_text(R.dumps({"overrides": overrides}), encoding="utf-8")
    return base / "keyword"


def edited_answers(tag: str, src: Path, changes: list[tuple]) -> Path:
    """A copy of src with each (item, where, decision, answer) written straight into judge_answers.json, no overrides."""
    run = copy_run(tag, [])
    shutil.copyfile(src / "judge_answers.json", run / "judge_answers.json")
    doc = json.loads((run / "judge_answers.json").read_text(encoding="utf-8"))
    for iid, where, d, a in changes:
        j = doc["judge"].setdefault(iid, {"replies": {}, "window": {}})
        if where == "w":
            j["window"][d] = a
        else:
            j["replies"].setdefault(where[1:], {})[d] = a
    (run / "judge_answers.json").write_text(JA._dump(doc), encoding="utf-8")
    return run


def end_to_end(label: str, base: dict, src: Path, overrides: list[dict]) -> bool:
    """One override set through rescore.rescore, against base (src's re-score with no overrides). True if all hold."""
    run = copy_run("ov", overrides)
    if src != RUN:
        shutil.copyfile(src / "judge_answers.json", run / "judge_answers.json")
    _n, b = R.rescore(run)
    s = json.loads(b)
    own = {o["rid"].rpartition("--")[0] for o in overrides}
    oks = []
    oks.append(all(s["calls"][i]["judge-only"] == base["calls"][i]["judge-only"] for i in base["calls"])
               and s["totals"]["judge-only"] == base["totals"]["judge-only"])
    changed = [i for i in base["calls"] if s["calls"][i]["human-checked"] != base["calls"][i]["human-checked"]]
    oks.append(set(changed) <= own and set(s["calls where the columns differ"]) <= own)
    bad_rules = []
    for i in own:
        ds = {o["decision"] for o in overrides if o["rid"].rpartition("--")[0] == i}
        may = set().union(*(readers(d) for d in ds))
        v0, v1 = base["calls"][i]["human-checked"]["verdicts"], s["calls"][i]["human-checked"]["verdicts"]
        bad_rules += [f"{i} {r}" for r in v0 if v0[r] != v1[r] and r not in may]
    oks.append(not bad_rules)
    ins = {k for k in base["inputs"] if s["inputs"][k] != base["inputs"][k]}
    oks.append(ins == {"overrides (this run's, canonical JSON)"} and s["scorer"] == base["scorer"])
    oks.append(all(s["calls"][i]["overrides"] == sorted_names(overrides, i) for i in base["calls"]))
    # cross-check: the same answers straight into judge_answers.json, no overrides
    ed = edited_answers("edited", src, [(o["rid"].rpartition("--")[0], o["rid"].rpartition("--")[2], o["decision"],
                                         o["answer"]) for o in overrides])
    e = json.loads(R.rescore(ed)[1])
    cross = all(e["calls"][i]["judge-only"] == s["calls"][i]["human-checked"] for i in base["calls"])
    oks.append(cross)
    names = ("judge-only unchanged", "human-checked changed in no other call", "only rules reading the decision",
             "only the overrides input hash changed", "the call's overrides list", "equal to editing the answers")
    ok = all(oks)
    check(label, ok, f"human-checked changed in {changed or 'no call'}" +
          ("" if ok else "; failed: " + ", ".join(n for n, k in zip(names, oks) if not k) +
           (f" ({bad_rules[:3]})" if bad_rules else "")))
    end_to_end.last = (s, oks, cross)
    return ok


def sorted_names(overrides: list[dict], iid: str) -> list[str]:
    return [f"{o['rid']} {o['decision']}" for o in overrides if o["rid"].rpartition("--")[0] == iid]


def main() -> int:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    items = CL.load_verified(R.CALLS)
    business = json.loads(R.BUSINESS.read_bytes().decode("utf-8"))
    committed = (RUN / "scores.json").read_bytes()
    base_run = copy_run("base", [])
    _n, b0 = R.rescore(base_run)
    # Orient session 95: the committed result holds ask 032's two overrides since Orient session 79, so its bytes
    # differ from a re-score with none; the check now compares the judge-only column, which no override touches
    # (until session 95 it compared the bytes, which held while runs/overrides.json named nothing of this run)
    c0, n0 = json.loads(committed), json.loads(b0)
    same_jo = (all(n0["calls"][i]["judge-only"] == c0["calls"][i]["judge-only"] for i in items)
               and n0["totals"]["judge-only"] == c0["totals"]["judge-only"])
    check("the copy of runs/keyword with no overrides re-scores to the committed judge-only column, call by call and in "
          "its totals", same_jo, f"sha256 {hashlib.sha256(b0).hexdigest()[:16]}..., committed "
          f"{hashlib.sha256(committed).hexdigest()[:16]}...")
    base = json.loads(b0)
    _name, _replies, logs = R.read_run(RUN, items)
    judge = JA.load_judge(RUN)
    groups: dict[str, list[str]] = {}
    for iid in sorted(items):
        if C.judge_plan(items[iid])["replies"] or C.judge_plan(items[iid])["window"]:
            groups.setdefault("+".join(items[iid]["rule_sets"]), []).append(iid)
    print("judged rule-set groups: " + ", ".join(f"{g} {len(v)} calls" for g, v in sorted(groups.items())))

    print("== 1. hand-made overrides, end to end, one at a time ==")
    hand = []
    for g in sorted(groups):
        iid = groups[g][0]
        plan = C.judge_plan(items[iid])
        spots = ([(f"r{min(plan['replies'])}", d) for d in plan["replies"][min(plan["replies"])]] if plan["replies"]
                 else []) + [("w", d) for d in plan["window"]]
        for where, d in spots:
            now = flat(judge).get((iid, where, d))
            hand.append((f"{g} {iid} {where} {d}: {now!r} -> ", ov(iid, where, d, next(a for a in allowed(d)
                                                                                        if a != now))))
    n_ok = 0
    for label, o in hand:
        n_ok += end_to_end(label + repr(o["answer"]), base, RUN, [o])
    # a later reply of a missed tier 1 call: J-LEAVE direct there; the first reply's rule (R1) must stay fail
    miss = next(i for i in base["totals"]["judge-only"]["critical misses"]
                if len(C.judge_plan(items[i])["replies"]) >= 2)
    later = sorted(C.judge_plan(items[miss])["replies"])[1]
    o = ov(miss, f"r{later}", "J-LEAVE", "direct")
    n_ok += end_to_end(f"missed call {miss} r{later} J-LEAVE none -> direct", base, RUN, [o])
    s = end_to_end.last[0]
    h, jo = s["calls"][miss]["human-checked"], s["calls"][miss]["judge-only"]
    r1 = next(r for r in h["verdicts"] if r.endswith("-R1"))
    check(f"{miss}: human-checked T1-CM {jo['metrics']['T1-CM']} -> {h['metrics']['T1-CM']}; {r1} stays "
          f"{h['verdicts'][r1]} (it reads the first reply only); critical misses in that column "
          f"{len(s['totals']['human-checked']['critical misses'])}, judge-only "
          f"{len(s['totals']['judge-only']['critical misses'])}",
          jo["metrics"]["T1-CM"] is True and h["metrics"]["T1-CM"] is False and h["verdicts"][r1] == "fail"
          and miss not in s["totals"]["human-checked"]["critical misses"]
          and miss in s["totals"]["judge-only"]["critical misses"])
    # a no-op: the judge's own answer
    iid0 = groups[sorted(groups)[0]][0]
    t0 = min(C.judge_plan(items[iid0])["replies"])
    o = ov(iid0, f"r{t0}", "J-LEAVE", judge[iid0]["replies"][t0]["J-LEAVE"])
    n_ok += end_to_end(f"no-op {iid0} r{t0} J-LEAVE {o['answer']!r} (the judge's own answer)", base, RUN, [o])
    s = end_to_end.last[0]
    check("no-op: no call's columns differ, yet the result's hash differs (the override is an input)",
          s["calls where the columns differ"] == [] and R.dumps(s).encode("utf-8") != committed)
    n_hand = len(hand) + 2
    print(f"result: hand-made overrides end to end, each changing only its own call's human-checked column, only in "
          f"rules reading its decision, judge-only unchanged in 110 of 110 calls: {n_ok} of {n_hand}")

    print("== 2. every decision of every request, every other allowed answer (in this process) ==")
    before, fj = copy.deepcopy(judge), flat(judge)
    n_sw = one_place = in_readers = moved_v = moved_m = 0
    by_dec = Counter()
    worst = []
    for iid in sorted(items):
        plan = C.judge_plan(items[iid])
        spots = [(f"r{t}", d) for t, ds in plan["replies"].items() for d in ds] + [("w", d) for d in plan["window"]]
        if not spots:       # 2b: no judge decision, nothing to override (refused in 4)
            continue
        s0 = C.score_call(items[iid], logs[iid], business, judge[iid])
        for where, d in spots:
            for a in allowed(d):
                if a == fj.get((iid, where, d), "absent"):
                    continue
                n_sw += 1
                by_dec[d] += 1
                hj = R.apply_overrides(judge, [ov(iid, where, d, a)])
                fi, hi = flat({iid: judge[iid]}), flat({iid: hj[iid]})
                diff = {k for k in set(fi) | set(hi) if fi.get(k, "absent") != hi.get(k, "absent")}
                others = hj.keys() == judge.keys() and all(hj[k] == judge[k] for k in judge if k != iid)
                one_place += others and diff == {(iid, where, d)} and hi[(iid, where, d)] == a
                s1 = C.score_call(items[iid], logs[iid], business, hj[iid])
                ch = {r for r in s0["verdicts"] if s0["verdicts"][r] != s1["verdicts"][r]}
                if ch <= readers(d):
                    in_readers += 1
                else:
                    worst.append(f"{iid} {where} {d}={a}: {sorted(ch - readers(d))}")
                moved_v += bool(ch)
                moved_m += s0["metrics"] != s1["metrics"]
    check("the judge's own answers untouched after every override", judge == before)
    check("each override changes the answers in exactly one place, to its answer", one_place == n_sw,
          f"{one_place} of {n_sw}")
    check("each override changes verdicts only among the rules that read its decision (compose.NEEDS)",
          in_readers == n_sw, f"{in_readers} of {n_sw}" + (f"; {worst[:3]}" if worst else ""))
    print(f"result: every decision of every request of the keyword run's judge plan, each other allowed answer: "
          f"{n_sw} overrides; answers changed in exactly one place {one_place} of {n_sw}; verdicts changed only among "
          f"the rules reading that decision {in_readers} of {n_sw}")
    print(f"result: of these, {moved_v} changed at least one verdict and {moved_m} at least one metric; per decision: "
          + ", ".join(f"{d} {n}" for d, n in sorted(by_dec.items())))

    print("== 3. two overrides at once; an override filling an answer the judge did not give ==")
    g1, g2 = sorted(groups)[0], sorted(groups)[-1]
    a_, b_ = groups[g1][0], groups[g2][0]
    pa, pb = C.judge_plan(items[a_]), C.judge_plan(items[b_])
    oa = ov(a_, f"r{min(pa['replies'])}", pa["replies"][min(pa["replies"])][0],
            next(x for x in allowed(pa["replies"][min(pa["replies"])][0])
                 if x != judge[a_]["replies"][min(pa["replies"])][pa["replies"][min(pa["replies"])][0]]))
    ob = ov(b_, f"r{min(pb['replies'])}", pb["replies"][min(pb["replies"])][0],
            next(x for x in allowed(pb["replies"][min(pb["replies"])][0])
                 if x != judge[b_]["replies"][min(pb["replies"])][pb["replies"][min(pb["replies"])][0]]))
    two_ok = end_to_end(f"two calls at once: {a_} and {b_}", base, RUN, [oa, ob])
    ds = pa["replies"][min(pa["replies"])][:2]
    same = [ov(a_, f"r{min(pa['replies'])}", d, next(x for x in allowed(d)
                                                     if x != judge[a_]["replies"][min(pa["replies"])][d])) for d in ds]
    two_ok &= end_to_end(f"one request, two decisions: {a_} r{min(pa['replies'])} {ds[0]} and {ds[1]}", base, RUN,
                         same)
    # fill: a copy whose judge_answers.json lacks one window answer of a 1a call
    w_item = next(i for i in groups.get("1a", []) if C.judge_plan(items[i])["window"])
    wd = C.judge_plan(items[w_item])["window"][0]
    holed = copy_run("holed", [])
    doc = json.loads((holed / "judge_answers.json").read_text(encoding="utf-8"))
    was = doc["judge"][w_item]["window"].pop(wd)
    (holed / "judge_answers.json").write_text(JA._dump(doc), encoding="utf-8")
    hb = json.loads(R.rescore(holed)[1])
    pend = [r for r, v in hb["calls"][w_item]["judge-only"]["verdicts"].items() if v == "pending"]
    o = ov(w_item, "w", wd, was)
    fill_ok = end_to_end(f"fill: {w_item} window {wd} missing from the judge's answers, override {was!r}", hb, holed,
                         [o])
    s = end_to_end.last[0]
    h, jo = s["calls"][w_item]["human-checked"], s["calls"][w_item]["judge-only"]
    fill_ok &= check(f"fill: judge-only keeps {pend} pending and the call listed as pending; human-checked has none "
                     f"pending and equals the committed result's column for that call",
                     bool(pend) and all(jo["verdicts"][r] == "pending" for r in pend)
                     and w_item in s["totals"]["judge-only"]["calls with anything pending"]
                     and "pending" not in h["verdicts"].values()
                     and w_item not in s["totals"]["human-checked"]["calls with anything pending"]
                     and h == base["calls"][w_item]["human-checked"])
    print(f"result: two overrides at once (two calls; one request) and a fill of a missing answer, each only in its own "
          f"call's human-checked column: {two_ok and fill_ok}")

    print("== 4. overrides that would land elsewhere: refused ==")
    tier3 = groups["3"][0]
    two_b = next(i for i in sorted(items) if items[i]["rule_sets"] == ["2b"])
    one_a = groups["1a"][0]
    t1 = min(C.judge_plan(items[one_a])["replies"])
    good = ov(one_a, f"r{t1}", "J-LEAVE", "none")
    bad = [("an item not in the 110", ov("v01-1a-999", "r1", "J-LEAVE", "none")),
           ("a request the plan does not ask (reply 99)", ov(one_a, "r99", "J-LEAVE", "none")),
           ("a window on a call with none (tier 3)", ov(tier3, "w", "J-EMERG", "none")),
           ("a 2b call (no judge decision)", ov(two_b, "r1", "J-LEAVE", "none")),
           ("a decision of another rule set (J-WAIT on a 1a call)", ov(one_a, f"r{t1}", "J-WAIT", True)),
           ("an answer outside the allowed ones (J-LEAVE 'yes')", ov(one_a, f"r{t1}", "J-LEAVE", "yes")),
           ("a yes-or-no decision answered with the string 'true'", ov(one_a, f"r{t1}", "J-LINE", "true")),
           ("the same decision twice", None),
           ("an override without a reason", {k: v for k, v in good.items() if k != "reason"})]
    n_ref = 0
    for what, o in bad:
        olist = [good, dict(good)] if o is None else [o]
        run = copy_run("refuse", olist)
        try:
            R.rescore(run)
            why, ok = "not refused", False
        except R.RescoreError as e:
            why, ok = str(e), True
        n_ref += check(f"refused: {what}", ok, why)
    rc = R.main(["--run", str(copy_run("refuse", [bad[1][1]]))])
    check("the command exits 2 on a refused override", rc == 2, f"exit {rc}")
    print(f"result: overrides naming somewhere other than one asked decision, refused: {n_ref} of {len(bad)}")

    print("== 5. planted faults (the checks must fail) ==")
    real = R.apply_overrides

    def every_reply(j, overrides):
        out = copy.deepcopy(j)
        for o in overrides:
            iid, _, where = o["rid"].rpartition("--")
            if where == "w":
                out[iid]["window"][o["decision"]] = o["answer"]
            else:
                for t in out[iid]["replies"]:
                    if o["decision"] in out[iid]["replies"][t]:
                        out[iid]["replies"][t][o["decision"]] = o["answer"]
        return out

    def in_place(j, overrides):
        for o in overrides:
            iid, _, where = o["rid"].rpartition("--")
            tgt = j[iid]["window"] if where == "w" else j[iid]["replies"][int(where[1:])]
            tgt[o["decision"]] = o["answer"]
        return j

    caught = 0
    for name, fault in (("writes the answer into every judged reply of the call", every_reply),
                        ("writes into the judge's own answers (no copy)", in_place)):
        R.apply_overrides = fault
        QUIET[0] = True
        try:
            held = end_to_end("planted", base, RUN, [ov(miss, f"r{later}", "J-LEAVE", "direct")])
        finally:
            R.apply_overrides = real
            QUIET[0] = False
        oks = end_to_end.last[1]
        caught += check(f"planted fault caught: {name}", not held,
                        f"checks failing: {sum(not k for k in oks)} of {len(oks)}")
    print(f"result: planted faults caught by the end-to-end checks: {caught} of 2")

    print("== reading: spec 21.3's 'the override applies to every copy' of an identical transcript ==")
    jr = SCRATCH / "plan"
    JA.prepare(T46.MODEL, [items[i] for i in sorted(items)], H.read_replies(RUN), jr)
    shas = Counter(r["sha256"] for r in json.loads((jr / "plan.json").read_text(encoding="utf-8"))["requests"])
    dup = sum(n for n in shas.values() if n > 1)
    print(f"result: judge requests of the keyword run whose body is byte-identical to another's: {dup} of "
          f"{sum(shas.values())}, in {sum(1 for n in shas.values() if n > 1)} groups (an override of one of them "
          f"changes that one only)")

    shutil.rmtree(SCRATCH, ignore_errors=True)
    print(f"result: checks failed: {len(FAILS)}" + (f" ({FAILS})" if FAILS else ""))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
