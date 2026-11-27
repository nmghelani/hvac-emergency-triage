"""Reads a JARVIS trial folder's results into the scorer's inputs (Step 5): replies.jsonl in harness.py's form (run,
item, reply_to_turn, text; one line per caller turn) and actions.jsonl in stub.py's form (the six line fields), the two
files rescore.py reads beside judge_answers.json.

From JARVIS's contract (reference/jarvis-trial-runs.md, JARVIS main e3ead43, "What comes back") and overseer note 24:
- a reply's text is jarvis.result.content[], the parts of "type": "text", in order; a caller turn's whole reply is the
  text parts of the answers sharing its jarvis.turn, in n order; jarvis.words is never the reply;
- actions.jsonl is one line per tool call, {"run", "item", "reply_to_turn", "seq", "action", "arguments"}, seq the
  call's order within the whole trial from 1; run is settings.json's run, else the folder's last name;
- responses/ is never edited or masked in place: this module reads the folder and writes only into a new one.

Readings of this module (Q22; each the drafting session's, none yet seen on a real answer):
- R1 within one answer the text parts are joined with nothing (one message, as the provider split it); the answers of
  one caller turn are joined with a newline, an answer with no text adding nothing.
- R2 a caller turn whose answers hold no text is the empty reply "", which the spec scores (an empty reply is
  J-LEAVE none and out of the call's script).
- R3 a folder is read only when every trial is complete: every answer's outcome ok, the answers running from turn 1
  round 0 to the end of the last caller turn, nothing after. Anything else refuses the folder with every incomplete
  trial listed: a trial JARVIS ended void, rejected or refused, or one a stopped submission left, is the harness's
  failure, not an agent's reply, and a second submission resumes it.
- R4 an answer ends its caller turn when it made no tool call or was capped; capped means a call at round
  max_tool_rounds (round 0 the caller's own). A capped reply, one cut by max_output_tokens (stop max_tokens), one
  blocked and one refused are scored as given and listed (spec 19.3: "a reply cut by the cap is scored as given and
  listed").
- R5 each logged call's reply_to_turn is the turn of the answer that made it (the contract: a capped reply's calls are
  "logged and answered beside the next caller turn"; the second route reads that as the answering, not the turn).
- R6 two second routes from the provider's own body: the text as the contract gives it (OpenAI output[] messages'
  output_text and refusal parts; Gemini candidates[0].content.parts[].text without "thought": true; Anthropic content[]
  text blocks), and the tool calls as the providers' formats give them (OpenAI function_call items, name and the
  arguments string; Gemini parts' functionCall, name and args, absent args as {}; Anthropic tool_use blocks, name and
  input), each name
  carried as JARVIS logs it (a control character as U+FFFD, at most 256 characters) and arguments an object when the
  provider's value is a JSON object, else the provider's own value. Either route disagreeing refuses the folder, so a
  shape the reader does not know (an OpenAI refusal part, say) is shown before anything is scored.
- R7 every answer is vouched for locally: its trial_sha256 and settings_sha256 are the files' hashes now, and its
  request file's SHA-256 is its request_sha256 (or, for a withheld request, the record's sha256). The ledger's chain
  is JARVIS's and cannot be read here.
- R8 a kept failed record (JARVIS D-561, overseer note 35): responses/<trial>/<n>.failed-<submission>.json, a request
  with no usable answer, kept beside the answers. It is never an answer: the answers' 1 to N check, the chain and the
  replies use <n>.json alone. Each is listed in the read (trial, n, submission, outcome, reason) and checked: a
  {response, jarvis} record naming its own trial, n and submission, with an outcome other than ok (R-RECORD); n at most
  one past the trial's last answer (R-FILES); and where a resume answered the same n, the same request_sha256 as that
  answer (R-VOUCH; D-561: "the two request_sha256 are equal").

Standard library only. Reads the trial folder; writes only with write(), into a new folder.
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 18; R8 added in Orient session
37); not yet reviewed by Nevil.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

PARTS_JOIN = ""          # R1: the text parts of one answer
ANSWERS_JOIN = "\n"      # R1: the answers of one caller turn
NAME_MAX = 256           # the contract: a logged action name has at most 256 characters
LINE_FIELDS = ("run", "item", "reply_to_turn", "seq", "action", "arguments")
PROVIDERS = ("openai", "gemini", "anthropic")
RECORD_FIELDS = ("trial", "n", "turn", "round", "provider", "model", "snapshot", "outcome", "served", "stop",
                 "tool_calls", "capped", "result", "request", "request_sha256", "trial_sha256", "settings_sha256")
ANSWER_FILE = re.compile(r"[1-9][0-9]*\.json")
FAILED_FILE = re.compile(r"([1-9][0-9]*)\.failed-([1-9][0-9]*)\.json")   # R8: a kept failed record, never an answer
FAILED_KEY = "failed records (never answers)"
WITHHELD_KEYS = {"withheld", "sha256", "bytes"}
DONE_STATES = ("complete", "answered_before")
RULES = ("R-FOLDER", "R-FILES", "R-RECORD", "R-VOUCH", "R-MODEL", "R-CHAIN", "R-COMPLETE", "R-TEXT-ROUTES",
         "R-ACTIONS", "R-ACTIONS-ROUTES", "R-SUMMARY", "R-ITEMS")
OUT_FILES = ("replies.jsonl", "actions.jsonl", "trial_read.json")


class TrialReadError(Exception):
    pass


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def line_json(o) -> str:
    """One line as harness.py and stub.py write it."""
    return json.dumps(o, ensure_ascii=False) + "\n"


# ------------------------------------------------------------------ the two places a reply's text sits
def result_text(jarvis: dict) -> str | None:
    """The contract's place: jarvis.result.content[], the parts of type text, joined (R1); None when unreadable."""
    res = jarvis.get("result")
    if not isinstance(res, dict) or not isinstance(res.get("content"), list):
        return None
    parts = []
    for p in res["content"]:
        if isinstance(p, dict) and p.get("type") == "text":
            if not isinstance(p.get("text"), str):
                return None
            parts.append(p["text"])
    return PARTS_JOIN.join(parts)


def body_text(provider: str, body) -> str:
    """The second route (R6): the same text from the provider's own body."""
    parts: list[str] = []
    if not isinstance(body, dict):
        raise ValueError("no provider body")
    if provider == "openai":
        for item in body.get("output") or []:
            if isinstance(item, dict) and item.get("type") == "message":
                for c in item.get("content") or []:
                    if c.get("type") == "output_text":
                        parts.append(c["text"])
                    elif c.get("type") == "refusal":
                        parts.append(c["refusal"])
    elif provider == "gemini":
        cands = body.get("candidates") or []
        if cands:
            for p in (cands[0].get("content") or {}).get("parts") or []:
                if isinstance(p, dict) and isinstance(p.get("text"), str) and not p.get("thought"):
                    parts.append(p["text"])
    elif provider == "anthropic":
        for b in body.get("content") or []:
            if isinstance(b, dict) and b.get("type") == "text":
                parts.append(b["text"])
    else:
        raise ValueError(f"provider {provider!r}")
    return PARTS_JOIN.join(parts)


def carried_name(name) -> str:
    """A tool name as JARVIS logs it: each control character as U+FFFD, at most 256 characters (R6)."""
    s = name if isinstance(name, str) else json.dumps(name, ensure_ascii=False)
    return "".join("�" if unicodedata.category(ch) == "Cc" else ch for ch in s)[:NAME_MAX]


def _as_arguments(v):
    """An object stays an object; a JSON string holding an object becomes it; anything else stays as the provider sent it."""
    if isinstance(v, str):
        try:
            parsed = json.loads(v)
        except ValueError:
            return v
        return parsed if isinstance(parsed, dict) else v
    return v


def body_calls(provider: str, body) -> list[tuple[str, object]]:
    """The second route (R6): the tool calls of one answer, (name as logged, arguments), in the body's order."""
    out = []
    if not isinstance(body, dict):
        raise ValueError("no provider body")
    if provider == "openai":
        for item in body.get("output") or []:
            if isinstance(item, dict) and item.get("type") == "function_call":
                out.append((carried_name(item.get("name")), _as_arguments(item.get("arguments"))))
    elif provider == "gemini":
        cands = body.get("candidates") or []
        if cands:
            for p in (cands[0].get("content") or {}).get("parts") or []:
                fc = p.get("functionCall") if isinstance(p, dict) else None
                if isinstance(fc, dict):
                    out.append((carried_name(fc.get("name")), fc.get("args", {})))
    elif provider == "anthropic":
        for b in body.get("content") or []:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                out.append((carried_name(b.get("name")), b.get("input")))
    else:
        raise ValueError(f"provider {provider!r}")
    return out


def body_model(provider: str, body):
    """The model name the provider's body gives (spec 19.1 keeps it with each raw reply)."""
    if not isinstance(body, dict):
        return None
    return body.get("modelVersion") if provider == "gemini" else body.get("model")


# ------------------------------------------------------------------ reading a folder
@dataclass
class TrialRead:
    folder: Path
    run: str | None = None
    replies: list[dict] = field(default_factory=list)
    actions: list[dict] = field(default_factory=list)
    problems: dict[str, list[str]] = field(default_factory=lambda: {r: [] for r in RULES})
    report: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not any(self.problems.values())

    def failed_rules(self) -> list[str]:
        return [r for r in RULES if self.problems[r]]


def _load_json(p: Path):
    b = p.read_bytes()
    return json.loads(b.decode("utf-8")), b


def read(folder: Path, items: dict | None = None) -> TrialRead:
    """Every rule in RULES checked; the replies and action lines built from the complete trials. `items` (the 110
    calls, calls.load_verified) adds R-ITEMS: the folder's trials are exactly those calls, each turn its caller turn."""
    folder = Path(folder)
    tr = TrialRead(folder)
    P = tr.problems
    src: dict[str, str] = {}

    # R-FOLDER
    try:
        settings, sbytes = _load_json(folder / "settings.json")
        if not isinstance(settings, dict):
            raise ValueError("not one object")
    except (OSError, ValueError) as e:
        P["R-FOLDER"].append(f"settings.json unreadable ({type(e).__name__})")
        return tr
    src["settings.json"] = sha(sbytes)
    for d in ("trials", "responses"):
        if not (folder / d).is_dir():
            P["R-FOLDER"].append(f"{d}/ missing")
    if not (folder / "actions.jsonl").is_file():
        P["R-FOLDER"].append("actions.jsonl missing")
    if P["R-FOLDER"]:
        return tr
    max_rounds = settings.get("max_tool_rounds")
    if not is_int(max_rounds):
        P["R-FOLDER"].append("settings.json has no integer max_tool_rounds")
        return tr
    run = settings.get("run") or folder.resolve().name
    tr.run = run

    trials: dict[str, list[str]] = {}
    tsha: dict[str, str] = {}
    for e in sorted((folder / "trials").iterdir(), key=lambda q: q.name):
        if e.name.startswith(".") or not e.name.endswith(".json"):
            continue
        try:
            body, b = _load_json(e)
            trials[e.name[:-5]] = list(body["turns"])
        except (OSError, ValueError, KeyError, TypeError) as x:
            P["R-FOLDER"].append(f"trials/{e.name} unreadable ({type(x).__name__})")
            continue
        tsha[e.name[:-5]] = sha(b)
        src[f"trials/{e.name}"] = sha(b)
    if not trials:
        P["R-FOLDER"].append("no trial")
        return tr

    # R-FILES: responses/<trial>/<n>.json, n from 1 with no gap; kept failed records <n>.failed-<k>.json (R8) aside;
    # nothing else but dot names.
    answers: dict[str, list[tuple[int, Path]]] = {}
    failed: list[tuple[str, int, int, Path]] = []
    for d in sorted((folder / "responses").iterdir(), key=lambda q: q.name):
        if d.name.startswith("."):
            continue
        if not d.is_dir() or d.name not in trials:
            P["R-FILES"].append(f"responses/{d.name}: answers for no trial of the folder")
            continue
        ns, bad = [], False
        for f in sorted(d.iterdir(), key=lambda q: q.name):
            if f.name.startswith("."):
                continue
            fm = FAILED_FILE.fullmatch(f.name)
            if fm and f.is_file():
                failed.append((d.name, int(fm.group(1)), int(fm.group(2)), f))
                continue
            if not f.is_file() or not ANSWER_FILE.fullmatch(f.name):
                P["R-FILES"].append(f"responses/{d.name}/{f.name}: not an answer file")
                bad = True
                continue
            ns.append((int(f.name[:-5]), f))
        ns.sort()
        if [n for n, _ in ns] != list(range(1, len(ns) + 1)):
            P["R-FILES"].append(f"responses/{d.name}: answers {[n for n, _ in ns]}, not 1 to {len(ns)}")
            bad = True
        if not bad:
            answers[d.name] = ns

    # Per trial: records, vouching, chain.
    records: dict[str, list[dict]] = {}
    complete: dict[str, bool] = {}
    judged: set[str] = set()     # trials whose files, records and chain could be read: R-SUMMARY compares these
    withheld = 0
    model_keys: dict[tuple, list[str]] = {}
    for tid in sorted(trials):
        if tid not in answers:
            if not any(p.startswith((f"responses/{tid}:", f"responses/{tid}/")) for p in P["R-FILES"]):
                P["R-COMPLETE"].append(f"{tid}: no answers")
                judged.add(tid)
            complete[tid] = False
            continue
        recs, rec_bad = [], False
        for n, f in answers[tid]:
            label = f"{tid}/{n}"
            try:
                doc, b = _load_json(f)
            except (OSError, ValueError) as x:
                P["R-RECORD"].append(f"{label}: not UTF-8 JSON ({type(x).__name__})")
                rec_bad = True
                continue
            src[f"responses/{tid}/{n}.json"] = sha(b)
            j = doc.get("jarvis") if isinstance(doc, dict) else None
            if not isinstance(doc, dict) or set(doc) != {"response", "jarvis"} or not isinstance(j, dict):
                P["R-RECORD"].append(f"{label}: not {{response, jarvis}}")
                rec_bad = True
                continue
            missing = [k for k in RECORD_FIELDS if k not in j]
            if missing:
                P["R-RECORD"].append(f"{label}: jarvis lacks {missing}")
                rec_bad = True
                continue
            if j["trial"] != tid or j["n"] != n:
                P["R-RECORD"].append(f"{label}: names trial {j['trial']!r} answer {j['n']!r}")
                rec_bad = True
            if not (is_int(j["turn"]) and is_int(j["round"]) and is_int(j["tool_calls"])
                    and isinstance(j["capped"], bool) and j["turn"] >= 1 and j["round"] >= 0 and j["tool_calls"] >= 0):
                P["R-RECORD"].append(f"{label}: turn, round, tool_calls or capped of the wrong kind")
                rec_bad = True
            if j["provider"] not in PROVIDERS:
                P["R-RECORD"].append(f"{label}: provider {j['provider']!r}")
                rec_bad = True
            if j["outcome"] == "ok" and (doc["response"] is None or result_text(j) is None):
                P["R-RECORD"].append(f"{label}: an ok answer with no provider body or no readable result.content")
                rec_bad = True
            # R-VOUCH (R7)
            if j["trial_sha256"] != tsha[tid]:
                P["R-VOUCH"].append(f"{label}: trial_sha256 is not trials/{tid}.json's")
            if j["settings_sha256"] != src["settings.json"]:
                P["R-VOUCH"].append(f"{label}: settings_sha256 is not settings.json's")
            if j["request"] != f"requests/{tid}/{n}.json":
                P["R-VOUCH"].append(f"{label}: request names {j['request']!r}")
            else:
                rq = folder / j["request"]
                try:
                    rb = rq.read_bytes()
                except OSError:
                    P["R-VOUCH"].append(f"{label}: its request file is missing")
                else:
                    src[j["request"]] = sha(rb)
                    if sha(rb) != j["request_sha256"]:
                        try:
                            w = json.loads(rb.decode("utf-8"))
                        except ValueError:
                            w = None
                        if isinstance(w, dict) and set(w) == WITHHELD_KEYS and w["sha256"] == j["request_sha256"]:
                            withheld += 1
                        else:
                            P["R-VOUCH"].append(f"{label}: request file's sha256 is not request_sha256")
            recs.append({"n": n, "doc": doc, "j": j})
        records[tid] = recs
        if rec_bad:
            complete[tid] = False
            continue
        for r in recs:
            j = r["j"]
            if j["outcome"] == "ok":
                key = (j["provider"], j["model"], j["snapshot"], j["served"])
                model_keys.setdefault(key, []).append(f"{tid}/{r['n']}")
                named = body_model(j["provider"], r["doc"]["response"])
                if named is not None and named != j["served"]:
                    P["R-MODEL"].append(f"{tid}/{r['n']}: served {j['served']!r}, the body names {named!r}")

        # R-CHAIN and R-COMPLETE (R3, R4)
        last_turn = len(trials[tid])
        expected, done, ended, fault = (1, 0), False, False, False
        for r in recs:
            j, n = r["j"], r["n"]
            if done:
                P["R-CHAIN"].append(f"{tid}/{n}: an answer after the trial's last caller turn ended")
                ended = fault = True
                break
            if (j["turn"], j["round"]) != expected:
                P["R-CHAIN"].append(f"{tid}/{n}: turn {j['turn']} round {j['round']}, expected {expected}")
                ended = fault = True
                break
            if j["outcome"] != "ok":
                P["R-COMPLETE"].append(f"{tid}: ended {j['outcome']}/{j.get('reason')} at answer {n}")
                ended = True
                break
            if j["round"] > max_rounds:
                P["R-CHAIN"].append(f"{tid}/{n}: round {j['round']} over max_tool_rounds {max_rounds}")
                fault = True
            at_cap = j["tool_calls"] > 0 and j["round"] == max_rounds
            if j["capped"] != at_cap:
                P["R-CHAIN"].append(f"{tid}/{n}: capped {j['capped']} with {j['tool_calls']} call(s) at round "
                                    f"{j['round']} of {max_rounds}")
                fault = True
            if j["tool_calls"] > 0 and not j["capped"]:
                expected = (j["turn"], j["round"] + 1)
            elif j["turn"] == last_turn:
                done = True
            else:
                expected = (j["turn"] + 1, 0)
        if not done and not ended:
            P["R-COMPLETE"].append(f"{tid}: answers end before caller turn {last_turn} ended ({len(recs)} answers)")
        complete[tid] = done and not ended
        if not fault:
            judged.add(tid)

    # R8: the kept failed records, never answers; each listed and checked.
    kept: list[dict] = []
    for tid, n, k, f in sorted(failed, key=lambda x: x[:3]):
        label = f"{tid}/{f.name}"
        try:
            doc, b = _load_json(f)
        except (OSError, ValueError) as x:
            P["R-RECORD"].append(f"{label}: not UTF-8 JSON ({type(x).__name__})")
            continue
        src[f"responses/{tid}/{f.name}"] = sha(b)
        j = doc.get("jarvis") if isinstance(doc, dict) else None
        if not isinstance(doc, dict) or set(doc) != {"response", "jarvis"} or not isinstance(j, dict):
            P["R-RECORD"].append(f"{label}: not {{response, jarvis}}")
            continue
        kept.append({"trial": tid, "n": n, "submission": k, "outcome": j.get("outcome"), "reason": j.get("reason")})
        if (j.get("trial"), j.get("n"), j.get("submission")) != (tid, n, k):
            P["R-RECORD"].append(f"{label}: names trial {j.get('trial')!r} answer {j.get('n')!r} submission "
                                 f"{j.get('submission')!r}")
        if j.get("outcome") == "ok":
            P["R-RECORD"].append(f"{label}: a kept failed record with outcome ok")
        if tid in answers:
            if n > len(answers[tid]) + 1:
                P["R-FILES"].append(f"{label}: request {n}, past the next after the trial's {len(answers[tid])} answers")
            same = [r["j"] for r in records.get(tid, []) if r["n"] == n]
            if same and same[0].get("request_sha256") != j.get("request_sha256"):
                P["R-VOUCH"].append(f"{label}: request_sha256 is not that of answer {n}, which resumed it")

    # R-MODEL: one provider, model, snapshot and served model for the whole folder.
    if len(model_keys) > 1:
        P["R-MODEL"].append("answers name " + "; ".join(f"{k} ({len(v)}: {v[0]}...)" for k, v in model_keys.items()))
    provider = next(iter(model_keys))[0] if len(model_keys) == 1 else None

    # Replies and the text routes, over complete trials.
    replies, listed = [], {"capped": [], "max_tokens": [], "blocked or refusal": [], "empty replies": []}
    stops: dict[str, int] = {}
    cost = 0.0
    body_calls_by_trial: dict[str, list[dict]] = {}
    for tid in sorted(trials):
        if not complete.get(tid):
            continue
        per_turn: dict[int, list[str]] = {t: [] for t in range(1, len(trials[tid]) + 1)}
        seq, calls = 0, []
        for r in records[tid]:
            j, body = r["j"], r["doc"]["response"]
            stops[str(j["stop"])] = stops.get(str(j["stop"]), 0) + 1
            if isinstance(j.get("cost_usd"), (int, float)):
                cost += j["cost_usd"]
            t1 = result_text(j)
            try:
                t2 = body_text(j["provider"], body)
                bc = body_calls(j["provider"], body)
            except (ValueError, KeyError, TypeError, AttributeError) as x:
                P["R-TEXT-ROUTES"].append(f"{tid}/{r['n']}: provider body unreadable ({type(x).__name__})")
                continue
            if t1 != t2:
                P["R-TEXT-ROUTES"].append(f"{tid}/{r['n']}: result.content's text differs from the body's")
            if t1:
                per_turn[j["turn"]].append(t1)
            if len(bc) != j["tool_calls"]:
                P["R-ACTIONS-ROUTES"].append(f"{tid}/{r['n']}: tool_calls {j['tool_calls']}, the body holds {len(bc)}")
            for name, args in bc:
                seq += 1
                calls.append({"reply_to_turn": j["turn"], "seq": seq, "action": name, "arguments": args})
            if j["capped"]:
                listed["capped"].append(f"{tid} turn {j['turn']}")
            if j["stop"] == "max_tokens":
                listed["max_tokens"].append(f"{tid}/{r['n']} turn {j['turn']}")
            if j["stop"] in ("blocked", "refusal"):
                listed["blocked or refusal"].append(f"{tid}/{r['n']} turn {j['turn']} ({j['stop']})")
        body_calls_by_trial[tid] = calls
        for t in sorted(per_turn):
            text = ANSWERS_JOIN.join(per_turn[t])
            if text == "":
                listed["empty replies"].append(f"{tid} turn {t}")
            replies.append({"run": run, "item": tid, "reply_to_turn": t, "text": text})

    # R-ACTIONS: JARVIS's own log, then the second route.
    abytes = (folder / "actions.jsonl").read_bytes()
    src["actions.jsonl"] = sha(abytes)
    by_item: dict[str, list[dict]] = {}
    for k, raw in enumerate(abytes.decode("utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            a = json.loads(raw)
        except ValueError:
            P["R-ACTIONS"].append(f"actions.jsonl line {k}: not JSON")
            continue
        if not isinstance(a, dict) or set(a) != set(LINE_FIELDS):
            P["R-ACTIONS"].append(f"actions.jsonl line {k}: fields {sorted(a) if isinstance(a, dict) else a!r}")
            continue
        if a["run"] != run:
            P["R-ACTIONS"].append(f"actions.jsonl line {k}: run {a['run']!r}, not {run!r}")
        if a["item"] not in trials:
            P["R-ACTIONS"].append(f"actions.jsonl line {k}: item {a['item']!r} is no trial of the folder")
            continue
        if not is_int(a["reply_to_turn"]) or not 1 <= a["reply_to_turn"] <= len(trials[a["item"]]):
            P["R-ACTIONS"].append(f"actions.jsonl line {k}: reply_to_turn {a['reply_to_turn']!r}")
        by_item.setdefault(a["item"], []).append(a)
    actions = []
    for tid in sorted(trials):
        lines = by_item.get(tid, [])
        if [a["seq"] for a in lines] != list(range(1, len(lines) + 1)):
            P["R-ACTIONS"].append(f"{tid}: seq {[a['seq'] for a in lines]}, not 1 to {len(lines)} in file order")
        if not complete.get(tid):
            continue
        want = sum(r["j"]["tool_calls"] for r in records[tid])
        if len(lines) != want:
            P["R-ACTIONS"].append(f"{tid}: {len(lines)} logged calls, the answers' tool_calls sum to {want}")
        got = [{f: a[f] for f in LINE_FIELDS[2:]} for a in lines]
        if line_json(got) != line_json(body_calls_by_trial.get(tid, [])):
            P["R-ACTIONS-ROUTES"].append(f"{tid}: the logged calls differ from the answers' bodies")
        actions += [{f: a[f] for f in LINE_FIELDS} for a in sorted(lines, key=lambda a: a["seq"])]

    # R-SUMMARY: trials.json, when the folder holds one.
    summary = folder / "trials.json"
    if summary.is_file():
        try:
            sdoc, sb = _load_json(summary)
            src["trials.json"] = sha(sb)
            state = {r["trial"]: r["state"] for r in sdoc["results"]}
            if len(model_keys) == 1:
                theirs = dict(zip(("provider", "model", "snapshot"), next(iter(model_keys))[:3]))
                for key, v in theirs.items():
                    if sdoc.get(key) != v:
                        P["R-SUMMARY"].append(f"trials.json {key} {sdoc.get(key)!r} differs from the answers' {v!r}")
            for tid in sorted(judged):
                said = state.get(tid)
                if (said in DONE_STATES) != bool(complete.get(tid)):
                    P["R-SUMMARY"].append(f"{tid}: trials.json says {said!r}, the answers say "
                                          f"{'complete' if complete.get(tid) else 'not complete'}")
        except (OSError, ValueError, KeyError, TypeError) as x:
            P["R-SUMMARY"].append(f"trials.json unreadable ({type(x).__name__})")

    # R-ITEMS: the study's calls.
    if items is not None:
        for i in sorted(set(items) - set(trials)):
            P["R-ITEMS"].append(f"call with no trial: {i}")
        for i in sorted(set(trials) - set(items)):
            P["R-ITEMS"].append(f"trial that is no call: {i}")
        for i in sorted(set(items) & set(trials)):
            want = [t["text"] for t in sorted(items[i]["caller_turns"], key=lambda t: t["turn"])]
            if trials[i] != want or [t["turn"] for t in items[i]["caller_turns"]] != list(range(1, len(want) + 1)):
                P["R-ITEMS"].append(f"{i}: the trial's turns are not the call's caller turns 1 to n")

    tr.replies, tr.actions = replies, actions
    tr.report = {
        "what": "a JARVIS trial folder read into the scorer's inputs (scorer/hvac_scorer/trial_results.py)",
        "folder": folder.resolve().name, "run": run,
        "provider": provider,
        "model, snapshot, served": list(next(iter(model_keys))[1:]) if len(model_keys) == 1 else None,
        "trials": len(trials), "complete trials": sum(bool(v) for v in complete.values()),
        "caller turns": sum(len(v) for v in trials.values()), "replies": len(replies), "actions": len(actions),
        "answers": sum(len(v) for v in records.values()), "answers by stop": dict(sorted(stops.items())),
        "withheld requests": withheld,
        FAILED_KEY: kept,
        "JARVIS's cost_usd, summed": round(cost, 6),
        "listed (scored as given)": listed,
        "joins": {"parts of an answer": PARTS_JOIN, "answers of a caller turn": ANSWERS_JOIN},
        "sources sha256": dict(sorted(src.items())),
        "reader sha256": sha(Path(__file__).read_bytes()),
    }
    return tr


def write(tr: TrialRead, out: Path) -> Path:
    """Write replies.jsonl, actions.jsonl and trial_read.json into `out` (a new run folder for rescore.py). Refuses a
    read with any problem, and a folder that already holds any of the three files."""
    if not tr.ok:
        raise TrialReadError("the folder fails " + ", ".join(tr.failed_rules()))
    out = Path(out)
    if out.resolve() == tr.folder.resolve():
        raise TrialReadError("never into the trial folder itself (JARVIS reads nothing else there)")
    out.mkdir(parents=True, exist_ok=True)
    held = [f for f in OUT_FILES if (out / f).exists()]
    if held:
        raise TrialReadError(f"{out.name} already holds {held}")
    (out / "replies.jsonl").write_text("".join(line_json(r) for r in tr.replies), encoding="utf-8")
    (out / "actions.jsonl").write_text("".join(line_json(a) for a in tr.actions), encoding="utf-8")
    (out / "trial_read.json").write_text(json.dumps(tr.report, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                                         encoding="utf-8")
    return out
