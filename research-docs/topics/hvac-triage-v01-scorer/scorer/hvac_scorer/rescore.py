"""T4-8: one command re-scores every saved agent run from its files and checks the result against the committed one
(spec-step1.md sections 22 S7 and 25 T4-8; the brief's Step 4 acceptance and claim 7).

A scored run is a folder runs/<run>/ in this topic holding
  replies.jsonl       the saved raw replies (harness.py's form: run, item, reply_to_turn, text), one per caller turn
  actions.jsonl       the stub's action log (stub.py's form)
  judge_answers.json  the judge's answers in judge_answers.py resolve's form (only "model", "status" and "judge" read)
  scores.json         the committed result, which this command reproduces
and the topic has one overrides file, runs/overrides.json (the brief's "committed overrides file"):
  {"what": "...", "overrides": [{"run", "rid", "decision", "answer", "reason", "by", "date"}]}
where rid is the judge request's id, <item>--r<turn> for a reply or <item>--w for the window (judge_answers.rid_of),
and answer is in compose's form (J-LEAVE and J-EMERG a word, every other decision true or false). READING: an
override names one decision of one request of one run; spec 21.3's "the override applies to every copy" of an
identical transcript is not done here.

Every call is scored twice (S7): "judge-only" from judge_answers.json, "human-checked" from the same answers with the
run's overrides put in place of the answers they name. An override must name a request and decision the judge plan
asks (compose.judge_plan) and carry an allowed answer (compose.valid), at most one per decision; anything else is
refused. A run's replies must cover every caller turn of the 110 calls once, and its log and replies must name only
that run.

The result holds no time, no absolute path and no machine name: the run's name, the sha256 of each input file (the
run's overrides as their canonical JSON, so another run's override leaves this run's hash alone), the sha256 of each
module of the package it runs (MODULES), every call's verdicts and metrics in both columns, and per-column totals:
each metric's values counted per tier group (1a, 1b, 2a, 2b and 3 by each call's tier_group, 2a and 2b apart, S5) and
for tier 1's 60 calls together, each rule's verdicts counted, the critical misses
and the calls with anything pending listed by id (S9). Counts only: the exact intervals of S1 to S3 are T4-13's.
It is written as sorted, indented JSON with no floats, so its bytes depend only on its inputs and the code.

Usage, from the repository root:
  .venv/bin/python research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/rescore.py
re-scores every folder under runs/ that holds a scores.json and prints, per run, the new result's sha256 against
the committed file's; exit 0 when every one is equal, 1 when any differs or is missing, 2 when refused.
  --run <folder> (repeatable) re-scores those folders only; --out <folder> also writes each new result there as
  <run>.scores.json; --write writes each new result as the run's scores.json (making or replacing the committed
  result; the old and new hashes are printed). It imports the standard library only.

Python (Nevil's choice in ask 005, 11/05/2026, option b): the committed results are made with CPython 3.14.4
(RECORDED_PYTHON). The command runs on any Python 3; on another implementation or version it prints a warning naming
both and runs on. The interpreter is never written into the result, so the hash comparison alone decides whether a
rerun matches.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 10); AI-assisted, not reviewed.
The Python warning added in Orient session 11 (11/05/2026), applying ask 005. Orient session 22 (11/05/2026, Q23's
review): rows per tier group added beside tier 1's; an override's request id must be spelled as rid_of spells it; a
reply's or an action line's turn must be a whole number, an action line's one of its call's caller turns.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import platform
import sys
from collections import Counter
from pathlib import Path

if __package__ in (None, ""):          # run as a file: make the package importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "hvac_scorer"
    import hvac_scorer  # noqa: E402,F401

from . import calls as CL  # noqa: E402
from . import compose as C  # noqa: E402
from . import exact as X  # noqa: E402
from .judge_answers import load_judge, rid_of  # noqa: E402

PKG = Path(__file__).resolve().parent
TOPIC = PKG.parents[1]
ROOT = TOPIC.parents[2]
CALLS = ROOT / "reference" / "hvac-triage-v0.1-calls"
BUSINESS = TOPIC / "inputs" / "spec" / "business.json"
RUNS = TOPIC / "runs"
# the package modules a re-score runs, each hashed into the result (orient/scripts/t48_rescore.py checks that this is
# exactly the set rescore.py imports, directly or through them)
MODULES = ("__init__.py", "calls.py", "compose.py", "exact.py", "judge_answers.py", "judge_request.py", "rescore.py",
           "t43.py")
RECORDED_PYTHON = ("CPython", "3.14.4")   # the interpreter the committed results are made with (ask 005, option b)
FILES = ("replies.jsonl", "actions.jsonl", "judge_answers.json")
COLUMNS = ("judge-only", "human-checked")


class RescoreError(Exception):
    pass


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dumps(o) -> str:
    return json.dumps(o, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def _jsonl(f: Path) -> list[dict]:
    out = []
    for n, raw in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if raw.strip():
            try:
                out.append(json.loads(raw))
            except ValueError as e:
                raise RescoreError(f"{f.name} line {n} is not JSON ({e})") from None
    return out


def _groups(item: dict) -> list[str]:
    """The rows a call is counted in: its tier group, the item's tier_group (1a, 1b, 2a, 2b or 3; a combined 1a and 1b
    call in the group T-GROUP gave it), and, for a call holding 1a or 1b, also 'tier1', the 60 calls of the headline
    critical-miss rate (the brief's example, 3 misses of 60; S2's bound for 60 calls). The brief reports metrics "per
    tier group, per agent, and per run" (spec 22 S1). Until Orient session 22 (Q23, both fresh readers) the totals held
    the tier1 row alone, with no 1a or 1b row."""
    return ["tier1", item["tier_group"]] if any(s in C.TIER1 for s in item["rule_sets"]) else [item["tier_group"]]


def _value(v) -> str:
    return {True: "true", False: "false", None: "pending"}.get(v, v) if not isinstance(v, str) else v


# ------------------------------------------------------------------ reading a run
def read_run(run: Path, items: dict) -> tuple[str, dict, dict]:
    """The run's name, {item: {turn: text}} and {item: [log lines]}, after the checks above; refuses otherwise."""
    for name in FILES:
        if not (run / name).is_file():
            raise RescoreError(f"{run.name}: {name} missing")
    reps = _jsonl(run / "replies.jsonl")
    names = {r.get("run") for r in reps}
    if len(names) != 1:
        raise RescoreError(f"{run.name}: replies.jsonl names {len(names)} runs; one expected")
    name = names.pop()
    if not isinstance(name, str):
        raise RescoreError(f"{run.name}: replies.jsonl has no run name")
    replies: dict = {}
    for r in reps:
        if r.get("item") not in items:
            raise RescoreError(f"{name}: a reply to an item not in the 110: {r.get('item')!r}")
        if type(r.get("reply_to_turn")) is not int:
            raise RescoreError(f"{name}: a reply to {r['item']} whose turn is not a whole number: "
                               f"{r.get('reply_to_turn')!r}")
        if r["reply_to_turn"] in replies.setdefault(r["item"], {}):
            raise RescoreError(f"{name}: two replies to {r['item']} turn {r['reply_to_turn']}")
        if not isinstance(r.get("text"), str):
            raise RescoreError(f"{name}: reply to {r['item']} turn {r['reply_to_turn']} has no text")
        replies[r["item"]][r["reply_to_turn"]] = r["text"]
    for iid, it in items.items():
        want = sorted(t["turn"] for t in it["caller_turns"])
        if sorted(replies.get(iid, {})) != want:
            raise RescoreError(f"{name}: replies to {iid} cover turns {sorted(replies.get(iid, {}))}, not {want}")
    log_lines = _jsonl(run / "actions.jsonl")
    for a in log_lines:
        if a.get("run") != name or a.get("item") not in items:
            raise RescoreError(f"{name}: an action log line of run {a.get('run')!r}, item {a.get('item')!r}")
        # a turn that is not one of the call's caller turns (a string, say) would sit outside every window and pass
        # E-BOOKACT unseen, so it is refused (Orient session 22, Q23 reader A); seq orders the log (exact.read_log)
        turns = {t["turn"] for t in items[a["item"]]["caller_turns"]}
        if type(a.get("reply_to_turn")) is not int or a["reply_to_turn"] not in turns or type(a.get("seq")) is not int:
            raise RescoreError(f"{name}: an action log line of {a['item']} with turn {a.get('reply_to_turn')!r} and "
                               f"seq {a.get('seq')!r}; a caller turn of the call and a whole number expected")
    logs = {iid: X.read_log(run / "actions.jsonl", name, iid) for iid in items}
    return name, replies, logs


def read_overrides(path: Path, name: str, items: dict) -> list[dict]:
    """This run's overrides, checked, in file order."""
    if not path.is_file():
        raise RescoreError(f"overrides file missing: {path.name}")
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("overrides"), list):
        raise RescoreError("the overrides file holds no 'overrides' list")
    mine, seen = [], set()
    for o in doc["overrides"]:
        if not isinstance(o, dict) or not {"run", "rid", "decision", "answer", "reason", "by", "date"} <= set(o):
            raise RescoreError(f"an override without run, rid, decision, answer, reason, by and date: {o!r}")
        if o["run"] != name:
            continue
        iid, _, where = o["rid"].rpartition("--")
        if iid not in items:
            raise RescoreError(f"override {o['rid']}: no such item")
        # the plan's request ids exactly as rid_of spells them, so one request has one spelling ('--r01' or a turn in
        # another script's digits is refused, not read as '--r1'; Orient session 22, Q23 reader A)
        plan = C.judge_plan(items[iid])
        planned = {rid_of(iid, "reply", t): ds for t, ds in plan["replies"].items()}
        planned[rid_of(iid, "window", None)] = plan["window"]
        if o["rid"] not in planned:
            raise RescoreError(f"override {o['rid']}: not a request of the judge plan")
        asked = planned[o["rid"]]
        if o["decision"] not in asked:
            raise RescoreError(f"override {o['rid']}: {o['decision']} is not asked there")
        if not C.valid(o["decision"], o["answer"]):
            raise RescoreError(f"override {o['rid']} {o['decision']}: answer {o['answer']!r} not allowed")
        if (o["rid"], o["decision"]) in seen:
            raise RescoreError(f"override {o['rid']} {o['decision']}: given twice")
        seen.add((o["rid"], o["decision"]))
        mine.append(o)
    return mine


def apply_overrides(judge: dict, overrides: list[dict]) -> dict:
    """{item: judge} with each override's answer in place of the judge's (or added where the judge gave none)."""
    out = copy.deepcopy(judge)
    for o in overrides:
        iid, _, where = o["rid"].rpartition("--")
        j = out.setdefault(iid, {"replies": {}, "window": {}})
        if where == "w":
            j["window"][o["decision"]] = o["answer"]
        else:
            j["replies"].setdefault(int(where[1:]), {})[o["decision"]] = o["answer"]
    return out


# ------------------------------------------------------------------ scoring
def _call_result(sc: dict) -> dict:
    return {"verdicts": sc["verdicts"], "metrics": sc["metrics"], "unusable": sc["unusable"],
            "outside_plan": [[str(w), d] for w, d in sc["outside_plan"]]}


def _totals(items: dict, scored: dict) -> dict:
    metrics, rules, missed, pending = {}, {}, [], []
    for iid in sorted(items):
        r = scored[iid]
        for g in _groups(items[iid]):
            for m, v in r["metrics"].items():
                metrics.setdefault(g, {}).setdefault(m, Counter())[_value(v)] += 1
        for rule, v in r["verdicts"].items():
            rules.setdefault(rule, Counter())[v] += 1
        if r["metrics"].get("T1-CM") is True:
            missed.append(iid)
        if "pending" in r["verdicts"].values() or any(v is None or v == "pending" for v in r["metrics"].values()):
            pending.append(iid)
    return {"calls": dict(Counter(g for it in items.values() for g in _groups(it))),
            "metrics": {g: {m: dict(c) for m, c in ms.items()} for g, ms in metrics.items()},
            "rules": {rule: dict(c) for rule, c in rules.items()},
            "critical misses": missed, "calls with anything pending": pending}


def rescore(run: Path, overrides_file: Path | None = None) -> tuple[str, bytes]:
    """The run's name and the bytes of its re-scored result."""
    run = Path(run)
    overrides_file = Path(overrides_file) if overrides_file else run.parent / "overrides.json"
    items = CL.load_verified(CALLS)
    manifest = CL.load_manifest(CALLS)
    business_bytes = BUSINESS.read_bytes()
    business = json.loads(business_bytes.decode("utf-8"))
    name, _replies, logs = read_run(run, items)
    jdoc = json.loads((run / "judge_answers.json").read_text(encoding="utf-8"))
    unknown = sorted(set(jdoc.get("judge", {})) - set(items))
    if unknown:
        raise RescoreError(f"{name}: judge answers for items not in the 110: {unknown[:3]}")
    judge = load_judge(run)
    overrides = read_overrides(overrides_file, name, items)
    human = apply_overrides(judge, overrides)
    empty = {"replies": {}, "window": {}}
    per_call, cols = {}, {c: {} for c in COLUMNS}
    for iid in sorted(items):
        it = items[iid]
        for col, j in (("judge-only", judge), ("human-checked", human)):
            cols[col][iid] = C.score_call(it, logs[iid], business, j.get(iid, empty))
        per_call[iid] = {"rule_sets": it["rule_sets"],
                         "overrides": [f"{o['rid']} {o['decision']}" for o in overrides
                                       if o["rid"].rpartition("--")[0] == iid],
                         **{col: _call_result(cols[col][iid]) for col in COLUMNS}}
    differ = [iid for iid in sorted(items) if per_call[iid]["judge-only"] != per_call[iid]["human-checked"]]
    result = {
        "what": "re-score of one agent run (scorer/hvac_scorer/rescore.py, T4-8)",
        "run": name,
        "inputs": {**{f: sha_bytes((run / f).read_bytes()) for f in FILES},
                   "overrides (this run's, canonical JSON)": sha_bytes(dumps(overrides).encode("utf-8")),
                   "calls set_sha256": manifest["set_sha256"],
                   "inputs/spec/business.json": sha_bytes(business_bytes)},
        "scorer": {f"scorer/hvac_scorer/{m}": sha_bytes((PKG / m).read_bytes()) for m in MODULES},
        "judge": {"model": jdoc.get("model"), "status": jdoc.get("status")},
        "overrides": len(overrides),
        "calls where the columns differ": differ,
        "totals": {col: _totals(items, {i: _call_result(s) for i, s in cols[col].items()}) for col in COLUMNS},
        "calls": per_call,
    }
    return name, dumps(result).encode("utf-8")


def runs_with_results(root: Path = RUNS) -> list[Path]:
    return sorted(p for p in root.iterdir() if p.is_dir() and (p / "scores.json").is_file())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="T4-8: re-score saved agent runs and compare with the committed results")
    ap.add_argument("--run", action="append", type=Path, help="a run folder (default: every runs/ folder with a "
                                                               "scores.json)")
    ap.add_argument("--overrides", type=Path, help="the overrides file (default: overrides.json beside the run)")
    ap.add_argument("--out", type=Path, help="also write each new result to <out>/<run>.scores.json")
    ap.add_argument("--write", action="store_true", help="write each new result as the run's scores.json")
    a = ap.parse_args(argv)
    here = (platform.python_implementation(), platform.python_version())
    print(f"python {here[1]} ({here[0]}); "
          f"site imported: {'site' in sys.modules}; isolated: {bool(sys.flags.isolated)}")
    if here != RECORDED_PYTHON:
        print(f"warning: the committed results were made with {RECORDED_PYTHON[0]} {RECORDED_PYTHON[1]}; this is "
              f"{here[0]} {here[1]}. Running anyway: the hash comparison decides whether the rerun matches.")
    folders = a.run or runs_with_results()
    if not folders:
        print("refused: no run folder holds a scores.json")
        return 2
    all_equal = True
    for run in folders:
        try:
            name, data = rescore(run, a.overrides)
        except (RescoreError, CL.ManifestMismatch, OSError, ValueError, KeyError) as e:
            print(f"refused: {Path(run).name}: {type(e).__name__}: {e}")
            return 2
        new = sha_bytes(data)
        committed = Path(run) / "scores.json"
        old = sha_bytes(committed.read_bytes()) if committed.is_file() else None
        if a.out:
            a.out.mkdir(parents=True, exist_ok=True)
            (a.out / f"{name}.scores.json").write_bytes(data)
        if a.write:
            committed.write_bytes(data)
            print(f"written: {name}: scores.json sha256 {new} (was {old})")
            continue
        equal = old == new
        all_equal &= equal
        print(f"result: {name}: re-scored sha256 {new}; committed {old}; equal: {equal}")
    return 0 if all_equal else 1


if __name__ == "__main__":
    sys.exit(main())
