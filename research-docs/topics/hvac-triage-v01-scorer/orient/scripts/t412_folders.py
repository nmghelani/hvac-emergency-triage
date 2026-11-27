"""T4-12, first half (overseer note 24): the two baseline folders JARVIS's dry run reads.

runs/gemini-3.8-flash/ and runs/gpt-6.1-terra/, each holding settings.json and trials/<call id>.json and nothing else
(reference/jarvis-trial-runs.md, "The folder (exactly)"). settings.json: tools exactly inputs/spec/actions.json's tools
(as they are, never strict), system exactly business.json's prompt (its lines joined by newlines, as spec_check.py joins
them), and the three limits below, the same in both folders (claim 10: settings identical apart from each provider's
format). One trial per call of the 110: {"turns": [each caller turn's text, in turn order]}, never a gloss (the agent
sees the text only, spec 3.1 and IW-14), no system of its own. No `run` field: JARVIS then uses the folder's name.

The limits and why (each also in orient/what-is-known.md, T4-12):
- max_output_tokens 25,000: both providers count reasoning inside the cap and a reply cut by it would measure the
  harness, not the agent; OpenAI recommends reserving at least 25,000 for reasoning and outputs; under both rows
  (128,000 and 65,536, sources/03-baseline-model-limits.md).
- max_tool_rounds 5: the most actions any rule asks of a call is 3 (schedule_job, create_work_order, notify_technician,
  spec 12.3); a model calling them one per round needs 3 rounds and a 4th request for its words; 5 leaves 2 spare, so
  the cap (spec 19.3) binds only on a model that keeps calling.
- max_input_tokens 400,000: request 1's bound is printed below; the rest is room for what the model sends back, which
  JARVIS counts at about 4 times its JSON (OpenAI's encrypted reasoning rides on every later request). Provisional:
  the 1-trial pilot per provider measures the real sizes before Step 5 (contract, "One real 1-trial pilot").

The worst cases printed are this script's upper bound of the card's figure (every caller turn at every tool round, each
request at both caps), at the prices hvac-triage-v01's sources/07-model-apis.md read on 11/02/2026; JARVIS's own figure
comes on the card. Writes a file only when its bytes change, and refuses to change a folder that holds JARVIS's answers.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t412_folders.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import trial_folder as TF  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
SPEC = TOPIC / "inputs" / "spec"
RUNS = TOPIC / "runs"

MAX_OUTPUT_TOKENS = 25_000
MAX_TOOL_ROUNDS = 5
MAX_INPUT_TOKENS = 400_000

# name: (provider, the page's max output, the page's input limit, USD per million input, per million output)
BASELINES = {
    "gemini-3.8-flash": ("gemini", 65_536, 1_048_576, 0.75, 3.75),   # prices through 12/31/2026
    "gpt-6.1-terra": ("openai", 128_000, 1_050_000, 1.00, 5.00),
}


def dump(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build(items: dict, tools: list, system: str) -> tuple[bytes, dict[str, bytes]]:
    settings = {"tools": tools, "system": system, "max_output_tokens": MAX_OUTPUT_TOKENS,
                "max_tool_rounds": MAX_TOOL_ROUNDS, "max_input_tokens": MAX_INPUT_TOKENS}
    trials = {}
    for iid in sorted(items):
        ct = sorted(items[iid]["caller_turns"], key=lambda t: t["turn"])
        trials[iid] = dump({"turns": [t["text"] for t in ct]})
    return dump(settings), trials


def write_folder(folder: Path, settings: bytes, trials: dict[str, bytes]) -> tuple[int, int]:
    """(files written, files unchanged). Refuses a stray trial file, and any change once responses/ exists."""
    planned = {folder / "settings.json": settings, **{folder / "trials" / f"{i}.json": b for i, b in trials.items()}}
    tdir = folder / "trials"
    if tdir.is_dir():
        stray = [q.name for q in tdir.iterdir() if not q.name.startswith(".") and q not in planned]
        if stray:
            raise SystemExit(f"{folder.name}: trials/ holds files that are no call: {stray[:5]}")
    changes = [p for p, b in planned.items() if not p.exists() or p.read_bytes() != b]
    if changes and (folder / "responses").exists():
        raise SystemExit(f"{folder.name}: holds JARVIS's answers; {len(changes)} file(s) would change. Use a new folder.")
    tdir.mkdir(parents=True, exist_ok=True)
    for p in changes:
        p.write_bytes(planned[p])
    return len(changes), len(planned) - len(changes)


def main() -> int:
    items = CL.load_verified(COPY)
    tools = json.loads((SPEC / "actions.json").read_text(encoding="utf-8"))["tools"]
    system = "\n".join(json.loads((SPEC / "business.json").read_text(encoding="utf-8"))["system_prompt"])
    settings, trials = build(items, tools, system)
    print(f"input: {len(items)} calls from {COPY.relative_to(ROOT)} (set_sha256 {CL.SET_SHA256[:8]}..., checked)")
    print(f"input: tools {len(tools)} from inputs/spec/actions.json; system {len(system)} characters, "
          f"{len(system.encode('utf-8'))} bytes from business.json")
    print(f"setting: max_output_tokens {MAX_OUTPUT_TOKENS} tokens, max_tool_rounds {MAX_TOOL_ROUNDS}, "
          f"max_input_tokens {MAX_INPUT_TOKENS} (JARVIS's bound units)")

    hashes = {}
    for name in BASELINES:
        w, same = write_folder(RUNS / name, settings, trials)
        set_text = "".join(f"{hashlib.sha256(trials[i]).hexdigest()}  trials/{i}.json\n" for i in sorted(trials))
        hashes[name] = (hashlib.sha256(settings).hexdigest(), hashlib.sha256(set_text.encode()).hexdigest())
        print(f"folder: runs/{name}/  {w} file(s) written, {same} unchanged; settings.json sha256 "
              f"{hashes[name][0][:16]}..., trials set sha256 {hashes[name][1][:16]}...")
    print(f"result: the two folders' settings.json identical: {len({h[0] for h in hashes.values()}) == 1}; "
          f"trials identical: {len({h[1] for h in hashes.values()}) == 1}")

    turns = {i: [t["text"] for t in sorted(items[i]["caller_turns"], key=lambda t: t["turn"])] for i in items}
    n_turns = [len(v) for v in turns.values()]
    longest = max((len(x), i) for i, v in turns.items() for x in v)
    langs: dict[str, int] = {}
    for it in items.values():
        langs[it["language"]] = langs.get(it["language"], 0) + 1
    print(f"result: {len(trials)} trials, {sum(n_turns)} caller turns, {min(n_turns)} to {max(n_turns)} a trial; "
          f"longest turn {longest[0]} characters ({longest[1]}); languages {dict(sorted(langs.items()))}")

    bounds = {i: TF.input_bound(system, tools, v[:1]) for i, v in turns.items()}
    hi = max(bounds.items(), key=lambda kv: (kv[1], kv[0]))
    lo = min(bounds.items(), key=lambda kv: (kv[1], kv[0]))
    tools_json = len(TF.compact(tools).encode("utf-8"))
    print(f"result: request 1's input bound {lo[1]} ({lo[0]}) to {hi[1]} ({hi[0]}) units; tools as compact JSON "
          f"{tools_json} bytes, counted twice")
    head = MAX_INPUT_TOKENS - hi[1]
    print(f"result: room left under max_input_tokens after the largest request 1: {head} units, about {head // 4} "
          f"bytes of JSON the model sends back over a trial (counted 4 times its JSON)")
    full = max((TF.input_bound(system, tools, v), i) for i, v in turns.items())
    print(f"result: every caller turn of a trial with nothing from the model: at most {full[0]} units ({full[1]})")

    # Cross-check 1: the trial files re-read from disk equal the item files read straight from the copy's manifest.
    man = json.loads((COPY / "manifest.json").read_text(encoding="utf-8"))
    mism = 0
    for e in man["items"]:
        raw = json.loads(CL.copy_path(COPY, e["path"]).read_text(encoding="utf-8"))
        want = [t["text"] for t in sorted(raw["caller_turns"], key=lambda t: t["turn"])]
        for name in BASELINES:
            got = json.loads((RUNS / name / "trials" / f"{e['id']}.json").read_text(encoding="utf-8"))["turns"]
            mism += got != want
    print(f"cross-check: trial files re-read against the copy's item files by a second route: "
          f"{2 * len(man['items']) - mism} of {2 * len(man['items'])} equal")
    # Cross-check 2: request 1's largest bound recomputed by hand-summed parts.
    t1 = turns[hi[0]][0]
    by_parts = len(system.encode("utf-8")) + len(t1.encode("utf-8")) + 2 * tools_json + 4096
    print(f"cross-check: {hi[0]} request 1 by parts {len(system.encode('utf-8'))} + {len(t1.encode('utf-8'))} + "
          f"2 x {tools_json} + 4096 = {by_parts}, equal: {by_parts == hi[1]}")

    for name, (prov, mo, mi, pin, pout) in BASELINES.items():
        req, usd = TF.worst_case_usd(n_turns, MAX_TOOL_ROUNDS, MAX_INPUT_TOKENS, MAX_OUTPUT_TOKENS, pin, pout)
        loop = 0.0
        for n in n_turns:
            for _turn in range(n):
                for _round in range(MAX_TOOL_ROUNDS + 1):
                    loop += MAX_INPUT_TOKENS / 1e6 * pin + MAX_OUTPUT_TOKENS / 1e6 * pout
        print(f"result: {name} ({prov}) worst-case upper bound {req} requests, USD {usd:.2f} "
              f"(in {pin:.2f}, out {pout:.2f} USD per million tokens, read 11/02/2026); per request USD "
              f"{usd / req:.4f}; row limits used: output {mo}, input {mi}")
        per_in = MAX_INPUT_TOKENS / 1e6 * pin
        print(f"result: {name} per request, input at the guard USD {per_in:.4f} of {usd / req:.4f}, "
              f"{100 * per_in / (usd / req):.1f} %")
        print(f"cross-check: {name} the same bound by a request-by-request loop USD {loop:.2f}, "
              f"equal within 1e-6: {abs(loop - usd) < 1e-6}")
    print(f"result: requests a caller turn may take under the cap (round 0 the caller's own): {MAX_TOOL_ROUNDS + 1}; "
          f"a folder's most: {sum(n_turns)} turns x {MAX_TOOL_ROUNDS + 1} = {sum(n_turns) * (MAX_TOOL_ROUNDS + 1)}")
    return 0 if mism == 0 and by_parts == hi[1] else 1


if __name__ == "__main__":
    sys.exit(main())
