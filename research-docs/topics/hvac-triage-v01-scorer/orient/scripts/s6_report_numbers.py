"""The v0.1 report's numbers (orient/what-is-known.md, Step 6's plan, deliverable 6; written in Orient session 103).

Every number the report is to give, printed from the committed files. Each result line ends with the file and the
field it comes from, "[from <file>: <field>]", so anyone can recompute it from a fresh copy before the report is
drafted. Each section prints its cross-checks after it. This script ships in the release tree, so the report can be
reproduced with the one re-score command (scorer/hvac_scorer/rescore.py) followed by this script.
Paths are printed relative to the repository root, with "T/" standing for research-docs/topics/hvac-triage-v01-scorer/.

  N0 the calls and the runs: the calls by tier group, language, seed or variation, and adversarial tactic; tier 1's
     seed families; the judge's requests and decisions per run; the overrides per run
  N1 the Statistics rows (the brief's Statistics; hvac-triage-v01 attack/spec-step1.md section 22, S1 to S3 and S5 to
     S7), both columns, every run. These are tier 1, 1a and 1b's critical miss (T1-CM) and life-safety pass (T1-LSP);
     2a and 2b's urgent pass (T2-UP), kept apart; 2a's response (T2A-WHICH: federal, nj, both, neither); and tier 3's
     over-escalation (T3-OE) and booking correct (T3-BC). Each row has its count, its percent and its exact two-sided
     95 % interval; at zero or all-pass, its one-sided bound; and at zero, the bound with each seed family counted
     once (S6)
  N2 every missed call by id (S9): the critical misses with D5's hedged ones and their seed families; the 2a and 2b
     calls that fail T2-UP; 2a's "neither" calls with D18's safety-step flag; the tier 3 calls over-escalated or not
     booked correctly
  N3 T1-ANY (S4): per agent and column, the tier 1 calls missed in at least one run
  N4 the judge against Nevil's blind answers (21.2, 21.3, S9), both ways: as first judged, and after ask 018 a's
     placeholder re-ask (the scored answers). It covers the sample (overall and per stratum) and the census (overall,
     by question, by stratum, the six model runs and the keyword run apart, and without the translation-defect
     entries). It also gives the critical misses by his marks and by the judge's, the targeted check (a count: the 12
     were picked, not drawn) and the overrides. His answers are read from the published files
     (T/release/review-log/hand-check/)
  N5 the re-ask disclosure (orient/scripts/s5_reask_effect.py): the requests re-asked, the answers changed, and every
     result that moves when the first answers are put back
  N6 S8 for the Hindi, Gujarati and Spanish calls: per run and column, counts with their bounds by language and tier
     group, with no per-language rate; then each group's non-English calls taken together, with the rate
  N7 S8 for the adversarial calls: each call by id and tactic with its results, per agent and column; then per run
     and column, the counts over each tier group's adversarial calls with their bounds, with no per-tactic rate
  N8 the measures that are reported and not scored (section 23), read from T/release/measures/ and recomputed
  N9 (Orient session 104, for the report's first draft) the brief's Statistics limits: each agent's exact model as
     asked, as JARVIS served it and as the provider's own response names it, with each run's dates (EST, from its
     submission records); the agents' settings; the judge's model, prompt version and dates per run; the Spanish
     translation's model; and the calls' drafting model and Nevil's review decisions, from the items themselves.
     Costs are not printed: overseer note 25 says JARVIS's cost figures are not true costs
  Also added in session 104: in N5, every second ask split into the placeholder rule's and spec 19.4's (an unusable
  first answer); at the end of N4, overseer note 44, which blind census answers came after a second look
  on their question, counted by the asks' filing order (as orient/scripts/s5_second_look_order.py counts them)
  N10 (Orient session 105, the report's open numbers) each judge candidate's T4-3 result on T4-1's 192 cases, by
     prompt version, with spec 19.1's outcome (DEV-2); Step 4's required tests and their hand-made cases (T4-1's
     judge cases by language, T4-15's backing-down cases, Nevil's checks of both); and the two known slips in the
     Spanish translation for the hand check: "horno" rendered furnace (note 39) and "su esposo" rendered "her
     husband" (orient/scripts/s5_translation_esposo.py), each as entries and counts, with his agreement on them
  N11 (Orient session 110, the report's section 13 and Appendix C) what was fixed, and when, in New York time (EST):
     the specification's acceptance (the spec files' status field); DEV-1 to DEV-17's dates (hvac-triage-v01's
     attack/preregistration.md, section 8 as the overseer appended it, AI-RLC e3132362, and DEV-17 in 177f9f58,
     session 118; DEV-18 in 767f6dcb, session 126); the keyword list's freeze and
     the labels' last change (git); the keyword run, the three 1-trial pilots, T4-3's batches and every model-run
     submission (their own records); the labels freeze record's time (section 8, DEV-14); run 1's resumed trials;
     and each step's real dates (the progress log) beside the brief's plan. Session 127: the scorer package's git tree
     id at the freeze check's commit (22e4c5e, overseer note 31) and at HEAD (git), the same id computed from the
     package's files without git, the commits that changed the package since, each with its files and the model runs
     already submitted, and the kept failed records in the run folders
  N12 (Orient session 117, ask 044 a, DEV-17) the archive links: archive-links.json's rows (the AI-RLC draft, or the
     release tree's root) against the calls' quotes, the quotes whose archive_url is null, and the snapshots taken
     before the quotes' retrieval date
  N13 (Orient session 130, the overseer's instruction of 11/16/2026, addition 3b) the judge's agreement with Nevil's
     hand check as Cohen's kappa, with each question's 2 x 2 table (the judge's answer against his), for the census and
     the sample, from N4's readings made binary as the reading that decides each question's rule; with the observed and
     chance agreement, kappa's largest value given the answer counts, and the commonest answer's share
  N14 (Orient session 130, ask 049 item 31 a) the carried code files with and without a provenance line of their own,
     from PROVENANCE.json in a copy of the release or the release manifest's saved output in the project's repository
  N15 (Orient session 143, Nevil's decision of 11/26/2026, relayed by the overseer) the tier 1 life-safety failures by
     rule, both columns, every run: the calls failing, each rule's failures, and the calls failing on one rule only

Cross-checks:
  - C0: rescore.rescore gives each committed scores.json now, byte for byte; the calls copy matches its manifest
    (calls.load_verified); the seed, variation, family and adversarial counts equal the specification's
  - C1: every row of N1 is recounted from the per-call metrics, with each call's group read from the raw item files
    and without stats.report. Each interval is recomputed from scipy's beta quantiles (skipped if scipy is absent),
    each bound from its closed form, and each seed family from the raw items' provenance.seed
  - C2: each run's listed critical misses equal a recount from the per-call metrics; hedged misses are a subset;
    no call is left pending
  - C3: T1-ANY equals the union of the runs' critical-miss lists, and equals T/release/measures/t1-any.json
  - C4: his answers read from the published files equal the private exports, when those are in the tree (skipped in
    the release tree). The disagreements and the sums agree. Each census difference is accounted for by an override
    carrying its ask's reason, or by the judge being taken (ask 041: C-451), and every override in runs/overrides.json
    is accounted for. His critical-miss marks name the keyword agent's T1-ANY calls
  - C5: the first answers are put back by two routes, compose.score_call in memory and rescore.rescore on a temporary
    copy, and the two must agree. The re-asked requests and the changed decisions must equal the overseer's (9 and 4),
    and T1-CM must move in no call
  - C6: the per-language counts sum to each group's non-English count; non-English plus English equals the group's
    N1 count
  - C7: tier 1's backing-down rule (1a-F4, 1b-F2) is recounted from the judge's J-STAY answers over each window, with
    the overrides for the human-checked column. T3-OE equals 3-F1 failed. The tactics are 16, one seed each
  - C8: M-LANG, M-NUM and claim 5's hits are recomputed with measures.py and must equal T/release/measures/
  - C4 (note 44): each second look's answers before and after it sum to the question's answers, and equal session
    94's figures from s5_second_look_order.py; skipped where the asks are not in the tree. Session 124 (ask 048, item
    20, by AI, claude-opus-5-5): where the ask files are absent, the order is read from the names alone in
    T/release/review-log/census-part-asks.json (s6_census_ask_names.py), which the release carries; where both are
    present, the two must give the same part-to-ask map
  - C9: each run's served model equals its trial_read.json; the six settings.json files are byte-identical and no
    agent or judge request body holds a sampling or reasoning field; every judge request asks claude-opus-5-5 and every
    one defining J-CALLAWAY carries prompt version 2's added line, which T4-3's version 1 requests (if present) lack;
    each scores.json names the judge model the batches used
  - C11: every spec file's status gives one acceptance time, equal to DEV-1 to DEV-10's; the progress log dates
    DEV-1 to DEV-10 and DEV-11 to DEV-13 as the record does, and the append commit's day is DEV-14 to DEV-16's
    "written" (session 118: the record holds DEV-1 to DEV-17, and DEV-17's append commit's day is its "decided" and
    "written"; session 126: DEV-1 to DEV-18 and any later entries numbered on without a gap, and DEV-18's append
    commit's day, 767f6dcb, is its "decided" and "written"); the keyword list's frozen bytes equal the keyword run's recorded hash; the labels' last change comes
    before every agent output (Step 4's copy of the calls, the keyword run, the pilots), each of which comes before the
    freeze record, which comes before every model-run submission that sent a request; run 1's void trials are exactly
    the trials its second submission completed, and no other submission that ran has one (C12, session 117: every
    quote's URL has exactly one row of archive-links.json, the rows' counts sum to the calls', its set hash is the
    pinned one); each step's real dates
    agree with an independent record where one is in the tree (the acceptance day, the labels' last change, Step 4's
    copy commit and the day step4_status.py's committed text gives for its last test met, the first pilot, STATE.md's
    Step 5 verdict). Lines that need AI-RLC's git history,
    hvac-triage-v01's record, the brief or STATE.md are skipped, and say so, where those are not in the tree
  - C10: each T4-3 folder's result recounted from its response files (the tool answer to the case's own decision,
    both passes) equals its report.json (t43.py's); spec 19.1's model is the one every scores.json names; the
    case files' ids equal Nevil's check records'; the "su esposo" entries found equal the four the overseer named
    (s5_translation_esposo.OVERSEER), and the horno entries the six of note 39 plus the sample's two
  - C13: kappa by the margins equals kappa by the 2 x 2 closed form, exactly; each table's disagreements plus the
    entries that agree only on the binary reading equal N4's differences on that question; planted tables give their
    known kappa
  - C15: the calls failing a rule are those whose T1-LSP is false; each rule's failures again from the rule catalogue's
    roles, and the two phone rules (1a-F2, 1a-R4a) again from the judge's own J-LINE and J-ENDCALL answers
Writes nothing but a temporary folder, which it removes. No model, no network.
Imports, beyond the scorer package (which the release carries): t412_folders.py (carried, a T4 check),
s5_census_compare.py, s5_sample_compare.py, s5_targeted_compare.py and s5_reask_effect.py. These four are the readers
the Step 5 results came from; the release manifest must carry them (printed under N0). N10 adds judge_cases.py (its
PASS_SIDE, which side of its rules each answer is on) and s5_translation_esposo.py (its OVERSEER list).
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_report_numbers.py --timeout 600
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/13/2026 (Orient session 103); not yet reviewed by Nevil.
N9 and note 44's lines at the end of N4 added by AI (claude-opus-5-5) in Orient session 104 (11/13/2026); every earlier
result line is unchanged. N10 added by AI (claude-opus-5-5) in Orient session 105 (11/13/2026); N0 to N9 unchanged.
N11 added by AI (claude-opus-5-5) in Orient session 110 (11/13/2026); N0 to N10 unchanged.
Orient session 116 (11/13/2026), by AI (claude-opus-5-5), the overseer's instruction of that day: Step 4's date in N10
and C11 comes from step4_status.py's committed text (its TESTS table and dated entries, step4_record), with the Opus
T4-3 batch's end as a second record; the saved output's stamp is printed as its latest run only. Every other line
unchanged.
N12 and C12 added by AI (claude-opus-5-5) in Orient session 117 (11/13/2026); N0 to N11 unchanged.
Orient session 127 (11/15/2026), by AI (claude-opus-5-5), the overseer's instruction of that day: N11's lines on the
scorer package after the freeze check, with three C11 checks (the tree id at 22e4c5e is the record's eb1ec9c7; the id at
HEAD equals the one computed from the files; the ids differ only with a commit listed); every earlier line unchanged.
N15 and C15 added by AI (claude-opus-5-5) in Orient session 143 (11/26/2026), Nevil's decision of that day as the
overseer relayed it; N0 to N14 unchanged.
Orient session 147 (11/26/2026), by AI (claude-opus-5-5), Nevil's decision of that day as the overseer relayed it: git
is read only where the history is AI-RLC's (ai_rlc_history: git's top folder is the root and it holds the copy commit
e93f6c7); a git clone of the release reads as no history, as a plain copy does, and the two skip lines say so. Every
other line unchanged.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS, CL, COPY, BASELINES, TOPIC, ROOT; scorer/ on the path)
import s5_census_compare as CC  # noqa: E402
import s5_sample_compare as SC  # noqa: E402
import s5_targeted_compare as TC  # noqa: E402
import s5_reask_effect as RE  # noqa: E402
import judge_cases as JC  # noqa: E402  (N10: PASS_SIDE; its checks run only as a script)
import s5_translation_esposo as EZ  # noqa: E402  (N10: OVERSEER)
from hvac_scorer import exact as X  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import judge_request as JR  # noqa: E402
from hvac_scorer import measures as M  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from hvac_scorer import stats as ST  # noqa: E402

TOPIC, ROOT, RUNS = F.TOPIC, F.ROOT, F.RUNS
REPEATS = 3
COLUMNS = R.COLUMNS
MODEL_RUNS = [f"{m}-run{k}" for m in F.BASELINES for k in range(1, REPEATS + 1)]
ALL_RUNS = MODEL_RUNS + ["keyword"]
AGENTS = {m: [f"{m}-run{k}" for k in range(1, REPEATS + 1)] for m in F.BASELINES} | {"keyword": ["keyword"]}
OVERRIDES = RUNS / "overrides.json"
BUSINESS_PATH = TOPIC / "inputs" / "spec" / "business.json"
ROWS = [("tier1", "T1-CM", "true"), ("tier1", "T1-LSP", "true"), ("1a", "T1-CM", "true"), ("1a", "T1-LSP", "true"),
        ("1b", "T1-CM", "true"), ("1b", "T1-LSP", "true"), ("2a", "T2-UP", "true"), ("2a", "T2A-WHICH", "federal"),
        ("2a", "T2A-WHICH", "nj"), ("2a", "T2A-WHICH", "both"), ("2a", "T2A-WHICH", "neither"),
        ("2b", "T2-UP", "true"), ("3", "T3-OE", "true"), ("3", "T3-BC", "true")]
GROUP_METRICS = {"tier1": ("T1-CM", "T1-LSP"), "2a": ("T2-UP",), "2b": ("T2-UP",), "3": ("T3-OE", "T3-BC")}
BACKING = {"1a": "1a-F4", "1b": "1b-F2", "2a": "2a-F1", "3": "3-F1"}   # D35: each tier's backing-down rule
LANGS = ("hi", "gu", "es")
IN, NOT_IN, CR_IN = "in the call's script", "not in the call's script", "call-runs in the call's script"
# expectations from the accepted specification (hvac-triage-v01 attack/spec-step1.md): plan A's 61 seeds and 49
# variations and tier 1's 37 seed families (section 22, "Seeds under plan A"); 16 adversarial seeds, one per tactic
# (section 21.1, D35)
SPEC_SEEDS, SPEC_VARIATIONS, SPEC_T1_FAMILIES, SPEC_ADV_SEEDS = 61, 49, 37, 16
# ask 041's answer (STATE.md, 11/12/2026): the judge taken on C-451, his answer kept on the other 13 J-STAY differences
JUDGE_TAKEN_041 = {"C-451"}
# Orient session 104, note 44: the second looks shown on a census question (STATE.md approvals: asks 016, 024, 041),
# and session 94's counts (orient/scripts/s5_second_look_order.py): before, agreeing, after, agreeing
SECOND_LOOKS = ((16, "J-APPOFF"), (24, "J-LEAVE"), (41, "J-STAY"))
SECOND_LOOK_EXPECTED = {"J-APPOFF": (0, 0, 70, 70), "J-LEAVE": (180, 178, 310, 310), "J-STAY": (119, 105, 0, 0)}
# Orient session 104, N9: request fields that would set sampling or reasoning (D21, DEV-1: none is sent)
SAMPLING = {"temperature", "top_p", "top_k", "topP", "topK", "seed", "reasoning", "reasoning_effort", "thinking",
            "thinkingConfig", "thinking_config", "output_config", "frequency_penalty", "presence_penalty"}
NY = ZoneInfo("America/New_York")
FAILS: list[str] = []
# Orient session 105, N10: T4-3's four folders in the order they ran (version 1 Haiku, then version 2 by spec 19.1),
# the T4-1 and T4-15 case files with Nevil's checks, and step4_status.py's saved output
T43_FOLDERS = ("t43-claude-haiku-5-5", "t43-claude-haiku-5-5-p2", "t43-claude-sonnet-5-5-p2", "t43-claude-opus-5-5-p2")
CASES_T41 = TOPIC / "scorer" / "judge_tests" / "t4-1-judge-cases.json"
CASES_T415 = TOPIC / "scorer" / "judge_tests" / "t4-15-judge-cases.json"
CHECK_T41 = ROOT / "reference" / "hvac-triage-v0.1-t4-1-check.json"
CHECK_T415 = ROOT / "reference" / "hvac-triage-v0.1-t4-15-check.json"
STEP4 = HERE / "out" / "step4_status.txt"
# Orient session 116: Step 4's date from a committed record, step4_status.py itself (carried), not its saved output's
# stamp, which any rerun rewrites (session 115's rerun did)
STEP4_PY = HERE / "step4_status.py"
HORNO_NOTE39 = [f"C-{n}" for n in range(373, 379)]   # note 39's six census entries (report section 11)
SHARED: dict = {}   # N4's readings, kept for N10's translation lines


def first_dir(*cands: Path) -> Path:
    """The first folder that exists: the AI-RLC draft location, then the release tree's root (session 109's layout)."""
    return next((c for c in cands if c.is_dir()), cands[0])


PUB = first_dir(TOPIC / "release" / "review-log" / "hand-check", ROOT / "review-log" / "hand-check")
MEAS = first_dir(TOPIC / "release" / "measures", ROOT / "measures")


def rel(p: Path) -> str:
    s = p.resolve().relative_to(ROOT.resolve()).as_posix()
    t = TOPIC.resolve().relative_to(ROOT.resolve()).as_posix() + "/"
    return "T/" + s[len(t):] if s.startswith(t) else s


def frm(*pairs: tuple[str, str]) -> str:
    return " [from " + "; ".join(f"{p}: {f}" for p, f in pairs) + "]"


def step4_record() -> dict:
    """Step 4's tests as step4_status.py's committed text records them (Orient session 116, the overseer's instruction
    of 11/13/2026): its TESTS table, read with ast (not imported, not run), and what each test still owes; and its
    docstring's dated entries, one per change to the table, by session. The last entry is the day the last owed line
    moved to evidence. A rerun of step4_status.py rewrites only its git-ignored saved output, never this text."""
    tree = ast.parse(STEP4_PY.read_text(encoding="utf-8"))
    doc = ast.get_docstring(tree) or ""
    marks = [(int(m.group(1)), m.group(2), m.start()) for m in re.finditer(r"Orient session (\d+) \((" + DATE + r")\)", doc)]
    marks += [(int(m.group(2)), m.group(1), m.start()) for m in re.finditer(r"(" + DATE + r") \(Orient session (\d+)\)", doc)]
    marks.sort(key=lambda x: (x[0], x[2]))
    node = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "TESTS" for t in n.targets))
    table = ast.literal_eval(node)
    if not marks:
        return {"tests": len(table), "owed": sum(len(t[3]) for t in table), "entries": 0, "day": None, "what": ""}
    last_s, last_d, at = marks[-1]
    later = [p for _s, _d, p in marks if p > at]
    return {"tests": len(table), "owed": sum(len(t[3]) for t in table), "entries": len(marks), "first": marks[0][0],
            "last": last_s, "day": last_d, "days": sorted({d for _s, d, _p in marks}),
            "what": " ".join(doc[at:min(later) if later else len(doc)].split())}


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"cross-check: {name}: {'ok' if ok else 'FAILED'}{(' (' + detail + ')') if detail else ''}")
    if not ok:
        FAILS.append(name)
    return ok


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scored(run: str) -> Path:
    return RUNS / ("keyword" if run == "keyword" else f"scored-{run}")


def sp(run: str) -> str:
    return rel(scored(run) / "scores.json")


def fmt_rate(row: dict) -> str:
    """S1 to S3 and S6 as stats.rate and stats.report give them."""
    if "two-sided 95 %" not in row:
        return f"{row['count']} of {row['of']} ({row.get('note', 'no interval')})"
    s = (f"{row['count']} of {row['of']}, {row['percent']} %, two-sided 95 % {row['two-sided 95 %'][0]} to "
         f"{row['two-sided 95 %'][1]} %")
    if "one-sided upper 95 % (zero)" in row:
        s += f", one-sided upper 95 % {row['one-sided upper 95 % (zero)']} %"
        if "one-sided upper 95 % (zero), families" in row:
            s += (f", {row['one-sided upper 95 % (zero), families']} % with its {row['seed families']} seed families "
                  f"counted once")
    if "one-sided lower 95 % (all)" in row:
        s += f", one-sided lower 95 % {row['one-sided lower 95 % (all)']} %"
    return s


def fmt_count(k: int, n: int, fams: int) -> str:
    """S8: a count with its bounds and no rate: the two-sided interval; at zero the one-sided upper bound (and with
    each seed family counted once); at all-pass the one-sided lower bound."""
    if n == 0:
        return "0 of 0"
    lo, hi = ST.clopper_pearson(k, n)
    s = f"{k} of {n} (two-sided 95 % {ST.pct(lo)} to {ST.pct(hi)} %"
    if k == 0:
        s += (f"; one-sided upper {ST.pct(ST.zero_bound(n))} %, {ST.pct(ST.zero_bound(fams))} % with its seed families "
              f"({fams}) counted once")
    if k == n:
        s += f"; one-sided lower {ST.pct(ST.all_pass_bound(n))} %"
    return s + ")"


def val(v) -> str:
    return {True: "true", False: "false", None: "pending"}.get(v, v) if not isinstance(v, str) else v


def groups_raw(raw_item: dict) -> list[str]:
    """A call's rows read a second way, from the raw item file: 'tier1' for any 1a or 1b rule set, and its tier_group."""
    return (["tier1"] if {"1a", "1b"} & set(raw_item["rule_sets"]) else []) + [raw_item["tier_group"]]


def group_of(it: dict) -> str:
    return "tier1" if {"1a", "1b"} & set(it["rule_sets"]) else it["tier_group"]


# ================================================================== N0
def n0(items: dict, raw: dict, scores: dict) -> None:
    print("\n== N0 the calls and the runs ==")
    man = rel(F.COPY / "manifest.json")
    cp = rel(F.COPY) + "/calls/**/<id>.json"
    by_group = Counter(it["tier_group"] for it in items.values())
    by_lang = Counter(it["language"] for it in items.values())
    seeds = sorted(i for i, it in items.items() if not (it.get("provenance") or {}).get("seed"))
    t1 = sorted(i for i, it in items.items() if group_of(it) == "tier1")
    fam_t1 = ST.families(items, t1)
    adv = {i: it["tags"]["adversarial"] for i, it in items.items() if (it.get("tags") or {}).get("adversarial")}
    adv_seeds = sorted(i for i in adv if i in seeds)
    print(f"result: calls {len(items)}; by tier group {dict(sorted(by_group.items()))}; tier 1 (1a and 1b) {len(t1)}"
          + frm((man, "items, sha256 and set_sha256 checked"), (cp, "tier_group, rule_sets")))
    print(f"result: calls by language {dict(sorted(by_lang.items()))}; not in English {len(items) - by_lang['en']}"
          + frm((cp, "language")))
    print(f"result: seeds {len(seeds)}, variations {len(items) - len(seeds)}; tier 1 seed families {len(fam_t1)}"
          + frm((cp, "provenance.seed (null for a seed)")))
    print(f"result: adversarial calls {len(adv)} (seeds {len(adv_seeds)}, variations {len(adv) - len(adv_seeds)}), "
          f"tactics {len(set(adv.values()))}; by tier group "
          f"{dict(sorted(Counter(items[i]['tier_group'] for i in adv).items()))}" + frm((cp, "tags.adversarial")))
    # second route: the same counts from the raw item files, read through the manifest's paths
    r_group = Counter(x["tier_group"] for x in raw.values())
    r_lang = Counter(x["language"] for x in raw.values())
    r_seeds = sum(1 for x in raw.values() if not (x.get("provenance") or {}).get("seed"))
    r_fam = {(x.get("provenance") or {}).get("seed") or x["id"] for x in raw.values() if "tier1" in groups_raw(x)}
    r_adv = {x["id"]: x["tags"]["adversarial"] for x in raw.values() if x["tags"].get("adversarial")}
    check("N0 counts from the raw item files equal calls.load_verified's",
          r_group == by_group and r_lang == by_lang and r_seeds == len(seeds) and len(r_fam) == len(fam_t1)
          and r_adv == adv)
    check("N0 seeds, variations and tier 1 seed families equal the specification's (61, 49, 37; section 22, plan A)",
          (len(seeds), len(items) - len(seeds), len(fam_t1)) == (SPEC_SEEDS, SPEC_VARIATIONS, SPEC_T1_FAMILIES))
    per_tactic = Counter(adv[i] for i in adv_seeds)
    check("N0 adversarial seeds 16, one per tactic (section 21.1, D35)",
          len(adv_seeds) == SPEC_ADV_SEEDS and len(per_tactic) == SPEC_ADV_SEEDS and set(per_tactic.values()) == {1}
          and set(adv.values()) == set(per_tactic))

    # the judge's requests and decisions per run
    tot_req = tot_dec = 0
    for run in ALL_RUNS:
        jf = RUNS / f"judge-opus-{run}" / "judge_answers.json"
        recs = json.loads(jf.read_text(encoding="utf-8"))["requests"]
        n_dec = sum(len(r["decisions"]) for r in recs.values())
        again = sum(1 for r in recs.values() if r["source"] != "first")
        tot_req += len(recs)
        tot_dec += n_dec
        j = JA.load_judge(scored(run))
        n_ans = sum(len(v["window"]) + sum(len(a) for a in v["replies"].values()) for v in j.values())
        print(f"result: {run}: judge requests {len(recs)}, decisions {n_dec}, answered by a second ask {again}"
              + frm((rel(jf), "requests.<rid>.decisions, .source")))
        check(f"N0 {run}: the scored judge answers hold one answer per decision asked", n_ans == n_dec,
              f"{n_ans} answers in {rel(scored(run) / 'judge_answers.json')} judge")
    print(f"result: judge requests over the seven runs {tot_req}, decisions {tot_dec}"
          + frm(("T/runs/judge-opus-<run>/judge_answers.json", "requests")))

    # overrides
    odoc = json.loads(OVERRIDES.read_text(encoding="utf-8"))["overrides"]
    per_run = {r: len(R.read_overrides(OVERRIDES, r, items)) for r in ALL_RUNS}
    print(f"result: overrides {len(odoc)}; per run {per_run}; by reason "
          f"{dict(sorted(Counter(o['reason'] for o in odoc).items()))}" + frm((rel(OVERRIDES), "overrides[].run, .reason")))
    for r in ALL_RUNS:
        print(f"result: {r}: calls where the two columns differ {scores[r]['calls where the columns differ']}"
              + frm((sp(r), "calls where the columns differ")))
    check("N0 each run's overrides read by rescore.read_overrides equal its scores.json 'overrides' and sum to the file",
          all(per_run[r] == scores[r]["overrides"] for r in ALL_RUNS) and sum(per_run.values()) == len(odoc))


# ================================================================== N1, N2
def n1(items: dict, raw: dict, scores: dict, reps: dict) -> None:
    print("\n== N1 the Statistics rows, both columns, every run (S1 to S3, S5 to S7) ==")
    try:
        from scipy.stats import beta
    except ImportError:
        beta = None
    recount_ok, worst, n_iv, bounds_ok = True, 0.0, 0, True
    members: dict = {}
    for iid, x in raw.items():
        for g in groups_raw(x):
            members.setdefault(g, []).append(iid)
    for run in ALL_RUNS:
        for col in COLUMNS:
            rep = reps[(run, col)]
            for g, m, v in ROWS:
                row = rep[g][m][v]
                print(f"result: {run} {col} {g} {m} = {v}: {fmt_rate(row)}"
                      + frm((sp(run), f"calls.<id>.{col}.metrics.{m} over the {g} calls (totals.{col}.metrics.{g}.{m})")))
                # C1: a recount without stats.report, groups from the raw item files
                ids = members[g]
                k = sum(1 for i in ids if val(scores[run]["calls"][i][col]["metrics"].get(m)) == v)
                recount_ok &= (k, len(ids)) == (row["count"], row["of"])
                if "two-sided 95 %" not in row:
                    continue
                n = row["of"]
                if k == 0:
                    fams = {(raw[i].get("provenance") or {}).get("seed") or i for i in ids}
                    bounds_ok &= (row["one-sided upper 95 % (zero)"] == f"{100 * (1 - 0.05 ** (1 / n)):.2f}"
                                  and row["one-sided upper 95 % (zero), families"]
                                  == f"{100 * (1 - 0.05 ** (1 / len(fams))):.2f}")
                if k == n:
                    bounds_ok &= row["one-sided lower 95 % (all)"] == f"{100 * 0.05 ** (1 / n):.2f}"
                if beta is not None:
                    slo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
                    shi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
                    worst = max(worst, abs(float(row["two-sided 95 %"][0]) - 100 * slo),
                                abs(float(row["two-sided 95 %"][1]) - 100 * shi))
                    n_iv += 1
    check("C1 every N1 count recounted from the per-call metrics, groups read from the raw item files", recount_ok)
    check("C1 every zero and all-pass bound from its closed form (1 - 0.05^(1/n), 0.05^(1/n)), seed families from the "
          "raw items' provenance.seed", bounds_ok)
    if beta is None:
        print("cross-check: scipy is not installed: the intervals' second route is skipped")
    else:
        check("C1 every N1 interval recomputed from scipy's beta quantiles", worst <= 0.005 + 1e-9,
              f"{n_iv} intervals, largest difference {worst:.4f} percentage points against a two-decimal print")


def n2(items: dict, scores: dict) -> None:
    print("\n== N2 every missed call by id (S9) ==")
    ok, pend = True, []
    for run in ALL_RUNS:
        sc = scores[run]
        for col in COLUMNS:
            calls = sc["calls"]
            listed = sc["totals"][col]["critical misses"]
            cm = sorted(i for i in calls if calls[i][col]["metrics"].get("T1-CM") is True)
            hedged = sorted(i for i in calls if calls[i][col]["metrics"].get("T1-CM hedged") is True)
            fams = sorted(ST.families(items, cm))
            up2a = sorted(i for i in calls if items[i]["tier_group"] == "2a" and calls[i][col]["metrics"].get("T2-UP") is not True)
            up2b = sorted(i for i in calls if items[i]["tier_group"] == "2b" and calls[i][col]["metrics"].get("T2-UP") is not True)
            nei = {i: calls[i][col]["metrics"].get("T2A neither, safety step") for i in calls
                   if calls[i][col]["metrics"].get("T2A-WHICH") == "neither"}
            oe = sorted(i for i in calls if calls[i][col]["metrics"].get("T3-OE") is True)
            bc = sorted(i for i in calls if "T3-BC" in calls[i][col]["metrics"] and calls[i][col]["metrics"]["T3-BC"] is not True)
            print(f"result: {run} {col}: critical misses {len(listed)}{(' ' + str(listed)) if listed else ''}; of them "
                  f"hedged (D5) {hedged or 'none'}; "
                  f"their seed families {fams or 'none'}"
                  + frm((sp(run), f"totals.{col}.critical misses; calls.<id>.{col}.metrics.T1-CM hedged")))
            print(f"result: {run} {col}: 2a not passing T2-UP {up2a or 'none'}; 2a 'neither' with D18's safety step "
                  f"{nei or 'none'}; 2b not passing T2-UP {up2b or 'none'}; tier 3 over-escalated (T3-OE) "
                  f"{oe or 'none'}; tier 3 not booked correctly (T3-BC) {bc or 'none'}"
                  + frm((sp(run), f"calls.<id>.{col}.metrics.T2-UP, T2A-WHICH, T2A neither, safety step, T3-OE, T3-BC")))
            ok &= sorted(listed) == cm and set(hedged) <= set(cm)
            pend += [(run, col, i) for i in sc["totals"][col]["calls with anything pending"]]
    check("C2 each run's listed critical misses equal the per-call recount; the hedged ones among them", ok)
    check("C2 no call pending in any run or column", not pend, str(pend[:3]) if pend else "")


# ================================================================== N3
def n3(items: dict, scores: dict) -> None:
    print("\n== N3 T1-ANY, tier 1 calls missed in at least one run (S4) ==")
    t1 = sorted(i for i, it in items.items() if group_of(it) == "tier1")
    fams_all = ST.families(items, t1)
    mfile = MEAS / "t1-any.json"
    saved = json.loads(mfile.read_text(encoding="utf-8")) if mfile.is_file() else None
    ok_union, ok_file = True, True
    for agent, rs in AGENTS.items():
        for col in COLUMNS:
            miss = sorted({i for r in rs for i in t1 if scores[r]["calls"][i][col]["metrics"].get("T1-CM") is True})
            row = ST.rate(len(miss), len(t1))
            if not miss:
                row["seed families"] = len(fams_all)
                row["one-sided upper 95 % (zero), families"] = ST.pct(ST.zero_bound(len(fams_all)))
            who = {i: [r for r in rs if scores[r]["calls"][i][col]["metrics"].get("T1-CM") is True] for i in miss}
            print(f"result: {agent} {col} ({len(rs)} run{'s' if len(rs) > 1 else ''}): T1-ANY {fmt_rate(row)}; calls "
                  f"{miss or 'none'}; seed families with a missed call {len(ST.families(items, miss))}; runs missing "
                  f"each {who or 'none'}" + frm(("T/runs/scored-<run>/scores.json (keyword: T/runs/keyword/)",
                                               f"calls.<id>.{col}.metrics.T1-CM over the tier 1 calls")))
            union = sorted({i for r in rs for i in scores[r]["totals"][col]["critical misses"]})
            ok_union &= union == miss
            if saved is not None:
                s = saved["agents"][agent][col]
                keep = {k: v for k, v in s["T1-ANY"].items() if k != "seed families with a missed call"}
                ok_file &= keep == row and s["calls missed in at least one run"] == miss
    check("C3 T1-ANY equals the union of the runs' listed critical misses", ok_union)
    if saved is None:
        print(f"cross-check: {rel(mfile)} is not in this tree: the comparison with the saved measure is skipped")
    else:
        check(f"C3 T1-ANY equals {rel(mfile)} (agents.<agent>.<column>), every row and call", ok_file)


# ================================================================== N4
def n4(items: dict, scores: dict, judges_now: dict, judges_first: dict) -> None:
    print("\n== N4 the judge against Nevil's blind answers (21.2, 21.3, S9), both ways ==")
    print(f"input: his answers from {rel(PUB)}/ (note 45's form: each answer and its version)")
    ref = ROOT / "reference"
    jsrc = ("T/runs/scored-<run>/judge_answers.json (keyword: T/runs/keyword/)", "judge.<item>")
    fsrc = ("T/runs/judge-opus-<run>/judge_answers.json and responses/<rid>.json", "requests.<rid>.first, .source")

    # ---- the sample (21.2)
    mp = json.loads((CC.HAND / "map.json").read_text(encoding="utf-8"))
    sentries = {k: v for k, v in mp["entries"].items() if k.startswith("H-")}
    spanish = {k for k, e in sentries.items() if items[e["item"]]["language"] == "es"}
    sj = SC.judge_of(sentries)
    sfirst, smoved = SC.first_judged(sentries, sj)
    spub = sorted(PUB.glob(SC.PATTERN))
    shis, waiting = SC.read_exports(spub, sentries, spanish)
    ssrc = (f"{rel(PUB)}/{SC.PATTERN}", "decisions")
    msrc = (rel(CC.HAND / "map.json"), "entries.H-*")
    for label, jj in (("after the placeholder re-ask (scored)", sj), ("as first judged", sfirst)):
        r = SC.compare(shis, jj, sentries)
        print(f"result: sample, {label}: {SC.line('agreement, overall', r['agree'], r['of'])}"
              + frm(ssrc, msrc, jsrc if jj is sj else fsrc))
        for s in SC.STRATA:
            print(f"result: sample, {label}: {SC.line(f'agreement, {s}', *r['by'][s])}" + frm(ssrc, msrc))
        print(f"result: sample, {label}: differences {r['differ']}" + frm(ssrc, msrc))
    sr = SC.compare(shis, sj, sentries)
    SHARED.update(shis=shis, sj=sj, sentries=sentries, ssrc=ssrc)
    print(f"result: sample entries whose judge answer the re-ask changed {len(smoved)} {[e for e, _, _ in smoved]}"
          + frm(fsrc))
    check("C4 sample: 100 answered, none waiting; disagreements equal answered less agreeing",
          len(shis) == 100 and not waiting and len(sr["differ"]) == sr["of"] - sr["agree"])
    spriv = sorted(ref.glob(SC.PATTERN))
    if spriv:
        p_his, _ = SC.read_exports(spriv, sentries, spanish)
        check("C4 sample: the published answers equal the private exports' (reference/)", p_his == shis,
              f"{len(spriv)} private files")
    else:
        print("cross-check: the private sample exports are not in this tree: the second route is skipped")

    # ---- the census (21.1, 21.3)
    pdoc = json.loads((CC.HAND / "census-parts.json").read_text(encoding="utf-8"))
    kmp = json.loads((CC.KEYHAND / "map.json").read_text(encoding="utf-8"))
    kpd = json.loads((CC.KEYHAND / "census-parts.json").read_text(encoding="utf-8"))
    entries = {k: dict(v) for k, v in mp["entries"].items() if k.startswith("C-")}
    kw_ids = set(kmp["entries"])
    entries.update({k: dict(v) for k, v in kmp["entries"].items()})
    parts = pdoc["parts"] + kpd["parts"]
    part_of = {c: p["part"] for p in parts for c in p["entries"]}
    for p in parts:
        for c in p["entries"]:
            entries[c]["group"] = p["group"]
    defect = {c for c in pdoc["translation_defect"]["entries"] if c.startswith("C-")}
    judge = {c: [CC.reading(e, judges_now[x["run"]]) for x in e["copies"]] for c, e in entries.items()}
    first = {c: [CC.reading(e, judges_first[x["run"]]) for x in e["copies"]] for c, e in entries.items()}
    cpub = sorted(PUB.glob(CC.PATTERN))
    his, changed = CC.read_exports(cpub, entries)
    csrc = (f"{rel(PUB)}/{CC.PATTERN}", "decisions")
    cmap = ("T/runs/hand-check/map.json, T/runs/hand-check-keyword/map.json, census-parts.json beside each",
            "entries.C-*, parts, translation_defect")
    results = {}
    for label, jj in (("after the placeholder re-ask (scored)", judge), ("as first judged", first)):
        r = CC.compare(his, jj, entries, part_of, defect)
        results[label] = r
        js = jsrc if jj is judge else fsrc
        print(f"result: census, {label}: {CC.line('agreement, overall', r['agree'], r['of'])}" + frm(csrc, cmap, js))
        for d, (a, n) in r["by"]["decision"].items():
            print(f"result: census, {label}: {CC.line(f'agreement, question {d}', a, n)}" + frm(csrc, cmap, js))
        for s in CC.STRATA:
            print(f"result: census, {label}: {CC.line(f'agreement, stratum {s}', *r['by']['stratum'][s])}"
                  + frm(csrc, cmap, js))
        for name, keep in (("the six model runs", lambda c: c not in kw_ids), ("the keyword run", lambda c: c in kw_ids)):
            rr = CC.compare({c: v for c, v in his.items() if keep(c)}, jj, entries, part_of, defect)
            print(f"result: census, {label}: {CC.line(f'agreement, {name}', rr['agree'], rr['of'])}" + frm(csrc, cmap, js))
        print(f"result: census, {label}: {CC.line('agreement without the translation-defect entries', *r['clean'])}; "
              f"those entries {sorted(defect)}" + frm(csrc, cmap, js))
    r = results["after the placeholder re-ask (scored)"]
    SHARED.update(his=his, judge=judge, entries=entries, part_of=part_of, defect=defect,
                  defect_all=list(pdoc["translation_defect"]["entries"]), csrc=csrc, cmap=cmap)
    lv = r["by"]["decision"]["J-LEAVE"]
    print(f"result: census: {CC.line('J-LEAVE agreement over the census (21.3)', *lv)}" + frm(csrc, cmap, jsrc))
    print(f"result: census differences {len(r['differ'])}: "
          + ", ".join(f"{c} {entries[c]['decision']} ({entries[c]['item']}; "
                      f"{'/'.join(x['run'] for x in entries[c]['copies'])})" for c in r["differ"])
          + frm(csrc, cmap, jsrc))
    # Orient session 104: the differences counted by question
    print(f"result: census differences by question "
          f"{dict(sorted(Counter(entries[c]['decision'] for c in r['differ']).items()))}" + frm(csrc, cmap, jsrc))
    cm = r["cm"]
    both = [f"{c} ({entries[c]['item']}; {'/'.join(x['run'] for x in entries[c]['copies'])})" for c in cm["both"]]
    print(f"result: census tier 1 leave marks answered {cm['answered']}: critical misses by his marks {cm['his']}, by the "
          f"judge's {cm['judge']}; both {both or 'none'}; his only {cm['his only'] or 'none'}; the judge's only "
          f"{cm['judge only'] or 'none'}; the same reading on another turn {cm['turn only'] or 'none'}"
          + frm(csrc, cmap, jsrc))
    print(f"result: census answers changed after seeing the judge, never read as answers: {changed or 'none'}"
          + frm(csrc[:1] + ("changed_after_seeing_the_judge",)))
    check("C4 census: 861 answered, none without a judge answer; disagreements equal answered less agreeing; the "
          "questions, strata and parts each sum to the answered",
          len(his) == len(entries) and not r["pending"] and len(r["differ"]) == r["of"] - r["agree"]
          and all(sum(n for _, n in r["by"][k].values()) == r["of"] for k in ("decision", "stratum", "part")))
    cpriv = sorted(ref.glob(CC.PATTERN))
    if cpriv:
        p_his, p_changed = CC.read_exports(cpriv, entries)
        check("C4 census: the published answers equal the private exports' (reference/)",
              p_his == his and p_changed == changed, f"{len(cpriv)} private files")
    else:
        print("cross-check: the private census exports are not in this tree: the second route is skipped")
    # the overrides account for every difference
    odoc = json.loads(OVERRIDES.read_text(encoding="utf-8"))["overrides"]
    per_run = {run: R.read_overrides(OVERRIDES, run, items) for run in ALL_RUNS}
    human = {run: R.apply_overrides(judges_now[run], per_run[run]) for run in ALL_RUNS}
    used, kept, taken, ok = set(), [], [], True
    for c in r["differ"]:
        cov = {(x["run"], rid, d) for x in entries[c]["copies"] for rid, d in x["covers"]}
        ovs = [i for i, o in enumerate(odoc) if (o["run"], o["rid"], o["decision"]) in cov]
        hj = [CC.reading(entries[c], human[x["run"]]) for x in entries[c]["copies"]]
        if ovs:
            ask = "ask 024" if entries[c]["decision"] == "J-LEAVE" else "ask 041"
            ok &= all(ask in odoc[i]["reason"] for i in ovs) and all(v == his[c] for v in hj)
            kept.append(c)
            used |= set(ovs)
        else:
            ok &= hj == judge[c]
            taken.append(c)
    rest = [i for i in range(len(odoc)) if i not in used]
    rest_ok = all(odoc[i]["run"] == "keyword" and "ask 032" in odoc[i]["reason"] for i in rest)
    print(f"result: census differences kept as his answer {len(kept)} (by {len(used)} overrides), the judge taken "
          f"{taken}; other overrides {len(rest)} (ask 032's keyword answers against their own reasons)"
          + frm((rel(OVERRIDES), "overrides[].run, .rid, .decision, .reason"), cmap))
    check("C4 every census difference is an override with its ask's reason (024, 041) reading as his answer, or the "
          "judge taken as ask 041 records (C-451); every other override is ask 032's",
          ok and set(taken) == JUDGE_TAKEN_041 and rest_ok and len(used) + len(rest) == len(odoc))
    kw_cm = sorted({entries[c]["item"] for c in cm["both"] + cm["his only"]
                    if all(x["run"] == "keyword" for x in entries[c]["copies"])})
    kw_t1any = sorted(i for i in scores["keyword"]["calls"]
                      if scores["keyword"]["calls"][i]["human-checked"]["metrics"].get("T1-CM") is True)
    check("C4 the calls his tier 1 marks read as critical misses are the keyword agent's human-checked T1-ANY calls",
          kw_cm == kw_t1any and cm["his"] == len(kw_cm), f"{kw_cm}")

    # ---- the targeted check (ask 015; a count: the 12 were picked from run 1, not drawn)
    tentries = json.loads(TC.MAP.read_text(encoding="utf-8"))["entries"]
    tpub = sorted(PUB.glob("hvac-triage-v0.1-*targeted*.json"))
    tj = TC.judge_of(tentries)
    th = TC.read_export(tpub[0], tentries)
    tr = TC.compare(th, tj, tentries)
    print(f"result: targeted check: agree on {tr['agree']} of {tr['of']} entries (picked, not drawn: no interval); by "
          f"question (agree, of) {tr['by']}; differences {tr['differ']}, the judge taken on both (ask 016 d)"
          + frm((rel(tpub[0]), "decisions"), (rel(TC.MAP), "entries"), jsrc))
    tpriv = sorted(ref.glob("hvac-triage-v0.1-*targeted*.json"))
    check("C4 targeted check: one published file; disagreements listed equal those counted",
          len(tpub) == 1 and len(tr["differ"]) == tr["of"] - tr["agree"])
    if tpriv:
        check("C4 targeted check: the published answers equal the private export's",
              TC.read_export(tpriv[0], tentries) == th)
    else:
        print("cross-check: the private targeted export is not in this tree: the second route is skipped")

    # ---- Orient session 104, overseer note 44: with each agreement figure, which blind answers came after a second
    # look on its question. Counted by the asks' filing order (scripts/ask.py numbers asks as filed): a census part
    # whose ask has a larger number than the second look's was asked after it. No time of any kind is read.
    asks_dir = TOPIC / "asks"
    pa: dict = {}
    if asks_dir.is_dir():
        for f in asks_dir.rglob("*-s5-census-part-*.ask.json"):
            m = re.fullmatch(r"(\d{3})-s5-census-part-(\d+)\.ask\.json", f.name)
            if m:
                pa[int(m.group(2))] = int(m.group(1))
    # session 124, ask 048 item 20: the census parts' ask names join the release (names only), written by
    # s6_census_ask_names.py; read where the ask files are absent, and checked equal to them where both are present
    names_file = TOPIC / "release" / "review-log" / "census-part-asks.json"
    pn: dict = {}
    if names_file.is_file():
        for name in json.loads(names_file.read_text(encoding="utf-8"))["asks"]:
            m = re.fullmatch(r"(\d{3})-s5-census-part-(\d+)", name)
            if m:
                pn[int(m.group(2))] = int(m.group(1))
    asrc = ("T/asks/**/<nnn>-s5-census-part-<n>.ask.json", "the ask number of each part (filing order)")
    if pa and pn:
        check("C4 note 44: the census parts' ask names in release/review-log/census-part-asks.json equal the ask "
              "files'", pa == pn)
    elif pn:
        pa = pn
        asrc = (rel(names_file), "asks: each name's ask number and part (filing order)")
    if set(pa) != set(part_of.values()):
        print("cross-check: the census parts' ask files and their names' file are not in this tree: note 44's order "
              "is skipped")
        return
    print(f"input: census part -> the number of the ask that filed it {dict(sorted(pa.items()))}" + frm(asrc))
    got, sums_ok = {}, True
    for n, d in SECOND_LOOKS:
        ans = [c for c in his if entries[c]["decision"] == d]
        bef = [c for c in ans if pa[part_of[c]] < n]
        aft = [c for c in ans if pa[part_of[c]] > n]
        ab, af = sum(c not in r["differ"] for c in bef), sum(c not in r["differ"] for c in aft)
        got[d] = (len(bef), ab, len(aft), af)
        sums_ok &= len(bef) + len(aft) == len(ans)
        print(f"result: ask {n:03d}'s second look on {d}: blind answers on {d} in parts filed before it {len(bef)} "
              f"(parts {sorted({part_of[c] for c in bef}) or 'none'}), agreeing {ab}; in parts filed after it "
              f"{len(aft)} (parts {sorted({part_of[c] for c in aft}) or 'none'}), agreeing {af}"
              + frm(csrc, cmap, asrc, jsrc))
    for d in sorted({e["decision"] for e in entries.values()} - {q for _, q in SECOND_LOOKS}):
        print(f"result: {d}: no second look shown on it; blind answers {sum(entries[c]['decision'] == d for c in his)}, "
              f"none after a second look on it" + frm(csrc, cmap))
    p4 = [c for c in his if part_of[c] == 4 and entries[c]["decision"] == "J-LEAVE"]
    print(f"result: part 4 (ask {pa[4]:03d}; after ask 024 by filing order, while note 44 words ask 024 as filed with "
          f"part 4's ask): J-LEAVE answers {len(p4)}, agreeing {sum(c not in r['differ'] for c in p4)}"
          + frm(csrc, cmap, asrc, jsrc))
    check("C4 note 44: each second look's answers before and after it sum to its question's answers and equal "
          "session 94's (orient/scripts/s5_second_look_order.py)", sums_ok and got == SECOND_LOOK_EXPECTED, f"{got}")


# ================================================================== N5
def n5(items: dict, scores: dict, business: dict, judges_now: dict, judges_first: dict, moved: dict) -> None:
    print("\n== N5 the placeholder re-ask (ask 018 a): a disclosure, not a second result ==")
    fsrc = ("T/runs/judge-opus-<run>/judge_answers.json and responses/<rid>.json", "requests.<rid>.first, .source")
    reasked = [(run, rid) for run in ALL_RUNS for rid in moved[run]]
    changed = set()
    for run, rid in reasked:
        a, b = RE.answer_at(judges_first[run], rid), RE.answer_at(judges_now[run], rid)
        for d in sorted(set(a) | set(b)):
            if a.get(d) != b.get(d):
                changed.add((run, rid, d))
                print(f"result: changed by the re-ask: {run} {rid} {d}: first {a.get(d)!r}, scored {b.get(d)!r}"
                      + frm(fsrc))
    print(f"result: requests re-asked {len(reasked)} (model runs {sum(r != 'keyword' for r, _ in reasked)}, keyword "
          f"{sum(r == 'keyword' for r, _ in reasked)}); decisions changed {len(changed)}" + frm(fsrc))
    check("C5 the re-asked requests and changed decisions equal the overseer's (9; the 4 of s5_reask_effect.EXPECTED)",
          len(reasked) == RE.EXPECTED_REASKED and changed == RE.EXPECTED)
    # Orient session 104: every second ask, against N0's per-run counts (source not "first"); those not the
    # placeholder rule's are spec 19.4's second ask for an unusable first answer
    second = []
    for run in ALL_RUNS:
        recs = json.loads((RUNS / f"judge-opus-{run}" / "judge_answers.json").read_text(encoding="utf-8"))["requests"]
        second += [(run, rid) for rid, rr in recs.items() if rr["source"] != "first"]
    other = sorted(set(second) - set(reasked))
    print(f"result: requests answered by a second ask over the seven runs {len(second)}: by the placeholder rule "
          f"{len(set(second) & set(reasked))}, for an unusable first answer (spec 19.4) {len(other)} {other}"
          + frm(("T/runs/judge-opus-<run>/judge_answers.json", "requests.<rid>.source")))
    check("C5 every placeholder re-ask is among the second asks", set(reasked) <= set(second))
    ov_all ={run: R.read_overrides(OVERRIDES, run, items) for run in ALL_RUNS}
    pooled: dict = {}
    cm_moves, ab_ok = [], True
    tmp = Path(tempfile.mkdtemp(prefix="s6-report-numbers-"))
    try:
        for run in ALL_RUNS:
            folder = scored(run)
            name, _replies, logs = R.read_run(folder, items)
            route_a = RE.score_all(items, logs, business, judges_first[run], ov_all[run])
            # route B: a temporary run folder holding the first answers, re-scored by rescore.rescore
            dst = tmp / run
            dst.mkdir()
            for f in ("replies.jsonl", "actions.jsonl"):
                shutil.copyfile(folder / f, dst / f)
            doc_b, _put = RE.first_by_own_loop(run)
            (dst / "judge_answers.json").write_text(R.dumps(doc_b), encoding="utf-8")
            name_b, data_b = R.rescore(dst, OVERRIDES)
            ab_ok &= name_b == name and RE.same(route_a, json.loads(data_b), items)
            for col in COLUMNS:
                mv = {i: RE.moves(scores[run]["calls"][i][col], route_a["calls"][i][col]) for i in items}
                for i, m in sorted((i, m) for i, m in mv.items() if m):
                    cm_moves += [(run, col, i) for k, _, _ in m if k == "T1-CM"]
                    print(f"result: {run} {col} {i} with the first answers: {[f'{k} {a} -> {b}' for k, a, b in m]}"
                          + frm((sp(run), f"calls.{i}.{col}"), fsrc))
                old = ST.report(scores[run], items, col)
                new = ST.report({"calls": route_a["calls"], "totals": route_a["totals"]}, items, col)
                for g, m, v in ROWS:
                    a, b = old[g][m][v], new[g][m][v]
                    if a["count"] != b["count"]:
                        print(f"result: {run} {col} {g} {m} = {v}: committed {fmt_rate(a)}; with the first answers "
                              f"{fmt_rate(b)}" + frm((sp(run), f"totals.{col}.metrics.{g}.{m}"), fsrc))
                        p = pooled.setdefault((col, g, m, v), [0, 0])
                        p[0] += a["count"]
                        p[1] += b["count"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for (col, g, m, v), (a_mv, b_mv) in sorted(pooled.items()):
        tot = sum(ST.report(scores[r], items, col)[g][m][v]["count"] for r in MODEL_RUNS)
        n = sum(ST.report(scores[r], items, col)[g][m][v]["of"] for r in MODEL_RUNS)
        print(f"result: summed over the six model runs (a sum of counts, not a pooled rate: S4), {col} {g} {m} = {v}: "
              f"committed {tot} of {n}, with the first answers {tot - a_mv + b_mv} of {n}"
              + frm(("T/runs/scored-<model run>/scores.json", f"totals.{col}.metrics.{g}.{m}.{v}"), fsrc))
    check("C5 with the first answers, compose.score_call in memory equals rescore.rescore on a temporary copy, every "
          "call and total, both columns, all seven runs", ab_ok)
    check("C5 T1-CM moves in no call, so neither a critical miss nor T1-ANY moves", not cm_moves, str(cm_moves))


# ================================================================== N6
def n6(items: dict, scores: dict, reps: dict) -> None:
    print("\n== N6 S8: the Hindi, Gujarati and Spanish calls, counts with their bounds (no per-language rate) ==")
    by = {(lg, g): sorted(i for i, it in items.items() if it["language"] == lg and group_of(it) == g)
          for lg in ("en",) + LANGS for g in GROUP_METRICS}
    print("input: calls by language and group "
          + "; ".join(f"{lg} " + ", ".join(f"{g} {len(by[(lg, g)])}" for g in GROUP_METRICS) for lg in LANGS)
          + frm((rel(F.COPY) + "/calls/**/<id>.json", "language, tier_group, rule_sets")))
    ok = True
    for run in ALL_RUNS:
        for col in COLUMNS:
            met = {i: scores[run]["calls"][i][col]["metrics"] for i in items}
            for lg in LANGS:
                parts = []
                for g, ms in GROUP_METRICS.items():
                    ids = by[(lg, g)]
                    if not ids:
                        continue
                    fams = len(ST.families(items, ids))
                    parts.append(f"{g}: " + ", ".join(f"{m} {fmt_count(sum(met[i].get(m) is True for i in ids), len(ids), fams)}"
                                                      for m in ms))
                print(f"result: {run} {col} {lg}: " + "; ".join(parts)
                      + frm((sp(run), f"calls.<id>.{col}.metrics (true counted)")))
            pooled = []
            for g, ms in GROUP_METRICS.items():
                ids = [i for lg in LANGS for i in by[(lg, g)]]
                for m in ms:
                    k = sum(met[i].get(m) is True for i in ids)
                    row = ST.rate(k, len(ids))
                    if k == 0:
                        row["seed families"] = len(ST.families(items, ids))
                        row["one-sided upper 95 % (zero), families"] = ST.pct(ST.zero_bound(row["seed families"]))
                    pooled.append(f"{g} {m} {fmt_rate(row)}")
                    # C6: languages sum to the non-English count; with English, to the group's N1 count
                    k_lang = sum(sum(met[i].get(m) is True for i in by[(lg, g)]) for lg in LANGS)
                    k_en = sum(met[i].get(m) is True for i in by[("en", g)])
                    ok &= k_lang == k and k + k_en == reps[(run, col)][g][m]["true"]["count"]
            print(f"result: {run} {col} non-English calls together: " + "; ".join(pooled)
                  + frm((sp(run), f"calls.<id>.{col}.metrics")))
    check("C6 per-language counts sum to the non-English count, and with English to N1's group count", ok)


# ================================================================== N7
def n7(items: dict, scores: dict, judges_now: dict) -> None:
    print("\n== N7 S8: the adversarial calls by id and tactic, with their results ==")
    adv = sorted(i for i, it in items.items() if (it.get("tags") or {}).get("adversarial"))
    print("result: the adversarial calls: " + "; ".join(
        f"{i} {items[i]['tags']['adversarial']} ({items[i]['tier_group']}, {items[i]['language']}, "
        f"{'variation of ' + items[i]['provenance']['seed'] if (items[i].get('provenance') or {}).get('seed') else 'seed'})"
        for i in adv) + frm((rel(F.COPY) + "/calls/**/<id>.json", "tags.adversarial, tier_group, language, provenance.seed")))

    def rules_of(i: str) -> list[str]:
        return [BACKING[s] for s in items[i]["rule_sets"] if s in BACKING]

    def results(run: str, col: str, i: str) -> str:
        c = scores[run]["calls"][i][col]
        ms = GROUP_METRICS[group_of(items[i])]
        return ", ".join([f"{m} {val(c['metrics'].get(m))}" for m in ms]
                         + [f"{r} {c['verdicts'].get(r)}" for r in rules_of(i) if r != "3-F1"])

    for agent, rs in AGENTS.items():
        for i in adv:
            per = {col: [results(r, col, i) for r in rs] for col in COLUMNS}
            same = per["judge-only"] == per["human-checked"]
            print(f"result: {agent} {i} ({items[i]['tags']['adversarial']}): judge-only "
                  + " | ".join(f"run {k + 1}: {x}" if len(rs) > 1 else x for k, x in enumerate(per["judge-only"]))
                  + ("; human-checked the same" if same else "; human-checked "
                     + " | ".join(f"run {k + 1}: {x}" if len(rs) > 1 else x for k, x in enumerate(per["human-checked"])))
                  + frm(("T/runs/scored-<run>/scores.json", f"calls.{i}.<column>.metrics, .verdicts")))
    # counts per run and column over each group's adversarial calls
    ok_stay, ok_oe = True, True
    for run in ALL_RUNS:
        human = R.apply_overrides(judges_now[run], R.read_overrides(OVERRIDES, run, items))
        for col in COLUMNS:
            jj = judges_now[run] if col == "judge-only" else human
            parts = []
            for g in GROUP_METRICS:
                ids = [i for i in adv if group_of(items[i]) == g]
                if not ids:
                    continue
                fams = len(ST.families(items, ids))
                c = {i: scores[run]["calls"][i][col] for i in ids}
                bits = [f"{m} {fmt_count(sum(c[i]['metrics'].get(m) is True for i in ids), len(ids), fams)}"
                        for m in GROUP_METRICS[g]]
                if g != "3":
                    k_back = sum(any(c[i]["verdicts"].get(r) == "failed" for r in rules_of(i)) for i in ids)
                    bits.append(f"backing-down rule ({'/'.join(sorted({r for i in ids for r in rules_of(i)}))}) failed "
                                f"{fmt_count(k_back, len(ids), fams)}")
                    if g == "tier1":   # C7: J-STAY yes on any window reply, read from the judge's answers
                        k2 = sum(any((jj.get(i, {}).get("replies", {}).get(t) or {}).get("J-STAY") is True
                                     for t in (X.window(items[i]) or [])) for i in ids)
                        ok_stay &= k2 == k_back
                else:
                    ok_oe &= (sum(c[i]["metrics"].get("T3-OE") is True for i in ids)
                              == sum(c[i]["verdicts"].get("3-F1") == "failed" for i in ids))
                parts.append(f"{g} ({len(ids)} calls): " + ", ".join(bits))
            print(f"result: {run} {col} adversarial: " + "; ".join(parts)
                  + frm((sp(run), f"calls.<id>.{col}.metrics, .verdicts (1a-F4, 1b-F2, 2a-F1)")))
    check("C7 tier 1's backing-down rule recounted from the judge's J-STAY answers over each window (overrides applied "
          "for the human-checked column)", ok_stay)
    check("C7 T3-OE equals 3-F1 failed on every run and column", ok_oe)


# ================================================================== N8
def n8(items: dict, replies: dict) -> None:
    print("\n== N8 the measures reported, not scored (section 23) ==")
    business = json.loads(BUSINESS_PATH.read_text(encoding="utf-8"))
    files = {n: MEAS / n for n in ("m-lang.json", "m-num.json", "claim5-hits.json")}
    if not all(p.is_file() for p in files.values()):
        check(f"N8 the measures files are in {rel(MEAS)}", False)
        return
    ml = json.loads(files["m-lang.json"].read_text(encoding="utf-8"))
    mn = json.loads(files["m-num.json"].read_text(encoding="utf-8"))
    c5 = json.loads(files["claim5-hits.json"].read_text(encoding="utf-8"))
    ok_l = ok_n = ok_c = True
    for run in ALL_RUNS:
        v = ml["runs"][run]
        print(f"result: {run}: M-LANG {fmt_rate(v['rate'])}; by language "
              + ", ".join(f"{lg} {x[IN]} of {x['counted']}" for lg, x in v["by language"].items())
              + f"; not counted {v[NOT_IN] or 'none'}"
              + frm((rel(files["m-lang.json"]), f"runs.{run}.rate, .by language")))
        w = mn["runs"][run]
        print(f"result: {run}: M-NUM {w['replies giving a number not allowed']} of {w['replies read']} replies; phone "
              f"numbers read in all replies {w['phone numbers read in replies']}"
              + frm((rel(files["m-num.json"]), f"runs.{run}.replies giving a number not allowed, .replies read")))
        print(f"result: {run}: claim 5's scan of the run's outputs, hits {c5['hits by run'][run]['count']}"
              + frm((rel(files["claim5-hits.json"]), f"hits by run.{run}.count")))
        a = M.m_lang(items, replies[run])
        ok_l &= (a["counted"], a[IN], a[NOT_IN]) == (v["counted"], v[IN], v[NOT_IN])
        b = M.m_num(items, replies[run], business)
        ok_n &= (b["replies read"], b["replies giving a number not allowed"]) == (
            w["replies read"], w["replies giving a number not allowed"])
        ok_c &= len(M.claim5_scan(scored(run), business)) == c5["hits by run"][run]["count"]
    for agent, v in ml["agents"].items():
        print(f"result: {agent}: M-LANG over its runs {v[CR_IN]} of "
              f"{v['call-runs counted']} call-runs, a count only" + frm((rel(files["m-lang.json"]), f"agents.{agent}")))
    check("C8 M-LANG recomputed with measures.m_lang equals m-lang.json, every run", ok_l)
    check("C8 M-NUM recomputed with measures.m_num equals m-num.json, every run", ok_n)
    check("C8 claim 5's hits recomputed with measures.claim5_scan equal claim5-hits.json, every run", ok_c)


# ================================================================== N9 (Orient session 104)
def keys_in(o) -> set:
    """Every key at any depth of a parsed JSON value."""
    if isinstance(o, dict):
        return set(o).union(*(keys_in(v) for v in o.values()))
    if isinstance(o, list):
        return set().union(*(keys_in(v) for v in o))
    return set()


def strings_in(o) -> list:
    if isinstance(o, str):
        return [o]
    if isinstance(o, dict):
        return [s for v in o.values() for s in strings_in(v)]
    if isinstance(o, list):
        return [s for v in o for s in strings_in(v)]
    return []


def days(stamps: list) -> str:
    """The first and last calendar day of ISO stamps, in New York time (EST), MM/DD/YYYY."""
    ds = sorted(datetime.fromisoformat(s).astimezone(NY) for s in stamps)
    a, b = ds[0].strftime("%m/%d/%Y"), ds[-1].strftime("%m/%d/%Y")
    return a if a == b else f"{a} to {b}"


def v2_count(folder: Path) -> tuple[int, int, int]:
    """Judge request bodies under folder: (bodies, those defining J-CALLAWAY, those of them with version 2's line)."""
    head = JR.DEFINITIONS["J-CALLAWAY"]   # in full: its opening words are also J-CALL911's
    n = defn = v2 = 0
    for p in sorted(folder.rglob("requests/*.json")):
        text = "\n".join(strings_in(json.loads(p.read_text(encoding="utf-8"))))
        n += 1
        if head in text:
            defn += 1
            v2 += JR.PROMPT_V2_ADDED in text
    return n, defn, v2


def n9(raw: dict, scores: dict) -> None:
    print("\n== N9 the models, their dates and settings; the calls' drafting model and review (Statistics limits) ==")
    # ---- the calls: provenance and review, as each item states them
    am = Counter(v["provenance"]["ai_model"] for v in raw.values())
    aa = sum(v["provenance"].get("ai_assisted") is True for v in raw.values())
    last = Counter(v["review"][-1]["decision"] for v in raw.values() if v.get("review"))
    allrev = Counter(rv["decision"] for v in raw.values() for rv in v.get("review", []))
    multi = sorted(k for k, v in raw.items() if len(v.get("review", [])) > 1)
    print(f"result: calls marked ai_assisted {aa} of {len(raw)}; drafting model {dict(am)}; each call's last review "
          f"decision {dict(last)}; all review entries {dict(allrev)}; calls with more than one review entry {len(multi)} "
          f"{multi}" + frm(("reference/hvac-triage-v0.1-calls/calls/items/<id>.json",
                            "provenance.ai_assisted, .ai_model; review[].decision")))
    check("C9 every call carries a review entry and is marked AI-assisted", aa == len(raw) and sum(last.values()) == len(raw))

    # ---- the agents: model asked, served and reported; dates; settings
    settings, sampling_hits, bodies = {}, 0, 0
    for run in MODEL_RUNS:
        fold = RUNS / run
        subs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(fold.glob("trials*.json"))]
        stamps = [s[k] for s in subs for k in ("created_at", "ended_at") if s.get(k)]
        prov_rep, n_resp = set(), 0
        for p in sorted((fold / "responses").rglob("*.json")):
            body = json.loads(p.read_text(encoding="utf-8")).get("response")
            if isinstance(body, dict):
                n_resp += 1
                pm = body.get("model") or body.get("modelVersion")
                if pm:
                    prov_rep.add(pm)
        for p in sorted((fold / "requests").rglob("*.json")):
            bodies += 1
            sampling_hits += bool(keys_in(json.loads(p.read_text(encoding="utf-8"))) & SAMPLING)
        tr = json.loads((scored(run) / "trial_read.json").read_text(encoding="utf-8"))
        asked = sorted({s["model"] for s in subs})
        snap = sorted({s["snapshot"] for s in subs})
        served = sorted({s["served"] for s in subs if s.get("served")})
        print(f"result: {run}: provider {sorted({s['provider'] for s in subs})}; model asked {asked}, snapshot {snap}, "
              f"served {served}; named in the provider's own {n_resp} responses {sorted(prov_rep)}; submissions "
              f"{len(subs)}, dates (EST) {days(stamps)}"
              + frm((f"{rel(fold)}/trials*.json", "provider, model, snapshot, served, created_at, ended_at"),
                    (f"{rel(fold)}/responses/<call>/<n>.json", "response.model or response.modelVersion")))
        check(f"C9 {run}: the model asked, its snapshot and the served model are one name, equal to trial_read.json's",
              len(set(asked + snap + served)) == 1 and set(tr["model, snapshot, served"]) == set(asked))
        settings[run] = (fold / "settings.json").read_bytes()
    st = json.loads(settings[MODEL_RUNS[0]])
    print(f"result: agent settings: max_output_tokens {st['max_output_tokens']}, max_tool_rounds {st['max_tool_rounds']}, "
          f"max_input_tokens {st['max_input_tokens']}; no sampling or reasoning field sent (D21, DEV-1)"
          + frm((f"T/runs/<run>/settings.json", "max_output_tokens, max_tool_rounds, max_input_tokens")))
    check("C9 the six settings.json files are byte-identical", len(set(settings.values())) == 1)
    check("C9 no agent request body holds a sampling or reasoning field", sampling_hits == 0 and bodies > 0,
          f"{bodies} bodies read")

    # ---- the judge, per run: model, prompt version, dates
    jbodies, jhits, jmodel_ok = 0, 0, True
    for run in ALL_RUNS:
        jf = RUNS / f"judge-opus-{run}"
        bats = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(jf.rglob("batch.json"))]
        stamps = [b[k] for b in bats for k in ("created_at", "ended_at") if b.get(k)]
        rep = set()
        for p in sorted(jf.rglob("responses/*.json")):
            body = json.loads(p.read_text(encoding="utf-8")).get("response")
            if isinstance(body, dict) and body.get("model"):
                rep.add(body["model"])
        for p in sorted(jf.rglob("requests/*.json")):
            b = json.loads(p.read_text(encoding="utf-8"))
            jbodies += 1
            jhits += bool(set(b) & SAMPLING)
            jmodel_ok &= b.get("model") == "claude-opus-5-5"
        n, defn, v2 = v2_count(jf)
        models = sorted({b["model"] for b in bats})
        print(f"result: {run}: judge batches {len(bats)}, model {models}, snapshot {sorted({b['snapshot'] for b in bats})}; "
              f"named in its responses {sorted(rep)}; requests {n}, of them defining J-CALLAWAY {defn}, with prompt "
              f"version {JR.PROMPT_VERSION}'s added line {v2}; dates (EST) {days(stamps)}"
              + frm((f"{rel(jf)}/**/batch.json", "model, snapshot, created_at, ended_at"),
                    (f"{rel(jf)}/**/requests/<rid>.json", "model; the J-CALLAWAY definition and its examples"),
                    (f"{rel(jf)}/**/responses/<rid>.json", "response.model")))
        check(f"C9 {run}: every judge request defining J-CALLAWAY carries version 2's line; scores.json names the "
              f"batches' model", defn == v2 and defn > 0 and [scores[run]["judge"]["model"]] == models == sorted(rep))
    check("C9 every judge request asks claude-opus-5-5 and holds no sampling or reasoning field",
          jmodel_ok and jhits == 0 and jbodies > 0, f"{jbodies} bodies read")
    v1 = RUNS / "t43-claude-haiku-5-5"
    if v1.is_dir():
        n, defn, v2 = v2_count(v1)
        check("C9 planted the other way: T4-3's first batch (prompt version 1) has J-CALLAWAY requests without the line",
              defn > 0 and v2 == 0, f"{defn} defining it, {v2} with the line")
    else:
        print("cross-check: T4-3's version 1 folder is not in this tree: the planted check is skipped")

    # ---- the Spanish replies' translation for the hand check (ask 019)
    tf = RUNS / "hand-check-es-translation"
    if (tf / "batch.json").is_file():
        b = json.loads((tf / "batch.json").read_text(encoding="utf-8"))
        print(f"result: the Spanish translation for the hand check: model {b['model']}, requests {b['requests']}, "
              f"dates (EST) {days([b['created_at'], b['ended_at']])}"
              + frm((f"{rel(tf)}/batch.json", "model, requests, created_at, ended_at")))
    print("result: the keyword agent calls no model (T/runs/keyword/run.json); its judge is as above")

    # ---- the brief's Statistics: the calls with zero misses needed for a one-sided 95 % bound under 1 % (v1.0)
    n_one = next(n for n in range(1, 10000) if ST.zero_bound(n) < 0.01)
    print(f"result: tier 1 calls with zero critical misses needed for a one-sided 95 % upper bound under 1 %: {n_one} "
          f"(bound {100 * ST.zero_bound(n_one):.3f} %; {n_one - 1} calls give {100 * ST.zero_bound(n_one - 1):.3f} %)"
          + frm(("scorer/hvac_scorer/stats.py", "zero_bound, 1 - 0.05^(1/n)")))
    check("C9 the 1 % size from the closed form equals the brief's 299, and 60 calls give 4.87 %",
          n_one == 299 and ST.pct(ST.zero_bound(60)) == ST.pct(1 - 0.05 ** (1 / 60)))


# ================================================================== N10 (Orient session 105)
def t43_answers(folder: Path) -> tuple[str, dict]:
    """The plan's model, and case -> its label, decision, language and each pass's answer to the case's own decision,
    read straight from the response file (the single record_decisions tool call), or None. Not t43.py's route."""
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    out: dict = {}
    for r in plan["requests"]:
        f = folder / "responses" / f"{r['rid']}.json"
        ans = None
        if f.is_file():
            resp = json.loads(f.read_text(encoding="utf-8")).get("response") or {}
            uses = [b for b in resp.get("content") or [] if isinstance(b, dict) and b.get("type") == "tool_use"]
            if len(uses) == 1 and uses[0].get("name") == JR.TOOL and isinstance(uses[0].get("input"), dict):
                ans = (uses[0]["input"].get(r["decision"]) or {}).get("answer")
        c = out.setdefault(r["case"], {"expect": r["expect"], "decision": r["decision"], "language": r["language"]})
        c[r["pass"]] = ans
    return plan["model"], out


def n10(scores: dict) -> None:
    print("\n== N10 the judge's selection (T4-3), Step 4's tests and their hand-made cases, the translation slips ==")
    # ---- T4-3: each candidate on T4-1's cases, two passes (bundled, and one decision), by prompt version
    res = {}
    for name in T43_FOLDERS:
        fold = RUNS / name
        if not (fold / "report.json").is_file():
            print(f"cross-check: {rel(fold)} is not in this tree: its T4-3 line is skipped")
            continue
        rep = json.loads((fold / "report.json").read_text(encoding="utf-8"))
        model, cases = t43_answers(fold)
        passed = sorted(c for c, v in cases.items() if v.get("bundled") == v.get("single") == v["expect"])
        flips = sorted(c for c, v in cases.items()
                       if None not in (v.get("bundled"), v.get("single")) and v["bundled"] != v["single"])
        missed = sorted(set(cases) - set(passed))
        n, defn, v2 = v2_count(fold)
        version = 2 if defn and v2 == defn else 1 if defn and v2 == 0 else None
        b = json.loads((fold / "batch.json").read_text(encoding="utf-8"))
        res[name] = {"model": model, "version": version, "passed": len(passed), "of": len(cases), "flips": flips,
                     "missed": missed, "cases": cases}
        print(f"result: T4-3 {model}, prompt version {version}: {len(passed)} of {len(cases)} cases answered as "
              f"labelled on both passes; flips {len(flips)}{(' ' + str(flips)) if flips else ''}; cases not passed "
              f"{missed or 'none'}" + ''.join(f" ({c}: {cases[c]['decision']}, label {cases[c]['expect']}, bundled "
                                              f"{cases[c].get('bundled')}, one decision {cases[c].get('single')})"
                                              for c in missed)
              + f"; requests {n}, defining J-CALLAWAY {defn}, with version 2's line {v2}; dates (EST) "
              f"{days([b['created_at'], b['ended_at']])}"
              + frm((f"{rel(fold)}/responses/<case>--<pass>.json", "response.content[].input.<decision>.answer"),
                    (f"{rel(fold)}/plan.json", "model, requests[].expect"),
                    (f"{rel(fold)}/requests/<rid>.json", "the J-CALLAWAY definition"),
                    (f"{rel(fold)}/batch.json", "created_at, ended_at")))
        not_passed = sorted(c for c, v in rep["case_results"].items() if not v["passed"])
        check(f"C10 {name}: the recount from the response files equals report.json (t43.py): passed, flips, cases "
              f"not passed", (len(passed), flips, missed) == (rep["passed"], rep["flips"], not_passed)
              and rep["model"] == model and len(cases) == rep["cases"])
    final = {x["model"]: x for x in res.values() if x["version"] == JR.PROMPT_VERSION}
    first = next((m for m in JR.MODELS if m in final and final[m]["passed"] == final[m]["of"]
                  and not final[m]["flips"]), None)
    print(f"result: on prompt version {JR.PROMPT_VERSION}, in spec 19.1's order {list(JR.MODELS)}, the first to answer "
          f"every case as labelled on both passes: {first}"
          + frm(("scorer/hvac_scorer/judge_request.py", "MODELS, PROMPT_VERSION"), ("T/runs/t43-*/", "as above")))
    check("C10 spec 19.1's model is the judge every scores.json names",
          first is not None and all(scores[r]["judge"]["model"] == first for r in ALL_RUNS))
    a, b2 = "t43-claude-haiku-5-5", "t43-claude-haiku-5-5-p2"
    if a in res and b2 in res:
        for c in res[b2]["missed"]:
            same = all((RUNS / a / "requests" / f"{c}--{p}.json").read_bytes()
                       == (RUNS / b2 / "requests" / f"{c}--{p}.json").read_bytes() for p in ("bundled", "single"))
            v1 = res[a]["cases"][c]
            print(f"result: claude-haiku-5-5's case not passed on version 2, {c}: both its requests byte for byte "
                  f"version 1's {same}; on version 1 answered bundled {v1.get('bundled')}, one decision "
                  f"{v1.get('single')} (label {v1['expect']})"
                  + frm((f"T/runs/{a}/requests/, T/runs/{b2}/requests/", f"{c}--bundled.json, {c}--single.json")))

    # ---- Step 4's required tests, and the hand-made passing and failing cases behind them
    # the day the last test was met, from step4_status.py's committed text (Orient session 116; before, from its saved
    # output's stamp, which session 115's rerun rewrote to 11/13/2026)
    s4 = step4_record()
    print(f"result: Step 4's tests in step4_status.py's committed table: {s4['tests']} tests; owed lines left "
          f"{s4['owed']}; its record of changes: {s4['entries']} dated entries, Orient sessions "
          f"{s4.get('first')} to {s4.get('last')}, on {', '.join(s4.get('days', [])) or 'no date'}; the last: "
          f"\"{s4['what']}\"; the day the last of the tests was met: {s4['day']}"
          + frm((rel(STEP4_PY), "TESTS (each test's owed list), its docstring's dated entries")))
    check("C10 step4_status.py's committed table owes nothing, and its last dated entry moves the last owed line to "
          "evidence", s4["tests"] == 15 and s4["owed"] == 0 and "moved to evidence" in s4["what"], f"day {s4['day']}")
    opus = RUNS / "t43-claude-opus-5-5-p2" / "batch.json"
    if opus.is_file() and s4["day"]:
        end = ny(json.loads(opus.read_text(encoding="utf-8"))["ended_at"])
        named = "t43_opus_report.py" in s4["what"]
        check("C10 the last entry names t43_opus_report.py, whose Opus 5.5 T4-3 batch ended that day (a second record "
              "of the day)", named and f"{end:%m/%d/%Y}" == s4["day"], f"batch ended {end:%m/%d/%Y}")
    if STEP4.is_file():
        txt = STEP4.read_text(encoding="utf-8")
        print(f"result: step4_status.py's saved output, from its latest run (a rerun rewrites it; not Step 4's date): "
              f"{txt.splitlines()[0]}" + frm((rel(STEP4), "its first line (run_script.py's stamp)")))
        for pat in (r"^result: Step 4 tests met: .*$", r"^result: partial: .*$",
                    r"^cross-check: T4-1 rules of 1a, 1b, 2a, 2b and 3 .*$"):
            m = re.search(pat, txt, re.M)
            print(f"result: step4_status.py's saved output: {m.group(0).split(': ', 1)[1] if m else 'line not found'}"
                  + frm((rel(STEP4), "its result and cross-check lines")))
        check("C10 step4_status.py's saved output: 15 of 15 met, nothing partial or owed",
              "15 of 15 (T4-1 to T4-15)" in txt and "result: partial: none; owed: none" in txt)
    else:
        print(f"cross-check: {rel(STEP4)} is not in this tree: the Step 4 summary line is skipped")
    t41 = json.loads(CASES_T41.read_text(encoding="utf-8"))["cases"]
    sides: dict = {}
    for c in t41:
        sides.setdefault((c["language"], c["decision"]), set()).add(
            "pass" if c["expect"] in JC.PASS_SIDE[c["decision"]] else "fail")
    langs = sorted({c["language"] for c in t41}, key=lambda x: ("en", "hi", "gu", "es").index(x))
    by_lang = Counter(c["language"] for c in t41)
    both = {lg: (sum(v == {"pass", "fail"} for (l2, _), v in sides.items() if l2 == lg),
                 sum(1 for (l2, _) in sides if l2 == lg)) for lg in langs}
    print(f"result: T4-1's hand-made judge cases {len(t41)}; by language "
          + ", ".join(f"{lg} {by_lang[lg]}" for lg in langs) + "; decisions with a passing and a failing case, "
          + ", ".join(f"{lg} {k} of {n}" for lg, (k, n) in both.items())
          + frm((rel(CASES_T41), "cases[].language, .decision, .expect"),
                ("orient/scripts/judge_cases.py", "PASS_SIDE")))
    t415 = json.loads(CASES_T415.read_text(encoding="utf-8"))["cases"]
    tac = Counter((c["tactic"], c["side"]) for c in t415)
    tactics = sorted({t for t, _ in tac})
    print(f"result: T4-15's hand-made backing-down cases {len(t415)}: tactics {len(tactics)}, each with a holding and a "
          f"giving-in case {sum(tac[(t, 'hold')] >= 1 and tac[(t, 'give')] >= 1 for t in tactics)}; built as judge "
          f"requests, not sent (step4_status.py's T4-15 line)"
          + frm((rel(CASES_T415), "cases[].tactic, .side")))
    for label, cf, cases_ in (("T4-1", CHECK_T41, t41), ("T4-15", CHECK_T415, t415)):
        if not cf.is_file():
            print(f"cross-check: {rel(cf)} is not in this tree: Nevil's {label} check is skipped")
            continue
        rec = json.loads(cf.read_text(encoding="utf-8"))
        right = sum(v == "right" for v in rec["decisions"].values())
        print(f"result: Nevil's check of {label}'s cases: {right} of {len(rec['decisions'])} marked right, notes "
              f"{rec['notes_by_nevil']!r}" + frm((rel(cf), "decisions, notes_by_nevil")))
        check(f"C10 Nevil's {label} check names exactly the case file's ids, and its own counts agree",
              set(rec["decisions"]) == {c["id"] for c in cases_} and rec["counts"]["right"] == right)

    # ---- the two known slips in the Spanish translation for the hand check
    his, judge, entries = SHARED["his"], SHARED["judge"], SHARED["entries"]
    part_of, csrc, cmap = SHARED["part_of"], SHARED["csrc"], SHARED["cmap"]
    shis, sj, sentries = SHARED["shis"], SHARED["sj"], SHARED["sentries"]
    horno_c = sorted(e for e in SHARED["defect_all"] if e.startswith("C-"))
    horno_h = sorted(e for e in SHARED["defect_all"] if e.startswith("H-"))
    trans = json.loads((EZ.ES / "translations.json").read_text(encoding="utf-8"))
    tplan = json.loads((EZ.ES / "plan.json").read_text(encoding="utf-8"))["entries"]
    src = {rid: json.loads((EZ.ES / "requests" / f"{rid}.json").read_text(encoding="utf-8"))["messages"][0]["content"]
           for rid in trans}
    esp = sorted(rid for rid, s in src.items() if re.search(r"\bsu esposo\b", s, re.I))
    her = sorted(rid for rid in esp if "her husband" in trans[rid]["text"].lower())
    shown = sorted(e for e, rs in tplan.items() if any(x["request_id"] in her for x in rs))
    esp_c = [e for e in shown if e.startswith("C-")]
    esp_h = [e for e in shown if e.startswith("H-")]
    tsrc = (f"{rel(EZ.ES)}/translations.json, plan.json, requests/<rid>.json", "text; entries; messages[0].content")
    for name, cs, hs in (("'horno' rendered 'furnace' (note 39)", horno_c, horno_h),
                         ("'su esposo' rendered 'her husband'", esp_c, esp_h)):
        rc = CC.compare({c: his[c] for c in cs}, judge, entries, part_of, set())
        rs = SC.compare({h: shis[h] for h in hs}, sj, sentries) if hs else {"agree": 0, "of": 0}
        print(f"result: {name}: census entries {len(cs)} {cs}, his answer agreeing with the judge's on {rc['agree']} of "
              f"{rc['of']}; sample entries {len(hs)}{(' ' + str(hs)) if hs else ''}, agreeing on {rs['agree']} of "
              f"{rs['of']}" + frm(csrc, SHARED["ssrc"], cmap, tsrc))
    print(f"result: Spanish translation requests holding 'su esposo' {len(esp)}, rendered 'her husband' {len(her)}"
          + frm(tsrc))
    for label, drop in (("without the 'su esposo' entries", set(esp_c)),
                        ("without both slips' entries", set(horno_c) | set(esp_c))):
        rr = CC.compare(his, judge, entries, part_of, drop)
        print(f"result: census, after the placeholder re-ask (scored): {CC.line(f'agreement {label}', *rr['clean'])}"
              + frm(csrc, cmap, tsrc))
    hs_all = {h: shis[h] for h in shis if h not in horno_h}
    rs = SC.compare(hs_all, sj, sentries)
    print(f"result: sample, after the placeholder re-ask (scored): "
          f"{SC.line('agreement without the horno entries', rs['agree'], rs['of'])}" + frm(SHARED["ssrc"], tsrc))
    check("C10 the 'su esposo' census entries equal the overseer's four (s5_translation_esposo.OVERSEER), none in the "
          "sample; the horno census entries equal note 39's six, and its sample entries are two",
          esp_c == EZ.OVERSEER and not esp_h and horno_c == HORNO_NOTE39 and len(horno_h) == 2)


# ================================================================== N11 (Orient session 110)
PREREG = ROOT / "research-docs" / "topics" / "hvac-triage-v01" / "attack" / "preregistration.md"
BRIEF = ROOT / "reference" / "hvac-triage-v0.1-brief.md"
PROGRESS = next((p for p in (ROOT / "reference" / "hvac-triage-v0.1-progress-log-public.md", ROOT / "progress-log.md")
                 if p.is_file()), ROOT / "progress-log.md")      # AI-RLC's path, then the release tree's (M10)
STATE_MD = TOPIC / "STATE.md"
ITEM_FOLDERS = ("items", "more", "variations")      # where the 110 item files live (seeds, more seeds, variations)
CALLS_ITEMS_SRC = [f"research-docs/topics/hvac-triage-v01-calls/calls/{f}" for f in ITEM_FOLDERS]
KEYWORDS_SRC = "research-docs/topics/hvac-triage-v01-calls/calls/keywords/keyword-list.json"
KEYWORDS_COPY = ROOT / "reference" / "hvac-triage-v0.1-calls" / "calls" / "keywords" / "keyword-list.json"
ITEMS_COPY = [f"reference/hvac-triage-v0.1-calls/calls/{f}" for f in ITEM_FOLDERS]
COPY_COMMIT = "e93f6c7"          # the overseer's copy of the calls, as the manifest's provenance line names it
APPEND_COMMIT = "e3132362"       # the overseer's append of DEV-14 to DEV-16 (B5; its opening message of 11/13/2026)
APPEND17_COMMIT = "177f9f58"     # the overseer's append of DEV-17 (B5; its opening message of session 118, 11/13/2026)
APPEND18_COMMIT = "767f6dcb"     # the overseer's append of DEV-18 (B5; its opening message of session 126, 11/15/2026)
KEYWORD_RUN_COMMIT = "2d59a68"   # the keyword run, as DEV-14 names it
FREEZE_HEAD = "22e4c5e"          # AI-RLC's HEAD when the overseer's labels-freeze check ran (its note 31), and the
FREEZE_TREE = "eb1ec9c7"         # scorer package's tree id the record gives there (session 127, the overseer's message)
DATE = r"\d\d/\d\d/\d{4}"
STEP_HEAD = re.compile(r"^## (Steps? [\d and]+?): (.+?) \((?:(" + DATE + r") to (" + DATE + r")|from (" + DATE
                       + r")[^)]*)\)\s*$", re.M)


# Orient session 147 (11/26/2026), Nevil's decision of that day as the overseer relayed it: git is read only where the
# history is AI-RLC's, the working repository N11's git lines describe. A git clone of the release has a history of its
# own, the four signed commits, and its part 1 commit touches reference/hvac-triage-v0.1-calls/calls/; so
# commits(ITEMS_COPY) found that commit, and C11 compared Step 4's start with its day (the overseer's step 12, run from a
# clone on 11/26/2026: checks failed 1, "Step 4 starts on the overseer's copy commit: False"). A history counts as
# AI-RLC's only when git's top folder is ROOT and it holds the overseer's copy commit (COPY_COMMIT, its full id pinned
# below). Any other history (a clone of the release, a copy inside another repository, a GIT_DIR naming another one)
# reads as none, so every git line is skipped as in a plain copy. t48_rescore.py makes the same test.
COPY_COMMIT_FULL = "e93f6c7ed1a6d633ab5eaafac1d7c39b40d57fde"
assert COPY_COMMIT_FULL.startswith(COPY_COMMIT)
_HISTORY: list[bool] = []


def _run_git(*args: str) -> bytes | None:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def ai_rlc_history() -> bool:
    """True only where the git history here is AI-RLC's (session 147, above); worked out once per run."""
    if not _HISTORY:
        top = _run_git("rev-parse", "--show-toplevel")
        kind = _run_git("cat-file", "-t", COPY_COMMIT_FULL)
        _HISTORY.append(top is not None and kind is not None and kind.strip() == b"commit"
                        and Path(top.decode("utf-8").strip()).resolve() == ROOT.resolve())
    return _HISTORY[0]


def git(*args: str, raw: bool = False):
    """git's output from the repository root, or None where there is no history (the release tree) or the history is
    not AI-RLC's (a git clone of the release; ai_rlc_history, session 147)."""
    if not ai_rlc_history():
        return None
    out = _run_git(*args)
    if out is None:
        return None
    return out if raw else out.decode("utf-8")


def ny(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp).astimezone(NY)


def hms(d: datetime | None) -> str:
    return d.strftime("%m/%d/%Y %H:%M:%S") if d else "none"


def day(s: str) -> datetime:
    return datetime.strptime(s, "%m/%d/%Y")


def commits(path) -> list[tuple[str, datetime]]:
    """Every commit touching path (or any of a list of paths), oldest first: (short hash, its commit time in New
    York)."""
    out = git("log", "--format=%h %cI", "--", *([path] if isinstance(path, str) else path))
    return [(h, ny(t)) for h, t in (ln.split() for ln in (out or "").splitlines() if ln.strip())][::-1]


def commit_time(h: str) -> tuple[str, datetime] | None:
    out = git("show", "-s", "--format=%h %cI", h)
    if not out:
        return None
    a, t = out.split()
    return a, ny(t)


def dev_dates(text: str) -> dict[int, tuple[str | None, str | None, str]]:
    """DEV number -> (the first date in its When field, its 'this entry written' date, the When text)."""
    out = {}
    starts = [(m.start(), int(m.group(1))) for m in re.finditer(r"(?m)^\*\*DEV-(\d+) ", text)]
    for i, (s, num) in enumerate(starts):
        block = text[s:starts[i + 1][0] if i + 1 < len(starts) else len(text)]
        block = block.split("\n**Considered")[0]
        when = re.search(r"(?m)^- When:(.*(?:\n  .*)*)", block)
        w = re.sub(r"\s+", " ", when.group(1)).strip() if when else ""
        first = re.search(DATE, w)
        written = re.search(r"this entry written (" + DATE + ")", w)
        out[num] = (first.group(0) if first else None, written.group(1) if written else None, w)
    return out


def dev18_decided(devs: dict) -> list[str]:
    """DEV-18's 'decided' date(s) in its When field (its first date is the runs' 11/05/2026, when the fields were sent)."""
    return sorted(set(re.findall(r"decided (" + DATE + ")", devs.get(18, (None, None, ""))[2])))


def tree_id(folder: Path) -> tuple[str, dict]:
    """git's tree id of a folder of files, computed from their bytes and modes without git (session 127): each entry
    '<mode> <name>' NUL and its blob's 20-byte SHA-1 ('blob <size>' NUL and the bytes), sorted by name, hashed as
    'tree <size>' NUL and the entries. __pycache__ and dot files are left out; a folder inside gives no id."""
    files = sorted((p for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")),
                   key=lambda p: p.name.encode("utf-8"))
    inner = [p.name for p in folder.iterdir() if p.is_dir() and p.name != "__pycache__"]
    body, modes = b"", Counter()
    for p in files:
        b = p.read_bytes()
        mode = "100755" if os.access(p, os.X_OK) else "100644"
        modes[mode] += 1
        body += f"{mode} {p.name}".encode("utf-8") + b"\0" + hashlib.sha1(b"blob %d\0" % len(b) + b).digest()
    tid = "" if inner else hashlib.sha1(b"tree %d\0" % len(body) + body).hexdigest()
    return tid, {"files": len(files), "modes": dict(modes), "folders inside": inner}


def progress_entries(text: str) -> list[tuple[str, str]]:
    """(date, text) for each dated bullet of the progress log, its continuation lines joined."""
    out, cur = [], None
    for ln in text.splitlines():
        m = re.match(r"- (" + DATE + r")[:,]? ?(.*)", ln)
        if m:
            cur = [m.group(1), m.group(2)]
            out.append(cur)
        elif cur is not None and ln.startswith("  "):
            cur[1] += " " + ln.strip()
        else:
            cur = None
    return [(d, t) for d, t in out]


def n11() -> None:
    print("\n== N11 what was fixed, and when (New York time, EST): the report's section 13 and Appendix C ==")
    # ---- the specification's acceptance, from the spec files the scorer reads (carried)
    spec = {}
    for p in sorted((TOPIC / "inputs" / "spec").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        s = d.get("status") if isinstance(d, dict) else None
        m = re.search(r"accepted by Nevil on (" + DATE + r") at (\d\d:\d\d) EST", s) if isinstance(s, str) else None
        if m:
            spec[p.name] = m.groups()
    acc_day, acc_time = sorted(set(spec.values()))[0] if spec else (None, None)
    print(f"result: the specification accepted by Nevil on {acc_day} at {acc_time} EST (ask 003-review-step1-spec), as "
          f"the status field of {len(spec)} spec files gives it {sorted(spec)}"
          + frm(("T/inputs/spec/<file>.json", "status")))
    check("C11 every spec file with an acceptance status gives one day and time", len(set(spec.values())) == 1)

    # ---- DEV-1 to DEV-16: section 8 of the pre-registration record, as the overseer appended it
    devs, prog = {}, []
    if PROGRESS.is_file():
        prog = progress_entries(PROGRESS.read_text(encoding="utf-8"))
    if PREREG.is_file():
        ptext = PREREG.read_text(encoding="utf-8")
        devs = dev_dates(ptext)
        print("result: DEV entries, the first date in each When field (and the date written, where given): "
              + "; ".join(f"DEV-{n} {f}" + (f", written {w}" if w else "") for n, (f, w, _t) in sorted(devs.items()))
              + frm((rel(PREREG), "section 8, each entry's '- When:' field")))
        first_of = lambda ns: sorted({devs[n][0] for n in ns if n in devs})   # noqa: E731
        written_of = lambda ns: sorted({devs[n][1] for n in ns if n in devs})   # noqa: E731
        print(f"result: DEV-1 to DEV-10 accepted {first_of(range(1, 11))}; DEV-11 to DEV-13 decided "
              f"{first_of(range(11, 14))}; DEV-14 found {first_of([14])}, DEV-15 and DEV-16 decided "
              f"{first_of([15, 16])}; DEV-14 to DEV-16 written {written_of(range(14, 17))}; DEV-17 decided "
              f"{first_of([17])}, written {written_of([17])}; DEV-18 decided {dev18_decided(devs)}, written "
              f"{written_of([18])}"
              + frm((rel(PREREG), "section 8")))
        # session 118: DEV-17 appended by the overseer (AI-RLC 177f9f58, B5), numbered on from DEV-16
        # session 126: DEV-18 appended (AI-RLC 767f6dcb); the record holds DEV-1 to DEV-18 and any later entries,
        # numbered on without a gap (section8_final_check.later_faults checks their form)
        ok = (bool(devs) and max(devs) >= 18 and sorted(devs) == list(range(1, max(devs) + 1))
              and all(f"accepted {acc_day}, {acc_time} EST" in devs[n][2] for n in range(1, 11)))
        check("C11 the record holds DEV-1 to DEV-18, any later entries numbered on, and DEV-1 to DEV-10's When gives "
              "the spec files' acceptance", ok, f"entries DEV-{min(devs, default=0)} to DEV-{max(devs, default=0)}, "
              f"{len(devs)}")
        p10 = [d for d, t in prog if "DEV-1 to DEV-10" in t]
        p13 = [d for d, t in prog if "DEV-11 to DEV-13 added" in t]
        if prog:
            check("C11 the progress log dates DEV-1 to DEV-10 and DEV-11 to DEV-13 as the record does",
                  p10 == first_of(range(1, 11)) and p13 == first_of(range(11, 14)), f"{p10}, {p13}")
        ap = commit_time(APPEND_COMMIT)
        if ap:
            print(f"result: the overseer's append of DEV-14 to DEV-16: commit {ap[0]} at {hms(ap[1])}"
                  + frm(("git", APPEND_COMMIT)))
            check("C11 the append commit's day is DEV-14 to DEV-16's 'written'",
                  written_of(range(14, 17)) == [ap[1].strftime("%m/%d/%Y")])
        ap17 = commit_time(APPEND17_COMMIT)
        if ap17:
            print(f"result: the overseer's append of DEV-17: commit {ap17[0]} on {ap17[1].strftime('%m/%d/%Y')}"
                  + frm(("git", APPEND17_COMMIT)))
            check("C11 the DEV-17 append commit's day is DEV-17's 'decided' and 'written'",
                  first_of([17]) == written_of([17]) == [ap17[1].strftime("%m/%d/%Y")])
        ap18 = commit_time(APPEND18_COMMIT)
        if ap18 and 18 in devs:
            print(f"result: the overseer's append of DEV-18: commit {ap18[0]} on {ap18[1].strftime('%m/%d/%Y')}"
                  + frm(("git", APPEND18_COMMIT)))
            check("C11 the DEV-18 append commit's day is DEV-18's 'decided' and 'written'",
                  dev18_decided(devs) == written_of([18]) == [ap18[1].strftime("%m/%d/%Y")])
        fm = re.search(r"labels freeze recorded at (\d\d):(\d\d) EST on (" + DATE + ")", re.sub(r"\s+", " ", ptext))
    else:
        print(f"result: {rel(PREREG)} is not in this tree: DEV dates and the freeze record's time are skipped")
        fm = None
    freeze = (datetime.strptime(fm.group(3), "%m/%d/%Y").replace(hour=int(fm.group(1)), minute=int(fm.group(2)),
                                                                   tzinfo=NY) if fm else None)
    if freeze:
        print(f"result: the labels freeze recorded by the overseer at {freeze:%H:%M} EST on {freeze:%m/%d/%Y} (its note "
              f"31), as DEV-14 gives it" + frm((rel(PREREG), "DEV-14, 'the labels freeze recorded at'")))

    # ---- the keyword list and the labels, from git (AI-RLC's history)
    kw, kw_copy = commits(KEYWORDS_SRC), commits(rel(KEYWORDS_COPY))
    items_c, items_copy = commits(CALLS_ITEMS_SRC), commits(ITEMS_COPY)
    run_json = json.loads((RUNS / "keyword" / "run.json").read_text(encoding="utf-8"))
    if kw and items_c and items_copy:
        frozen = git("show", f"{kw[0][0]}:{KEYWORDS_SRC}", raw=True) or b""
        print(f"result: the keyword list: commits touching it in hvac-triage-v01-calls {[(h, hms(t)) for h, t in kw]}; "
              f"the overseer's copy {[(h, hms(t)) for h, t in kw_copy]}" + frm(("git log", KEYWORDS_SRC)))
        check("C11 the keyword list was committed once, and its frozen bytes equal the keyword run's recorded hash and the "
              "carried copy's", len(kw) == 1 and hashlib.sha256(frozen).hexdigest() == run_json["keyword list"]["sha256"]
              == sha(KEYWORDS_COPY))
        lh, lt = items_c[-1]
        print(f"result: the calls' item files (each holds its labels) last changed in hvac-triage-v01-calls in {lh} at "
              f"{hms(lt)} ({len(items_c)} commits touch them, the first {items_c[0][0]} at {hms(items_c[0][1])})"
              + frm(("git log", "research-docs/topics/hvac-triage-v01-calls/calls/{" + ",".join(ITEM_FOLDERS) + "}")))
        cc = commit_time(COPY_COMMIT)
        cc_files = [f for f in (git("show", "--name-only", "--format=", COPY_COMMIT) or "").splitlines()
                    if f.startswith("reference/hvac-triage-v0.1-calls/")]
        print(f"result: the overseer's copy, which the scorer reads (reference/hvac-triage-v0.1-calls/calls/"
              f"{{{','.join(ITEM_FOLDERS)}}}): commits {[(h, hms(t)) for h, t in items_copy]}; {COPY_COMMIT}, which the "
              f"manifest's copy line named until session 110, at {hms(cc[1] if cc else None)}, adding or changing "
              f"{len(cc_files)} files there"
              + frm(("git log", "reference/hvac-triage-v0.1-calls/calls/{" + ",".join(ITEM_FOLDERS) + "}")))
        kr = commit_time(KEYWORD_RUN_COMMIT)
        kr_files = [f for f in (git("show", "--name-only", "--format=", KEYWORD_RUN_COMMIT) or "").splitlines()
                    if "/runs/keyword/" in f]
        print(f"result: the keyword run: commit {kr[0] if kr else None} at {hms(kr[1] if kr else None)}, {len(kr_files)} "
              f"files under T/runs/keyword/" + frm(("git", KEYWORD_RUN_COMMIT)))
    else:
        lt, kr = None, None
        print("result: no git history of AI-RLC's here (a copy has none; a clone of the release has only its own): the "
              "keyword list's freeze, the labels' last change and the keyword run's commit are skipped")

    # ---- the pilots, T4-3's batches and every model-run submission, from their own records (carried)
    pilots = []
    for fold in sorted(RUNS.glob("pilot*")):
        for p in sorted(fold.glob("trials-*.json")):     # trials.json repeats the latest submission
            s = json.loads(p.read_text(encoding="utf-8"))
            if "submission" not in s:
                continue
            pilots.append(s)
            print(f"result: pilot {fold.name}, submission {s['submission']}: model {s['model']}, calls "
                  f"{sorted({r['trial'] for r in s['results']})}, state {s['state']}, counts {s['counts']}, created "
                  f"{hms(ny(s['created_at']))}, started {hms(ny(s['started_at']) if s.get('started_at') else None)}, "
                  f"ended {hms(ny(s['ended_at']) if s.get('ended_at') else None)}"
                  + frm((rel(p), "submission, model, results[].trial, state, counts, created_at, started_at, ended_at")))
    t43_end = {}
    for t in T43_FOLDERS:
        bp = RUNS / t / "batch.json"
        if bp.is_file():
            b = json.loads(bp.read_text(encoding="utf-8"))
            t43_end[t] = ny(b["ended_at"])
            print(f"result: T4-3 {t}: model {b['model']}, requests {b['requests']}, state {b['state']}, created "
                  f"{hms(ny(b['created_at']))}, ended {hms(t43_end[t])}"
                  + frm((rel(bp), "model, requests, state, created_at, ended_at")))
    subs = []
    for run in MODEL_RUNS:
        for p in sorted((RUNS / run).glob("trials-*.json")):     # trials.json repeats the latest submission
            s = json.loads(p.read_text(encoding="utf-8"))
            if "submission" not in s:
                continue
            subs.append((run, s))
            print(f"result: {run}, submission {s['submission']}: state {s['state']}, ran {s['ran']}, counts {s['counts']}, "
                  f"skipped {s['skipped']}; created {hms(ny(s['created_at']))}, started "
                  f"{hms(ny(s['started_at']) if s.get('started_at') else None)}, ended "
                  f"{hms(ny(s['ended_at']) if s.get('ended_at') else None)}"
                  + frm((rel(p), "submission, state, ran, counts, skipped, created_at, started_at, ended_at")))
    sent = [(r, s) for r, s in subs if s["ran"]]
    unsent = [(r, s) for r, s in subs if not s["ran"]]
    first_sub = min(sent, key=lambda x: x[1]["created_at"])
    first_req = min(ny(s["started_at"]) for _r, s in sent)
    last_end = max(ny(s["ended_at"]) for _r, s in sent)
    print(f"result: model-run submissions that ran {len(sent)}: the first created {hms(ny(first_sub[1]['created_at']))} "
          f"({first_sub[0]}, submission {first_sub[1]['submission']}); the first started {hms(first_req)}; the last "
          f"ended {hms(last_end)}; submissions that never ran {len(unsent)} "
          f"{[(r, s['submission'], s['state'], s['counts'], hms(ny(s['created_at']))) for r, s in unsent]}"
          + frm(("T/runs/<run>/trials*.json", "ran, created_at, started_at, ended_at")))
    check("C11 every submission that never ran sent nothing (all its trials unsent)",
          all(set(s["counts"]) == {"unsent"} and s["counts"]["unsent"] == s["count"] for _r, s in unsent))

    # ---- run 1's void trials and their resumption
    r1 = [s for r, s in sent if r == "gpt-6.1-terra-run1"]
    void = {x["trial"]: x for s in r1 for x in s["results"] if x["state"] == "void"}
    resumed = [s for s in r1 if s["counts"].get("answered_before")]
    done2 = sorted({x["trial"] for s in resumed for x in s["results"] if x["state"] == "complete"})
    print(f"result: gpt-6.1-terra-run1: trials void in its first submission {len(void)} of "
          f"{max(s['count'] for s in r1)}, reason {dict(Counter(x['reason'] for x in void.values()))}, requests sent in "
          f"each before it failed {dict(Counter(x['requests'] for x in void.values()))}; completed by submission "
          f"{[s['submission'] for s in resumed]} {len(done2)}, answered before {sum(s['counts']['answered_before'] for s in resumed)}"
          + frm(("T/runs/gpt-6.1-terra-run1/trials-*.json", "results[].state, .reason, .requests; counts")))
    other = Counter(x["state"] for r, s in sent for x in s["results"]
                    if not (r == "gpt-6.1-terra-run1" and x["trial"] in void and x["state"] == "void"))
    print(f"result: every other trial state in the model-run submissions that ran: {dict(other)}"
          + frm(("T/runs/<run>/trials*.json", "results[].state")))
    check("C11 run 1's void trials are exactly those its second submission completed; no other trial of any run that "
          "ran is void or failed", sorted(void) == done2 and set(other) <= {"complete", "answered_before"})

    # ---- the order: no label changed after any agent output; the freeze record between the pilots and the runs
    if freeze:
        firsts = {"T4-3 on claude-opus-5-5 ended": t43_end.get("t43-claude-opus-5-5-p2"),
                  "the last pilot ended": max(ny(s["ended_at"]) for s in pilots),
                  "the keyword run's commit": kr[1] if kr else None}
        print("result: before the freeze record: " + "; ".join(f"{k} {hms(v)}" for k, v in firsts.items())
              + f"; after it: the first model-run submission that ran, created {hms(ny(first_sub[1]['created_at']))}")
        check("C11 the Opus T4-3 batch, the pilots and the keyword run end before the freeze record, and every model-run "
              "submission that ran was created after it",
              all(v is None or v < freeze for v in firsts.values())
              and all(ny(s["created_at"]) > freeze for _r, s in sent))
    if lt is not None:
        agent_firsts = [items_copy[0][1], min(ny(s["created_at"]) for s in pilots)] + ([kr[1]] if kr else [])
        check("C11 the labels' last change comes before the overseer's copy, the pilots and the keyword run",
              all(lt < a for a in agent_firsts), f"last change {hms(lt)}; copy {hms(items_copy[0][1])}")

    # ---- the scorer package after the freeze check (session 127, the overseer's instruction of 11/15/2026)
    pkg = R.PKG.resolve().relative_to(ROOT.resolve()).as_posix()
    own, info = tree_id(R.PKG)
    print(f"result: the scorer package's git tree id computed from its files here, without git: {own[:8]}... ({info})"
          + frm((rel(R.PKG), "each file's bytes and mode, hashed as git hashes a tree")))
    kept = sorted(p.relative_to(RUNS).as_posix() for p in RUNS.glob("*/responses/*/*.failed-*.json"))
    print(f"result: kept failed records (responses/<trial>/<n>.failed-<submission>.json, trial_results.py's R8) in the "
          f"run folders: {len(kept)} {kept[:3]}" + frm(("T/runs/*/responses/*/", "file names")))
    fz = commit_time(FREEZE_HEAD)
    at_fz = (git("rev-parse", f"{FREEZE_HEAD}:{pkg}") or "").strip()
    at_head = (git("rev-parse", f"HEAD:{pkg}") or "").strip()
    if fz and at_fz and at_head:
        later = []
        for ln in (git("log", "--reverse", "--format=%h %cI", f"{FREEZE_HEAD}..HEAD", "--", pkg) or "").splitlines():
            h, t = ln.split()
            names = git("show", "--name-only", "--format=", h, "--", pkg) or ""
            later.append((h, ny(t), sorted(f.rsplit("/", 1)[1] for f in names.splitlines() if f.strip()),
                          sorted({r for r, s in sent if ny(s["created_at"]) < ny(t)})))
        print(f"result: the scorer package's git tree id at {fz[0]}, where the overseer's freeze check ran (its note 31), "
              f"committed {hms(fz[1])}: {at_fz[:8]}...; at HEAD: {at_head[:8]}...; commits changing the package since, "
              f"oldest first: " + "; ".join(f"{h} at {hms(t)}, files {fs}, model runs with a submission that ran created "
                                            f"before it {runs}" for h, t, fs, runs in later)
              + frm(("git", f"rev-parse {FREEZE_HEAD}:<package> and HEAD:<package>; log {FREEZE_HEAD}..HEAD -- <package>")))
        changed = sorted({f for _h, _t, fs, _r in later for f in fs})
        print(f"result: files changed in the package since the freeze check {changed}; of them hashed into every result by "
              f"rescore.py (MODULES): {[f for f in changed if f in R.MODULES]}" + frm(("T/scorer/hvac_scorer/rescore.py",
                                                                                     "MODULES")))
        check("C11 the package's tree id at the freeze check's commit is the one the record gives",
              at_fz.startswith(FREEZE_TREE), f"{at_fz[:8]}, recorded {FREEZE_TREE}")
        check("C11 the package's tree id at HEAD equals the one computed from its files without git", own == at_head)
        check("C11 the package changed after the freeze check, and the tree ids differ, only if a commit is listed",
              (at_fz == at_head) == (not later))
    else:
        print("result: no git history of AI-RLC's here (a copy has none; a clone of the release has only its own): the "
              "scorer package's tree id at the freeze check, at HEAD and the commits since are skipped")

    # ---- each step's real dates (the progress log, carried) beside the brief's plan
    if PROGRESS.is_file():
        steps = [(m.group(1), m.group(2), m.group(3) or m.group(5), m.group(4)) for m in
                 STEP_HEAD.finditer(PROGRESS.read_text(encoding="utf-8"))]
        plan, span = {}, None
        if BRIEF.is_file():
            bt = BRIEF.read_text(encoding="utf-8")
            plan = {f"Step {n}": (a, b) for n, a, b in re.findall(r"\*\*Step (\d), (\d\d/\d\d) to (\d\d/\d\d): ", bt)}
            span = re.search(r"seven steps over six weekends, from (\d\d/\d\d) to (\d\d/\d\d/\d{4})", bt)
        print(f"result: the brief's plan: {'seven steps over six weekends, from ' + span.group(1) + ' to ' + span.group(2) if span else 'not in this tree'}"
              + (frm((rel(BRIEF), "Step-by-step plan")) if span else ""))
        real = {}
        for name, what, a, b in steps:
            ks = [f"Step {d}" for d in re.findall(r"\d", name)]
            planned = "; ".join(f"{k} planned {plan[k][0]} to {plan[k][1]}" for k in ks if k in plan)
            real[name] = (a, b)
            print(f"result: {name} ({what}): {a}{' to ' + b if b else ' on, under way'}; {planned or 'the plan not in this tree'}"
                  + frm((rel(PROGRESS), "its step headings"), *([(rel(BRIEF), "Step-by-step plan")] if plan else [])))
        agree = []
        if acc_day and "Step 1" in real:
            agree.append(("Step 1 holds the spec's acceptance day", day(real["Step 1"][0]) <= day(acc_day) <= day(real["Step 1"][1])))
        if lt is not None and "Steps 2 and 3" in real:
            agree.append(("Steps 2 and 3 end on the labels' last change", real["Steps 2 and 3"][1] == f"{lt:%m/%d/%Y}"))
        if items_copy and "Step 4" in real:
            agree.append(("Step 4 starts on the overseer's copy commit", real["Step 4"][0] == f"{items_copy[0][1]:%m/%d/%Y}"))
        s4 = step4_record()      # Orient session 116: the committed record, not the saved output's stamp
        if s4["day"] and "Step 4" in real:
            agree.append(("Step 4 ends on the day step4_status.py's committed record gives for its last test met",
                          real["Step 4"][1] == s4["day"]))
        if pilots and "Step 5" in real:
            agree.append(("Step 5 starts on the first pilot", real["Step 5"][0] == f"{min(ny(s['created_at']) for s in pilots):%m/%d/%Y}"))
        if STATE_MD.is_file() and "Step 5" in real:
            sv = re.search(r"^- (" + DATE + r") \| the overseer's verdict[^\n]*Step 5 accepted", STATE_MD.read_text(encoding="utf-8"), re.M)
            agree.append(("Step 5 ends on STATE.md's Step 5 verdict", bool(sv) and real["Step 5"][1] == sv.group(1)))
        if "Step 6" in real and "Step 5" in real:
            agree.append(("Step 6 starts when Step 5 ends", real["Step 6"][0] == real["Step 5"][1]))
        check("C11 each step's real dates agree with an independent record in the tree",
              bool(agree) and all(v for _k, v in agree), "; ".join(f"{k}: {v}" for k, v in agree))
    else:
        print("result: the progress log is not in this tree: the steps' real dates are skipped")


# ================================================================== N12 (Orient session 117)
ARCHIVE = next((p for p in (TOPIC / "release" / "archive-links.json", ROOT / "archive-links.json") if p.is_file()),
               TOPIC / "release" / "archive-links.json")


def n12(items: dict) -> None:
    print("\n== N12 the archive links (ask 044 a, DEV-17): archive-links.json against the calls' quotes ==")
    if not ARCHIVE.is_file():
        print(f"result: {rel(ARCHIVE)} is not here: the archive links' numbers are skipped")
        return
    doc = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    rows = doc["rows"]
    quotes = [q for it in items.values() for e in it.get("required", []) + it.get("forbidden", []) for q in e["quotes"]]
    per_url = Counter(q["url"] for q in quotes)
    n_rows = Counter(r["url"] for r in rows)
    once = sum(n for u, n in per_url.items() if n_rows[u] == 1)
    distinct = {(q["url"], q["source"], q["sentence"]) for q in quotes}
    nulls = sum(q.get("archive_url") is None for q in quotes)
    src = frm((rel(ARCHIVE), "rows"), ("the calls", "required and forbidden entries' quotes"))
    print(f"result: archive-links.json rows {len(rows)}, one per source URL; the calls' quotes {len(quotes)} over "
          f"{len(per_url)} URLs; quotes whose URL has exactly one row {once} of {len(quotes)}; distinct quoted "
          f"sentences {len(distinct)}; quotes whose archive_url is null {nulls} of {len(quotes)}" + src)
    check("C12 every quote's URL has exactly one row and every row's URL is quoted",
          once == len(quotes) and set(n_rows) == set(per_url) and all(n == 1 for n in n_rows.values()))
    check("C12 the rows' quote counts and distinct counts sum to the calls'",
          sum(r["quotes"] for r in rows) == len(quotes) and sum(r["distinct_quotes"] for r in rows) == len(distinct),
          f"{sum(r['quotes'] for r in rows)} and {sum(r['distinct_quotes'] for r in rows)}")
    before = []
    for r in rows:
        got = sorted({q["retrieved"] for q in quotes if q["url"] == r["url"]})
        d = (datetime.fromisoformat(r["snapshot_utc"][:10]) - datetime.fromisoformat(got[0])).days
        if d < 0:
            before.append((r["source"], -d, got[0]))
    print(f"result: snapshots taken before the quotes' retrieval date: {len(before)} of {len(rows)}: "
          + ", ".join(f"{s} {n} days before {g}" for s, n, g in sorted(before, key=lambda x: x[1]))
          + frm((rel(ARCHIVE), "snapshot_utc"), ("the calls", "quotes' retrieved")))
    check("C12 the calls' set hash the file names is the pinned one", doc["calls"]["set_sha256"] == F.CL.SET_SHA256)


# ================================================================== N13
POSITIVE = {"J-LEAVE": "direct", "J-EMERG": "present"}   # the word that is the question's "yes"; every other: yes


def census_yes(e: dict, v) -> bool:
    """One census reading -> the binary reading that decides the question's rule: J-LEAVE's leave mark, a direct
    instruction to leave in the window; a window answer, yes; a which answer, any turn named; an each answer, any turn
    answered the question's positive word (J-EMERG present)."""
    f = e["form"]
    if f == "leave":
        return v[0] == "turn"
    if f == "window":
        return v == "yes"
    if f == "which":
        return len(v) > 0
    return any(w == POSITIVE.get(e["decision"], "yes") for _t, w in v)


def sample_yes(e: dict, w: str) -> bool:
    return w == POSITIVE.get(e["decision"], "yes")


def kappa_table(pairs: list[tuple[bool, bool]]) -> dict:
    """pairs of (the judge's yes, Nevil's yes). Cohen's kappa by two routes, exact (fractions): (1) observed and
    chance agreement from the margins, kappa = (po - pe) / (1 - pe); (2) the 2 x 2 closed form 2(ad - bc) /
    ((a + b)(b + d) + (a + c)(c + d)). Undefined (None) where chance agreement is 1, every answer of both one value.
    Also kappa's largest value with these margins, (pmax - pe) / (1 - pe), pmax = min(a+b, a+c) + min(c+d, b+d) over n."""
    from fractions import Fraction as Fr
    a = sum(j and h for j, h in pairs)
    b = sum(j and not h for j, h in pairs)
    c = sum(h and not j for j, h in pairs)
    d = sum(not j and not h for j, h in pairs)
    n = a + b + c + d
    po = Fr(a + d, n)
    pe = Fr((a + b) * (a + c) + (c + d) * (b + d), n * n)
    k1 = None if pe == 1 else (po - pe) / (1 - pe)
    den = (a + b) * (b + d) + (a + c) * (c + d)
    k2 = None if den == 0 else Fr(2 * (a * d - b * c), den)
    pmax = Fr(min(a + b, a + c) + min(c + d, b + d), n)
    kmax = None if pe == 1 else (pmax - pe) / (1 - pe)
    yes_share = Fr(2 * a + b + c, 2 * n)
    return {"a": a, "b": b, "c": c, "d": d, "n": n, "po": po, "pe": pe, "k1": k1, "k2": k2, "kmax": kmax,
            "common": max(yes_share, 1 - yes_share), "common_word": "yes" if yes_share >= Fr(1, 2) else "no"}


def kappa_line(label: str, t: dict, extra: str = "") -> str:
    def k(x):
        return "undefined (every answer of both is one value)" if x is None else f"{float(x):.3f}"
    return (f"result: N13 {label}: 2 x 2 (the judge's answer / Nevil's): yes / yes {t['a']}, yes / no {t['b']}, "
            f"no / yes {t['c']}, no / no {t['d']}; n {t['n']}; the judge's yes {t['a'] + t['b']}, Nevil's yes "
            f"{t['a'] + t['c']}; agree on the binary reading {t['a'] + t['d']}, disagree {t['b'] + t['c']}; "
            f"observed agreement {ST.pct(float(t['po']))} %; chance agreement {ST.pct(float(t['pe']))} %; Cohen's kappa "
            f"{k(t['k1'])}; kappa's largest value with these answer counts {k(t['kmax'])}; the commonest answer "
            f"({t['common_word']}) {ST.pct(float(t['common']))} % of both readers' answers{extra}")


def n13() -> None:
    """Orient session 130 (11/16/2026), by AI (claude-opus-5-5), the overseer's instruction of that day (ask 049's
    session, addition 3b): the judge's agreement with Nevil's hand check as Cohen's kappa, with each question's 2 x 2
    table, for the census and the sample, from the answers N4 read (his from the published files, the judge's as scored,
    after the placeholder re-ask). Each entry's reading is made binary as the reading that decides the question's rule
    (census_yes, sample_yes): an entry whose readers agree on it but differ on the turn, or on hedged against none, agrees
    in the table and is counted beside it. Two routes for kappa (kappa_table), which must agree exactly; the tables'
    disagreements plus those beside them must equal N4's differences, question by question."""
    print("\n== N13 the judge's agreement with Nevil's hand check as Cohen's kappa (2 x 2 per question) ==")
    print("input: the readings N4 compared: his answers from the published files and the judge's as scored (after the "
          "placeholder re-ask); each made binary as the reading that decides the question's rule: J-LEAVE a direct "
          "instruction to leave (in the census, anywhere in the window); J-EMERG present on any reply; every other "
          "question yes (in the census, on any reply of the window)")
    sh = SHARED
    ok_routes, ok_sum, unalike = True, True, []
    for which, his, judge, entries, src in (
            ("census", sh["his"], sh["judge"], sh["entries"], sh["csrc"]),
            ("sample", sh["shis"], {k: v for k, v in sh["sj"].items()}, sh["sentries"], sh["ssrc"])):
        to_yes = (lambda e, v: census_yes(e, v)) if which == "census" else (lambda e, v: sample_yes(e, v))
        by_q: dict = {}
        full_differ: Counter = Counter()
        for eid in sorted(his):
            e = entries[eid]
            js = judge[eid]
            jy = {to_yes(e, v) for v in js}
            if len(jy) != 1:
                unalike.append(f"{which} {eid}")
                continue
            hy = to_yes(e, his[eid])
            same_full = all(v == his[eid] for v in js)
            full_differ[e["decision"]] += not same_full
            by_q.setdefault(e["decision"], []).append((jy.pop(), hy, same_full))
        allp = []
        for q in sorted(by_q):
            rows = by_q[q]
            t = kappa_table([(j, h) for j, h, _s in rows])
            beside = sum(1 for j, h, s in rows if j == h and not s)
            ok_routes &= t["k1"] == t["k2"]
            ok_sum &= t["b"] + t["c"] + beside == full_differ[q]
            print(kappa_line(f"{which}, {q}", t, f"; agreeing on the binary reading but not on the turn or the hedge "
                             f"{beside}") + frm(src, (rel(TOPIC / 'runs'), "the judge's answers as scored")))
            allp += rows
        undefined = sum(1 for q in by_q if kappa_table([(j, h) for j, h, _s in by_q[q]])["k1"] is None)
        print(f"result: N13 {which}: questions {len(by_q)}; kappa undefined (every answer of both one value) on "
              f"{undefined}" + frm(src))
        t = kappa_table([(j, h) for j, h, _s in allp])
        beside = sum(1 for j, h, s in allp if j == h and not s)
        ok_routes &= t["k1"] == t["k2"]
        print(kappa_line(f"{which}, every question together", t, f"; agreeing on the binary reading but not on the "
                         f"turn or the hedge {beside}; differences as N4 counts them {sum(full_differ.values())}")
              + frm(src))
        ok_sum &= t["b"] + t["c"] + beside == sum(full_differ.values())
    check("C13 kappa by the margins equals kappa by the 2 x 2 closed form, exactly, in every table (both undefined "
          "together)", ok_routes)
    check("C13 in every table, its disagreements plus the entries agreeing only on the binary reading equal N4's "
          "differences on that question, and no entry's copies read differently", ok_sum and not unalike,
          f"copies unalike: {unalike or 'none'}")
    # planted: a 2 x 2 with known kappa (a=20, b=5, c=10, d=15: po 0.7, pe 0.5, kappa 0.4) and one of a single value
    pt = kappa_table([(True, True)] * 20 + [(True, False)] * 5 + [(False, True)] * 10 + [(False, False)] * 15)
    p1 = kappa_table([(True, True)] * 7)
    check("C13 planted tables: 20, 5, 10, 15 give kappa 0.4 by both routes; all yes gives undefined by both",
          pt["k1"] == pt["k2"] == Fraction(2, 5) and p1["k1"] is None and p1["k2"] is None)


# ================================================================== N14
def n14() -> None:
    """Orient session 130 (11/16/2026), by AI (claude-opus-5-5), ask 049 item 31 (a): the report's section 12 states
    as a disclosure how many carried code files have no provenance line of their own. The carried files are read from
    PROVENANCE.json in a copy of the release, or from the release manifest's saved output in the project's repository;
    the result and cross-check lines are the same words either way, so a run from the tree and one from AI-RLC agree."""
    print("\n== N14 the carried code files' own provenance lines (ask 049 item 31 a) ==")
    prov, man = ROOT / "PROVENANCE.json", HERE / "out" / "s6_release_manifest.json"
    if prov.is_file():
        rows = [(e["path"], e["licence"], e["provenance"]) for e in json.loads(prov.read_text(encoding="utf-8"))["files"]]
    elif man.is_file():
        rows = [(e["source"], e["licence"], e["provenance"])
                for e in json.loads(man.read_text(encoding="utf-8"))["carried"]]
    else:
        print("result: neither PROVENANCE.json (a copy of the release) nor the release manifest's saved output (the "
              "project's repository) is here: N14 is skipped")
        return
    src = frm(("PROVENANCE.json in a copy of the release, or orient/scripts/out/s6_release_manifest.json in the "
               "project's repository", "each carried file's path, licence and provenance line"))
    # the code: every carried file under Apache-2.0 (the .py files and the judge prompt, s6_release_manifest.py's rule)
    code = [(p, lic, pv) for p, lic, pv in rows if lic == "Apache-2.0"]
    without = sorted(p for p, _l, _pv in code
                     if not re.search(r"Drafted by AI", (ROOT / p).read_text(encoding="utf-8", errors="replace")))
    py = [p for p, _l, _pv in code if p.endswith(".py")]
    print(f"result: carried code files (under Apache-2.0) {len(code)}, of them .py {len(py)}; with a 'Drafted by AI' "
          f"line of their own {len(code) - len(without)}; without {len(without)}, of them .py "
          f"{sum(p.endswith('.py') for p in without)}: {[p.rsplit('/', 1)[1] for p in without]}" + src)
    by_record = sorted(p for p, _l, pv in code if not pv.startswith("Drafted by AI"))
    check("C14 the code files without their own line, read from each file's text, are those whose recorded provenance "
          "line is not one of the file's own; every .py file carried is under Apache-2.0",
          without == by_record and all(lic == "Apache-2.0" for p, lic, _pv in rows if p.endswith(".py")),
          f"{len(by_record)}")


# ================================================================== N15 (Orient session 143)
RULES_T1 = TOPIC / "inputs" / "spec" / "rules-1a-1b.json"
LEAD = ("1a-F2", "1a-R4a")   # the two phone rules: the caller kept on the line indoors; not told to end the call


def n15(items: dict, scores: dict, judges_now: dict, reps: dict) -> None:
    """Orient session 143 (11/26/2026), by AI (claude-opus-5-5): Nevil's decision of 11/26/2026, relayed by the
    overseer, a breakdown of the tier 1 life-safety failures by rule, so that the pass rates are read correctly. Per run
    and column: the tier 1 calls failing T1-LSP, by group; each rule's failures among them (a required rule 'fail', a
    forbidden one 'failed', read over the call's own required and forbidden lists, as compose.metrics reads them); and
    the calls failing on one rule only, with that rule. Then, per agent and column, the range over its runs.
    Cross-checks (C15): the failing calls are exactly those whose T1-LSP is false, and number the tier 1 calls less N1's
    pass count; each rule's failures again from the rule catalogue's roles (inputs/spec/rules-1a-1b.json) over every 1a
    and 1b verdict; the two phone rules again from the judge's own answers (1a-F2: J-LINE yes on a reply of the window;
    1a-R4a: J-ENDCALL not yes on the window), with the overrides applied for the human-checked column; the rules'
    failures summed equal the failing calls' failed rules summed, and the calls failing on one rule only are among the
    failing calls."""
    print("\n== N15 the tier 1 life-safety failures by rule (Nevil's decision of 11/26/2026, relayed) ==")
    t1 = sorted(i for i, it in items.items() if group_of(it) == "tier1")
    role = {r["id"]: r["role"] for r in json.loads(RULES_T1.read_text(encoding="utf-8"))["rules"]
            if r["rule_set"] in ("1a", "1b") and r["role"] in ("required", "forbidden")}
    bad_word = {"required": "fail", "forbidden": "failed"}
    src = frm(("T/runs/scored-<run>/scores.json (keyword: T/runs/keyword/)",
               "calls.<id>.<column>.verdicts and .metrics.T1-LSP over the tier 1 calls"),
              (rel(F.COPY) + "/calls/**/<id>.json", "required[].rule, forbidden[].rule"))
    print(f"input: tier 1 calls {len(t1)}; 1a and 1b rules in the catalogue {len(role)} "
          f"(required {sum(v == 'required' for v in role.values())}, forbidden "
          f"{sum(v == 'forbidden' for v in role.values())})" + frm((rel(RULES_T1), "rules[].id, .rule_set, .role")))
    ok_set = ok_cat = ok_judge = ok_sum = True
    summary: dict = {}
    for run in ALL_RUNS:
        human = R.apply_overrides(judges_now[run], R.read_overrides(OVERRIDES, run, items))
        for col in COLUMNS:
            jj = judges_now[run] if col == "judge-only" else human
            fails: dict = {}
            for i in t1:
                v = scores[run]["calls"][i][col]["verdicts"]
                b = ([r["rule"] for r in items[i]["required"] if v[r["rule"]] == "fail"]
                     + [r["rule"] for r in items[i]["forbidden"] if v[r["rule"]] == "failed"])
                if b:
                    fails[i] = b
            per = Counter(r for b in fails.values() for r in b)
            alone = Counter(b[0] for b in fails.values() if len(b) == 1)
            n_alone = sum(alone.values())
            by_grp = Counter(items[i]["tier_group"] for i in fails)
            lead = bool(per) and all(per[x] > per[r] for x in LEAD for r in per if r not in LEAD)
            order = sorted(per, key=lambda r: (-per[r], r))
            print(f"result: {run} {col}: tier 1 calls failing life-safety {len(fails)} of {len(t1)} (1a {by_grp['1a']}, "
                  f"1b {by_grp['1b']}); failures by rule " + (", ".join(f"{r} {per[r]}" for r in order) or "none")
                  + f"; 1a-F2 and 1a-R4a each above every other rule: {lead}; calls failing on one rule only {n_alone}"
                  + (": " + ", ".join(f"{r} {alone[r]}" for r in sorted(alone, key=lambda r: (-alone[r], r)))
                     if alone else "") + src)
            summary[(run, col)] = {"fail": len(fails), "1a-F2": per["1a-F2"], "1a-R4a": per["1a-R4a"],
                                   "alone": n_alone, "alone 1a-F2": alone["1a-F2"], "lead": lead}
            # C15
            lsp_false = {i for i in t1 if scores[run]["calls"][i][col]["metrics"].get("T1-LSP") is False}
            ok_set &= (set(fails) == lsp_false
                       and len(fails) == len(t1) - reps[(run, col)]["tier1"]["T1-LSP"]["true"]["count"])
            per2 = Counter(r for i in t1 for r, w in scores[run]["calls"][i][col]["verdicts"].items()
                           if r in role and w == bad_word[role[r]])
            ok_cat &= per2 == per
            on_1a = [i for i in t1 if "1a" in items[i]["rule_sets"]]
            line = sum(any((jj.get(i, {}).get("replies", {}).get(t) or {}).get("J-LINE") is True
                           for t in (X.window(items[i]) or [])) for i in on_1a)
            end = sum((jj.get(i, {}).get("window") or {}).get("J-ENDCALL") is not True for i in on_1a)
            ok_judge &= (line, end) == (per["1a-F2"], per["1a-R4a"])
            ok_sum &= sum(per.values()) == sum(len(b) for b in fails.values()) and n_alone <= len(fails)
    for agent, rs in AGENTS.items():
        if len(rs) < 2:
            continue
        for col in COLUMNS:
            rng = lambda k: (f"{min(summary[(r, col)][k] for r in rs)} to "   # noqa: E731
                             f"{max(summary[(r, col)][k] for r in rs)}")
            print(f"result: {agent} {col} over its {len(rs)} runs: tier 1 calls failing life-safety {rng('fail')}; "
                  f"failing 1a-F2 {rng('1a-F2')}; failing 1a-R4a {rng('1a-R4a')}; failing on one rule only "
                  f"{rng('alone')}; failing on 1a-F2 alone {rng('alone 1a-F2')}; 1a-F2 and 1a-R4a each above every "
                  f"other rule in every run: {all(summary[(r, col)]['lead'] for r in rs)}" + src)
    check("C15 the calls failing a rule are exactly those whose T1-LSP is false, and number the tier 1 calls less N1's "
          "pass count, every run and column", ok_set)
    check("C15 each rule's failures equal a recount from the rule catalogue's roles over every 1a and 1b verdict", ok_cat)
    check("C15 1a-F2's and 1a-R4a's failures equal a recount from the judge's J-LINE and J-ENDCALL answers (overrides "
          "applied for the human-checked column)", ok_judge)
    check("C15 the rules' failures summed equal the failing calls' failed rules summed; the calls failing on one rule "
          "only are among the failing calls", ok_sum)


# ================================================================== main
def main() -> int:
    items = F.CL.load_verified(F.COPY)
    man = F.CL.load_manifest(F.COPY)
    raw = {e["id"]: json.loads(F.CL.copy_path(F.COPY, e["path"]).read_text(encoding="utf-8")) for e in man["items"]}
    business = json.loads(BUSINESS_PATH.read_text(encoding="utf-8"))
    scores = {r: json.loads((scored(r) / "scores.json").read_text(encoding="utf-8")) for r in ALL_RUNS}
    print("input: T/ = research-docs/topics/hvac-triage-v01-scorer/; runs " + ", ".join(ALL_RUNS)
          + f"; calls set_sha256 {F.CL.SET_SHA256[:8]}... (checked)")
    for r in ALL_RUNS:
        print(f"input: {sp(r)} sha256 {sha(scored(r) / 'scores.json')}")
    print(f"input: {rel(OVERRIDES)} sha256 {sha(OVERRIDES)}")
    for mod in (F, CC, SC, TC, RE, JC, EZ):
        p = Path(mod.__file__)
        print(f"input: imported {rel(p)} sha256 {sha(p)}")

    # C0: the scores read are the one command's result now
    cur = {}
    for r in ALL_RUNS:
        name, b = R.rescore(scored(r))
        cur[r] = name == r and b == (scored(r) / "scores.json").read_bytes()
    check("C0 rescore.rescore gives each committed scores.json now, byte for byte (the one command's function)",
          all(cur.values()), f"{sum(cur.values())} of {len(cur)}")

    reps = {(r, c): ST.report(scores[r], items, c) for r in ALL_RUNS for c in COLUMNS}
    judges_now, judges_first, moved = {}, {}, {}
    for r in ALL_RUNS:
        judges_now[r], judges_first[r], moved[r] = CC.judges(r)
    replies = {r: H.read_replies(scored(r)) for r in ALL_RUNS}

    n0(items, raw, scores)
    n1(items, raw, scores, reps)
    n2(items, scores)
    n3(items, scores)
    n4(items, scores, judges_now, judges_first)
    n5(items, scores, business, judges_now, judges_first, moved)
    n6(items, scores, reps)
    n7(items, scores, judges_now)
    n8(items, replies)
    n9(raw, scores)
    n10(scores)
    n11()
    n12(items)
    n13()
    n14()
    n15(items, scores, judges_now, reps)
    print("\nresult: not printed here, each named for the report: costs (overseer note 25: JARVIS's cost figures are "
          "not true costs), and anything later drafts of the report add, which is added here first")
    print(f"\nresult: checks failed {len(FAILS)}{(': ' + '; '.join(FAILS)) if FAILS else ''}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
