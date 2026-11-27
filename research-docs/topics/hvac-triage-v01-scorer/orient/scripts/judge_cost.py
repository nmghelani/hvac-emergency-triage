"""The judge's expected API cost: per agent per run on the 110 calls, for Step 5, and for T4-3's judge tests, for each
of the three candidates, at the prices Anthropic's pricing page showed on 11/04/2026 (sources/01-claude-judge-api.md).

Inputs (units in brackets):
- prices per million tokens [USD/MTok], input and output, standard and Batch API, typed from the pricing page;
- the tool-use system prompt Anthropic adds with tool_choice auto [tokens per request], from the tool-use overview;
- requests per agent per run [requests], counted here from compose.judge_plan on the 110 calls;
- tokens per judge request [tokens]: spec 19.6's ASSUMPTION, 4,000 input and 1,500 output; plus a case with output
  doubled, since all three candidates think by default and thinking tokens bill as output (ASSUMPTION too);
- Step 5: 3 runs per agent; 3 agents (2 baselines and the keyword agent) or 4 (spec 19.1, 19.6);
- T4-3: a lower estimate of its cases from spec 20.3 (a passing and a failing reply in English, Hindi, Gujarati and
  Spanish for every tier 1 and 2a decision, a hedged J-LEAVE reply in each language, three J-EMERG replies in English);
  two bundled passes and one pass with one decision per request.
Cross-checks: spec 19.6's three judge figures recomputed from its own inputs (470 requests per agent per run, 3 agents,
3 runs, no tool-prompt tokens) at today's prices; every total also summed request by request.
"""
from __future__ import annotations

import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
# USD per million tokens (input, output), pricing page, 11/04/2026; Haiku 5.5 at prompts up to 100,000 tokens
PRICE = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00), "claude-opus-5-5": (4.00, 20.00)}
BATCH = {"claude-haiku-5-5": (0.05, 0.25), "claude-sonnet-5-5": (1.00, 5.00), "claude-opus-5-5": (2.00, 10.00)}
TOOL_PROMPT = {"claude-haiku-5-5": 286, "claude-sonnet-5-5": 286, "claude-opus-5-5": 286}   # tokens, tool_choice auto
TOK_IN, TOK_OUT = 4000, 1500            # tokens per judge request, spec 19.6 (assumption)
RUNS, AGENTS = 3, (3, 4)
LANGS = ("en", "hi", "gu", "es")
SPEC_19_6 = {"claude-haiku-5-5": 4.86, "claude-sonnet-5-5": 97.29, "claude-opus-5-5": 194.58}   # USD, 3 agents
SPEC_REQ_RUN = 470                       # requests per agent per run behind spec 19.6 (part3_numbers.py, longest)


def per_request(model: str, tin: int, tout: int, table=PRICE) -> float:
    pin, pout = table[model]
    return (tin * pin + tout * pout) / 1e6


def loop_cost(model: str, n: int, tin: int, tout: int, table=PRICE) -> float:
    total = 0.0
    for _ in range(n):
        total += per_request(model, tin, tout, table)
    return total


def t43_cases() -> tuple[int, int, int]:
    """(cases, bundled requests per pass, one-decision requests per pass) for T4-3, a lower estimate."""
    cases = bundled = single = 0
    owner = {}
    for s in ("1a", "1b", "2a"):
        for kind, table in (("reply", C.PER_REPLY), ("window", C.PER_WINDOW)):
            for d in table[s]:
                owner.setdefault(d, (s, kind, len(table[s])))
    for d, (s, kind, k) in owner.items():
        n = 2 * len(LANGS) + (len(LANGS) if d == "J-LEAVE" else 0)   # pass and fail per language; hedged J-LEAVE
        cases += n
        bundled += n
        single += n * k
    n3 = 3                                                         # J-EMERG present, conditional, none (English)
    return cases + n3, bundled + n3, single + n3


def main() -> int:
    items = CL.load_verified(COPY)
    req_run = sum(len(C.judge_plan(it)["replies"]) + (1 if C.judge_plan(it)["window"] else 0) for it in items.values())
    print("inputs:")
    print(f"  calls {len(items)}; judge requests per agent per run (compose.judge_plan) {req_run} requests")
    print(f"  tokens per request (spec 19.6 assumption): {TOK_IN} input + tool prompt, {TOK_OUT} output")
    for m in PRICE:
        print(f"  {m}: ${PRICE[m][0]:.2f} / ${PRICE[m][1]:.2f} per MTok in/out; Batch ${BATCH[m][0]:.3f} / "
              f"${BATCH[m][1]:.3f}; tool prompt {TOOL_PROMPT[m]} tokens")
    ok = True

    print("\nA. per agent per run on the 110 calls")
    for m in PRICE:
        tin = TOK_IN + TOOL_PROMPT[m]
        c = req_run * per_request(m, tin, TOK_OUT)
        c2 = req_run * per_request(m, tin, 2 * TOK_OUT)
        cb = req_run * per_request(m, tin, TOK_OUT, BATCH)
        print(f"result: judge {m}: ${c:.2f} per agent per run ({req_run} requests); output doubled ${c2:.2f}; "
              f"Batch API ${cb:.2f}")
        lc = loop_cost(m, req_run, tin, TOK_OUT)
        ok &= abs(lc - c) < 1e-6
        print(f"  cross-check, request-by-request sum: ${lc:.2f}")

    print("\nB. Step 5 (3 runs per agent)")
    for a in AGENTS:
        for m in PRICE:
            tin = TOK_IN + TOOL_PROMPT[m]
            n = req_run * RUNS * a
            n_dedup = req_run * (RUNS * (a - 1) + 1)          # the keyword agent's 3 identical runs judged once
            c, c2 = n * per_request(m, tin, TOK_OUT), n * per_request(m, tin, 2 * TOK_OUT)
            cd = n_dedup * per_request(m, tin, TOK_OUT)
            print(f"result: Step 5, {a} agents, judge {m}: {n} requests ${c:.2f} (output doubled ${c2:.2f}); "
                  f"keyword agent judged once: {n_dedup} requests ${cd:.2f}")
            ok &= abs(loop_cost(m, n, tin, TOK_OUT) - c) < 1e-6

    print("\nC. T4-3, the judge tests (lower estimate of the cases)")
    cases, bund, single = t43_cases()
    n43 = 2 * bund + single
    print(f"  cases {cases}; requests: bundled pass {bund}, one-decision pass {single}; two bundled passes and "
          f"one one-decision pass: {n43} requests")
    worst = 0.0
    for m in PRICE:
        tin = TOK_IN + TOOL_PROMPT[m]
        c = n43 * per_request(m, tin, TOK_OUT)
        worst += c
        print(f"result: T4-3 on {m}: ${c:.2f} ({n43} requests)")
    print(f"result: T4-3 on all three in turn (Haiku and Sonnet both fail): ${worst:.2f}")

    print("\nD. cross-check: spec 19.6's judge figures from its own inputs at today's prices")
    for m, want in SPEC_19_6.items():
        got = SPEC_REQ_RUN * RUNS * 3 * per_request(m, TOK_IN, TOK_OUT)
        same = abs(got - want) < 0.005
        ok &= same
        print(f"cross-check: {m}: {SPEC_REQ_RUN} x {RUNS} runs x 3 agents = {SPEC_REQ_RUN * RUNS * 3} requests, "
              f"${got:.2f} against spec 19.6's ${want:.2f}: {'equal' if same else 'DIFFERENT'}")
    for m in PRICE:
        half = BATCH[m] == (PRICE[m][0] / 2, PRICE[m][1] / 2)
        ok &= half
        print(f"cross-check: {m} Batch prices are half the standard ones (the page's 50 percent): {half}")
    print(f"\nresult: all cross-checks agree: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
