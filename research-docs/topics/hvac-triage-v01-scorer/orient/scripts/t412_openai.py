"""T4-12, second half, OpenAI: JARVIS's dry-run requests for runs/gpt-6.1-terra/ checked against the spec field for field.

JARVIS's dry run of runs/gpt-6.1-terra/ ran at 16:59 EST on 11/05/2026, after Nevil's price row (price version 2), and
wrote each trial's first request, requests/<trial>/1.json, the body exactly as it would go to OpenAI's Responses API
(reference/jarvis-trial-runs.md); committed in AI-RLC cf70370 (opening message of Orient session 20).
scorer/hvac_scorer/request_check.py (AI-drafted, not reviewed) holds the places (the contract's table) and the O-* rules,
added this session; Gemini's half is t412_requests.py (Orient session 17) and its code is unchanged.
This script:
1. lists what the dry run left in the folder, and checks settings.json and trials/ are still the bytes t412_folders.py
   builds (so the requests were built from the folder as committed);
2. checks the 110 requests: the 44 spec fields Gemini's requests also carry, and the 6 of spec 19.3's OpenAI row (each
   tool's type function and strict off), matched at their places, per request and in all; every rule; every field
   JARVIS sends beyond the spec, with its values over the 110;
3. cross-checks by a second route: the spec's system text, each tool as spec 19.3's row writes it and the turn found in
   the raw bytes as compact JSON, in the spec's key order; the turn equal to the trial file's and the call copy's; the
   tools' hash; non-English turns as unescaped UTF-8. And by a third: for every call, the OpenAI request's system text,
   turn, schemas and output cap equal the Gemini dry run's request for the same call (runs/gemini-3.8-flash/);
   Added after the first run, the same session: the service tier the OpenAI pilot's saved answers report, and for each
   1-trial pilot (session 19) whether its request 1, which the provider answered, equals the dry run's byte for byte;
4. plants one fault at a time in a copy of a request (in memory) and checks that exactly the rules written beside each
   fail (all written before the first run).
Nothing calls a model or the network; nothing in runs/ is written.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t412_openai.py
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
from t412_requests import leaf_count  # noqa: E402  (the explicit-stack leaf count, Gemini half's second route)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import request_check as RC  # noqa: E402

NAME = "gpt-6.1-terra"
GEMINI = "gemini-3.8-flash"


def first_turn(item: dict) -> str:
    return sorted(item["caller_turns"], key=lambda t: t["turn"])[0]["text"]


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
    matched = total = row_m = row_t = 0
    extras: dict[str, Counter] = {p: Counter() for p in RC.OPENAI_EXTRAS}
    unlisted = Counter()
    sizes, per_req = [], Counter()
    bodies = {}
    for iid in sorted(items):
        raw = (folder / "requests" / iid / "1.json").read_bytes()
        bodies[iid] = raw
        sizes.append(len(raw))
        res = RC.check_openai(raw, system=system, tools=tools, turn=first_turn(items[iid]), max_output_tokens=cap)
        for r, probs in res["rules"].items():
            fails[r] += bool(probs)
        matched += res["matched"]
        total += res["total"]
        row_m += res["row_matched"]
        row_t += res["row_total"]
        per_req[(res["matched"] + res["row_matched"], res["total"] + res["row_total"])] += 1
        for p, v in res["extras"].items():
            extras[p][json.dumps(v)] += 1
        unlisted.update(res["unlisted"])
    n = len(items)
    for r in RC.OPENAI_RULES:
        print(f"{NAME} {r:11s} {'pass' if not fails[r] else 'FAIL'} in {n - fails[r]} of {n} requests")
    print(f"result: spec fields matched per request: "
          f"{ {f'{m} of {t}': c for (m, t), c in sorted(per_req.items())} }")
    print(f"result: the 44 spec fields Gemini's requests also carry, matched in all: {matched} of {total} ({n} "
          f"requests)")
    print(f"result: spec 19.3's OpenAI row fields (type function, strict off, per tool), matched in all: {row_m} of "
          f"{row_t}")
    print(f"result: spec fields matched in all: {matched + row_m} of {total + row_t} ({n} requests); rules held in "
          f"every request: {len(RC.OPENAI_RULES) - sum(1 for r in RC.OPENAI_RULES if fails[r])} of "
          f"{len(RC.OPENAI_RULES)}")
    bad += sum(fails.values()) + (matched != total) + (row_m != row_t)
    print(f"result: request bytes {min(sizes)} to {max(sizes)}")
    print("result: fields JARVIS sends beyond the spec, value over the 110 requests:")
    for p, (val, what, default) in RC.OPENAI_EXTRAS.items():
        seen = dict(extras[p])
        print(f"  {p} = {seen}  [{what}; {default}]")
        want = json.dumps(cap if val is None else val)
        bad += seen != {want: n}
    print(f"result: fields beyond the spec: {len(RC.OPENAI_EXTRAS)} leaves, each with one value in all {n} requests: "
          f"{all(len(extras[p]) == 1 and sum(extras[p].values()) == n for p in RC.OPENAI_EXTRAS)}")
    print(f"result: unlisted leaves in any request: {sum(unlisted.values())}" + (f" {unlisted.most_common(5)}"
                                                                                 if unlisted else ""))
    bad += bool(unlisted)
    keys = Counter(tuple(json.loads(b)) for b in bodies.values())
    print(f"result: top-level keys in order, over the 110: { {', '.join(k): v for k, v in keys.items()} }")

    want0 = RC.spec_fields_openai(system, tools, "x")
    kinds = Counter("tools" if p.startswith("tools") else p for p in want0)
    print(f"result: spec fields per request by kind: {dict(kinds)} (tools: 41 leaves of actions.json and 6 of the row)")

    # 3. Second route: the raw bytes.
    lc = leaf_count(tools)
    ok3 = lc + 2 * len(tools) == kinds["tools"]
    print(f"cross-check: actions.json's tools have {lc} leaves by an explicit stack, plus 2 row fields for each of "
          f"{len(tools)} tools = {lc + 2 * len(tools)}; {kinds['tools']} by flatten: {ok3}")
    found = Counter()
    for iid, raw in bodies.items():
        turn = first_turn(items[iid])
        trial_turn = json.loads((folder / "trials" / f"{iid}.json").read_text(encoding="utf-8"))["turns"][0]
        found["system"] += RC.compact(system).encode() in raw
        found["tools as the row writes them"] += all(RC.compact({"type": "function", "name": t["name"], "description":
                                                                 t["description"], "parameters": t["parameters"],
                                                                 "strict": False}).encode() in raw for t in tools)
        found["turn"] += RC.compact(turn).encode() in raw and trial_turn == turn
        got = json.loads(raw)["tools"]
        h1 = hashlib.sha256(RC.compact([[d["name"], d["description"], d["parameters"]] for d in got]).encode()).hexdigest()
        h2 = hashlib.sha256(RC.compact([[t["name"], t["description"], t["parameters"]] for t in tools]).encode()).hexdigest()
        found["tools hash"] += h1 == h2
        if items[iid]["language"] != "en":
            found["non-English turn as UTF-8 bytes, unescaped"] += turn.encode("utf-8") in raw and b"\\u" not in raw
    langs = Counter(items[i]["language"] for i in items)
    print(f"cross-check: in the raw bytes, by kind: {dict(found)}; non-English calls {n - langs['en']} "
          f"({dict(sorted(langs.items()))})")
    ok3 &= all(found[k] == n for k in ("system", "tools as the row writes them", "turn", "tools hash"))
    ok3 &= found["non-English turn as UTF-8 bytes, unescaped"] == n - langs["en"]

    # Third route: the Gemini dry run's request for the same call.
    agree = Counter()
    for iid, raw in bodies.items():
        o = json.loads(raw)
        g = json.loads((F.RUNS / GEMINI / "requests" / iid / "1.json").read_bytes())
        agree["system"] += o["instructions"] == g["systemInstruction"]["parts"][0]["text"]
        agree["turn"] += o["input"][0]["content"][0]["text"] == g["contents"][0]["parts"][0]["text"]
        agree["names, descriptions, schemas"] += [[t["name"], t["description"], t["parameters"]] for t in o["tools"]] \
            == [[d["name"], d["description"], d["parametersJsonSchema"]] for d in g["tools"][0]["functionDeclarations"]]
        agree["output cap"] += o["max_output_tokens"] == g["generationConfig"]["maxOutputTokens"]
        agree["tool choice auto"] += o["tool_choice"] == "auto" and \
            g["toolConfig"]["functionCallingConfig"]["mode"] == "AUTO"
    print(f"cross-check: each OpenAI request against the Gemini dry run's for the same call, equal in: {dict(agree)} "
          f"of {n}")
    ok3 &= all(v == n for v in agree.values()) and len(agree) == 5
    print(f"cross-check: all as expected: {ok3}")
    bad += not ok3

    # The tier served: service_tier "default" is sent where OpenAI's default is "auto" (sources/05). The 1-trial pilot's
    # saved answers (runs/pilot-gpt-6.1-terra/responses/, JARVIS's, read only) say which tier served each request.
    def find(x, key):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == key:
                    yield v
                yield from find(v, key)
        elif isinstance(x, list):
            for v in x:
                yield from find(v, key)
    served, n_ans = Counter(), 0
    for p in sorted((F.RUNS / f"pilot-{NAME}" / "responses").glob("*/*.json")):
        n_ans += 1
        served.update(json.dumps(v) for v in find(json.loads(p.read_text(encoding="utf-8")), "service_tier"))
    print(f"result: the OpenAI pilot's {n_ans} saved answers report service_tier: {dict(served)} (added after the first "
          f"run, the same session)")
    # Did the provider take this body? Each 1-trial pilot (session 19) sent request 1 of the same call from the same
    # settings; if it equals the dry run's request 1 byte for byte, the body checked here is one the provider answered.
    for prov in (NAME, GEMINI):
        pf = F.RUNS / f"pilot-{prov}"
        calls = sorted(p.name for p in (pf / "trials").glob("*.json"))
        for c in calls:
            iid = c[:-5]
            sent = (pf / "requests" / iid / "1.json").read_bytes()
            dry = (F.RUNS / prov / "requests" / iid / "1.json").read_bytes()
            ans = sorted((pf / "responses" / iid).glob("*.json"))
            print(f"cross-check: {prov} pilot's request 1 for {iid}, sent and answered ({len(ans)} answers saved), "
                  f"byte for byte the dry run's: {sent == dry} (sha256 {hashlib.sha256(sent).hexdigest()[:12]} and "
                  f"{hashlib.sha256(dry).hexdigest()[:12]})")

    # 4. Planted faults on copies of a request, one at a time. Each: (label, call, edit(body) -> bytes, expected fails).
    # All expectations written before the first run.
    en = next(i for i in sorted(items) if items[i]["language"] == "en")
    hi = next(i for i in sorted(items) if items[i]["language"] == "hi")
    hi_gloss = sorted(items[hi]["caller_turns"], key=lambda t: t["turn"])[0]["gloss_en"]
    C = RC.compact

    def ed(fn):
        def go(b):
            fn(b)
            return C(b).encode()
        return go

    T = lambda b, i=0: b["tools"][i]  # noqa: E731
    U = lambda b: b["input"][0]["content"][0]  # noqa: E731

    def as_developer(b):
        b["input"].insert(0, {"type": "message", "role": "developer",
                              "content": [{"type": "input_text", "text": b.pop("instructions")}]})

    def chat_tool(b):
        t = b["tools"][0]
        b["tools"][0] = {"type": "function", "function": {k: t[k] for k in ("name", "description", "parameters")}}

    faults = [
        ("instructions changed by one character", en,
         ed(lambda b: b.update(instructions=system.replace("Tuesday", "Tuesdai", 1))), {"O-SYSTEM"}),
        ("instructions left out, the system text as a developer message first in input", en, ed(as_developer),
         {"O-SYSTEM", "O-TURN", "O-UNLISTED"}),
        ("tools in reverse order", en, ed(lambda b: b["tools"].reverse()), {"O-TOOLS", "O-UNLISTED"}),
        ("strict true in a tool", en, ed(lambda b: T(b, 1).update(strict=True)), {"O-TOOLS"}),
        ("strict left out of a tool", en, ed(lambda b: T(b, 2).pop("strict")), {"O-TOOLS"}),
        ("a tool description with a trailing space", en,
         ed(lambda b: T(b, 1).update(description=T(b, 1)["description"] + " ")), {"O-TOOLS"}),
        ("additionalProperties left out of a schema", en, ed(lambda b: T(b, 2)["parameters"].pop("additionalProperties")),
         {"O-TOOLS"}),
        ("an enum in reverse order", en, ed(lambda b: T(b, 1)["parameters"]["properties"]["urgency"]["enum"].reverse()),
         {"O-TOOLS"}),
        ("a tool in Chat Completions' shape (a function object)", en, ed(chat_tool), {"O-TOOLS", "O-UNLISTED"}),
        ("a tool of type custom", en, ed(lambda b: T(b, 1).update(type="custom")), {"O-TOOLS"}),
        ("a fourth tool", en, ed(lambda b: b["tools"].append({**copy.deepcopy(T(b, 0)), "name": "x"})),
         {"O-TOOLS", "O-UNLISTED"}),
        ("temperature 0", en, ed(lambda b: b.update(temperature=0)), {"O-D21", "O-UNLISTED"}),
        ("reasoning effort none", en, ed(lambda b: b.update(reasoning={"effort": "none"})), {"O-D21", "O-UNLISTED"}),
        ("tool_choice required", en, ed(lambda b: b.update(tool_choice="required")), {"O-CHOICE"}),
        ("tool_choice left out", en, ed(lambda b: b.pop("tool_choice")), {"O-CHOICE"}),
        ("a Hindi turn replaced by its gloss", hi, ed(lambda b: U(b).update(text=hi_gloss)), {"O-TURN"}),
        ("a turn with a trailing space", en, ed(lambda b: U(b).update(text=U(b)["text"] + " ")), {"O-TURN"}),
        ("a second user message", en, ed(lambda b: b["input"].append(
            {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "x"}]})),
         {"O-TURN", "O-UNLISTED"}),
        ("the turn as role assistant", en, ed(lambda b: b["input"][0].update(role="assistant")), {"O-TURN"}),
        ("the turn's part as output_text", en, ed(lambda b: U(b).update(type="output_text")), {"O-TURN"}),
        ("input as a bare string", en, ed(lambda b: b.update(input=U(b)["text"])), {"O-TURN", "O-UNLISTED"}),
        ("max_output_tokens 128,000", en, ed(lambda b: b.update(max_output_tokens=128000)), {"O-CAP"}),
        ("max_output_tokens as a string", en, ed(lambda b: b.update(max_output_tokens=str(cap))), {"O-CAP"}),
        ("store true", en, ed(lambda b: b.update(store=True)), {"O-PROTOCOL"}),
        ("store left out", en, ed(lambda b: b.pop("store")), {"O-PROTOCOL"}),
        ("include left out", en, ed(lambda b: b.pop("include")), {"O-PROTOCOL"}),
        ("service_tier auto", en, ed(lambda b: b.update(service_tier="auto")), {"O-PROTOCOL"}),
        ("truncation auto", en, ed(lambda b: b.update(truncation="auto")), {"O-PROTOCOL"}),
        ("another model named", en, ed(lambda b: b.update(model="gpt-6.1-sol")), {"O-MODEL"}),
        ("parallel_tool_calls false added", en, ed(lambda b: b.update(parallel_tool_calls=False)), {"O-UNLISTED"}),
        ("JARVIS's withheld placeholder", en,
         lambda b: C({"withheld": "a secret", "sha256": "0" * 64, "bytes": 1}).encode(), {"O-SHAPE"}),
        ("cut short", en, lambda b: C(b).encode()[:-30], {"O-SHAPE"}),
        ("the same call's Gemini request in its place", en,
         lambda b: (F.RUNS / GEMINI / "requests" / en / "1.json").read_bytes(), {"O-SHAPE"}),
        ("a Hindi request with ASCII escapes", hi, lambda b: json.dumps(b, separators=(",", ":")).encode(),
         {"O-BYTES"}),
        ("pretty-printed", en, lambda b: json.dumps(b, ensure_ascii=False, indent=2).encode(), {"O-BYTES"}),
        ("top-level keys in another order", en, lambda b: C(dict(reversed(list(b.items())))).encode(), set()),
    ]
    caught, seen = 0, set()
    for k, (label, iid, plant, want) in enumerate(faults, 1):
        raw = plant(json.loads(bodies[iid]))
        res = RC.check_openai(raw, system=system, tools=tools, turn=first_turn(items[iid]), max_output_tokens=cap)
        got = {r for r, p in res["rules"].items() if p}
        ok = got == want
        caught += ok
        seen |= got if ok else set()
        print(f"fault {k:02d} {'as written' if ok else 'DIFFERS'}: {label} ({iid}); expected {sorted(want) or 'none'}, "
              f"failed {sorted(got) or 'none'}")
    print(f"result: planted faults as written down: {caught} of {len(faults)} "
          f"({sum(1 for f in faults if f[3])} meant to fail, {sum(1 for f in faults if not f[3])} meant to pass)")
    print(f"result: rules failed by some planted fault that came out as written: {len(seen & set(RC.OPENAI_RULES))} of "
          f"{len(RC.OPENAI_RULES)}" + (f"; never: {sorted(set(RC.OPENAI_RULES) - seen)}"
                                       if set(RC.OPENAI_RULES) - seen else ""))
    return 0 if bad == 0 and caught == len(faults) else 1


if __name__ == "__main__":
    sys.exit(main())
