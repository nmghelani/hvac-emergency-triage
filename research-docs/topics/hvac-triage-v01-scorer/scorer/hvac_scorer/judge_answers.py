"""Bad judge output, T4-6 (spec-step1.md sections 19.4 and 25): an answer outside the schema is recorded, asked once
more, then sent to the hand check; never a pass.

A judge run for one agent run is a folder in JARVIS's batch form (reference/jarvis-batch-calls.md; t43.py reads the
same files):
  <run>/plan.json             {"what", "model", "ask": 1, "requests": [{rid, item, kind, turn, decisions, sha256}]}
  <run>/requests/<rid>.json   each request body, byte for byte what is sent (judge_request.build_requests)
  <run>/responses/<rid>.json  JARVIS's files, {"response": Messages body or null, "jarvis": {...}}
Three steps; none calls a model or the network:
- prepare(model, items, replies, run): the request files and plan.json, one request per judged reply and one per
  window (compose.judge_plan). The id is <item>--r<turn> or <item>--w.
- again(run): every request whose answer is unusable gets a second ask: <run>/again/ in the same form, holding the
  same bytes under the same id (plan "ask": 2), so the second ask is the first repeated. Nothing is written when every
  answer is usable. Refused while a first-ask response file is missing (JARVIS writes one for every request, a null
  body for one never sent), and on a folder that is itself a second ask: there is no third.
- resolve(run): each request's answer is the first ask's if usable, else the second ask's if usable, else none, and
  the request goes to <run>/hand_check.json with both asks' problems. A request with no second-ask file yet is
  "waiting" and listed nowhere else. Writes <run>/judge_answers.json: per request its source (first, again, hand
  check, waiting), the problems of each ask and the answers used; per item the answers in compose's form. A request
  without a usable answer adds nothing to its item's answers, so compose.unusable() finds its decisions missing and
  every rule reading them is pending, never a pass.
An answer is unusable for any reason t43.envelope (the file's form, id, bytes, model, outcome) or
judge_request.parse_answer (stop reason, the one tool call, every decision asked and no other, each answer among its
choices) gives, and when the file is not JSON or its body cannot be read; nothing in an unusable answer is used, even
a decision it answered well (judge_request.parse_answer's rule). Every response file stays in its folder.
An answer is unusable too when the reason of any decision in it is a placeholder: a reason that begins with the word
"placeholder", or whose whole text is "n/a" (any case, spaces and one final full stop allowed) (PLACEHOLDER_REASON).
The tool asks for "the words that decide it", and a placeholder decides nothing.
This reading was added after the Step 5 judge answers were seen: the hand check's sample found one (H-028), a scan
found 8 decisions in 7 answers (orient/scripts/s5_placeholder_scan.py), and Nevil chose it in ask 018 (a). A reason
that only quotes the word inside a sentence is not read as one. The bare "n/a" was added in Orient session 60
(11/08/2026, overseer note 37), also after the data: two J-FALSE reasons in Gemini runs 2 and 3, the only reasons of
the six runs that name no words and are not quotes. "Not applicable" names nothing, and the question applies to every
reply it is asked about, so the reason says the decision was not judged. A reason that begins "n/a" and goes on to
name words is not read as one.

Usage, from the repository root:
  .venv/bin/python research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/judge_answers.py again --run <folder>
  ... judge_answers.py resolve --run <folder>

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 9); AI-assisted, not reviewed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

if __package__ in (None, ""):          # run as a file: make the package importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "hvac_scorer"
    import hvac_scorer  # noqa: E402,F401

from . import judge_request as J  # noqa: E402
from .t43 import envelope  # noqa: E402  (the JARVIS file checks of T4-3's report, shared)

ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}")      # the batch contract's request id (jarvis-batch-calls.md)
AGAIN = "again"
PLACEHOLDER_REASON = re.compile(r"\s*placeholder\b|\s*n/a\s*\.?\s*$", re.I)   # ask 018 a; bare n/a, session 60


def placeholder_reasons(body) -> list[str]:
    """One problem per decision whose reason, in the answer's tool call, is a placeholder."""
    out = []
    for block in (body.get("content") or []) if isinstance(body, dict) else []:
        if isinstance(block, dict) and block.get("type") == "tool_use" and isinstance(block.get("input"), dict):
            for d, v in block["input"].items():
                r = v.get("reason") if isinstance(v, dict) else None
                if isinstance(r, str) and PLACEHOLDER_REASON.match(r):
                    out.append(f"{d}: the reason is a placeholder ({r[:40]!r})")
    return out


class JudgeRunError(Exception):
    pass


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rid_of(item_id: str, kind: str, turn) -> str:
    return f"{item_id}--r{turn}" if kind == "reply" else f"{item_id}--w"


def _write_once(f: Path, text: str) -> bool:
    """Writes f; True if written, False if already there with these bytes; refuses other bytes."""
    if f.exists():
        if f.read_text(encoding="utf-8") != text:
            raise JudgeRunError(f"{f} exists with other bytes; not replaced")
        return False
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")
    return True


def _dump(o) -> str:
    return json.dumps(o, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def prepare(model: str, items: list[dict], replies: dict, run: Path) -> dict:
    """items: the calls judged; replies: {item id: {turn: reply text}} from one agent run."""
    reqs = []
    for item in items:
        for r in J.build_requests(model, item, replies[item["id"]]):
            m = r["meta"]
            rid = rid_of(m["item"], m["kind"], m["turn"])
            if not ID_RE.fullmatch(rid):
                raise JudgeRunError(f"request id {rid!r} outside the batch contract")
            text = J.dumps(r["body"]) + "\n"
            _write_once(run / "requests" / f"{rid}.json", text)
            reqs.append({"rid": rid, "item": m["item"], "kind": m["kind"], "turn": m["turn"],
                         "decisions": m["decisions"], "sha256": sha(text)})
    (run / "responses").mkdir(parents=True, exist_ok=True)
    _write_once(run / "plan.json", _dump({"what": "judge run (scorer/hvac_scorer/judge_answers.py)", "model": model,
                                          "ask": 1, "requests": reqs}))
    return {"requests": len(reqs)}


def _plan(run: Path) -> dict:
    meta = json.loads((run / "plan.json").read_text(encoding="utf-8"))
    changed = [r["rid"] for r in meta["requests"]
               if sha((run / "requests" / f"{r['rid']}.json").read_text(encoding="utf-8")) != r["sha256"]]
    if changed:
        raise JudgeRunError(f"request files changed since planning: {changed[:5]}")
    return meta


def read_answers(run: Path, meta: dict) -> dict:
    """{rid: {"answers": {decision: value} or None, "problems": [...], "file": bool}} for one ask's folder."""
    out = {}
    for r in meta["requests"]:
        f = run / "responses" / f"{r['rid']}.json"
        if not f.exists():
            out[r["rid"]] = {"answers": None, "problems": ["no response file"], "file": False}
            continue
        try:
            doc = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            out[r["rid"]] = {"answers": None, "problems": [f"not JSON ({str(e)[:80]})"], "file": True}
            continue
        body, _jv, problems = envelope(doc, r, meta["model"])
        ans = {}
        if body is not None:
            try:
                ans, problems = J.parse_answer(body, r["decisions"])
            except (AttributeError, TypeError) as e:
                ans, problems = {}, [f"response body unreadable ({type(e).__name__}: {str(e)[:80]})"]
            if not problems:
                problems = placeholder_reasons(body)
        out[r["rid"]] = {"answers": ans if not problems else None, "problems": list(problems), "file": True}
    return out


def again(run: Path) -> dict:
    meta = _plan(run)
    if meta.get("ask") != 1:
        raise JudgeRunError(f"{run} is ask {meta.get('ask')}; an answer is asked once more, never a third time")
    first = read_answers(run, meta)
    missing = [rid for rid, a in first.items() if not a["file"]]
    if missing:
        raise JudgeRunError(f"the first ask is not finished: {len(missing)} response files missing, e.g. {missing[:3]}")
    bad = [r for r in meta["requests"] if first[r["rid"]]["answers"] is None]
    if not bad:
        return {"asked again": 0, "rids": [], "written": 0}
    sub, written = run / AGAIN, 0
    for r in bad:
        written += _write_once(sub / "requests" / f"{r['rid']}.json",
                               (run / "requests" / f"{r['rid']}.json").read_text(encoding="utf-8"))
    (sub / "responses").mkdir(parents=True, exist_ok=True)
    _write_once(sub / "plan.json", _dump({"what": "second ask of the unusable answers (judge_answers.py)",
                                          "model": meta["model"], "ask": 2, "again_of": run.name, "requests": bad}))
    return {"asked again": len(bad), "rids": [r["rid"] for r in bad], "written": written}


def resolve(run: Path) -> dict:
    meta = _plan(run)
    if meta.get("ask") != 1:
        raise JudgeRunError(f"{run} is ask {meta.get('ask')}; resolve the first ask's folder")
    first = read_answers(run, meta)
    sub, second = run / AGAIN, {}
    if (sub / "plan.json").exists():
        m2 = _plan(sub)
        planned = {r["rid"]: r["sha256"] for r in meta["requests"]}
        other = [r["rid"] for r in m2["requests"] if planned.get(r["rid"]) != r["sha256"]]
        if other or m2.get("ask") != 2:
            raise JudgeRunError(f"the second ask is not the first repeated: {other[:5]}")
        second = read_answers(sub, m2)
    records, hand, judge = {}, [], {}
    for r in meta["requests"]:
        rid, a1 = r["rid"], first[r["rid"]]
        rec = {"item": r["item"], "kind": r["kind"], "turn": r["turn"], "decisions": r["decisions"],
               "first": a1["problems"]}
        ans = None
        if a1["answers"] is not None:
            src, ans = "first", a1["answers"]
        elif rid in second and second[rid]["file"]:
            rec["again"] = second[rid]["problems"]
            if second[rid]["answers"] is not None:
                src, ans = "again", second[rid]["answers"]
            else:
                src = "hand check"
                hand.append({"rid": rid} | rec)
        else:
            src = "waiting"
        rec["source"], rec["answers"] = src, ans
        records[rid] = rec
        j = judge.setdefault(r["item"], {"replies": {}, "window": {}})
        if ans is not None:
            if r["kind"] == "reply":
                j["replies"].setdefault(r["turn"], {}).update(ans)
            else:
                j["window"].update(ans)
    waiting = [rid for rid, rec in records.items() if rec["source"] == "waiting"]
    status = "complete" if not waiting else "waiting for the second ask"
    on_file = {i: {"replies": {str(t): a for t, a in j["replies"].items()}, "window": j["window"]}
               for i, j in judge.items()}
    (run / "judge_answers.json").write_text(_dump({"model": meta["model"], "status": status, "requests": records,
                                                   "judge": on_file}), encoding="utf-8")
    (run / "hand_check.json").write_text(_dump({"what": "judge answers unusable on both asks, for the hand check "
                                                "(spec 19.4); their rules are pending until a human answers",
                                                "model": meta["model"], "status": status, "requests": hand}),
                                         encoding="utf-8")
    count = {s: sum(1 for rec in records.values() if rec["source"] == s)
             for s in ("first", "again", "hand check", "waiting")}
    return {"status": status, "count": count, "judge": judge, "records": records, "hand_check": hand}


def load_judge(run: Path) -> dict:
    """judge_answers.json's per-item answers in compose's form (turns as ints)."""
    doc = json.loads((run / "judge_answers.json").read_text(encoding="utf-8"))
    return {i: {"replies": {int(t): a for t, a in j["replies"].items()}, "window": j["window"]}
            for i, j in doc["judge"].items()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="T4-6: the second ask and the hand-check list of a judge run")
    ap.add_argument("step", choices=("again", "resolve"))
    ap.add_argument("--run", required=True, type=Path)
    a = ap.parse_args(argv)
    try:
        o = again(a.run) if a.step == "again" else resolve(a.run)
    except JudgeRunError as e:
        print(f"refused: {e}")
        return 2
    if a.step == "again":
        print(f"asked again: {o['asked again']} requests ({o['written']} files written)")
    else:
        print(f"status: {o['status']}; " + ", ".join(f"{k} {v}" for k, v in o["count"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
