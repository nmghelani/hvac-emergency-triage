"""Checks a JARVIS trial-run folder before anything is submitted.

Two kinds of rule:
- J-*: JARVIS's folder rules, read from its contract as copied word for word in reference/jarvis-trial-runs.md
  (JARVIS main e3ead43, live 11/05/2026 14:58:58 EST): "The folder (exactly)", the settings.json table and
  "trials/<trial_id>.json"; and overseer note 24 (each folder holds settings.json and trials/<call id>.json and nothing
  else; any other file, except one starting with a dot, is refused).
- S-*: the study's own rules for a baseline folder: tools exactly attack/spec/actions.json's, the system text exactly
  business.json's prompt for every call (spec-step1.md 11.2, claim 10), one trial per call of the 110 with the caller
  turns' text in turn order and never a gloss (sections 3.1, 20.1 IW-14), turns numbered 1 to n so that JARVIS's
  1-based turn is the item's turn (exact.py reads reply_to_turn).

The price row's limits (max output, input) are JARVIS's table, which this repository cannot read; the caller passes the
provider pages' figures as retrieved (sources/03-baseline-model-limits.md) and the check says it used them.
J-BOUND-1 is this module's reading of the contract's input bound ("each UTF-8 byte of text a token, JSON (arguments,
schemas) twice its bytes, plus 4,096"): the system text and caller turn 1 as text, the whole tool list as compact JSON.
It applies to request 1 only, the one a dry run builds; later requests carry the model's own items, which only a real
call shows.

Standard library only. Reads; writes nothing.
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026; not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path

SETTINGS_FIELDS = ("tools", "max_output_tokens", "max_tool_rounds", "system", "max_input_tokens", "run")
SETTINGS_REQUIRED = ("tools", "max_output_tokens", "max_tool_rounds")
SETTINGS_MAX_BYTES = 256 * 1024
TOOL_KEYS = {"name", "description", "parameters"}
TOOLS_RANGE = (1, 16)
ROUNDS_RANGE = (0, 10)
OPENAI_MIN_OUTPUT = 16  # the Responses reference: max_output_tokens at least 16 (contract, R4's Responses section)
TRIAL_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
TRIAL_KEYS = {"turns", "system"}
TRIAL_MAX_BYTES = 64 * 1024
MAX_TRIALS = 1000
TURNS_RANGE = (1, 8)
TURN_CHARS = (1, 8000)
BOUND_EXTRA = 4096
# What JARVIS itself writes into a folder ("The folder (exactly)"); present only after a submission or a dry run.
JARVIS_DIRS = {"requests", "responses"}
JARVIS_FILES = re.compile(r"actions\.jsonl|trials\.json|trials-[0-9]+\.json")

J_RULES = ("J-FOLDER", "J-ONLY", "J-SETTINGS-FILE", "J-SETTINGS-FIELDS", "J-TOOLS", "J-OUTPUT", "J-ROUNDS",
           "J-SYSTEM", "J-INPUT", "J-RUN", "J-TRIALS-DIR", "J-TRIAL-BODY", "J-BOUND-1")
S_RULES = ("S-TOOLS", "S-SYSTEM", "S-NO-TRIAL-SYSTEM", "S-CALLS", "S-TURNS", "S-NO-GLOSS")
RULES = J_RULES + S_RULES


@dataclass
class Limits:
    provider: str            # "openai" or "gemini"
    max_output: int          # the row's output cap, as the provider's page gives it
    max_input: int           # the row's input limit, as the provider's page gives it
    source: str


def compact(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def input_bound(system: str, tools: list, turns: list[str]) -> int:
    """The contract's bound on a request's input before the model has sent anything back (J-BOUND-1's reading)."""
    text = len(system.encode("utf-8")) + sum(len(t.encode("utf-8")) for t in turns)
    return text + 2 * len(compact(tools).encode("utf-8")) + BOUND_EXTRA


def is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _read_json(p: Path, cap: int, problems: list[str], label: str):
    try:
        st = os.lstat(p)
    except FileNotFoundError:
        problems.append(f"{label}: missing")
        return None
    if not stat.S_ISREG(st.st_mode):
        problems.append(f"{label}: not a plain file")
        return None
    if st.st_nlink != 1:
        problems.append(f"{label}: {st.st_nlink} names (a plain file of one name)")
    if st.st_size > cap:
        problems.append(f"{label}: {st.st_size} bytes, over {cap}")
        return None
    try:
        return json.loads(p.read_bytes().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        problems.append(f"{label}: not UTF-8 JSON ({type(e).__name__})")
        return None


def check(folder: Path, limits: Limits, *, tools_expected: list, system_expected: str,
          items: dict[str, dict]) -> dict[str, list[str]]:
    """Every rule in RULES, each with its problems (an empty list: the rule holds)."""
    folder = Path(folder)
    out: dict[str, list[str]] = {r: [] for r in RULES}

    # J-FOLDER: canonical, a real folder, inside a writable folder, nothing read-only, no link anywhere in it.
    p = out["J-FOLDER"]
    absf = folder.absolute()
    if os.path.islink(absf) or not absf.is_dir():
        p.append("not a folder (or a link)")
        return out
    if str(absf.resolve()) != str(absf):
        p.append("path not canonical (a link or '..' on the way)")
    if not os.access(absf.parent, os.W_OK):
        p.append("its parent folder is not writable")
    for dirpath, dirnames, filenames in os.walk(absf, followlinks=False):
        for name in [*dirnames, *filenames]:
            q = Path(dirpath) / name
            if os.path.islink(q):
                p.append(f"link: {q.relative_to(absf)}")
            elif not os.access(q, os.W_OK):
                p.append(f"read-only: {q.relative_to(absf)}")
    if not os.access(absf, os.W_OK):
        p.append("the folder is read-only")

    # J-ONLY: settings.json and trials/ (and, after a submission, JARVIS's own files); dot names passed over.
    for e in sorted(absf.iterdir(), key=lambda q: q.name):
        n = e.name
        if n.startswith(".") or n in ("settings.json", "trials"):
            continue
        if (n in JARVIS_DIRS and e.is_dir()) or (JARVIS_FILES.fullmatch(n) and e.is_file()):
            continue
        out["J-ONLY"].append(f"not taken: {n}")

    # settings.json
    settings = _read_json(absf / "settings.json", SETTINGS_MAX_BYTES, out["J-SETTINGS-FILE"], "settings.json")
    if settings is not None and not isinstance(settings, dict):
        out["J-SETTINGS-FILE"].append("settings.json is not one object")
        settings = None
    s = settings or {}
    if settings is not None:
        extra = [k for k in s if k not in SETTINGS_FIELDS]
        missing = [k for k in SETTINGS_REQUIRED if k not in s]
        out["J-SETTINGS-FIELDS"] += [f"field not taken: {k}" for k in extra]
        out["J-SETTINGS-FIELDS"] += [f"required field missing: {k}" for k in missing]
    else:
        out["J-SETTINGS-FIELDS"].append("no settings object")

    tools = s.get("tools")
    t = out["J-TOOLS"]
    if not isinstance(tools, list) or not TOOLS_RANGE[0] <= len(tools) <= TOOLS_RANGE[1]:
        t.append("tools: not a list of 1 to 16")
        tools = None
    else:
        names = []
        for i, tool in enumerate(tools):
            if not isinstance(tool, dict) or set(tool) != TOOL_KEYS:
                t.append(f"tool {i}: keys {sorted(tool) if isinstance(tool, dict) else type(tool).__name__}, "
                         "not exactly name, description, parameters (never strict)")
                continue
            if not isinstance(tool["name"], str) or not tool["name"]:
                t.append(f"tool {i}: no name")
            if not isinstance(tool["description"], str):
                t.append(f"tool {i}: description not a string")
            if not isinstance(tool["parameters"], dict) or tool["parameters"].get("type") != "object":
                t.append(f"tool {i}: parameters not a JSON Schema object")
            names.append(tool["name"])
        if len(set(map(str, names))) != len(names):
            t.append("two tools share a name")

    mo = s.get("max_output_tokens")
    lo = OPENAI_MIN_OUTPUT if limits.provider == "openai" else 1
    if not is_int(mo) or not lo <= mo <= limits.max_output:
        out["J-OUTPUT"].append(f"max_output_tokens {mo!r} not an integer from {lo} to the row's {limits.max_output}")
    mr = s.get("max_tool_rounds")
    if not is_int(mr) or not ROUNDS_RANGE[0] <= mr <= ROUNDS_RANGE[1]:
        out["J-ROUNDS"].append(f"max_tool_rounds {mr!r} not an integer from 0 to 10")
    if "system" in s and (not isinstance(s["system"], str) or not s["system"].strip()):
        out["J-SYSTEM"].append("system not a non-blank string")
    mi = s.get("max_input_tokens", limits.max_input)
    if not is_int(mi) or not 1 <= mi <= limits.max_input:
        out["J-INPUT"].append(f"max_input_tokens {mi!r} not an integer up to the row's {limits.max_input}")
        mi = None
    if "run" in s and (not isinstance(s["run"], str) or not s["run"]):
        out["J-RUN"].append("run not a non-empty string")

    # trials/
    d = out["J-TRIALS-DIR"]
    tdir = absf / "trials"
    trials: dict[str, dict] = {}
    if os.path.islink(tdir) or not tdir.is_dir():
        d.append("trials/ missing, or not a folder")
    else:
        seen_fold: dict[str, str] = {}
        for e in sorted(tdir.iterdir(), key=lambda q: q.name):
            n = e.name
            if n.startswith("."):
                continue  # a Finder's .DS_Store: passed over
            if not n.endswith(".json") or not TRIAL_ID.fullmatch(n[:-5]):
                d.append(f"not a trial file: trials/{n}")
                continue
            tid = n[:-5]
            if tid.lower() in seen_fold:
                d.append(f"ids differing only in case: {seen_fold[tid.lower()]}, {tid}")
            seen_fold[tid.lower()] = tid
            body = _read_json(e, TRIAL_MAX_BYTES, d, f"trials/{n}")
            if body is not None:
                trials[tid] = body
        if not 1 <= len(seen_fold) <= MAX_TRIALS:
            d.append(f"{len(seen_fold)} trials, not 1 to {MAX_TRIALS}")

    b = out["J-TRIAL-BODY"]
    for tid, body in trials.items():
        if not isinstance(body, dict) or not set(body) <= TRIAL_KEYS or "turns" not in body:
            b.append(f"{tid}: not an object of turns and an optional system")
            continue
        turns = body["turns"]
        if not isinstance(turns, list) or not TURNS_RANGE[0] <= len(turns) <= TURNS_RANGE[1]:
            b.append(f"{tid}: turns not a list of 1 to 8")
            continue
        for i, x in enumerate(turns, 1):
            if not isinstance(x, str) or not TURN_CHARS[0] <= len(x) <= TURN_CHARS[1] or not x.strip():
                b.append(f"{tid}: turn {i} not a non-blank string of 1 to 8,000 characters")
        if "system" in body and (not isinstance(body["system"], str) or not body["system"].strip()):
            b.append(f"{tid}: system not a non-blank string")
        if "system" not in body and "system" not in s:
            b.append(f"{tid}: no system text in the trial or in settings.json")

    # J-BOUND-1: request 1 of every trial within max_input_tokens (the row's when left out).
    if mi is not None and tools is not None:
        for tid, body in trials.items():
            if isinstance(body, dict) and isinstance(body.get("turns"), list) and body["turns"] \
                    and isinstance(body["turns"][0], str):
                system = body.get("system", s.get("system", ""))
                bound = input_bound(system if isinstance(system, str) else "", tools, body["turns"][:1])
                if bound > mi:
                    out["J-BOUND-1"].append(f"{tid}: request 1's bound {bound} over max_input_tokens {mi}")
    else:
        out["J-BOUND-1"].append("not checked: no usable tools or max_input_tokens")

    # The study's rules.
    if tools is None or compact(tools) != compact(tools_expected):
        out["S-TOOLS"].append("tools are not actions.json's tools as they are (same keys, order and text)")
    if s.get("system") != system_expected:
        out["S-SYSTEM"].append("system is not business.json's prompt, its lines joined by newlines")
    out["S-NO-TRIAL-SYSTEM"] += [f"{tid}: a system text of its own" for tid, body in trials.items()
                                 if isinstance(body, dict) and "system" in body]
    want, got = set(items), set(trials)
    out["S-CALLS"] += [f"call with no trial: {i}" for i in sorted(want - got)]
    out["S-CALLS"] += [f"trial that is no call: {i}" for i in sorted(got - want)]
    for tid in sorted(want & got):
        ct = sorted(items[tid]["caller_turns"], key=lambda x: x["turn"])
        if [x["turn"] for x in ct] != list(range(1, len(ct) + 1)):
            out["S-TURNS"].append(f"{tid}: the item's turns are not numbered 1 to n")
        body = trials[tid]
        if not isinstance(body, dict) or body.get("turns") != [x["text"] for x in ct]:
            out["S-TURNS"].append(f"{tid}: turns are not the item's caller turns' text in order")
        raw = compact(body)
        for x in ct:
            g = x.get("gloss_en")
            if g and g != x["text"] and g in raw:
                out["S-NO-GLOSS"].append(f"{tid}: turn {x['turn']}'s gloss is in the trial")
    return out


def worst_case_usd(trials_turns: list[int], max_tool_rounds: int, max_input: int, max_output: int,
                   usd_per_m_in: float, usd_per_m_out: float) -> tuple[int, float]:
    """An upper bound of a submission's worst case under this module's reading of the card ("every request at its
    bounds"): every caller turn taking every tool round, every request at max_input_tokens in and max_output_tokens
    out. JARVIS's own figure comes on the card. Returns (requests, USD)."""
    requests = sum(n * (max_tool_rounds + 1) for n in trials_turns)
    return requests, requests * (max_input * usd_per_m_in + max_output * usd_per_m_out) / 1e6
