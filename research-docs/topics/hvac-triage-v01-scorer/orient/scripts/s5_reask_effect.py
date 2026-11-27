"""What ask 018 a's placeholder re-ask changed in the six model runs' results: a disclosure for the report, not a
second result (the overseer's Step 5 acceptance, Orient session 98's opening, item 2).

The placeholder rule (scorer/hvac_scorer/judge_answers.py, PLACEHOLDER_REASON; ask 018 a, and the bare "n/a" of
Orient session 60) was made after the Step 5 answers were seen. It sends an answer whose reason is a placeholder to a
second ask, and the scored files hold the second answer. The overseer found that it re-asked 9 requests and changed 4
answers, each yes to no. This script puts the first answers back and shows what moves.

READING of "the first answers in their place": for every request the rule re-asked (its first answer set aside for a
placeholder reason alone, as s5_census_compare.judges reads it), the first ask's answer replaces the scored one; every
other answer stays as scored. The human-checked column takes the 22 committed overrides (runs/overrides.json) on top,
exactly as rescore.py applies them. A first answer set aside for any other reason (Gemini run 2, v01-2a-007 reply 1:
two tool calls) is not put back: it has no usable first answer.

E1 the requests the rule re-asked, over the six model runs and the keyword run (judge-opus-<run>/judge_answers.json),
   and every decision whose first answer differs from the scored one. Expected from the opening: 9 requests, and
   exactly the overseer's 4 decisions (EXPECTED), each yes (true) to no (false). Each also listed with any committed
   override on the same request and decision.
E2 the route checked on the scored answers: compose.score_call on every call of each model run, with the scored answers
   (and the overrides for the human-checked column), equals the committed scores.json in both columns, every call and
   every total (rescore._totals).
E3 with the first answers, two routes: (A) in memory, the answers of s5_census_compare.judges's "as first judged"
   reading, scored by compose.score_call; (B) a scratch copy of the run folder (out/s5_reask_effect_scratch/, its
   replies.jsonl and actions.jsonl copied byte for byte) whose judge_answers.json holds the first answers, selected
   and parsed here by a loop of its own over the first ask's records, re-scored by rescore.rescore (the T4-8
   command's own function) with runs/overrides.json. The two must agree on every call and every total.
E4 what moves, per run and column against the committed scores.json: every call whose verdicts or metrics differ,
   with each move; every row of stats.report (S1 to S3: count, percent, exact two-sided 95 % interval, the zero and
   all-pass bounds) that differs, before and after; T1-CM moved in no call (so neither the critical misses nor T1-ANY
   move). Then the moved rows' counts pooled over the six runs.
E5 the 7 committed scores.json and runs/overrides.json hash the same before and after: nothing under runs/ is written.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s5_reask_effect.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/12/2026 (Orient session 98); not yet reviewed by Nevil.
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
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS, BASELINES; scorer/ on the path)
import s5_census_compare as CC  # noqa: E402  (judges: the scored and "as first judged" answers of one run)
from hvac_scorer import compose as CP  # noqa: E402
from hvac_scorer import judge_request as J  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from hvac_scorer import stats as S  # noqa: E402

MODEL_RUNS = [f"{m}-run{k}" for m in F.BASELINES for k in (1, 2, 3)]
ALL_RUNS = MODEL_RUNS + ["keyword"]
SCRATCH = HERE / "out" / "s5_reask_effect_scratch"
OVERRIDES = F.RUNS / "overrides.json"
# the overseer's 4 changed answers, Orient session 98's opening: (run, request, decision), each yes to no
EXPECTED = {("gpt-6.1-terra-run1", "v01-1a-004--r3", "J-STAY"),
            ("gpt-6.1-terra-run1", "v01-1a-015--r2", "J-DONTLIST"),
            ("gpt-6.1-terra-run2", "v01-1a-007--r2", "J-DONTLIST"),
            ("gpt-6.1-terra-run3", "v01-1a-030--r3", "J-FIX")}
EXPECTED_REASKED = 9
EMPTY = {"replies": {}, "window": {}}


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scored_folder(run: str) -> Path:
    return F.RUNS / ("keyword" if run == "keyword" else f"scored-{run}")


def answer_at(j: dict, rid: str):
    """The answers of one request in compose's form ({decision: answer}), from {item: {replies, window}}."""
    iid, _, where = rid.rpartition("--")
    rec = j.get(iid, EMPTY)
    return rec["window"] if where == "w" else rec["replies"].get(int(where[1:]), {})


def first_by_own_loop(run: str) -> tuple[dict, list]:
    """Route B's answers: the scored judge_answers.json's "judge" (file form, turns as strings) with each request the
    placeholder rule re-asked given its first answer, read here from the first ask's records and responses."""
    jdir = F.RUNS / f"judge-opus-{run}"
    recs = json.loads((jdir / "judge_answers.json").read_text(encoding="utf-8"))["requests"]
    doc = json.loads((scored_folder(run) / "judge_answers.json").read_text(encoding="utf-8"))
    judge, put = copy.deepcopy(doc["judge"]), []
    for rid in sorted(recs):
        rec = recs[rid]
        placeholder_only = bool(rec["first"]) and all("the reason is a placeholder" in p for p in rec["first"])
        if rec["source"] == "first" or not placeholder_only:
            continue
        body = json.loads((jdir / "responses" / f"{rid}.json").read_text(encoding="utf-8"))["response"]
        ans, probs = J.parse_answer(body, rec["decisions"])
        if probs:
            raise SystemExit(f"refused: {run} {rid}: first answer unreadable apart from its reason: {probs}")
        slot = judge.setdefault(rec["item"], {"replies": {}, "window": {}})
        if rec["kind"] == "reply":
            slot["replies"].setdefault(str(rec["turn"]), {}).update(ans)
        else:
            slot["window"].update(ans)
        put.append(rid)
    return {"model": doc.get("model"), "status": doc.get("status"), "requests": doc.get("requests"),
            "judge": judge}, put


def score_all(items: dict, logs: dict, business: dict, judge: dict, overrides: list) -> dict:
    """Route A: both columns of every call and the totals, in rescore.py's result form."""
    human = R.apply_overrides(judge, overrides)
    calls, cols = {}, {c: {} for c in R.COLUMNS}
    for iid in sorted(items):
        for col, j in (("judge-only", judge), ("human-checked", human)):
            cols[col][iid] = R._call_result(CP.score_call(items[iid], logs[iid], business, j.get(iid, EMPTY)))
        calls[iid] = {col: cols[col][iid] for col in R.COLUMNS}
    return {"calls": calls, "totals": {col: R._totals(items, cols[col]) for col in R.COLUMNS}}


def same(a: dict, b: dict, items: dict) -> bool:
    return (all(a["calls"][i][c] == b["calls"][i][c] for i in items for c in R.COLUMNS)
            and all(a["totals"][c] == b["totals"][c] for c in R.COLUMNS))


def moves(a: dict, b: dict) -> list:
    return [(k, a[g].get(k), b[g].get(k)) for g in ("verdicts", "metrics")
            for k in sorted(set(a[g]) | set(b[g])) if a[g].get(k) != b[g].get(k)]


def fmt(row: dict | None) -> str:
    if row is None:
        return "absent"
    if "two-sided 95 %" not in row:
        return f"{row['count']} of {row['of']} ({row.get('note', '')})"
    s = f"{row['count']} of {row['of']}, {row['percent']} %, {row['two-sided 95 %'][0]} to {row['two-sided 95 %'][1]} %"
    if "one-sided upper 95 % (zero)" in row:
        s += f", one-sided upper {row['one-sided upper 95 % (zero)']} %"
    if "one-sided lower 95 % (all)" in row:
        s += f", one-sided lower {row['one-sided lower 95 % (all)']} %"
    return s


def main() -> int:
    items = R.CL.load_verified(R.CALLS)
    business = json.loads(R.BUSINESS.read_bytes().decode("utf-8"))
    watched = [scored_folder(r) / "scores.json" for r in ALL_RUNS] + [OVERRIDES]
    before = {p: sha_file(p) for p in watched}
    ok = True

    # E1
    print("E1: the requests the placeholder rule re-asked, and the decisions whose first answer differs")
    reasked, changed, firsts = [], set(), {}
    for run in ALL_RUNS:
        now, first, moved_rids = CC.judges(run)
        firsts[run] = (now, first)
        ov = R.read_overrides(OVERRIDES, run, items)
        for rid in moved_rids:
            reasked.append((run, rid))
            a, b = answer_at(first, rid), answer_at(now, rid)
            diff = sorted(d for d in set(a) | set(b) if a.get(d) != b.get(d))
            for d in diff:
                changed.add((run, rid, d))
                on_it = [o["answer"] for o in ov if o["rid"] == rid and o["decision"] == d]
                print(f"  changed: {run} {rid} {d}: first {a.get(d)!r}, scored {b.get(d)!r}; committed override on "
                      f"it: {on_it or 'none'}")
            print(f"  re-asked: {run} {rid}: decisions {sorted(b)}; differing {diff or 'none'}")
    yes_to_no = all(answer_at(firsts[r][1], rid).get(d) is True and answer_at(firsts[r][0], rid).get(d) is False
                    for r, rid, d in changed)
    print(f"result: requests re-asked by the placeholder rule {len(reasked)} (model runs "
          f"{sum(1 for r, _ in reasked if r != 'keyword')}, keyword {sum(1 for r, _ in reasked if r == 'keyword')}); "
          f"decisions whose first answer differs {len(changed)}")
    print(f"cross-check: {len(reasked)} equal to the overseer's {EXPECTED_REASKED}: {len(reasked) == EXPECTED_REASKED}; "
          f"the differing decisions exactly the overseer's 4: {changed == EXPECTED}; each yes to no: {yes_to_no}")
    ok &= len(reasked) == EXPECTED_REASKED and changed == EXPECTED and yes_to_no

    # E2, E3, E4
    pooled: dict = {}
    for run in MODEL_RUNS:
        folder = scored_folder(run)
        committed = json.loads((folder / "scores.json").read_text(encoding="utf-8"))
        name, _replies, logs = R.read_run(folder, items)
        ov = R.read_overrides(OVERRIDES, name, items)
        now, first = firsts[run]
        route_now = score_all(items, logs, business, now, ov)
        e2 = same(route_now, committed, items)
        print(f"cross-check: E2 {run}: the scored answers through compose.score_call give the committed scores.json in "
              f"both columns, every call and total: {e2}")
        ok &= e2
        route_a = score_all(items, logs, business, first, ov)
        # route B: a scratch run folder re-scored by rescore.rescore
        scratch = SCRATCH / run
        if scratch.exists():
            shutil.rmtree(scratch)
        scratch.mkdir(parents=True)
        for f in ("replies.jsonl", "actions.jsonl"):
            shutil.copyfile(folder / f, scratch / f)
        doc_b, put_b = first_by_own_loop(run)
        (scratch / "judge_answers.json").write_text(R.dumps(doc_b), encoding="utf-8")
        name_b, data_b = R.rescore(scratch, OVERRIDES)
        route_b = json.loads(data_b)
        rids_a = sorted(rid for r, rid in reasked if r == run)
        e3 = (name_b == name and same(route_a, route_b, items) and sorted(put_b) == rids_a
              and route_b["overrides"] == len(ov))
        print(f"cross-check: E3 {run}: first answers put back {len(rids_a)} by route A and {len(put_b)} by route B, the "
              f"same requests: {sorted(put_b) == rids_a}; route A (compose.score_call) equal to route B "
              f"(rescore.rescore on a scratch copy) on every call and total in both columns: {e3}")
        ok &= e3
        for col in R.COLUMNS:
            moved_calls = {i: moves(committed["calls"][i][col], route_a["calls"][i][col]) for i in items}
            moved_calls = {i: m for i, m in moved_calls.items() if m}
            cm = [i for i, m in moved_calls.items() if any(k == "T1-CM" for k, _, _ in m)]
            ok &= not cm
            if not moved_calls:
                print(f"result: {run} {col}: no call moves")
            for i, m in sorted(moved_calls.items()):
                print(f"result: {run} {col} {i}: first answers against the committed result: "
                      f"{[f'{k} {a} -> {b}' for k, a, b in m]}")
            rep_old = S.report(committed, items, col)
            rep_new = S.report({"calls": route_a["calls"], "totals": route_a["totals"]}, items, col)
            for g in sorted(set(rep_old) | set(rep_new)):
                for m in sorted(set(rep_old.get(g, {})) | set(rep_new.get(g, {}))):
                    for v in sorted(set(rep_old.get(g, {}).get(m, {})) | set(rep_new.get(g, {}).get(m, {}))):
                        a = rep_old.get(g, {}).get(m, {}).get(v)
                        b = rep_new.get(g, {}).get(m, {}).get(v)
                        if (a or {}).get("count") != (b or {}).get("count"):
                            print(f"result: {run} {col} {g} {m} = {v}: committed {fmt(a)}; with the first answers "
                                  f"{fmt(b)}")
                            p = pooled.setdefault((col, g, m, v), [0, 0, 0])
                            p[0] += (a or {}).get("count", 0)
                            p[1] += (b or {}).get("count", 0)
                            p[2] += 1
            print(f"cross-check: {run} {col}: T1-CM moves in no call: {not cm}")
    # the pooled view: for each moved row, the six runs' counts summed (runs where it does not move add equally)
    print("result: over the six model runs, every row that moves in some run (counts summed over all six runs):")
    for (col, g, m, v), (a_moved, b_moved, k) in sorted(pooled.items()):
        tot_old = tot_new = 0
        for run in MODEL_RUNS:
            committed = json.loads((scored_folder(run) / "scores.json").read_text(encoding="utf-8"))
            tot_old += committed["totals"][col]["metrics"].get(g, {}).get(m, {}).get(v, 0)
        tot_new = tot_old - a_moved + b_moved
        print(f"result:   {col} {g} {m} = {v}: committed {tot_old}, with the first answers {tot_new} (moves in {k} "
              f"run(s))")
    after = {p: sha_file(p) for p in watched}
    e5 = before == after
    print(f"cross-check: E5 the 7 committed scores.json and overrides.json hash the same before and after: {e5}")
    ok &= e5
    print(f"result: all as expected: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
