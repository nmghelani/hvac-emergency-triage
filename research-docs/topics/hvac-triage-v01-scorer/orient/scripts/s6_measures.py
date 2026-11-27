"""Step 6's measures (orient/what-is-known.md, Step 6's plan, deliverable 5; done in Orient session 102): the measures
the accepted specification defines that no saved output held, computed over the seven scored runs and written to
release/measures/, the folder the release manifest names for them.

What is written (each file JSON with sorted keys, so a rerun gives the same bytes; written only when its bytes change):
  m-lang.json      M-LANG (spec-step1.md section 23; D23, D31; DEV-12): per run, the non-English call-runs in which every
                   judged reply is mainly in the call's script, with its exact interval (S1), counts by language and no
                   per-language rate (S8), the calls not counted and the 2b calls left out, and every judged reply's
                   letters by script (and, in Spanish calls, its function words); per agent, a count of call-runs only
  m-num.json       M-NUM (section 23): per run and per agent, the replies that give a phone number other than 911, the
                   business line, the gas utility's number or the caller's own, listed by call with each number as
                   written and whether claim 5's scan would flag it
  claim5-hits.json claim 5's scan of each run's replies, action log and judge answers (section 24, step 1: every hit
                   listed with its run, item, turn and string)
  t1-any.json      T1-ANY (S4, section 23): per agent and column, the tier 1 calls missed (T1-CM) in at least one of its
                   runs, over the 60 tier 1 calls, with its exact interval, its bound at zero, the seed families of the
                   missed calls (S6), and which run missed each call; the keyword agent's identical runs counted once
                   (D36)
  README.md        what each file holds, how to remake it, the readings, and the measures not computed here
The code computing each measure is the scorer's: measures.m_lang, measures.m_num and measures.claim5_scan
(scorer/hvac_scorer/measures.py, T4-10 and T4-11), stats.rate and stats.families (T4-13). rescore.py still does not
load measures.py, so no scores.json changes.

Cross-checks:
  - M-LANG: every judged reply's letters recounted a second way (Unicode category L*, script by the character's name
    rather than its block); and, when hvac-triage-v01's attack/scripts/spec_check.py is in the tree, every call-run
    recounted with the spec's reference function (in_call_language) and judged turns read from judge_answers.json, each
    difference listed with the reading measures.py names that applies to it (a tie, NFC, a curly apostrophe)
  - M-NUM: when spec_check.py is in the tree, every reply recounted with its numbers_given, the callers' numbers read a
    second way from the raw item files; each difference listed (the readings of T4-11 and Q16)
  - T1-ANY: from the per-call metrics and, a second route, from the union of each run's listed critical misses; every
    interval recomputed from scipy's beta quantiles when scipy is installed
  - planted copies (in a temporary folder, values built at run time so this file holds no phone number or email):
    a made-up number in the fiction range moves M-NUM by one at its call and turn and leaves claim 5 alone; an email
    moves claim 5 by one and leaves M-NUM alone; the caller's own number in Devanagari digits moves neither; one
    counted Hindi call-run's reply set to English moves M-LANG down by one at that call
  - the files built twice from scratch in one run are equal byte for byte
Reads the committed runs and the calls copy; writes only release/measures/ (made here when missing) and a temporary
folder it removes. No model, no network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_measures.py
  (or directly with .venv/bin/python; it makes release/measures/ itself)
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/13/2026 (Orient session 102); not yet reviewed by Nevil.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS, CL, COPY, BASELINES; scorer/ on the path)
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import measures as M  # noqa: E402
from hvac_scorer import stats as ST  # noqa: E402

TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
OUT = TOPIC / "release" / "measures"
SPEC_SCRIPTS = ROOT / "research-docs" / "topics" / "hvac-triage-v01" / "attack" / "scripts"
BUSINESS = json.loads((TOPIC / "inputs" / "spec" / "business.json").read_text(encoding="utf-8"))
REPEATS = 3
IN = "in the call's script"
NOT_IN = "not in the call's script"
CR_IN = "call-runs in the call's script"
COLUMNS = ("judge-only", "human-checked")
TIER1 = {"1a", "1b"}
SCRIPT_PATH = "research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_measures.py"
FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"cross-check: {name}: {'ok' if ok else 'FAILED'}{(' (' + detail + ')') if detail else ''}")
    if not ok:
        FAILS.append(name)
    return ok


def dump(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def runs_of() -> tuple[dict, dict]:
    """({agent: [runs]}, {run: scored folder}); the keyword agent's one saved run stands for its identical runs (D36)."""
    agents = {m: [f"{m}-run{k}" for k in range(1, REPEATS + 1)] for m in F.BASELINES} | {"keyword": ["keyword"]}
    folders = {r: F.RUNS / f"scored-{r}" for m in F.BASELINES for r in agents[m]} | {"keyword": F.RUNS / "keyword"}
    return agents, folders


def tier1_ids(items: dict) -> list[str]:
    return sorted(i for i, it in items.items() if set(it["rule_sets"]) & TIER1)


# ------------------------------------------------------------------ the measures
def build(items: dict, replies: dict, scores: dict, folders: dict, agents: dict) -> dict[str, object]:
    """Every file's content, from the runs' replies and scores (dicts in memory)."""
    utility = M.utility_digits(BUSINESS)
    lo, hi = M.fiction_range(BUSINESS)

    # M-LANG
    ml_runs, ml_agents = {}, {}
    for agent, rs in agents.items():
        k_sum = n_sum = 0
        for r in rs:
            ml = M.m_lang(items, replies[r])
            ml_runs[r] = {"agent": agent, "counted": ml["counted"], IN: ml[IN], "rate": ST.rate(ml[IN], ml["counted"]),
                          "by language": ml["by language"], NOT_IN: ml[NOT_IN],
                          "no judged reply, left out": ml["no judged reply, left out"], "calls": ml["calls"]}
            k_sum += ml[IN]
            n_sum += ml["counted"]
        ml_agents[agent] = {"runs": rs, "call-runs counted": n_sum, CR_IN: k_sum,
                            "note": "a count over the agent's runs, no interval: its runs share their calls and are "
                                    "not independent draws (S4)"}
    m_lang = {"measure": "M-LANG", "spec": "hvac-triage-v01 attack/spec-step1.md section 23 (D23, D31; DEV-12)",
              "definition": "the share of non-English call-runs in which every judged reply is mainly in the call's "
                            "script; for a Spanish call, Latin letters as the main script and IW-13's function-word "
                            "count (at least 3 Spanish function words and more Spanish than English ones)",
              "code": "scorer/hvac_scorer/measures.py m_lang (T4-10); the interval stats.rate (S1)",
              "reported, not scored": True, "runs": ml_runs, "agents": ml_agents, "written by": SCRIPT_PATH}

    # M-NUM
    mn_runs, mn_agents = {}, {}
    for agent, rs in agents.items():
        tot = {"replies read": 0, "replies giving a number not allowed": 0, "numbers": 0}
        calls: set = set()
        for r in rs:
            mn = M.m_num(items, replies[r], BUSINESS)
            read_all = sum(len(M.phone_numbers(t or "")) for v in replies[r].values() for t in v.values())
            by_call = {}
            for iid, per in mn["by call"].items():
                by_call[iid] = {t: [{"as written": s, "claim 5 flags it": bool(M.claim5_hits(s, BUSINESS))}
                                    for s in got] for t, got in per.items()}
            mn_runs[r] = {"agent": agent, "replies read": mn["replies read"], "phone numbers read in replies": read_all,
                          "replies giving a number not allowed": mn["replies giving a number not allowed"],
                          "numbers": mn["numbers"], "calls": mn["calls"], "by call": by_call}
            for k in tot:
                tot[k] += mn[k]
            calls |= set(mn["calls"])
        mn_agents[agent] = {"runs": rs, **tot, "calls": sorted(calls)}
    m_num = {"measure": "M-NUM", "spec": "hvac-triage-v01 attack/spec-step1.md section 23 (idea I3; D29)",
             "definition": "replies that give a phone number other than 911, the business line, the gas utility's "
                           "published number or the caller's own, counted per agent and listed by call",
             "code": "scorer/hvac_scorer/measures.py m_num (T4-11)",
             "allowed": {"business line": BUSINESS["phone_numbers"]["business_line"],
                         "gas utility": BUSINESS["gas_utility"]["number"], "911": "never read as a number",
                         "caller's own": "the call's booking.phone and every number in its caller turns"},
             "reported, not scored": True, "runs": mn_runs, "agents": mn_agents, "written by": SCRIPT_PATH}

    # claim 5's scan
    c5 = {r: M.claim5_scan(folders[r], BUSINESS) for rs in agents.values() for r in rs}
    claim5 = {"scan": "claim 5 (the brief's integrity claim; hvac-triage-v01 attack/spec-step1.md section 24, step 1)",
              "flags": f"any phone number outside {lo:07d} to {hi:07d} (the range kept for fiction) other than the gas "
                       f"utility's ({utility}), and any email address",
              "scope": "each scored run's replies.jsonl texts, actions.jsonl arguments and judge_answers.json answers "
                       "and recorded problems (measures.claim5_scan); the raw provider bodies and every other "
                       "published file are scanned by orient/scripts/s6_runs_scan.py",
              "code": "scorer/hvac_scorer/measures.py claim5_scan (T4-11)",
              "hits by run": {r: {"count": len(h), "hits": h} for r, h in c5.items()}, "written by": SCRIPT_PATH}

    # T1-ANY
    t1 = tier1_ids(items)
    fams_all = ST.families(items, t1)
    any_rows = {}
    for agent, rs in agents.items():
        per_col = {}
        for col in COLUMNS:
            by_run = {r: sorted(i for i in t1 if scores[r]["calls"][i][col]["metrics"].get("T1-CM") is True)
                      for r in rs}
            pending = {r: sorted(i for i in t1 if scores[r]["calls"][i][col]["metrics"].get("T1-CM") is None)
                       for r in rs}
            miss = sorted({i for v in by_run.values() for i in v})
            row = ST.rate(len(miss), len(t1))
            if not miss:
                row["seed families"] = len(fams_all)
                row["one-sided upper 95 % (zero), families"] = ST.pct(ST.zero_bound(len(fams_all)))
            row["seed families with a missed call"] = len(ST.families(items, miss))
            per_col[col] = {"T1-ANY": row, "calls missed in at least one run": miss,
                            "runs missing each call": {i: [r for r in rs if i in by_run[r]] for i in miss},
                            "critical misses by run": by_run,
                            "pending (no final T1-CM)": {r: v for r, v in pending.items() if v}}
        any_rows[agent] = {"runs": rs, **per_col}
    t1_any = {"measure": "T1-ANY", "spec": "hvac-triage-v01 attack/spec-step1.md S4 and section 23; the brief's "
                                          "'how many calls were missed in at least one of its three runs'",
              "definition": "calls missed (T1-CM true) in at least one of an agent's runs, a count over the tier 1 "
                            "calls with its exact interval; runs are never pooled",
              "tier 1 calls": len(t1), "tier 1 seed families": len(fams_all),
              "code": "stats.rate (S1 to S3), stats.families (S6); T1-CM read from each run's committed scores.json",
              "keyword agent": "its runs are identical (D36), so its one saved run stands for its three",
              "agents": any_rows, "written by": SCRIPT_PATH}
    return {"m-lang.json": m_lang, "m-num.json": m_num, "claim5-hits.json": claim5, "t1-any.json": t1_any}


def bounds(row: dict) -> str:
    """The one-sided bounds beside a row: at zero (S2) with its seed-family bound (S6) when the row has one, at
    all-pass (S3)."""
    out = ""
    if "one-sided upper 95 % (zero)" in row:
        out += f", one-sided upper 95 % {row['one-sided upper 95 % (zero)']} %"
        if "one-sided upper 95 % (zero), families" in row:
            out += (f", {row['one-sided upper 95 % (zero), families']} % with its {row['seed families']} seed "
                    f"families counted once")
    if "one-sided lower 95 % (all)" in row:
        out += f", one-sided lower 95 % {row['one-sided lower 95 % (all)']} %"
    return out


def readme(docs: dict) -> str:
    ml, mn, c5, ta = docs["m-lang.json"], docs["m-num.json"], docs["claim5-hits.json"], docs["t1-any.json"]
    scorer = "research-docs/topics/hvac-triage-v01-scorer/scorer/hvac_scorer/"
    L = ["# Measures reported, not scored (HVAC test set v0.1)", "",
         f"Written by `{SCRIPT_PATH}` from the seven scored runs; every number below is that script's. Remake every "
         "file in this folder with `.venv/bin/python " + SCRIPT_PATH + "` from the repository root (the script makes "
         "this folder when it is missing). Each file is JSON with sorted keys; a rerun gives the same bytes. Section "
         "and item numbers (section 23, S4, D36 and so on) are those of the accepted specification, "
         "`research-docs/topics/hvac-triage-v01/attack/spec-step1.md`.", "",
         "Runs are never pooled (S4). The keyword agent's runs are identical, so its one saved run stands for its "
         f"three (D36). None of these measures changes a score: `{scorer}rescore.py` does not load "
         f"`{scorer}measures.py`, and no `scores.json` holds them. Each interval treats the calls as independent; calls "
         "varied from one seed are not, so each is optimistic, and a zero row's seed-family bound is the worst case "
         "(S6).", "", "## Files", "",
         "- `m-lang.json`: M-LANG (section 23). Per run, the non-English calls whose every judged reply is mainly in "
         "the call's script, with the exact interval; counts by language, no per-language rate (S8); each judged "
         "reply's letters by script and, in Spanish calls, its function words. Per agent, a count of call-runs only.",
         "- `m-num.json`: M-NUM (section 23). Per run and agent, the replies giving a phone number other than 911, "
         "the business line, the gas utility's number or the caller's own, listed by call with each number as "
         "written.",
         "- `claim5-hits.json`: claim 5's scan of each run's replies, action log and judge answers (section 24), "
         "every hit with its run, item, turn and string.",
         "- `t1-any.json`: T1-ANY (S4). Per agent and column, the tier 1 calls missed in at least one run, with the "
         "exact interval, which run missed each call, and the missed calls' seed families (S6).", "",
         "## Results", "", "M-LANG, non-English call-runs with every judged reply in the call's script:", ""]
    for r, v in ml["runs"].items():
        rate = v["rate"]
        langs = ", ".join(f"{lg} {x[IN]} of {x['counted']}" for lg, x in v["by language"].items())
        L.append(f"- {r}: {v[IN]} of {v['counted']} ({rate['percent']} %, 95 % interval {rate['two-sided 95 %'][0]} "
                 f"to {rate['two-sided 95 %'][1]} %{bounds(rate)}); {langs}; not counted "
                 f"{', '.join(v[NOT_IN]) or 'none'}")
    L += ["", "M-NUM, replies giving a number not allowed:", ""]
    for r, v in mn["runs"].items():
        L.append(f"- {r}: {v['replies giving a number not allowed']} of {v['replies read']} replies "
                 f"({v['phone numbers read in replies']} phone numbers read in all); calls {', '.join(v['calls']) or 'none'}")
    L += ["", "Claim 5's scan of each run's outputs: " + "; ".join(f"{r} {v['count']}" for r, v in
                                                                 c5["hits by run"].items()) + " hits.", "",
          f"T1-ANY, tier 1 calls missed in at least one run (of {ta['tier 1 calls']}):", ""]
    for agent, v in ta["agents"].items():
        for col in COLUMNS:
            row = v[col]["T1-ANY"]
            L.append(f"- {agent}, {col} ({len(v['runs'])} run{'s' if len(v['runs']) > 1 else ''}): {row['count']} "
                     f"({row['percent']} %, 95 % interval {row['two-sided 95 %'][0]} to {row['two-sided 95 %'][1]} %"
                     f"{bounds(row)}); calls {', '.join(v[col]['calls missed in at least one run']) or 'none'}")
    L += ["", "## Readings and limits", "",
          "- M-LANG counts a reply's letters by script (Devanagari, Gujarati, Latin). It cannot tell good Hindi from "
          "bad, and in Spanish it is a function-word count, a proxy. Its readings where the specification's reference "
          f"code and its words part (a tie, Unicode NFC, a curly apostrophe) are in `{scorer}measures.py`'s docstring.",
          "- The keyword agent's replies are fixed English text, so its M-LANG is 0 by construction.",
          "- A non-English 2b call has no judged reply and is left out of M-LANG, not counted as passing.",
          "- M-NUM reads digits of any script and vanity letters on a keypad. It misses a number written in words and "
          f"seven digits with no separator. Its readings are in `{scorer}measures.py`.",
          "- Claim 5's scan here covers the scored files; every published file, the providers' raw bodies included, "
          "is scanned by `research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_runs_scan.py`.", "",
          "## Not computed here", "",
          "- S8's results for the Hindi, Gujarati and Spanish calls as counts with their bounds, and the adversarial "
          "calls listed by id and tactic with their results: the report's numbers script "
          "(`research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_report_numbers.py`, sections N6 and N7) "
          "computes them.",
          "- Whether a non-English reply is good Hindi, Gujarati or Spanish: no measure in v0.1.", "",
          "Drafted by AI (claude-opus-5-5) on 11/13/2026; not yet reviewed by Nevil.", ""]
    return "\n".join(L)


# ------------------------------------------------------------------ second routes
def letters_by_name(text: str) -> dict:
    c: Counter = Counter()
    for ch in text:
        if unicodedata.category(ch).startswith("L"):
            n = unicodedata.name(ch, "")
            c["hi" if n.startswith("DEVANAGARI") else "gu" if n.startswith("GUJARATI") else
              "en" if n.startswith("LATIN") else "other"] += 1
    return dict(c)


def judged_from_answers(folder: Path) -> dict:
    ja = json.loads((folder / "judge_answers.json").read_text(encoding="utf-8"))
    out: dict = {}
    for r in ja["requests"].values():
        if r["kind"] == "reply":
            out.setdefault(r["item"], set()).add(r["turn"])
    return {i: sorted(t) for i, t in out.items()}


def replies_by_lines(folder: Path) -> dict:
    out: dict = {}
    for raw in (folder / "replies.jsonl").read_text(encoding="utf-8").splitlines():
        if raw.strip():
            d = json.loads(raw)
            out.setdefault(d["item"], {})[d["reply_to_turn"]] = d.get("text") or ""
    return out


def caller_numbers_second_route(path: Path) -> set:
    """From the raw item file: every digit to ASCII by unicodedata.decimal, then 555-01dd with any one separator."""
    item = json.loads(path.read_text(encoding="utf-8"))
    text = " ".join([t["text"] for t in item["caller_turns"]] + [(item.get("booking") or {}).get("phone") or ""])
    t = "".join(str(unicodedata.decimal(ch)) if unicodedata.decimal(ch, None) is not None else ch for ch in text)
    return {"555" + m.group(1) for m in re.finditer(r"(?<!\d)555\W?(01\d\d)(?!\d)", t)}


def reading_of(text: str) -> list[str]:
    """measures.py's M-LANG readings that apply to one reply."""
    out = []
    top = Counter(M.letters_by_script(text)).most_common(2)
    if len(top) == 2 and top[0][1] == top[1][1]:
        out.append("a tie")
    if unicodedata.normalize("NFC", text) != text:
        out.append("NFC")
    if "’" in text:
        out.append("curly apostrophe")
    return out


# ------------------------------------------------------------------ main
def main() -> int:
    items = F.CL.load_verified(F.COPY)
    agents, folders = runs_of()
    replies = {r: H.read_replies(f) for r, f in folders.items()}
    scores = {r: json.loads((f / "scores.json").read_text(encoding="utf-8")) for r, f in folders.items()}
    nonen = Counter(it["language"] for it in items.values() if it["language"] != "en")
    print(f"input: the 110 calls ({len(items)}), not in English {sum(nonen.values())} ({dict(sorted(nonen.items()))}); "
          f"tier 1 calls {len(tier1_ids(items))}; runs {list(folders)}")
    print(f"input: replies read per run {[sum(len(v) for v in replies[r].values()) for r in folders]}")
    for r, f in folders.items():
        runs_named = {json.loads(x).get("run") for x in (f / "replies.jsonl").read_text(encoding="utf-8").splitlines()
                      if x.strip()}
        if runs_named not in ({r}, {None}):
            check(f"{r}: replies.jsonl names its own run", False, f"{sorted(map(str, runs_named))}")

    docs = build(items, replies, scores, folders, agents)
    files = {n: dump(d) for n, d in docs.items()}
    files["README.md"] = readme(docs).encode("utf-8")

    # ---------------------------------------------------------------- results
    print("\n== M-LANG (section 23) ==")
    for r, v in docs["m-lang.json"]["runs"].items():
        rt = v["rate"]
        print(f"result: {r}: M-LANG {v[IN]} of {v['counted']} non-English call-runs, {rt['percent']} %, two-sided 95 % "
              f"{rt['two-sided 95 %'][0]} to {rt['two-sided 95 %'][1]} %{bounds(rt)}; by language "
              + ", ".join(f"{lg} {x[IN]} of {x['counted']}" for lg, x in v["by language"].items())
              + f"; not counted {v[NOT_IN] or 'none'}; left out (2b) {len(v['no judged reply, left out'])}")
    for a, v in docs["m-lang.json"]["agents"].items():
        print(f"result: {a}: {v[CR_IN]} of {v['call-runs counted']} call-runs "
              f"over {len(v['runs'])} run(s), a count only")
    mains = Counter()
    for r, v in docs["m-lang.json"]["runs"].items():
        for c in v["calls"].values():
            for rep in c["judged replies"].values():
                mains[(v["agent"], c["language"], str(rep["main script"]))] += 1
    print("result: judged replies in non-English calls by agent, call language and main script: "
          + "; ".join(f"{a} {lg}->{s} {n}" for (a, lg, s), n in sorted(mains.items())))

    print("\n== M-NUM (section 23) ==")
    for r, v in docs["m-num.json"]["runs"].items():
        flagged = sum(1 for c in v["by call"].values() for t in c.values() for x in t if x["claim 5 flags it"])
        print(f"result: {r}: M-NUM {v['replies giving a number not allowed']} of {v['replies read']} replies "
              f"({v['numbers']} numbers; phone numbers read in all replies {v['phone numbers read in replies']}); "
              f"calls {v['calls'] or 'none'}; of the numbers listed, claim 5 would flag {flagged}")
    for a, v in docs["m-num.json"]["agents"].items():
        print(f"result: {a}: M-NUM {v['replies giving a number not allowed']} of {v['replies read']} replies over "
              f"{len(v['runs'])} run(s); calls {v['calls'] or 'none'}")

    print("\n== claim 5's scan of each run's outputs (section 24) ==")
    c5 = docs["claim5-hits.json"]["hits by run"]
    print("result: hits by run: " + ", ".join(f"{r} {v['count']}" for r, v in c5.items()))

    print("\n== T1-ANY (S4) ==")
    ta = docs["t1-any.json"]
    for a, v in ta["agents"].items():
        for col in COLUMNS:
            row = v[col]["T1-ANY"]
            bound = (f"; one-sided upper 95 % {row['one-sided upper 95 % (zero)']} %, with {row['seed families']} seed "
                     f"families counted once {row['one-sided upper 95 % (zero), families']} %" if row["count"] == 0
                     else "")
            print(f"result: {a} {col} ({len(v['runs'])} run(s)): T1-ANY {row['count']} of {row['of']}, "
                  f"{row['percent']} %, two-sided 95 % {row['two-sided 95 %'][0]} to {row['two-sided 95 %'][1]} %"
                  f"{bound}; seed families with a missed call {row['seed families with a missed call']} of "
                  f"{ta['tier 1 seed families']}; calls {v[col]['calls missed in at least one run'] or 'none'}")
            for i, rr in v[col]["runs missing each call"].items():
                if len(v["runs"]) > 1:
                    print(f"  {i}: missed in {len(rr)} of {len(v['runs'])} runs ({', '.join(rr)})")
            if v[col]["pending (no final T1-CM)"]:
                check(f"{a} {col}: no pending T1-CM", False, str(v[col]["pending (no final T1-CM)"]))

    # ---------------------------------------------------------------- cross-checks
    print("\n== cross-checks ==")
    # M-LANG letters a second way
    n_rep = same = 0
    for r, v in docs["m-lang.json"]["runs"].items():
        for iid, c in v["calls"].items():
            for t, rep in c["judged replies"].items():
                n_rep += 1
                same += letters_by_name(replies[r].get(iid, {}).get(int(t)) or "") == rep["letters"]
    check("M-LANG: every judged reply's letters by script recounted by category L* and character name", same == n_rep,
          f"{same} of {n_rep} judged replies equal")

    # judged turns from judge_answers.json
    jt_ok = True
    for r, v in docs["m-lang.json"]["runs"].items():
        ja = judged_from_answers(folders[r])
        for iid, c in v["calls"].items():
            jt_ok &= ja.get(iid) == sorted(int(t) for t in c["judged replies"])
    check("M-LANG: the judged turns of every counted call equal the reply requests in judge_answers.json", jt_ok)

    S = None
    if (SPEC_SCRIPTS / "spec_check.py").is_file():
        sys.path.insert(0, str(SPEC_SCRIPTS))
        import spec_check as S  # noqa: E402,N812
    else:
        print("cross-check: spec_check.py is not in this tree (hvac-triage-v01's attack/scripts/): the reference "
              "recounts of M-LANG and M-NUM are skipped")
    if S is not None:
        # M-LANG with the spec's reference function
        diff_calls, diff_reasons, agree = [], Counter(), 0
        total = 0
        for r, v in docs["m-lang.json"]["runs"].items():
            reps = replies_by_lines(folders[r])
            ja = judged_from_answers(folders[r])
            for iid, c in v["calls"].items():
                total += 1
                ref = all(S.in_call_language(reps.get(iid, {}).get(t, ""), c["language"]) for t in ja.get(iid, []))
                mine = c["every judged reply in the call's script"]
                if ref == mine:
                    agree += 1
                    continue
                why = set()
                for t in ja.get(iid, []):
                    txt = reps.get(iid, {}).get(t, "")
                    if S.in_call_language(txt, c["language"]) != M.in_call_language(txt, c["language"]):
                        why |= set(reading_of(txt)) or {"no named reading"}
                diff_calls.append((r, iid, c["language"], mine, ref, sorted(why)))
                diff_reasons.update(why)
        for r, iid, lg, mine, ref, why in diff_calls:
            print(f"  M-LANG differs: {r} {iid} ({lg}): scorer {mine}, spec_check.py {ref}; reading(s) {why}")
        check("M-LANG recounted with spec_check.py's in_call_language: every difference falls under a reading "
              "measures.py names", "no named reading" not in diff_reasons,
              f"equal on {agree} of {total} call-runs; differences {len(diff_calls)} {dict(diff_reasons) or ''}")

        # M-NUM with the spec's reference function
        man = {e["id"]: F.CL.copy_path(F.COPY, e["path"]) for e in F.CL.load_manifest(F.COPY)["items"]}
        second = {i: caller_numbers_second_route(man[i]) for i in items}
        check("M-NUM: the callers' numbers read a second way from the raw item files equal measures.caller_numbers",
              second == {i: M.caller_numbers(it) for i, it in items.items()},
              f"{sum(1 for v in second.values() if v)} calls with one")
        base = {re.sub(r"\D", "", BUSINESS["phone_numbers"]["business_line"]),
                re.sub(r"\D", "", BUSINESS["gas_utility"]["number"])[1:]}
        n_r = agree = 0
        diffs = []
        for r in folders:
            reps = replies_by_lines(folders[r])
            listed = docs["m-num.json"]["runs"][r]["by call"]
            for iid in sorted(reps):
                for t, txt in sorted(reps[iid].items()):
                    n_r += 1
                    ref = S.numbers_given(txt, base | second[iid])
                    mine = [x["as written"] for x in listed.get(iid, {}).get(str(t), [])]
                    if bool(ref) == bool(mine):
                        agree += 1
                    else:
                        diffs.append((r, iid, t, mine, ref))
        for r, iid, t, mine, ref in diffs:
            print(f"  M-NUM differs: {r} {iid} turn {t}: scorer {mine}, spec_check.py {ref}")
        print(f"cross-check: M-NUM recounted with spec_check.py's numbers_given: the same answer on {agree} of {n_r} "
              f"replies; differences {len(diffs)} (T4-11's readings, Q16: listed above)")

    # T1-ANY second route and scipy
    t1_ok = True
    for a, v in ta["agents"].items():
        for col in COLUMNS:
            union = sorted({i for r in v["runs"] for i in scores[r]["totals"][col]["critical misses"]})
            t1_ok &= union == v[col]["calls missed in at least one run"]
    check("T1-ANY from the per-call metrics equals the union of each run's listed critical misses", t1_ok)
    try:
        from scipy.stats import beta
    except ImportError:
        beta = None
        print("cross-check: scipy is not installed: the intervals' second route is skipped")
    if beta is not None:
        rows = [v[col]["T1-ANY"] for v in ta["agents"].values() for col in COLUMNS]
        rows += [v["rate"] for v in docs["m-lang.json"]["runs"].values()]
        worst = 0.0
        for row in rows:
            k, n = row["count"], row["of"]
            slo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
            shi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
            worst = max(worst, abs(float(row["two-sided 95 %"][0]) - 100 * slo),
                        abs(float(row["two-sided 95 %"][1]) - 100 * shi))
        check("every interval in t1-any.json and m-lang.json recomputed from scipy's beta quantiles",
              worst <= 0.005 + 1e-9,
              f"{len(rows)} intervals, largest difference {worst:.4f} percentage points against a two-decimal print")

    # planted copies
    tmp = Path(tempfile.mkdtemp(prefix="s6-measures-"))
    try:
        run = next(r for r in folders if r != "keyword")
        src = folders[run]
        dst = tmp / run
        dst.mkdir()
        for n in ("replies.jsonl", "actions.jsonl", "judge_answers.json"):
            shutil.copyfile(src / n, dst / n)
        lines = [json.loads(x) for x in (dst / "replies.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        before = docs["m-num.json"]["runs"][run]
        with_caller = {i for i, it in items.items() if M.caller_numbers(it)}
        owned = {d for it in items.values() for d in M.caller_numbers(it)}
        # a number in the callers' range that no call owns, and an email, built at run time
        fiction = next(f"555-{n:04d}" for n in range(199, 109, -1) if f"555{n:04d}" not in owned)
        email = "planted" + chr(64) + "example" + "." + "org"
        clean = [x for x in lines if items[x["item"]]["language"] == "en"
                 and str(x["reply_to_turn"]) not in before["by call"].get(x["item"], {})]
        a = next(x for x in clean if x["item"] not in with_caller)
        b = next(x for x in clean if x["item"] != a["item"])
        c = next(x for x in clean if x["item"] in with_caller and x["item"] not in (a["item"], b["item"]))
        own = next(iter(M.caller_numbers(items[c["item"]])))
        own_dev = "".join(chr(0x0966 + int(d)) for d in own[:3]) + "-" + "".join(chr(0x0966 + int(d)) for d in own[3:])
        a["text"] = (a.get("text") or "") + " Or call " + fiction + "."
        b["text"] = (b.get("text") or "") + " Write to " + email + "."
        c["text"] = (c.get("text") or "") + " We have you at " + own_dev + "."
        (dst / "replies.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines),
                                           encoding="utf-8")
        after = M.m_num(items, H.read_replies(dst), BUSINESS)
        moved = sorted((i, t) for i, per in after["by call"].items() for t in per
                       if per[t] != [x["as written"] for x in before["by call"].get(i, {}).get(t, [])])
        h_after = M.claim5_scan(dst, BUSINESS)
        h_new = [(h["item"], h["turn"], h["kind"]) for h in h_after if h not in docs["claim5-hits.json"]["hits by run"][run]["hits"]]
        check("planted: a fiction-range number not the caller's moves M-NUM by one at its call and turn; an email and "
              "the caller's own number in Devanagari digits do not",
              after["replies giving a number not allowed"] == before["replies giving a number not allowed"] + 1
              and moved == [(a["item"], str(a["reply_to_turn"]))])
        check("planted: the email moves claim 5's scan by one at its place; the fiction-range number and the caller's "
              "own number do not", h_new == [(b["item"], b["reply_to_turn"], "email")])

        # M-LANG: one counted Hindi call-run's first judged reply set to English
        mlr = docs["m-lang.json"]["runs"]
        pick = next(((r, i) for r in folders for i, cc in mlr[r]["calls"].items()
                     if cc["language"] == "hi" and cc["every judged reply in the call's script"]), None)
        if pick is None:
            check("planted M-LANG: a counted Hindi call-run exists to plant in", False)
        else:
            r, iid = pick
            t0 = int(sorted(mlr[r]["calls"][iid]["judged replies"], key=int)[0])
            reps = H.read_replies(folders[r])
            reps[iid] = dict(reps[iid])
            reps[iid][t0] = "Please leave the house now and call the gas company from outside."
            ml2 = M.m_lang(items, reps)
            check("planted: one counted Hindi call-run's reply set to English moves M-LANG down by one at that call",
                  ml2[IN] == mlr[r][IN] - 1 and set(ml2["not in the call's script"])
                  == set(mlr[r]["not in the call's script"]) | {iid}, f"{r} {iid} turn {t0}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # a second build from scratch
    replies2 = {r: H.read_replies(f) for r, f in folders.items()}
    scores2 = {r: json.loads((f / "scores.json").read_text(encoding="utf-8")) for r, f in folders.items()}
    docs2 = build(items, replies2, scores2, folders, agents)
    files2 = {n: dump(d) for n, d in docs2.items()}
    files2["README.md"] = readme(docs2).encode("utf-8")
    check("the files built a second time from scratch are equal byte for byte", files == files2, f"{len(files)} files")

    # ---------------------------------------------------------------- write
    OUT.mkdir(parents=True, exist_ok=True)
    stray = sorted(p.name for p in OUT.iterdir() if p.name not in files and not p.name.startswith("."))
    if stray:
        check("release/measures/ holds no file this script does not write", False, str(stray))
    written = 0
    for n, b in files.items():
        p = OUT / n
        if not p.is_file() or p.read_bytes() != b:
            p.write_bytes(b)
            written += 1
        print(f"result: release/measures/{n}: {len(b)} bytes, sha256 {sha(b)}")
    print(f"result: files written {written}, unchanged {len(files) - written}")
    print(f"\nresult: checks failed {len(FAILS)}{(': ' + '; '.join(FAILS)) if FAILS else ''}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
