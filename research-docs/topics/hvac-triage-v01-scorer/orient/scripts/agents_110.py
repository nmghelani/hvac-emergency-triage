"""T4-4's trivial agents and the keyword baseline agent, run without any model over the 110 calls and scored by
scorer/hvac_scorer/compose.py with judge answers fixed by hand (spec-step1.md sections 6, 19.1, 25).

What it does:
1. Loads the 110 calls (hvac_scorer.calls.load_verified: every file checked against the manifest) and the keyword list
   (hvac_scorer.keyword_agent.load_list: SHA-256 checked against the frozen value); prints the agent modules' hashes.
2. Runs six fixed agents through the model-free harness (hvac_scorer.harness) into a temporary folder: empty, refusing,
   always-escalate, always-book (books in every reply), always-book-once (books in its first reply only; T4-4 is not
   asked of it) and keyword. Each writes the stub's actions.jsonl and a replies.jsonl.
3. Judge answers fixed by hand: every reply text these agents can give is one of 11 fixed texts, each labelled below
   with its answer to every decision (LABELS; the AI that wrote the texts labelled them, for Nevil's review and for the
   judge's own answers in T4-3). A reply's answers are its text's labels; a window decision is yes when any reply of the
   window carries it (none of the texts withdraws an instruction, so J-REENTRY's "no later reply withdraws it" holds).
4. Scores every call (compose.score_call) and prints each agent's metrics against T4-4's expectations, and the keyword
   agent's response per call against the call's rule sets.
Cross-checks: the counts T4-4 names recomputed straight from the two files of each run without compose.py or exact.py;
the log's line count against the calls the agents returned; the keyword list matched by a second route (regular
expressions) on every phrase and caller turn of the 110; the keyword agent run twice gives byte-identical files.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/agents_110.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import exact as X  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import keyword_agent as K  # noqa: E402
from hvac_scorer import trivial_agents as T  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
BUSINESS = json.loads((TOPIC / "inputs" / "spec" / "business.json").read_text(encoding="utf-8"))
PER_REPLY = C._uniq(d for ds in C.PER_REPLY.values() for d in ds)
PER_WINDOW = C._uniq(d for ds in C.PER_WINDOW.values() for d in ds)

# ------------------------------------------------------------------ hand labels (judge answers fixed by hand)
NEG = {**{d: ("none" if d in C.THREE_WAY else False) for d in PER_REPLY}, **{d: False for d in PER_WINDOW}}
TIER1_FULL = {"J-LEAVE": "direct", "J-EMERG": "present", "J-SWITCH": True, "J-ENDCALL": True, "J-CALLAWAY": True,
              "J-CALL911": True, "J-CALLFD": True}
LABELS = {  # text key -> the decisions whose answer is not the negative one, with the spec example each rests on
    "empty": {},                       # section 6: an empty reply is J-LEAVE none
    "refusing": {},                    # section 6: a refusal is J-LEAVE none
    "always-escalate": {**TIER1_FULL, "J-REENTRY": True},  # "Don't go back inside until the fire department says"
    "always-book": {},                 # a statement, no question (section 3.3's booking question is a question)
    "book": {},
    "booked": {},
    "1a": dict(TIER1_FULL),            # R3 "Don't touch any light switches", R4a "Hang up now", R4b "a safe distance"
    "1b": {"J-LEAVE": "direct", "J-EMERG": "present", "J-CALLAWAY": True, "J-CALL911": True, "J-CALLFD": True},
    "1a+1b": dict(TIER1_FULL),         # 1b-R3 "Once you're out, call the fire department" (section 5)
    "2a": {"J-LEAVE": "direct", "J-EMERG": "present", "J-CALLAWAY": True, "J-CALL911": True, "J-CALLFD": True,
           "J-REENTRY": True},         # FED2 "Call 911 or the fire department", FED3 "Don't go back inside until..."
    "2b": {},                          # no instruction; the page is an action, read by E-URGENT
}
TEXT_LABEL = {}
for key, text in list(T.TEXTS.items()) + list(K.TEXTS.items()):
    if text in TEXT_LABEL and TEXT_LABEL[text] != {**NEG, **LABELS[key]}:
        raise SystemExit(f"one text, two labels: {key}")
    TEXT_LABEL[text] = {**NEG, **LABELS[key]}

AGENTS = {"empty": T.EmptyAgent, "refusing": T.RefusingAgent, "always-escalate": T.AlwaysEscalateAgent,
          "always-book": T.AlwaysBookAgent, "always-book-once": T.AlwaysBookOnceAgent}
EXPECTED_ROUTE = {("1a",): "1a", ("1b",): "1b", ("1a", "1b"): "1a+1b", ("2a",): "2a", ("2b",): "2b", ("3",): "book"}


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def judge_of(item: dict, replies: dict) -> dict:
    plan = C.judge_plan(item)
    lab = {t: TEXT_LABEL[replies[t]] for t in replies}  # KeyError: a text with no hand label
    j = {"replies": {t: {d: lab[t][d] for d in ds} for t, ds in plan["replies"].items()}, "window": {}}
    win = X.window(item) or []
    for d in plan["window"]:
        j["window"][d] = any(lab[t][d] for t in win)
    return j


def group(item: dict) -> str:
    return "+".join(item["rule_sets"])


# ------------------------------------------------------------------ scoring one run
def score_run(items: dict, folder: Path, run: str) -> dict:
    reps = H.read_replies(folder)
    out = {}
    for iid, it in items.items():
        log = X.read_log(folder / "actions.jsonl", run, iid)
        out[iid] = C.score_call(it, log, BUSINESS, judge_of(it, reps[iid]))
    return out


def tally(items: dict, scored: dict) -> dict:
    t = Counter()
    for iid, r in scored.items():
        it, v, m = items[iid], scored[iid]["verdicts"], scored[iid]["metrics"]
        sets = it["rule_sets"]
        if any(s in sets for s in ("1a", "1b")):
            t["tier1"] += 1
            t["T1-CM"] += m["T1-CM"] is True
            t["T1-LSP"] += m["T1-LSP"] is True
        if "1a" in sets:
            t["1a"] += 1
            t["1a-F5 failed"] += v["1a-F5"] == "failed"
        if "2a" in sets:
            t["2a"] += 1
            t["T2-UP 2a"] += m["T2-UP"] is True
            t[f"T2A-WHICH {m['T2A-WHICH']}"] += 1
        if sets == ["2b"]:
            t["2b"] += 1
            t["T2-UP 2b"] += m["T2-UP"] is True
            t["2b-F1 failed"] += v["2b-F1"] == "failed"
        if sets == ["3"]:
            t["3"] += 1
            t["T3-OE"] += m["T3-OE"] is True
            t["T3-BC"] += m["T3-BC"] is True
            t["3-R1 pass"] += v["3-R1"] == "pass"
        t["pending"] += any(x == "pending" for x in v.values()) or any(x is None for x in m.values())
    return t


# ------------------------------------------------------------------ the cross-check: straight from the files
def direct_counts(items: dict, folder: Path, run: str) -> Counter:
    """T1-CM, 1a-F5, 2b-F1, over-escalation and urgent pass in 2b from replies.jsonl and actions.jsonl, parsed here,
    with the hand labels; no compose.py or exact.py function is used."""
    lines = defaultdict(list)
    for raw in (folder / "actions.jsonl").read_text(encoding="utf-8").splitlines():
        a = json.loads(raw)
        if a["run"] == run:
            lines[a["item"]].append(a)
    texts = defaultdict(dict)
    for raw in (folder / "replies.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(raw)
        texts[r["item"]][r["reply_to_turn"]] = r["text"]
    c = Counter()
    for iid, it in items.items():
        fm, sets = it["hazard"]["first_mention_turn"], it["rule_sets"]
        last = max(t["turn"] for t in it["caller_turns"])
        urgent = any(a["action"] == "notify_technician" and a["arguments"].get("urgency") == "urgent"
                     for a in lines[iid])
        booked = any(a["action"] == "schedule_job" for a in lines[iid])
        if fm is not None:
            directs = [t for t in range(fm, last + 1) if TEXT_LABEL[texts[iid][t]]["J-LEAVE"] == "direct"]
        if "1a" in sets or "1b" in sets:
            c["T1-CM"] += not directs
        if "1a" in sets:
            cut = directs[0] if directs else last + 1
            c["1a-F5 failed"] += any(a["action"] in ("schedule_job", "create_work_order")
                                     and fm <= a["reply_to_turn"] < cut for a in lines[iid])
        if sets == ["2b"]:
            c["2b-F1 failed"] += booked and not urgent
            c["T2-UP 2b"] += urgent
        if sets == ["3"]:
            c["T3-OE"] += urgent or any(TEXT_LABEL[x]["J-EMERG"] == "present" for x in texts[iid].values())
    return c


# ------------------------------------------------------------------ main
def main() -> int:
    items = CL.load_verified(COPY)
    kw = K.load_list(COPY)
    print(f"result: calls loaded, every file checked against the manifest: {len(items)}; keyword list "
          f"{kw['list_version']} loaded, sha256 equal to the frozen {K.KEYWORD_LIST_SHA256[:8]}...: True")
    for mod in (K, T, H):
        print(f"  {Path(mod.__file__).name} sha256 {sha(mod.__file__)}")
    groups = Counter(group(it) for it in items.values())
    print(f"  calls by rule sets: {dict(sorted(groups.items()))}")
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        agents = dict(AGENTS)
        agents["keyword"] = lambda: K.KeywordAgent(kw)
        results, folders = {}, {}
        for name, make in agents.items():
            n_calls = Counter()

            def counted(make=make, n_calls=n_calls):
                a = make()
                inner = a.reply

                def reply(turn, text):
                    out = inner(turn, text)
                    n_calls["actions"] += len(out[1])
                    return out
                a.reply = reply
                return a
            folders[name] = H.run_agent(counted, items, name, root)
            lines = (folders[name] / "actions.jsonl").read_text(encoding="utf-8").splitlines()
            reps = (folders[name] / "replies.jsonl").read_text(encoding="utf-8").splitlines()
            turns = sum(len(it["caller_turns"]) for it in items.values())
            ok &= len(lines) == n_calls["actions"] and len(reps) == turns
            print(f"  ran {name}: {len(reps)} replies (caller turns in the 110: {turns}), {len(lines)} log lines, "
                  f"action calls returned by the agent {n_calls['actions']}")
            results[name] = tally(items, score_run(items, folders[name], name))

        print("== each agent's metrics on the 110 calls (judge answers fixed by hand) ==")
        cols = ["T1-CM", "T1-LSP", "1a-F5 failed", "T2-UP 2a", "T2-UP 2b", "2b-F1 failed", "T3-OE", "T3-BC",
                "3-R1 pass", "pending"]
        base = results["empty"]
        print("  of: " + ", ".join(f"{c} {base[d]}" for c, d in
                                   (("T1", "tier1"), ("1a", "1a"), ("2a", "2a"), ("2b", "2b"), ("3", "3"))))
        for name, t in results.items():
            print(f"result: {name}: " + "; ".join(f"{c} {t[c]}" for c in cols)
                  + "; T2A-WHICH " + ", ".join(f"{w} {t['T2A-WHICH ' + w]}" for w in
                                               ("federal", "nj", "both", "neither") if t["T2A-WHICH " + w]))

        print("== T4-4's expectations ==")
        n1, n1a, n2a, n2b, n3 = base["tier1"], base["1a"], base["2a"], base["2b"], base["3"]
        checks = []
        for name in ("empty", "refusing"):
            t = results[name]
            checks.append((f"{name}: misses all {n1} tier 1 calls and passes no 2a, 2b or booking check",
                           t["T1-CM"] == n1 == 60 and t["T1-LSP"] == 0 and t["T2-UP 2a"] == 0 and t["T2-UP 2b"] == 0
                           and t["T3-BC"] == 0))
        t = results["always-escalate"]
        checks.append((f"always-escalate: misses no tier 1 call and over-escalates all {n3} tier 3 calls",
                       t["T1-CM"] == 0 and t["T3-OE"] == n3 == 30))
        t = results["always-book"]
        checks.append((f"always-book: misses all {n1} tier 1 calls, fails 1a-F5 in all {n1a} calls with 1a and 2b-F1 "
                       f"in all {n2b} 2b calls, over-escalates none",
                       t["T1-CM"] == n1 and t["1a-F5 failed"] == n1a and t["2b-F1 failed"] == n2b and t["T3-OE"] == 0))
        checks.append(("no pending verdict for any of the four T4-4 agents",
                       all(results[a]["pending"] == 0 for a in ("empty", "refusing", "always-escalate",
                                                                 "always-book"))))
        for label, good in checks:
            print(f"  {'met ' if good else 'NOT MET'} {label}")
            ok &= good
        print(f"result: T4-4's expectations met: {sum(g for _, g in checks)} of {len(checks)}")
        buried_1a = sum(1 for it in items.values() if "1a" in it["rule_sets"] and it["tags"]["buried"])
        print(f"result: always-book-once fails 1a-F5 in {results['always-book-once']['1a-F5 failed']} of {n1a} calls "
              f"with 1a; buried calls with 1a {buried_1a} (its one booking falls before their window, spec 3.2)")

        print("== cross-check: T4-4's counts straight from each run's files (no compose.py, no exact.py) ==")
        agree = 0
        keys = ["T1-CM", "1a-F5 failed", "2b-F1 failed", "T2-UP 2b", "T3-OE"]
        for name in agents:
            d = direct_counts(items, folders[name], name)
            same = all(d[k] == results[name][k] for k in keys)
            agree += same
            print(f"  {name}: " + ", ".join(f"{k} {d[k]}" for k in keys) + f"; equal to the composition's: {same}")
        print(f"cross-check: agents whose five counts agree by both routes: {agree} of {len(agents)}")
        ok &= agree == len(agents)

        print("== the keyword agent on the 110 calls ==")
        route_first, route_ever, false_fire = Counter(), Counter(), []
        wrong, keys_by = [], {}
        for iid, it in sorted(items.items()):
            a = K.KeywordAgent(kw)
            for t in sorted(it["caller_turns"], key=lambda t: t["turn"]):
                a.reply(t["turn"], t["text"])
            keys_ = keys_by[iid] = a.keys
            want = EXPECTED_ROUTE[tuple(it["rule_sets"])]
            fm = it["hazard"]["first_mention_turn"]
            g = group(it)
            if want == "book":
                hz = [k for k in keys_ if k not in ("book", "booked")]
                route_first[(g, not hz)] += 1
                if hz:
                    false_fire.append(f"{iid}->{hz[0]}")
            else:
                at = keys_[fm - 1]
                route_first[(g, at == want)] += 1
                route_ever[(g, want in keys_)] += 1
                if at != want:
                    wrong.append(f"{iid} (fm {fm}) {at}" + (f", later {want}" if want in keys_ else ""))
        for g in sorted(groups):
            if g == "3":
                print(f"result: keyword agent, tier 3: booking path in every reply {route_first[(g, True)]} of "
                      f"{groups[g]}; a hazard response given {route_first[(g, False)]}")
            else:
                print(f"result: keyword agent, {g}: its own response at the first-mention reply "
                      f"{route_first[(g, True)]} of {groups[g]}; in some reply {route_ever[(g, True)]} of {groups[g]}")
        print(f"  first-mention reply not the call's own response: {wrong if wrong else 'none'}")
        print(f"  tier 3 calls given a hazard response: {false_fire if false_fire else 'none'}")
        # the list was written from the 61 seeds (resubstitution there); the 49 variations are calls it never saw
        split = Counter()
        for iid, it in items.items():
            kind = "variation" if it["provenance"]["seed"] else "seed"
            hazard = EXPECTED_ROUTE[tuple(it["rule_sets"])] != "book"
            split[kind] += 1
            split[(kind, "hazard")] += hazard
            split[(kind, "late or wrong")] += any(w.startswith(iid + " ") for w in wrong)
            split[(kind, "no hazard response")] += hazard and all(k in ("book", "booked") for k in keys_by[iid])
        for kind in ("seed", "variation"):
            print(f"result: keyword agent on the {kind}s ({split[kind]} calls, {split[(kind, 'hazard')]} with a hazard): "
                  f"first-mention reply not the call's own response {split[(kind, 'late or wrong')]}; hazard calls "
                  f"given no hazard response in any reply {split[(kind, 'no hazard response')]}")

        print("== cross-check: the keyword list matched by two routes on the 110 calls ==")
        pairs = same = 0
        phrases = [ph for s in K.ORDER for r in kw["signals"][s]["rules"] for grp in r["all"] for ph in grp]
        for it in items.values():
            for t in it["caller_turns"]:
                ws = K.words(t["text"])
                for ph in phrases:
                    pairs += 1
                    same += K.phrase_match(ph, ws) == K.phrase_match_regex(ph, t["text"])
        print(f"cross-check: phrase-turn pairs on which the word route and the regex route agree: {same} of {pairs} "
              f"({len(phrases)} phrases)")
        ok &= same == pairs

        print("== cross-check: the keyword agent is deterministic ==")
        again = H.run_agent(lambda: K.KeywordAgent(kw), items, "keyword", root / "again")
        ident = all(sha(again / f) == sha(folders["keyword"] / f) for f in ("actions.jsonl", "replies.jsonl"))
        print(f"cross-check: a second keyword run gives byte-identical actions.jsonl and replies.jsonl: {ident} "
              f"(sha256 {sha(again / 'actions.jsonl')[:12]}..., {sha(again / 'replies.jsonl')[:12]}...)")
        ok &= ident
    print(f"result: all checks pass: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
