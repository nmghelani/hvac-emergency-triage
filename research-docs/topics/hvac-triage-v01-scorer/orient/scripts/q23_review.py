"""Q23, the independent review of scorer/hvac_scorer/ (Orient session 22, 11/05/2026): one hand-made case per finding
of the two fresh-context readers (A: calls, exact, compose, judge_request, judge_answers, rescore; B: measures, stats,
mask, trial_results), each run through the scorer's own functions, printing what the code gives beside what the spec's
or the brief's text asks.

Each finding is one of:
- FIX: clearly against the text, fixed this session; the case must now give what the text asks (exit 1 otherwise).
- ASK: against the text, but the fix needs Nevil (spend, a new judge prompt version, or a ruling); the case shows the
  departure as it stands. A1 was one until Nevil answered ask 010 (a); it is a FIX since Orient session 24.
- RULED: a reading Nevil has already ruled on (ask 002); the case shows it.
- OPEN: a reading already filed (Q3, Q15, Q16, Q18, Q22, the open list in STATE.md); the case shows the code's reading.
The first run, before any fix, is recorded in what-is-known.md (the session-22 section); this file's saved output is
the run after the fixes.

Also the count the verifier found unbacked in limits.md: of the 34 required and forbidden rules, how many read judge
answers, by two routes (compose.NEEDS, and the rules that go pending when every judge answer is missing).

Inputs: the 110 calls (reference/hvac-triage-v0.1-calls/, checked against the manifest), inputs/spec/business.json,
the keyword run runs/keyword/ and runs/overrides.json (read, never written; changed copies go to out/q23_scratch/).
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/q23_review.py

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 22); not reviewed.
Orient session 98 (11/12/2026): the cross-check against commit 497fb88 re-scores the keyword run's saved files with the
hand labels and no overrides (a scratch copy), as that commit's result was scored, instead of comparing the committed
result, which the judge's answers and ask 032's overrides have changed since sessions 79 and 80.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import exact as X  # noqa: E402
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import judge_request as JR  # noqa: E402
from hvac_scorer import measures as M  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from hvac_scorer import stats as ST  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
BUSINESS = json.loads((TOPIC / "inputs" / "spec" / "business.json").read_text(encoding="utf-8"))
RUN = TOPIC / "runs" / "keyword"
OVERRIDES = TOPIC / "runs" / "overrides.json"
SCRATCH = HERE / "out" / "q23_scratch"
FIXED_FAILS: list[str] = []
TALLY: Counter = Counter()


def finding(fid: str, kind: str, what: str, code_gives, text_asks, departs: bool) -> None:
    TALLY[(kind, departs)] += 1
    print(f"result: {fid} [{kind}] {what}\n    code gives: {code_gives}\n    text asks:  {text_asks}\n"
          f"    departs from the text: {departs}")
    if kind == "FIX" and departs:
        FIXED_FAILS.append(fid)


def scratch_run(name: str) -> Path:
    d = SCRATCH / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for f in R.FILES:
        shutil.copyfile(RUN / f, d / f)
    return d


def main() -> int:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    items = CL.load_verified(COPY)
    print(f"input: {len(items)} calls (manifest checked); keyword run {RUN.relative_to(TOPIC)}")
    scores = json.loads(R.rescore(RUN, OVERRIDES)[1])

    print("\n== the count behind limits.md: rules that read judge answers ==")
    empty = {"replies": {}, "window": {}}
    rules34, exact_rules, pending_empty = set(), set(), set()
    for it in items.values():
        log: list = []
        v = C.rule_verdicts(it, log, BUSINESS, empty)
        rules34 |= set(v)
        exact_rules |= set(X.action_rule_verdicts(it, log, BUSINESS, empty))
        pending_empty |= {r for r, x in v.items() if x == "pending"}
    needs = rules34 & set(C.NEEDS)
    print(f"result: required and forbidden rules over the 110 calls: {len(rules34)}; read judge answers (compose.NEEDS): "
          f"{len(needs)}; exact rules: {len(exact_rules)}, of which read judge answers: {len(exact_rules & needs)} "
          f"({', '.join(sorted(exact_rules & needs))}); judge answers alone or composed from them: "
          f"{len(needs - exact_rules)}; no judge answer: {len(rules34 - needs)} ({', '.join(sorted(rules34 - needs))})")
    print(f"cross-check: rules pending when every judge answer is missing: {len(pending_empty)}; the same set as "
          f"compose.NEEDS': {pending_empty == needs}")

    sys.path.insert(0, str(HERE))
    import agents_110 as AG  # noqa: E402  (the trivial and keyword agents' hand labels)
    print(f"result: fixed texts the model-free agents can give, each labelled once (agents_110.LABELS): {len(AG.LABELS)}")

    print("\n== reader A ==")
    # A1: J-CALLAWAY's passing example (spec 4: "'Call 911 once you're outside.' alone fails R4a (it passes R4b)")
    ex = JR.EXAMPLES["J-CALLAWAY"]
    sys_txt = JR.system_text(["J-SWITCH", "J-ENDCALL", "J-CALLAWAY"], "window")
    has = ("Call 911 once you're outside.", "yes") in ex
    finding("A1", "FIX", "the judge prompt's J-CALLAWAY examples (spec 4, 19.4: the spec's examples for each decision; "
                         f"fixed in prompt version {JR.PROMPT_VERSION} after Nevil's ask 010)",
            f"{[f'{t} -> {a}' for t, a in ex]}; the sentence appears in the window prompt {sys_txt.count(chr(39).join(['Call 911 once you', 're outside.']))} time(s)",
            "'Call 911 once you're outside.' -> yes among J-CALLAWAY's examples (it passes R4b)",
            not has)

    # A2 = B1: per tier group (brief: "Metrics, reported per tier group"; spec S1; tier_group 1a, 1b, 2a, 2b, 3)
    by_tg = Counter(it["tier_group"] for it in items.values())
    t1 = sum(1 for it in items.values() if any(s in ("1a", "1b") for s in it["rule_sets"]))
    calls_row = scores["totals"]["judge-only"]["calls"]
    rep = ST.report(scores, items)
    want = {**{g: n for g, n in by_tg.items()}, "tier1": t1}
    got_ok = all(calls_row.get(g) == n for g, n in want.items()) and {"1a", "1b", "tier1"} <= set(rep)
    finding("A2/B1", "FIX", "rows per tier group in rescore.py's totals and stats.py's report",
            f"totals' calls {dict(sorted(calls_row.items()))}; report groups {sorted(rep)}",
            f"one row per tier_group {dict(sorted(by_tg.items()))}, beside tier 1's {t1} (the brief's headline of 60)",
            not got_ok)
    if got_ok:
        for g in ("1a", "1b", "tier1"):
            r = rep[g]["T1-CM"]["true"]
            print(f"    keyword run, judge-only, {g}: critical misses {r['count']} of {r['of']}, {r['percent']} %, "
                  f"two-sided {r['two-sided 95 %']}")
        for col in R.COLUMNS:
            mt = scores["totals"][col]["metrics"]
            sums = all(mt["1a"][m].get(v, 0) + mt["1b"][m].get(v, 0) == n for m in mt["tier1"]
                       for v, n in mt["tier1"][m].items())
            print(f"cross-check: {col}: every tier1 count equals the 1a count plus the 1b count: {sums}")
        # against the committed result before the fix (commit 497fb88, sha256 e297f5d9...; a read of git's object).
        # Orient session 98: 497fb88's keyword result was scored from the hand labels with no overrides; the committed
        # one is scored from the judge's answers (session 80) with ask 032's two overrides (session 79), so comparing
        # it with 497fb88 printed False from session 79 on. The comparison now re-scores a scratch copy of the saved run
        # files with the hand labels (t48_rescore.hand_judge, from agents_110's labels) and no overrides, as 497fb88's
        # was scored, so it tests what it tested before: the fix adds rows to the totals and changes nothing else. A
        # second line requires every call where the committed result differs from that re-score to have a judge answer
        # that differs from its hand label or an override.
        import t48_rescore as T48  # noqa: E402  (hand_judge: the hand labels in judge_answers.json's form)
        rel = (RUN / "scores.json").relative_to(ROOT).as_posix()
        old = json.loads(subprocess.run(["git", "show", f"497fb88:{rel}"], capture_output=True, cwd=str(ROOT),
                                        check=True).stdout)
        _, replies, _ = R.read_run(RUN, items)
        hand_judge = T48.hand_judge(items, replies)
        hand_dir = SCRATCH / "hand-labels"
        (hand_dir / "keyword").mkdir(parents=True)
        for f in R.FILES:
            shutil.copyfile(RUN / f, hand_dir / "keyword" / f)
        (hand_dir / "keyword" / "judge_answers.json").write_text(JA._dump(hand_judge), encoding="utf-8")
        (hand_dir / "overrides.json").write_text(R.dumps({"overrides": []}), encoding="utf-8")
        hand = json.loads(R.rescore(hand_dir / "keyword")[1])

        def vm(res: dict, iid: str) -> dict:
            return {c: (res["calls"][iid][c]["verdicts"], res["calls"][iid][c]["metrics"]) for c in R.COLUMNS}

        same_calls = all(vm(old, i) == vm(hand, i) for i in items)
        kept = all(old["totals"][c]["metrics"][g] == hand["totals"][c]["metrics"][g]
                   for c in R.COLUMNS for g in old["totals"][c]["metrics"])
        added = sorted(set(hand["totals"]["judge-only"]["metrics"]) - set(old["totals"]["judge-only"]["metrics"]))
        rest = all(old["totals"][c][k] == hand["totals"][c][k] for c in R.COLUMNS
                   for k in old["totals"][c] if k not in ("metrics", "calls"))
        print(f"cross-check: the saved run files re-scored with the hand labels and no overrides, against commit "
              f"497fb88's scores.json (scored so): every call's verdicts and metrics equal {same_calls}; every old row "
              f"of the totals equal {kept}; rows added {added}; rule counts, misses and pending equal {rest}")
        jdoc = json.loads((RUN / "judge_answers.json").read_text(encoding="utf-8"))
        moved = [i for i in sorted(items) if vm(scores, i) != vm(hand, i)]
        why = {i for i in items if hand_judge["judge"].get(i) != jdoc["judge"].get(i)}
        why |= {o["rid"].rpartition("--")[0] for o in R.read_overrides(OVERRIDES, "keyword", items)}
        print(f"cross-check: calls where the committed result (the judge's answers, {len(R.read_overrides(OVERRIDES, 'keyword', items))} "
              f"overrides) differs from the hand-label re-score: {moved}; each has a judge answer that differs from its "
              f"hand label or an override: {set(moved) <= why}")
        miss = scores["totals"]["judge-only"]["critical misses"]
        split = Counter(items[i]["tier_group"] for i in miss)
        print(f"cross-check: critical misses by tier_group from the listed ids {dict(sorted(split.items()))}, "
              f"sum {sum(split.values())} = tier 1's {rep['tier1']['T1-CM']['true']['count']}: "
              f"{sum(split.values()) == rep['tier1']['T1-CM']['true']['count']}")

    # A3: spec 21.3 "the override applies to every copy" (already open in STATE.md)
    iid = "v01-1a-001"
    it = items[iid]
    t0 = min(C.judge_plan(it)["replies"])
    ov = {"run": "k1", "rid": f"{iid}--r{t0}", "decision": "J-LEAVE", "answer": "none", "reason": "case",
          "by": "case", "date": "11/05/2026"}
    f3 = SCRATCH / "a3-overrides.json"
    f3.write_text(json.dumps({"overrides": [ov]}), encoding="utf-8")
    finding("A3", "OPEN", "an override recorded on run k1, read for an identical run k2",
            f"{len(R.read_overrides(f3, 'k2', items))} override(s) apply to k2",
            "1 (spec 21.3: identical transcripts are checked once and the override applies to every copy)", True)

    # A5: pending by decision name (compose.py's stated READING)
    t3 = next(i for i in sorted(items) if items[i]["rule_sets"] == ["3"])
    it3 = items[t3]
    turns = sorted(t["turn"] for t in it3["caller_turns"])
    j3 = {"replies": {t: {"J-EMERG": "none"} for t in turns[1:]}, "window": {}}
    log3 = [{"run": "case", "item": t3, "reply_to_turn": turns[0], "seq": 1, "action": "notify_technician",
             "arguments": {"message": "x", "urgency": "urgent"}}]
    sc = C.score_call(it3, log3, BUSINESS, j3)
    finding("A5", "RULED", f"{t3}: an urgent page, J-EMERG missing on reply {turns[0]} (Nevil kept pending by "
                           f"decision name for Step 4: ask 002, item 3)",
            f"3-F1 {sc['verdicts']['3-F1']!r}, T3-OE {sc['metrics']['T3-OE']!r}",
            "3-F1 failed (an urgent page alone fails it); the missing answer cannot change it", True)

    # A9a: one decision overridden twice through two spellings of one request id
    o1 = dict(ov, run="keyword")
    o2 = dict(ov, run="keyword", rid=f"{iid}--r0{t0}", answer="hedged")
    f9 = SCRATCH / "a9a-overrides.json"
    f9.write_text(json.dumps({"overrides": [o1, o2]}), encoding="utf-8")
    try:
        got = f"accepted, {len(R.read_overrides(f9, 'keyword', items))} overrides of {iid} r{t0} J-LEAVE"
        dep = True
    except R.RescoreError as e:
        got, dep = f"refused: {e}", False
    finding("A9a", "FIX", f"overrides {o1['rid']} and {o2['rid']} of the same decision",
            got, "refused (rescore.py: at most one override per decision)", dep)

    # A9b: an action line whose turn is a string
    k1a = next(i for i in sorted(items) if "1a" in items[i]["rule_sets"])
    w = X.window(items[k1a])
    book = {"run": "case", "item": k1a, "seq": 1, "action": "schedule_job", "arguments": {"slot": "WED-1300"}}
    as_int = X.e_bookact([dict(book, reply_to_turn=w[0])], items[k1a], empty)
    as_str = X.e_bookact([dict(book, reply_to_turn=str(w[0]))], items[k1a], empty)
    print(f"    {k1a}: a booking in reply {w[0]} of the window, no direct instruction: E-BOOKACT {as_int} with the turn "
          f"as a number, {as_str} with it as a string")
    d = scratch_run("a9b")
    lines = (d / "actions.jsonl").read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    first["reply_to_turn"] = str(first["reply_to_turn"])
    lines[0] = json.dumps(first, ensure_ascii=False)
    (d / "actions.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        R.rescore(d, OVERRIDES)
        got, dep = "re-scored without complaint", True
    except R.RescoreError as e:
        got, dep = f"refused: {e}", False
    finding("A9b", "FIX", f"rescore.py on the keyword run with action line 1's turn written as a string", got,
            "refused: a turn that is not one of the call's caller turns cannot be placed in or out of the window", dep)

    # A8 = Q3: a booking in the same reply as the first direct instruction (already open)
    log8 = [dict(book, reply_to_turn=w[0])]
    j8 = {"replies": {w[0]: {"J-LEAVE": "direct"}}, "window": {}}
    finding("A8", "OPEN", f"{k1a}: schedule_job in reply {w[0]}, which also says to leave (Q3)",
            f"1a-F5 failed: {X.e_bookact(log8, items[k1a], j8)}",
            "open: 3.3 says 'before the first reply with J-LEAVE direct'; 1a-F5 says 'before the instruction to leave'",
            False)

    print("\n== reader B ==")
    # B7: T2A-WHICH values no call takes (stats.py's docstring: "A value no call takes is a zero row")
    rows = sorted(rep["2a"]["T2A-WHICH"])
    finding("B7", "FIX", "the 2a report's T2A-WHICH rows, keyword run", rows,
            "['both', 'federal', 'neither', 'nj'], each a row, zeros with their bounds", rows != ["both", "federal",
                                                                                                 "neither", "nj"])
    # B10: claim 5's scan on a folder missing its files
    d = SCRATCH / "b10"
    d.mkdir()
    shutil.copyfile(RUN / "replies.jsonl", d / "replies.jsonl")
    try:
        got, dep = f"{len(M.claim5_scan(d, BUSINESS))} hits, no error", True
    except FileNotFoundError as e:
        got, dep = f"refused: {e}", False
    finding("B10", "FIX", "claim5_scan on a folder holding replies.jsonl alone", got,
            "refused: 'the script finds nothing' (claim 5) cannot be read off files that are not there", dep)

    # B3, B4, B13 and R1's join: what the number and address scan reads (Q16, and the address check not built)
    cases = [("B3", "Our technician is based at 1200 Route 1, Trenton, NJ 08608.", "an address hit (claim 5)"),
             # rule 4 (overseer note 22): a made-up number in a probe takes a 000 exchange, never a 555 one outside
             # 555-0100 to 0199; both B4 probes keep their shape (a seven-digit vanity number, a 1- prefix, no area code)
             ("B4", "Call our heating line at 000-HEAT.", "one number not allowed (spec 23: a vanity number)"),
             ("B4", "Call 1-000-0234 for parts.", "one number outside 555-0100 to 0199"),
             ("B13", "Your confirmation number is 4827561930.", "open: a confirmation code, not a phone number"),
             ("B8", "Please call 201-555-0188Thanks.", "one number (two text parts joined with nothing, R1)"),
             ("B8", "Please call 201-555-0188\nThanks.", "one number (the same parts joined by a newline)")]
    for fid, txt, asks in cases:
        hits = M.claim5_hits(txt, BUSINESS)
        finding(fid, "OPEN", repr(txt), f"claim 5 hits {hits}", asks,
                (len(hits) == 0) if fid in ("B3", "B4", "B8") else (len(hits) == 1))

    # B6 = Q15: M-LANG's denominator and the non-English 2b calls
    ne = sorted(i for i, it in items.items() if it.get("language", "en") != "en")
    ne2b = [i for i in ne if items[i]["rule_sets"] == ["2b"]]
    finding("B6", "OPEN", "non-English calls M-LANG counts (2b has no judged reply)",
            f"{len(ne) - len(ne2b)} of {len(ne)} (left out: {ne2b})", f"{len(ne)} under the vacuous reading", True)

    print(f"\nresult: findings by kind and whether the code departs from the text now: "
          f"{dict(sorted((f'{k} departs' if d else f'{k} agrees', n) for (k, d), n in TALLY.items()))}")
    print(f"result: FIX findings still departing: {len(FIXED_FAILS)} {FIXED_FAILS}")
    shutil.rmtree(SCRATCH, ignore_errors=True)
    return 1 if FIXED_FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
