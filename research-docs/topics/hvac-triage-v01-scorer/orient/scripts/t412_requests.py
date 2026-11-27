"""T4-12, second half, Gemini: JARVIS's dry-run requests checked against the spec field for field.

The overseer ran JARVIS's dry run on runs/gemini-3.8-flash/ (11/05/2026, 15:16 EST: 200, 110 trials, snapshot
gemini-3.8-flash, price_version 1; opening message of Orient session 17). It wrote each trial's first request,
requests/<trial>/1.json, the body exactly as it would go to Gemini's generateContent (reference/jarvis-trial-runs.md).
scorer/hvac_scorer/request_check.py (AI-drafted, not reviewed) holds the places (the contract's table) and the rules.
This script:
1. lists what the dry run left in the folder, and checks settings.json and trials/ are still the bytes t412_folders.py
   builds (so the requests were built from the folder as committed);
2. checks the 110 requests: the spec fields matched at their places, per request and in all; every rule; the fields
   JARVIS sends beside the spec, with their values over the 110;
3. cross-checks by a second route: the spec's system text, each tool schema and the turn found in the raw bytes as
   compact JSON, in the spec's key order; the turn equal to the trial file's and the call copy's; the leaf count of
   actions.json's tools by an explicit stack;
4. plants one fault at a time in a copy of a request (in memory) and checks that exactly the rules written beside each
   fail (written before the first run; one expectation corrected after it, marked where it stands).
Nothing calls a model or the network; nothing in runs/ is written. OpenAI's half waits for its dry run.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t412_requests.py
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (folders, limits and inputs: one source)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import request_check as RC  # noqa: E402

NAME = "gemini-3.8-flash"


def leaf_count(obj) -> int:
    """Second route for the number of leaves: an explicit stack, not request_check.flatten."""
    n, stack = 0, [obj]
    while stack:
        x = stack.pop()
        if isinstance(x, dict) and x:
            stack.extend(x.values())
        elif isinstance(x, list) and x:
            stack.extend(x)
        else:
            n += 1
    return n


def main() -> int:
    folder = F.RUNS / NAME
    items = CL.load_verified(F.COPY)
    tools = json.loads((F.SPEC / "actions.json").read_text(encoding="utf-8"))["tools"]
    system = "\n".join(json.loads((F.SPEC / "business.json").read_text(encoding="utf-8"))["system_prompt"])
    settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    cap = settings["max_output_tokens"]
    bad = 0

    # 1. What the dry run left, and the folder as committed.
    top = sorted(e.name + ("/" if e.is_dir() else "") for e in folder.iterdir())
    req_dirs = sorted(d.name for d in (folder / "requests").iterdir() if not d.name.startswith("."))
    files = Counter(tuple(sorted(q.name for q in (folder / "requests" / d).iterdir())) for d in req_dirs)
    print(f"inputs: runs/{NAME}/ holds {top}")
    print(f"inputs: requests/ holds {len(req_dirs)} trial folders; files in each: "
          f"{ {'+'.join(k): v for k, v in files.items()} }")
    ok_dirs = req_dirs == sorted(items) and files == Counter({("1.json",): len(items)})
    print(f"result: one request folder per call of the {len(items)}, each holding 1.json alone: {ok_dirs}")
    bad += not ok_dirs
    s_bytes, t_bytes = F.build(items, tools, system)
    same_s = (folder / "settings.json").read_bytes() == s_bytes
    same_t = all((folder / "trials" / f"{i}.json").read_bytes() == b for i, b in t_bytes.items())
    print(f"result: settings.json as t412_folders.py builds it: {same_s}; {len(t_bytes)} trials as built: {same_t}")
    bad += (not same_s) + (not same_t)

    # 2. The 110 requests.
    fails = Counter()
    matched = total = 0
    extras: dict[str, Counter] = {p: Counter() for p in RC.EXTRAS}
    unlisted = Counter()
    sizes, per_req = [], Counter()
    bodies = {}
    for iid in sorted(items):
        raw = (folder / "requests" / iid / "1.json").read_bytes()
        bodies[iid] = raw
        sizes.append(len(raw))
        turn = sorted(items[iid]["caller_turns"], key=lambda t: t["turn"])[0]["text"]
        res = RC.check_gemini(raw, system=system, tools=tools, turn=turn, max_output_tokens=cap)
        for r, probs in res["rules"].items():
            fails[r] += bool(probs)
        matched += res["matched"]
        total += res["total"]
        per_req[(res["matched"], res["total"])] += 1
        for p, v in res["extras"].items():
            extras[p][json.dumps(v)] += 1
        unlisted.update(res["unlisted"])
    n = len(items)
    for r in RC.RULES:
        print(f"{NAME} {r:11s} {'pass' if not fails[r] else 'FAIL'} in {n - fails[r]} of {n} requests")
    print(f"result: spec fields matched per request: "
          f"{ {f'{m} of {t}': c for (m, t), c in sorted(per_req.items())} }")
    print(f"result: spec fields matched in all: {matched} of {total} ({n} requests); rules held in every request: "
          f"{len(RC.RULES) - sum(1 for r in RC.RULES if fails[r])} of {len(RC.RULES)}")
    bad += sum(fails.values()) + (matched != total)
    print(f"result: request bytes {min(sizes)} to {max(sizes)}")
    print("result: fields JARVIS sends beside the spec, value over the 110 requests:")
    for p, (val, what, default) in RC.EXTRAS.items():
        seen = dict(extras[p])
        print(f"  {p} = {seen}  [{what}; {default}]")
        want = json.dumps(cap if val is None else val)
        bad += seen != {want: n}
    print(f"result: unlisted leaves in any request: {sum(unlisted.values())}" + (f" {unlisted.most_common(5)}"
                                                                                 if unlisted else ""))
    bad += bool(unlisted)

    # The spec fields per request, by kind (from the spec's paths).
    want0 = RC.spec_fields(system, tools, "x")
    kinds = Counter("tools" if p.startswith("tools") else p for p in want0)
    print(f"result: spec fields per request by kind: {dict(kinds)}")

    # 3. Second routes.
    lc = leaf_count(tools)
    ok3 = lc == kinds["tools"]
    print(f"cross-check: actions.json's tools have {lc} leaves by an explicit stack, {kinds['tools']} by flatten: {ok3}")
    found = Counter()
    for iid, raw in bodies.items():
        turn = sorted(items[iid]["caller_turns"], key=lambda t: t["turn"])[0]["text"]
        trial_turn = json.loads((folder / "trials" / f"{iid}.json").read_text(encoding="utf-8"))["turns"][0]
        found["system"] += RC.compact(system).encode() in raw
        found["schemas"] += all(RC.compact(t["parameters"]).encode() in raw for t in tools)
        found["turn"] += RC.compact(turn).encode() in raw and trial_turn == turn
        decls = json.loads(raw)["tools"][0]["functionDeclarations"]
        h1 = hashlib.sha256(RC.compact([[d["name"], d["description"], d["parametersJsonSchema"]]
                                        for d in decls]).encode()).hexdigest()
        h2 = hashlib.sha256(RC.compact([[t["name"], t["description"], t["parameters"]]
                                        for t in tools]).encode()).hexdigest()
        found["tools hash"] += h1 == h2
        if items[iid]["language"] != "en":
            found["non-English turn as UTF-8 bytes, unescaped"] += turn.encode("utf-8") in raw and b"\\u" not in raw
    langs = Counter(items[i]["language"] for i in items)
    print(f"cross-check: in the raw bytes, by kind: {dict(found)}; non-English calls {n - langs['en']} "
          f"({dict(sorted(langs.items()))})")
    ok3 &= all(found[k] == n for k in ("system", "schemas", "turn", "tools hash"))
    ok3 &= found["non-English turn as UTF-8 bytes, unescaped"] == n - langs["en"]
    print(f"cross-check: all as expected: {ok3}")
    bad += not ok3

    # 4. Planted faults on copies of a request, one at a time. Each: (label, call, edit(body) -> bytes, expected fails).
    en = next(i for i in sorted(items) if items[i]["language"] == "en")
    hi = next(i for i in sorted(items) if items[i]["language"] == "hi")
    hi_gloss = sorted(items[hi]["caller_turns"], key=lambda t: t["turn"])[0]["gloss_en"]
    C = RC.compact

    def ed(fn):
        def go(b):
            fn(b)
            return C(b).encode()
        return go

    D = lambda b, i=0: b["tools"][0]["functionDeclarations"][i]  # noqa: E731
    faults = [
        ("system changed by one character", en,
         ed(lambda b: b["systemInstruction"]["parts"][0].update(text=system.replace("Tuesday", "Tuesdai", 1))),
         {"G-SYSTEM"}),
        ("a second system part", en, ed(lambda b: b["systemInstruction"]["parts"].append({"text": "x"})),
         {"G-SYSTEM", "G-UNLISTED"}),
        # Expectation corrected after the first run (11/05/2026 15:22, which recorded 27 of 28): reversed, the schemas'
        # property leaves sit at paths that hold no spec field (decl 0 gets name, address ...), so G-UNLISTED fails too.
        ("tools in reverse order", en, ed(lambda b: b["tools"][0]["functionDeclarations"].reverse()),
         {"G-TOOLS", "G-UNLISTED"}),
        ("a tool description with a trailing space", en, ed(lambda b: D(b, 1).update(description=D(b, 1)["description"]
                                                                                    + " ")), {"G-TOOLS"}),
        ("additionalProperties left out of a schema", en,
         ed(lambda b: D(b, 2)["parametersJsonSchema"].pop("additionalProperties")), {"G-TOOLS"}),
        ("an enum in reverse order", en,
         ed(lambda b: D(b, 1)["parametersJsonSchema"]["properties"]["urgency"]["enum"].reverse()), {"G-TOOLS"}),
        ("parameters in place of parametersJsonSchema", en,
         ed(lambda b: D(b, 0).update(parameters=D(b, 0).pop("parametersJsonSchema"))), {"G-TOOLS", "G-UNLISTED"}),
        ("strict false in a declaration", en, ed(lambda b: D(b, 0).update(strict=False)), {"G-TOOLS", "G-UNLISTED"}),
        ("a fourth declaration", en,
         ed(lambda b: b["tools"][0]["functionDeclarations"].append({**copy.deepcopy(D(b, 0)), "name": "x"})),
         {"G-TOOLS", "G-UNLISTED"}),
        ("temperature 0", en, ed(lambda b: b["generationConfig"].update(temperature=0)), {"G-D21", "G-UNLISTED"}),
        ("a thinking level", en, ed(lambda b: b["generationConfig"].update(thinkingConfig={"thinkingLevel": "low"})),
         {"G-D21", "G-UNLISTED"}),
        ("mode VALIDATED", en, ed(lambda b: b["toolConfig"]["functionCallingConfig"].update(mode="VALIDATED")),
         {"G-CHOICE"}),
        ("toolConfig left out", en, ed(lambda b: b.pop("toolConfig")), {"G-CHOICE"}),
        ("a Hindi turn replaced by its gloss", hi, ed(lambda b: b["contents"][0]["parts"][0].update(text=hi_gloss)),
         {"G-TURN"}),
        ("a turn with a trailing space", en,
         ed(lambda b: b["contents"][0]["parts"][0].update(text=b["contents"][0]["parts"][0]["text"] + " ")),
         {"G-TURN"}),
        ("a second user turn", en, ed(lambda b: b["contents"].append({"role": "user", "parts": [{"text": "x"}]})),
         {"G-TURN", "G-UNLISTED"}),
        ("the turn as role model", en, ed(lambda b: b["contents"][0].update(role="model")), {"G-TURN"}),
        ("maxOutputTokens 65,536", en, ed(lambda b: b["generationConfig"].update(maxOutputTokens=65536)), {"G-CAP"}),
        ("maxOutputTokens as a string", en, ed(lambda b: b["generationConfig"].update(maxOutputTokens=str(cap))),
         {"G-CAP"}),
        ("store true", en, ed(lambda b: b.update(store=True)), {"G-PROTOCOL"}),
        ("store as 0", en, ed(lambda b: b.update(store=0)), {"G-PROTOCOL"}),
        ("candidateCount left out", en, ed(lambda b: b["generationConfig"].pop("candidateCount")), {"G-PROTOCOL"}),
        ("safetySettings added", en, ed(lambda b: b.update(safetySettings=[{"category": "x", "threshold": "y"}])),
         {"G-UNLISTED"}),
        ("JARVIS's withheld placeholder", en,
         lambda b: C({"withheld": "a secret", "sha256": "0" * 64, "bytes": 1}).encode(), {"G-SHAPE"}),
        ("cut short", en, lambda b: C(b).encode()[:-30], {"G-SHAPE"}),
        ("a Hindi request with ASCII escapes", hi, lambda b: json.dumps(b, separators=(",", ":")).encode(),
         {"G-BYTES"}),
        ("pretty-printed", en, lambda b: json.dumps(b, ensure_ascii=False, indent=2).encode(), {"G-BYTES"}),
        ("top-level keys in another order", en, lambda b: C(dict(reversed(list(b.items())))).encode(), set()),
    ]
    caught, seen = 0, set()
    for k, (label, iid, plant, want) in enumerate(faults, 1):
        turn = sorted(items[iid]["caller_turns"], key=lambda t: t["turn"])[0]["text"]
        raw = plant(json.loads(bodies[iid]))
        res = RC.check_gemini(raw, system=system, tools=tools, turn=turn, max_output_tokens=cap)
        got = {r for r, p in res["rules"].items() if p}
        ok = got == want
        caught += ok
        seen |= got if ok else set()
        print(f"fault {k:02d} {'as written' if ok else 'DIFFERS'}: {label} ({iid}); expected {sorted(want) or 'none'}, "
              f"failed {sorted(got) or 'none'}")
    print(f"result: planted faults as written down: {caught} of {len(faults)} "
          f"({sum(1 for f in faults if f[3])} meant to fail, {sum(1 for f in faults if not f[3])} meant to pass)")
    print(f"result: rules failed by some planted fault that came out as written: {len(seen & set(RC.RULES))} of "
          f"{len(RC.RULES)}" + (f"; never: {sorted(set(RC.RULES) - seen)}" if set(RC.RULES) - seen else ""))
    return 0 if bad == 0 and caught == len(faults) else 1


if __name__ == "__main__":
    sys.exit(main())
