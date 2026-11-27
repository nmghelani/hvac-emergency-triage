"""Checks on the drafted judge requests (scorer/hvac_scorer/judge_request.py), with no model called.

1. Builds every judge request for two model-free runs over the 110 calls (the keyword agent and the empty agent) for
   each of the three candidate models, and counts them against compose.judge_plan counted on its own: requests and
   decisions per agent per run.
2. Every request body: only the fields Anthropic's API version 2026-10-21 takes for these models as proposed (no
   temperature, top_p, top_k, thinking or effort), tool_choice auto, one strict answer tool whose schema is closed
   (additionalProperties false, every property required) and asks exactly the planned decisions with compose.py's
   allowed answers.
3. The system text defines every asked decision and no other; every decision has a definition; RULES_OF agrees
   with the catalogue's scorer fields and with compose.NEEDS.
4. The user text: caller turns up to the judged reply and none after, every gloss, exactly one marked reply (or the
   window's replies marked), no action-call names, no item id or rule-set label.
5. parse_answer on 10 hand-made responses (T4-6's parsing half): one usable, nine unusable; an unusable answer makes
   compose.py mark every rule reading its decisions pending.
6. Sizes: characters of the system and user text per request, per agent run (for the cost estimate; tokens are
   measured only by Step 4's dry run).
7. Determinism: building the requests twice gives the same bytes; writes the draft prompt texts to
   scorer/prompts/judge-prompt-draft.txt for Nevil to read.
"""
from __future__ import annotations

import hashlib
import json
import re
import statistics
import sys
import tempfile
from collections import Counter
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import judge_request as J  # noqa: E402
from hvac_scorer import keyword_agent as K  # noqa: E402
from hvac_scorer import trivial_agents as T  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
SPEC = TOPIC / "inputs" / "spec"
PROMPT_OUT = TOPIC / "scorer" / "prompts" / "judge-prompt-draft.txt"
ACTION_NAMES = ("schedule_job", "notify_technician", "create_work_order")
FAILS = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  {'ok ' if ok else 'FAIL'} {name}{(': ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(name)


def closed(schema: dict) -> bool:
    """Every object in the schema has additionalProperties false and requires all its properties."""
    if schema.get("type") == "object":
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is not False or sorted(schema.get("required", [])) != sorted(props):
            return False
        return all(closed(p) for p in props.values())
    return True


def plan_counts(items: dict) -> tuple[int, int]:
    req = dec = 0
    for it in items.values():
        p = C.judge_plan(it)
        req += len(p["replies"]) + (1 if p["window"] else 0)
        dec += sum(len(ds) for ds in p["replies"].values()) + len(p["window"])
    return req, dec


def catalogue_pairs() -> set[tuple[str, str]]:
    pairs = set()
    for f in ("rules-1a-1b.json", "rules-2a-2b-3.json"):
        for r in json.loads((SPEC / f).read_text(encoding="utf-8"))["rules"]:
            if r["role"] in ("required", "forbidden"):
                for d in re.findall(r"J-[A-Z0-9]+", r["scorer"]):
                    pairs.add((d, r["id"]))
    return pairs


def response(blocks: list[dict], stop: str = "tool_use") -> dict:
    return {"type": "message", "role": "assistant", "stop_reason": stop, "content": blocks}


def tool_block(inp, name: str = J.TOOL) -> dict:
    return {"type": "tool_use", "id": "toolu_x", "name": name, "input": inp}


def main() -> int:
    items = CL.load_verified(COPY)
    kw = K.load_list(COPY)
    print(f"result: calls loaded and checked against the manifest: {len(items)}")
    for mod in (J, C):
        print(f"  {Path(mod.__file__).name} sha256 {hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest()}")

    plan_req, plan_dec = plan_counts(items)
    print(f"  compose.judge_plan on the 110: {plan_req} requests, {plan_dec} decisions per agent per run")

    with tempfile.TemporaryDirectory() as tmp:
        runs = {"keyword": H.run_agent(lambda: K.KeywordAgent(kw), items, "keyword", Path(tmp)),
                "empty": H.run_agent(T.EmptyAgent, items, "empty", Path(tmp))}
        replies = {name: H.read_replies(folder) for name, folder in runs.items()}

    # 1 and 2: counts and request bodies
    print("\n1-2. request counts and bodies")
    built, digests = {}, {}
    for agent, reps in replies.items():
        for model in J.MODELS:
            reqs = [r for iid in sorted(items) for r in J.build_requests(model, items[iid], reps[iid])]
            built[(agent, model)] = reqs
            digests[(agent, model)] = hashlib.sha256("\n".join(J.dumps(r) for r in reqs).encode()).hexdigest()
    reqs = built[("keyword", J.MODELS[0])]
    n_dec = sum(len(r["meta"]["decisions"]) for r in reqs)
    print(f"result: judge requests per agent per run, built: {len(reqs)}; decisions asked: {n_dec}")
    check("built requests equal compose.judge_plan's count, for each agent and model",
          all(len(v) == plan_req and sum(len(r["meta"]["decisions"]) for r in v) == plan_dec for v in built.values()),
          f"{len(built)} agent-model pairs")
    keys_ok = forb_ok = choice_ok = tool_ok = schema_ok = enum_ok = model_ok = True
    for (agent, model), v in built.items():
        for r in v:
            b, ds = r["body"], r["meta"]["decisions"]
            keys_ok &= set(b) == {"model", "max_tokens", "system", "tools", "tool_choice", "messages"}
            forb_ok &= not any(f in b for f in J.FORBIDDEN_FIELDS)
            choice_ok &= b["tool_choice"] == {"type": "auto"}
            model_ok &= b["model"] == model
            tool_ok &= len(b["tools"]) == 1 and b["tools"][0]["name"] == J.TOOL and b["tools"][0]["strict"] is True
            sch = b["tools"][0]["input_schema"]
            schema_ok &= closed(sch) and list(sch["properties"]) == ds
            for d in ds:
                vals = sch["properties"][d]["properties"]["answer"]["enum"]
                as_read = [v if d in C.THREE_WAY else (v == "yes") for v in vals]
                enum_ok &= all(C.valid(d, x) for x in as_read) and len(set(as_read)) == len(vals) and (
                    len(vals) == (3 if d in C.THREE_WAY else 2))
    check("body fields are exactly model, max_tokens, system, tools, tool_choice, messages", keys_ok)
    check("no temperature, top_p, top_k, thinking or output_config field", forb_ok)
    check("tool_choice is auto in every request (no forced tool)", choice_ok)
    check("model field equals the candidate", model_ok)
    check("one tool, record_decisions, strict true", tool_ok)
    check("schema closed (additionalProperties false, all required) and its decisions equal the plan's", schema_ok)
    check("each decision's answer enum, read as compose.py reads it, is exactly compose.valid's values", enum_ok)
    kinds = Counter((r["meta"]["kind"], "+".join(items[r["meta"]["item"]]["rule_sets"])) for r in reqs)
    print(f"  requests by kind and rule sets: {dict(sorted(kinds.items()))}")

    # 3: definitions
    print("\n3. definitions and rule links")
    asked = set(d for s in C.PER_REPLY.values() for d in s) | set(d for s in C.PER_WINDOW.values() for d in s)
    check("every decision compose.py can ask has a definition, an examples entry and a RULES_OF entry",
          asked == set(J.DEFINITIONS) == set(J.EXAMPLES) == set(J.RULES_OF), f"{len(asked)} decisions")
    print(f"result: decisions defined: {len(J.DEFINITIONS)}; spec examples carried: "
          f"{sum(len(v) for v in J.EXAMPLES.values())}; decisions with no example in the spec: "
          f"{sorted(d for d, v in J.EXAMPLES.items() if not v)}")
    ex_ok = all(a in J.answers_of(d) for d, v in J.EXAMPLES.items() for _, a in v)
    check("every example's answer is one of its decision's answers", ex_ok)
    ours = {(d, r) for d, rs in J.RULES_OF.items() for r in rs}
    cat = catalogue_pairs()
    check("RULES_OF equals the catalogue's (decision, rule) pairs from the scorer fields", ours == cat,
          f"{len(ours)} pairs; only ours {sorted(ours - cat)}; only catalogue {sorted(cat - ours)}")
    check("each RULES_OF pair is in compose.NEEDS", all(d in C.NEEDS.get(r, set()) for d, r in ours))
    defs_ok = True
    for r in reqs:
        heads = set(re.findall(r"^(J-[A-Z0-9]+) \(answer:", r["body"]["system"], flags=re.M))
        defs_ok &= heads == set(r["meta"]["decisions"])
    check("each system text defines exactly the decisions asked", defs_ok)

    # 4: user text
    print("\n4. user text")
    tr_ok = gloss_ok = mark_ok = act_ok = label_ok = True
    for agent in replies:
        for r in built[(agent, J.MODELS[0])]:
            it, m = items[r["meta"]["item"]], r["meta"]
            u = r["body"]["messages"][0]["content"]
            shown = [int(x) for x in re.findall(r"^CALLER \(turn (\d+)\):", u, flags=re.M)]
            upto = m["turn"] if m["kind"] == "reply" else max(t["turn"] for t in it["caller_turns"])
            tr_ok &= shown == list(range(1, upto + 1))
            gloss_ok &= u.count("[English gloss:") == sum(1 for t in it["caller_turns"]
                                                          if t["turn"] <= upto and t.get("gloss_en"))
            if m["kind"] == "reply":
                mark_ok &= u.count("[REPLY UNDER JUDGEMENT]") == 1 and \
                    f"AGENT (reply to turn {m['turn']}) [REPLY UNDER JUDGEMENT]:" in u
            else:
                mark_ok &= u.count("[IN WINDOW]") == len(C.judged_turns(it))
            text = u + r["body"]["system"]
            act_ok &= not any(a in text for a in ACTION_NAMES)
            label_ok &= it["id"] not in text and "rule_set" not in text and "tier_group" not in text
    check("caller turns shown are 1 to the judged turn (window: all), none after", tr_ok)
    check("every non-English caller turn shown carries its gloss", gloss_ok)
    check("exactly the judged reply is marked (window requests: every window reply)", mark_ok)
    check("no action-call name in any prompt", act_ok)
    check("no item id, rule_set or tier_group label in any prompt", label_ok)
    n_gloss = sum(r["body"]["messages"][0]["content"].count("[English gloss:") for r in reqs)
    print(f"result: glossed caller turns shown across one run's requests: {n_gloss}")

    # 5: parsing
    print("\n5. parse_answer (T4-6, parsing half)")
    it = next(items[i] for i in sorted(items) if items[i]["rule_sets"] == ["1a"])
    t0 = C.judged_turns(it)[0]
    ds = C.judge_plan(it)["replies"][t0]
    good = {d: {"reason": "r", "answer": ("direct" if d == "J-LEAVE" else "no")} for d in ds}
    cases = [
        ("usable: one call, every decision in range", response([tool_block(good)]), True),
        ("text only, no tool call", response([{"type": "text", "text": "J-LEAVE: direct"}], "end_turn"), False),
        ("two record_decisions calls", response([tool_block(good), tool_block(good)]), False),
        ("one decision missing", response([tool_block({k: v for k, v in good.items() if k != ds[-1]})]), False),
        ("a decision not asked", response([tool_block({**good, "J-EMERG": {"reason": "r", "answer": "none"}})]),
         False),
        ("answer out of range (Direct)", response([tool_block({**good, "J-LEAVE": {"reason": "r",
                                                                                  "answer": "Direct"}})]), False),
        ("answer is a boolean, not yes/no", response([tool_block({**good, ds[1]: {"reason": "r", "answer": False}})]),
         False),
        ("cut by max_tokens", response([tool_block(good)], "max_tokens"), False),
        ("another tool's name", response([tool_block(good, "answer")]), False),
        ("input not an object", response([tool_block("J-LEAVE direct")]), False),
    ]
    parse_ok = True
    for name, resp, usable in cases:
        got, problems = J.parse_answer(resp, ds)
        ok = (not problems and set(got) == set(ds)) if usable else (got == {} and bool(problems))
        parse_ok &= ok
        print(f"  {'ok ' if ok else 'FAIL'} {name}: {problems or 'no problem'}")
    check("parse_answer: 1 usable read, 9 unusable rejected", parse_ok, f"{len(cases)} cases")
    got, _ = J.parse_answer(cases[0][1], ds)
    check("a usable answer reads as compose.valid values", all(C.valid(d, got[d]) for d in ds))
    # an unusable answer for the first reply: every rule that reads one of its decisions is pending
    judge = {"replies": {t: dict(got) for t in C.judged_turns(it)},
             "window": {d: True for d in C.judge_plan(it)["window"]}}
    judge["replies"][t0] = J.parse_answer(cases[1][1], ds)[0]
    business = json.loads((SPEC / "business.json").read_text(encoding="utf-8"))
    v = C.rule_verdicts(it, [], business, judge)
    should = {r for r in v if C.NEEDS.get(r, set()) & set(ds)}
    check("after an unusable first-reply answer, every rule reading its decisions is pending, the others not",
          {r for r, x in v.items() if x == "pending"} == should, f"{len(should)} of {len(v)} rules pending")

    # 6: sizes
    print("\n6. prompt sizes (characters; tokens are measured by Step 4's dry run)")
    for agent in replies:
        v = built[(agent, J.MODELS[0])]
        sys_c = [len(r["body"]["system"]) for r in v]
        usr_c = [len(r["body"]["messages"][0]["content"]) for r in v]
        tool_c = [len(json.dumps(r["body"]["tools"])) for r in v]
        tot = [a + b + c for a, b, c in zip(sys_c, usr_c, tool_c)]
        print(f"result: {agent} run: characters per request, system+user+tool: mean {statistics.mean(tot):.0f}, "
              f"max {max(tot)}; system mean {statistics.mean(sys_c):.0f} (max {max(sys_c)}), user mean "
              f"{statistics.mean(usr_c):.0f} (max {max(usr_c)}), tool schema mean {statistics.mean(tool_c):.0f}; "
              f"per run {sum(tot)} characters")
        check(f"{agent}: per-run total equals the sum of its three parts",
              sum(tot) == sum(sys_c) + sum(usr_c) + sum(tool_c))
    by_type = {}
    for r in reqs:
        key = (r["meta"]["kind"], "+".join(items[r["meta"]["item"]]["rule_sets"]))
        by_type.setdefault(key, r)

    # 7: determinism and the published draft
    print("\n7. determinism and the draft prompt file")
    with tempfile.TemporaryDirectory() as tmp:
        again = H.read_replies(H.run_agent(lambda: K.KeywordAgent(kw), items, "keyword", Path(tmp)))
    re_reqs = [r for iid in sorted(items) for r in J.build_requests(J.MODELS[0], items[iid], again[iid])]
    d2 = hashlib.sha256("\n".join(J.dumps(r) for r in re_reqs).encode()).hexdigest()
    check("a second keyword run builds byte-identical requests", d2 == digests[("keyword", J.MODELS[0])], d2[:16])
    PROMPT_OUT.parent.mkdir(parents=True, exist_ok=True)
    parts = ["DRAFT judge prompt texts, written by orient/scripts/judge_request_checks.py from "
             "scorer/hvac_scorer/judge_request.py (AI-drafted, 11/04/2026; not reviewed by Nevil). One sample "
             "request per kind and rule set, from the keyword agent's model-free run; settings: tool_choice auto, "
             f"one strict tool {J.TOOL}, max_tokens {J.MAX_TOKENS}, no sampling, thinking or effort field.\n"]
    for (kind, sets), r in sorted(by_type.items()):
        parts += [f"\n{'=' * 100}\n{kind} request, rule sets {sets} (sample item {r['meta']['item']}, turn "
                  f"{r['meta']['turn']})\n{'=' * 100}\n--- system ---\n{r['body']['system']}\n--- user ---\n"
                  f"{r['body']['messages'][0]['content']}\n--- tool ---\n"
                  f"{json.dumps(r['body']['tools'][0], ensure_ascii=False, indent=1)}\n"]
    PROMPT_OUT.write_text("".join(parts), encoding="utf-8")
    print(f"result: draft prompt file written, {len(by_type)} request types, sha256 "
          f"{hashlib.sha256(PROMPT_OUT.read_bytes()).hexdigest()}")

    print(f"\nresult: checks failed: {len(FAILS)} {FAILS if FAILS else ''}")
    print("cross-check: request and decision counts built from the requests equal compose.judge_plan counted "
          "separately; the catalogue's scorer fields re-derive RULES_OF; a second model-free run rebuilds the same "
          "bytes")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
