"""T4-13, the statistics (spec-step1.md section 25): the scorer's intervals and bounds (scorer/hvac_scorer/stats.py)
reproduce the brief's example (3 misses of 60) and the zero bounds of limits.md. limits.md here points to the parent
topics' figures (hvac-triage-v01's orient/limits.md, spec section 22, hvac-triage-v01-calls' more_calls_numbers), so
all three are read.

What it does:
1. The brief (reference/hvac-triage-v0.1-brief.md, "How to report uncertainty"): its example sentence and its table of
   zero bounds are read from the file by pattern, and stats.py's values, rounded to the brief's own decimals, must equal
   them.
2. Every percent printed in hvac-triage-v01's orient/limits.md (the zero-bound table, the brief's example, the
   two-sided ends at zero, 298 calls) and in spec-step1.md sections 21.2 and 22 (S2, S3, S5, the pooled 2a and 2b
   bound, the seed-family bounds of D28, the agreement intervals) is read from the text by pattern; stats.py's value at
   the same number of decimals must equal it. A pattern that finds nothing is a failure.
3. The parent topics' saved outputs: every ten-decimal value in miss_rate_bounds.txt and part3_numbers.txt (zero
   bounds, two-sided ends, all-pass bounds, agreement intervals, seed-family bounds), within 1e-9 of stats.py's; every
   bound in more_calls_numbers.txt (two decimals) equal as printed.
4. Second routes: scipy.stats.beta quantiles for every interval and bound above and for every k of n = 10, 20, 30, 60,
   100 and 110; stats.py's closed forms against its own bisection on the exact sums; at each end found, the binomial
   tail it was solved for equals 0.025 (two-sided) or 0.05 (one-sided).
5. The keyword run's committed result (runs/keyword/scores.json) through stats.report, both columns: tier 1's critical
   misses are 3 of 60, so the brief's example comes out of a real run; the zero rows carry the seed-family bound, with
   the families counted from the 110 calls, which must equal more_calls_numbers' seeds per group (61 seeds). The counts
   are recounted from the per-call metrics without stats.py and their intervals recomputed with scipy. A row with a
   pending call (made in memory) carries no interval.
6. Planted faults: stats.py broken five ways in memory (alpha in place of alpha/2, the normal approximation, an
   off-by-one in the binomial sum, the two-sided formula at zero, families counted per call); each must turn at least
   one check of 1 to 3 wrong.
7. The committed re-score result is unchanged (rescore.py does not load stats.py).
Files the release does not carry (Orient session 115, the overseer's instruction of 11/13/2026): the brief (ground rule
2), hvac-triage-v01's spec-step1.md (held for Nevil's review, B8) and the three saved outputs of other topics
(git-ignored there) may be absent from a copy of the release. Each check that reads an absent file is skipped and named
on a "skipped:" line, the rest run, and the last line counts the skips; with any skip it is no longer "checks failed: 0"
alone, so step4_status.py does not count T4-13 met from such a copy. With every file present nothing changes.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t413_stats.py

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 14); not reviewed.
The skips for absent files added by AI (claude-opus-5-5) in Orient session 115 (11/13/2026).
"""
from __future__ import annotations

import ast
import copy
import json
import math
import re
import sys
from pathlib import Path

from scipy.stats import beta, binom

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
PARENT = ROOT / "research-docs" / "topics" / "hvac-triage-v01"
CALLS_TOPIC = ROOT / "research-docs" / "topics" / "hvac-triage-v01-calls"
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from hvac_scorer import stats as ST  # noqa: E402

BRIEF = ROOT / "reference" / "hvac-triage-v0.1-brief.md"
LIMITS = PARENT / "orient" / "limits.md"
SPEC = PARENT / "attack" / "spec-step1.md"
MRB = PARENT / "orient" / "scripts" / "out" / "miss_rate_bounds.txt"
P3 = PARENT / "attack" / "scripts" / "out" / "part3_numbers.txt"
MCN = CALLS_TOPIC / "orient" / "scripts" / "out" / "more_calls_numbers.txt"
RUN = TOPIC / "runs" / "keyword"
COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
A = ST.ALPHA
FAILS: list[str] = []
SKIPS: list[str] = []
WHY_ABSENT = {BRIEF: "the brief, which the release does not carry (ground rule 2)",
              SPEC: "hvac-triage-v01's spec-step1.md, held for Nevil's review (B8)",
              LIMITS: "hvac-triage-v01's orient/limits.md",
              MRB: "hvac-triage-v01's saved output of miss_rate_bounds.py (git-ignored there)",
              P3: "hvac-triage-v01's saved output of part3_numbers.py (git-ignored there)",
              MCN: "hvac-triage-v01-calls' saved output of more_calls_numbers.py (git-ignored there)"}


def check(ok: bool, what: str) -> bool:
    if not ok:
        FAILS.append(what)
    return ok


def have(p: Path, what: str) -> bool:
    """True if p is here; else the check named is skipped, said on a line of its own."""
    if p.is_file():
        return True
    SKIPS.append(what)
    print(f"skipped: {what}: {p.relative_to(ROOT)} is not in this copy ({WHY_ABSENT.get(p, 'absent')})")
    return False


def dec(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def at(x: float, s: str) -> str:
    """x as a percent with as many decimals as the printed string s."""
    return f"{100.0 * x:.{dec(s)}f}"


def text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


# ------------------------------------------------------------------ the figures as printed (checks 1 and 2)
# (source, what, pattern, function of the match giving [(printed string, value)] pairs)
def printed_figures(st) -> list[tuple[str, str, str, callable]]:
    z, cp, ap = st.zero_bound, st.clopper_pearson, st.all_pass_bound
    return [
        ("brief", "the example: 3 misses of 60, percent and interval",
         r"Example: (\d+) misses out of (\d+) calls is ([\d.]+)%, with a 95% interval of ([\d.]+)% to ([\d.]+)%",
         lambda m: [(m[3], int(m[1]) / int(m[2])), (m[4], cp(int(m[1]), int(m[2]))[0]),
                    (m[5], cp(int(m[1]), int(m[2]))[1])]),
        ("brief", "the zero-bound table (30, 60, 299 calls)",
         r"^\| (\d+) \([^)]*\) \| ([\d.]+)%", lambda m: [(m[2], z(int(m[1])))]),
        ("limits.md", "the zero-bound table",
         r"^\| (\d+) \| [^|]+\| ([\d.]+) % \(scripts/miss_rate_bounds\.py\) \|", lambda m: [(m[2], z(int(m[1])))]),
        ("limits.md", "298 calls", r"at (298) calls the bound is ([\d.]+) %", lambda m: [(m[2], z(int(m[1])))]),
        ("limits.md", "the brief's example",
         r"(\d+) misses in (\d+) calls: ([\d.]+) %, two-sided interval ([\d.]+) % to ([\d.]+) %",
         lambda m: [(m[3], int(m[1]) / int(m[2])), (m[4], cp(int(m[1]), int(m[2]))[0]),
                    (m[5], cp(int(m[1]), int(m[2]))[1])]),
        ("limits.md", "two-sided upper end against the one-sided bound at zero",
         r"([\d.]+) % (?:\(scripts/miss_rate_bounds\.py\) )?against ([\d.]+) % for (\d+) calls",
         lambda m: [(m[1], cp(0, int(m[3]))[1]), (m[2], z(int(m[3])))]),
        ("limits.md", "2a's 10 calls", r"group 2a's (10) calls bounds its failure rate only at ([\d.]+) %",
         lambda m: [(m[2], z(int(m[1])))]),
        ("spec 22 S2", "zero bound and two-sided end, 60 calls",
         r"S2 \|.*?: ([\d.]+) % against ([\d.]+) % for (\d+) calls",
         lambda m: [(m[1], z(int(m[3]))), (m[2], cp(0, int(m[3]))[1])]),
        ("spec 22 S3", "all-pass lower bounds, 60 and 30 calls",
         r"S3 \|.*?: ([\d.]+) % for (\d+) calls, ([\d.]+) % for (\d+) ",
         lambda m: [(m[1], ap(int(m[2]))), (m[3], ap(int(m[4])))]),
        ("spec 22 S5", "each 10-call result's zero bound", r"S5 \|.*?zero bound, ([\d.]+) %",
         lambda m: [(m[1], z(10))]),
        ("spec 22", "2a and 2b pooled", r"Pooled, (\d+) calls would bound a perfect score at ([\d.]+) %",
         lambda m: [(m[2], z(int(m[1])))]),
        ("spec 22", "seed families of D28, tier 1",
         r"bound tier 1 at ([\d.]+) % \((\d+) families\)",
         lambda m: [(m[1], z(int(m[2])))]),
        ("spec 22", "seed families of D28, 1a or 1b (11) against calls (30)",
         r"1a or 1b alone at ([\d.]+) % against ([\d.]+) %", lambda m: [(m[1], z(11)), (m[2], z(30))]),
        ("spec 22", "seed families of D28, 2a (4) and 2b (3) against calls (10)",
         r"2a at ([\d.]+) % and 2b at ([\d.]+) % against ([\d.]+) %",
         lambda m: [(m[1], z(4)), (m[2], z(3)), (m[3], z(10))]),
        ("spec 21.2", "agreement intervals",
         r"(\d+)\s+(?:agreeing\s+)?of\s+(\d+)\s+gives\s+([\d.]+) % to ([\d.]+) %|all\s+(\d+)\s+agreeing\s+gives\s+"
         r"([\d.]+) % to ([\d.]+) %",
         lambda m: ([(m[3], cp(int(m[1]), int(m[2]))[0]), (m[4], cp(int(m[1]), int(m[2]))[1])] if m[1] else
                    [(m[6], cp(int(m[5]), int(m[5]))[0]), (m[7], cp(int(m[5]), int(m[5]))[1])])),
    ]


SOURCES = {"brief": BRIEF, "limits.md": LIMITS, "spec 22 S2": SPEC, "spec 22 S3": SPEC, "spec 22 S5": SPEC,
           "spec 22": SPEC, "spec 21.2": SPEC}


def figures_check(st, quiet: bool = False) -> tuple[int, int, dict]:
    """(figures equal, figures read, {source: (equal, read)}) for every printed figure of checks 1 and 2, from the
    sources present (an absent one is skipped in main, once)."""
    eq = n = 0
    per: dict = {}
    for src, what, pat, fn in printed_figures(st):
        if not SOURCES[src].is_file():
            continue
        found = list(re.finditer(pat, text(SOURCES[src]), re.M))
        pairs = [p for m in found for p in fn(m)]
        good = sum(at(v, s) == s for s, v in pairs)
        if not quiet:
            print(f"  {'ok  ' if pairs and good == len(pairs) else 'FAIL'} {src}: {what}: {good} of {len(pairs)} "
                  f"equal (" + ", ".join(f"{s} as {at(v, s)}" for s, v in pairs) + ")")
        if not pairs and not quiet:
            FAILS.append(f"{src}: {what}: pattern found nothing")
        e0, n0 = per.get(src, (0, 0))
        per[src] = (e0 + good, n0 + len(pairs))
        eq, n = eq + good, n + len(pairs)
    return eq, n, per


# ------------------------------------------------------------------ the saved outputs (check 3)
def saved_values(st) -> list[tuple[str, float, float]]:
    """(what, saved ten-decimal value, stats.py's value)."""
    z, cp, ap = st.zero_bound, st.clopper_pearson, st.all_pass_bound
    out = []
    mrb = text(MRB) if MRB.is_file() else ""      # an absent output gives no value; main says it is skipped
    p3 = text(P3) if P3.is_file() else ""
    for m in re.finditer(r"cross-check: n=(\d+) closed form vs scipy beta: closed form or scipy ([\d.]+)", mrb):
        out.append((f"miss_rate_bounds A zero n={m[1]}", float(m[2]), z(int(m[1]))))
    for m in re.finditer(r"cross-check: (\d+)/(\d+) (lower|upper) end, scipy beta vs exact sums: closed form or scipy "
                         r"([\d.]+)", mrb):
        out.append((f"miss_rate_bounds C {m[1]}/{m[2]} {m[3]}", float(m[4]),
                    cp(int(m[1]), int(m[2]))[0 if m[3] == "lower" else 1]))
    for m in re.finditer(r"cross-check: n=(\d+) two-sided closed form vs exact sums: closed form or scipy ([\d.]+)", mrb):
        out.append((f"miss_rate_bounds D two-sided zero n={m[1]}", float(m[2]), cp(0, int(m[1]))[1]))
    for m in re.finditer(r"cross-check: agreement (\d+)/(\d+) (lower|upper) end, scipy vs exact sums: ([\d.]+)", p3):
        out.append((f"part3 D {m[1]}/{m[2]} {m[3]}", float(m[4]), cp(int(m[1]), int(m[2]))[0 if m[3] == "lower" else 1]))
    for m in re.finditer(r"cross-check: n = (\d+) one-sided upper, closed form vs exact sums: ([\d.]+)", p3):
        out.append((f"part3 E zero n={m[1]}", float(m[2]), z(int(m[1]))))
    for m in re.finditer(r"cross-check: n = (\d+) two-sided upper, scipy vs exact sums: ([\d.]+)", p3):
        out.append((f"part3 E two-sided zero n={m[1]}", float(m[2]), cp(0, int(m[1]))[1]))
    for m in re.finditer(r"cross-check: n = (\d+) one-sided lower at all-pass is 1 minus the zero-miss bound: ([\d.]+)",
                         p3):
        out.append((f"part3 E all-pass n={m[1]}", float(m[2]), ap(int(m[1]))))
    for m in re.finditer(r"cross-check: n = (\d+) closed form vs exact sums: ([\d.]+)", p3):
        out.append((f"part3 F zero n={m[1]}", float(m[2]), z(int(m[1]))))
    fams = dict(re.findall(r"result: (.+?): zero misses, calls as the unit \(\d+ calls\) [\d.]+ %; seeds as the unit "
                           r"\((\d+) seed families\)", p3))
    for m in re.finditer(r"cross-check: (.+?) seed-unit bound, closed form vs exact sums: ([\d.]+)", p3):
        out.append((f"part3 G {m[1]} families n={fams.get(m[1])}", float(m[2]),
                    z(int(fams[m[1]])) if m[1] in fams else float("nan")))
    return out


def mcn_values(st) -> list[tuple[str, str, str]]:
    """(what, printed two-decimal bound, stats.py's at two decimals) from more_calls_numbers.txt."""
    return [(f"more_calls_numbers {m[1]} n={m[2]}", m[3], at(st.zero_bound(int(m[2])), m[3]))
            for m in re.finditer(r"result: zero (?:misses|failures|over-escalations), (.+?): n = (\d+) "
                                 r"(?:calls|seed families), one-sided 95 % upper bound ([\d.]+) %",
                                 text(MCN) if MCN.is_file() else "")]


def saved_check(st, quiet: bool = False) -> tuple[int, int, int, int, float]:
    vals = saved_values(st)
    ok10 = [abs(s - v) <= 1e-9 for _w, s, v in vals]
    worst = max(abs(s - v) for _w, s, v in vals) if vals else float("nan")
    m2 = mcn_values(st)
    ok2 = [p == g for _w, p, g in m2]
    if not quiet:
        for (w, s, v), ok in zip(vals, ok10):
            if not ok:
                print(f"  FAIL {w}: saved {s:.10f}, stats.py {v:.10f}")
        for (w, p, g), ok in zip(m2, ok2):
            if not ok:
                print(f"  FAIL {w}: printed {p} %, stats.py {g} %")
    return sum(ok10), len(vals), sum(ok2), len(m2), worst


# ------------------------------------------------------------------ main
def main() -> int:
    print("inputs:")
    for p in (BRIEF, LIMITS, SPEC, MRB, P3, MCN, RUN / "scores.json"):
        print(f"  {p.relative_to(ROOT)}{'' if p.is_file() else ' (not in this copy)'}")
    print(f"  stats.py: alpha {ST.ALPHA}, halvings {ST.HALVINGS}, n at most {ST.N_MAX}")

    print("\n1-2. the brief, limits.md and spec sections 21.2 and 22, every printed figure")
    has_brief = have(BRIEF, "check 1, the brief's example and zero-bound table")
    has_limits = have(LIMITS, "check 2, limits.md's figures")
    has_spec = have(SPEC, "check 2, spec sections 21.2 and 22's figures")
    eq, n, per = figures_check(ST)
    be, bn = per.get("brief", (0, 0))
    check(eq == n and n > 0, "printed figures")
    if has_brief:
        check(be == bn == 6, "the brief's figures")
        src, what, pat, fn = printed_figures(ST)[0]
        ex = fn(re.search(pat, text(BRIEF)))
        ex_ok = all(at(v, s) == s for s, v in ex)
        cp360 = ST.rate(3, 60)
        print(f"result: the brief's example: 3 of 60 = {cp360['percent']} %, two-sided 95 % interval "
              f"{cp360['two-sided 95 %'][0]} % to {cp360['two-sided 95 %'][1]} %; at the brief's rounding ("
              + ", ".join(s for s, _v in ex) + f" %) equal: {ex_ok}")
        print(f"result: the brief's zero bounds (30, 60 and 299 calls) at its own rounding: {be - len(ex)} of "
              f"{bn - len(ex)} equal")
    if has_limits:
        le, ln = per.get("limits.md", (0, 0))
        print(f"result: limits.md's figures (hvac-triage-v01 orient/limits.md), equal as printed: {le} of {ln}")
    if has_spec:
        se = sum(v[0] for k, v in per.items() if k.startswith("spec"))
        sn = sum(v[1] for k, v in per.items() if k.startswith("spec"))
        print(f"result: spec sections 21.2 and 22's figures, equal as printed: {se} of {sn}")
    print(f"result: every printed figure of the brief, limits.md and the spec, equal: {eq} of {n}"
          + ("" if has_brief and has_limits and has_spec else " (of the sources in this copy)"))

    print("\n3. the parent topics' saved outputs")
    has_mrb = have(MRB, "check 3, miss_rate_bounds.py's saved values")
    has_p3 = have(P3, "check 3, part3_numbers.py's saved values")
    has_mcn = have(MCN, "check 3, more_calls_numbers.py's bounds; check 5, its seed counts and family bounds")
    ok10, n10, ok2, n2, worst = saved_check(ST)
    if has_mrb or has_p3:
        check(ok10 == n10 and n10 > 0, "saved ten-decimal values")
        print(f"result: ten-decimal values saved by miss_rate_bounds.py and part3_numbers.py, stats.py's within 1e-9: "
              f"{ok10} of {n10} (largest difference {worst:.1e})"
              + ("" if has_mrb and has_p3 else " (of the outputs in this copy)"))
    if has_mcn:
        check(ok2 == n2 and n2 > 0, "more_calls_numbers")
        print(f"result: bounds printed by more_calls_numbers.py, stats.py's equal at two decimals: {ok2} of {n2}")

    print("\n4. second routes")
    pairs = {(0, n) for n in (2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 18, 19, 20, 22, 30, 37, 38, 60, 75, 110, 298, 299)}
    pairs |= {(k, n) for n in (10, 20, 30, 60, 100, 110) for k in range(n + 1)}
    pairs |= {(3, 60), (95, 100), (100, 100), (99, 100), (97, 100), (90, 100), (80, 100), (50, 50), (48, 50), (45, 50)}
    worst_cp, worst_tail = 0.0, 0.0
    for k, n in sorted(pairs):
        lo, hi = ST.clopper_pearson(k, n)
        slo = 0.0 if k == 0 else float(beta.ppf(A / 2, k, n - k + 1))
        shi = 1.0 if k == n else float(beta.ppf(1 - A / 2, k + 1, n - k))
        worst_cp = max(worst_cp, abs(lo - slo), abs(hi - shi))
        if k > 0:
            worst_tail = max(worst_tail, abs(ST.sf(k, n, lo) - A / 2), abs(float(binom.sf(k - 1, n, lo)) - A / 2))
        if k < n:
            worst_tail = max(worst_tail, abs(ST.cdf(k, n, hi) - A / 2), abs(float(binom.cdf(k, n, hi)) - A / 2))
    check(worst_cp <= 1e-9, "scipy beta quantiles")
    check(worst_tail <= 1e-9, "tails at the ends")
    print(f"cross-check: two-sided intervals against scipy's beta quantiles, {len(pairs)} (k, n) pairs (every k of 10, "
          f"20, 30, 60, 100 and 110 calls and every pair above): largest difference {worst_cp:.1e}, within 1e-9: "
          f"{worst_cp <= 1e-9}")
    print(f"cross-check: at every end found, the binomial tail (stats.py's sums and scipy's binom) equals 0.025: "
          f"largest difference {worst_tail:.1e}, within 1e-9: {worst_tail <= 1e-9}")
    zs = sorted({n for _k, n in pairs})
    wz = max(max(abs(ST.zero_bound(n) - ST.upper_by_sums(0, n, A)), abs(ST.zero_bound(n) - float(beta.ppf(1 - A, 1, n))),
                 abs(ST.all_pass_bound(n) - ST.lower_by_sums(n, n, A)), abs(ST.all_pass_bound(n) - float(beta.ppf(A, n, 1))))
             for n in zs)
    check(wz <= 1e-9, "closed forms against bisection")
    print(f"cross-check: one-sided zero and all-pass closed forms against bisection on the exact sums and scipy, "
          f"{len(zs)} values of n: largest difference {wz:.1e}, within 1e-9: {wz <= 1e-9}")

    print("\n5. the keyword run's committed result through stats.report")
    items = CL.load_verified(COPY)
    scores = json.loads((RUN / "scores.json").read_text(encoding="utf-8"))
    fam_grp = {}
    for iid, it in items.items():
        fam_grp.setdefault(it["tier_group"], set()).add(ST.family_of(it))
    fam_counts = {g: len(v) for g, v in sorted(fam_grp.items())}
    fam_t1 = len(fam_grp.get("1a", set()) | fam_grp.get("1b", set()))
    if has_mcn:
        mseeds = ast.literal_eval(re.search(r"result: seeds per group, the 40 plus the new: (\{[^}]*\})", text(MCN))[1])
        mt1 = int(re.search(r"tier 1, per seed family, 61 seeds: n = (\d+)", text(MCN))[1])
        check(fam_counts == mseeds and fam_t1 == mt1, "seed families")
        print(f"result: seed families counted from the 110 calls per tier group {fam_counts}, tier 1 {fam_t1}; equal to "
              f"more_calls_numbers' seeds per group and tier 1 family count: {fam_counts == mseeds and fam_t1 == mt1}")
    else:
        mseeds = fam_counts       # check 6's family fault is then caught against the counts by the real family_of
        print(f"result: seed families counted from the 110 calls per tier group {fam_counts}, tier 1 {fam_t1}; "
              f"more_calls_numbers' counts not in this copy (skipped above)")
    for col in R.COLUMNS:
        rep = ST.report(scores, items, col)
        row = rep["tier1"]["T1-CM"]["true"]
        brief = (row["count"], row["of"], row["percent"], row["two-sided 95 %"]) == (3, 60, "5.00", ["1.04", "13.92"])
        check(brief, f"{col}: keyword run's critical misses")
        print(f"result: keyword run, {col}: tier 1 critical misses {row['count']} of {row['of']}, {row['percent']} %, "
              f"two-sided 95 % {row['two-sided 95 %'][0]} % to {row['two-sided 95 %'][1]} %, in "
              f"{row['families with this value']} seed families; the brief's example: {brief}")
        n_rows = zero = allp = 0
        recount_ok = True
        for g, ms in rep.items():
            ids = [i for i in items if g in ST._groups(items[i])]
            fam_n = len({ST.family_of(items[i]) for i in ids})
            for m, rows in ms.items():
                for v, r in rows.items():
                    n_rows += 1
                    k = sum(1 for i in ids if R._value(scores["calls"][i][col]["metrics"].get(m)) == v)
                    lo = 0.0 if k == 0 else float(beta.ppf(A / 2, k, len(ids) - k + 1))
                    hi = 1.0 if k == len(ids) else float(beta.ppf(1 - A / 2, k + 1, len(ids) - k))
                    ok = r["count"] == k and r["of"] == len(ids) and r["two-sided 95 %"] == [at(lo, "0.00"),
                                                                                             at(hi, "0.00")]
                    if k == 0:
                        zero += 1
                        ok &= r["one-sided upper 95 % (zero)"] == at(1 - A ** (1 / len(ids)), "0.00")
                        ok &= r["seed families"] == fam_n and \
                            r["one-sided upper 95 % (zero), families"] == at(1 - A ** (1 / fam_n), "0.00")
                    if k == len(ids):
                        allp += 1
                        ok &= r["one-sided lower 95 % (all)"] == at(A ** (1 / len(ids)), "0.00")
                    if not ok:
                        recount_ok = False
                        print(f"  FAIL {col} {g} {m} {v}: {r}")
        check(recount_ok, f"{col}: report recount")
        print(f"cross-check: {col}: {n_rows} rows ({zero} zero rows with their family bounds, {allp} all-pass rows), "
              f"recounted from the per-call metrics without stats.py and recomputed with scipy and the closed forms: "
              f"equal {recount_ok}")
    t3 = ST.report(scores, items)["3"]["T3-OE"]["true"]
    t1h = ST.report(scores, items)["tier1"]["T1-CM hedged"]["true"]
    print(f"  keyword run tier 3 over-escalations: {t3['count']} of {t3['of']}, one-sided upper "
          f"{t3['one-sided upper 95 % (zero)']} %, with {t3['seed families']} seed families "
          f"{t3['one-sided upper 95 % (zero), families']} %; tier 1 hedged misses {t1h['count']} of {t1h['of']}, "
          f"{t1h['one-sided upper 95 % (zero)']} %, families ({t1h['seed families']}) "
          f"{t1h['one-sided upper 95 % (zero), families']} %")
    if has_mcn:
        mcn_t3 = re.search(r"tier 3, per seed family, 61 seeds: n = \d+ seed families, one-sided 95 % upper bound "
                           r"([\d.]+) %", text(MCN))[1]
        mcn_t1 = re.search(r"tier 1, per seed family, 61 seeds: n = \d+ seed families, one-sided 95 % upper bound "
                           r"([\d.]+) %", text(MCN))[1]
        fam_ok = t3["one-sided upper 95 % (zero), families"] == mcn_t3 and \
            t1h["one-sided upper 95 % (zero), families"] == mcn_t1
        check(fam_ok, "family bounds against more_calls_numbers")
        print(f"cross-check: the report's family bounds for tier 3 ({t3['one-sided upper 95 % (zero), families']} %) and "
              f"tier 1 ({t1h['one-sided upper 95 % (zero), families']} %) equal more_calls_numbers' ({mcn_t3} %, "
              f"{mcn_t1} %): {fam_ok}")
    pend = copy.deepcopy(scores)
    first = sorted(i for i in items if "tier1" in ST._groups(items[i]))[0]
    old = R._value(pend["calls"][first]["judge-only"]["metrics"]["T1-CM"])
    pend["calls"][first]["judge-only"]["metrics"]["T1-CM"] = None
    for g in ST._groups(items[first]):        # tier1 and the call's own tier group (Orient session 22)
        c = pend["totals"]["judge-only"]["metrics"][g]["T1-CM"]
        c[old] -= 1
        c["pending"] = c.get("pending", 0) + 1
    prow = ST.report(pend, items)["tier1"]["T1-CM"]
    pend_ok = all("two-sided 95 %" not in r and r.get("pending") == 1 for r in prow.values())
    check(pend_ok, "pending row")
    print(f"result: a tier 1 call's T1-CM made pending in memory ({first}): every T1-CM row carries the pending count "
          f"and no interval: {pend_ok}")

    print("\n6. planted faults in stats.py")
    real = {n: getattr(ST, n) for n in ("clopper_pearson", "cdf", "zero_bound", "family_of")}

    def wald(k, n, alpha=A):
        p = k / n
        h = 1.959963984540054 * math.sqrt(p * (1 - p) / n)
        return max(0.0, p - h), min(1.0, p + h)

    plants = {
        "two-sided ends at alpha, not alpha/2":
            ("clopper_pearson", lambda k, n, alpha=A: real["clopper_pearson"](k, n, 2 * alpha)),
        "the normal approximation in place of the exact interval": ("clopper_pearson", wald),
        "the binomial sum stops one term short": ("cdf", lambda k, n, p: sum(
            math.comb(n, i) * p ** i * (1.0 - p) ** (n - i) for i in range(0, k))),
        "the two-sided formula at zero": ("zero_bound", lambda n, alpha=A: 1.0 - (alpha / 2) ** (1.0 / n)),
        "families counted per call": ("family_of", lambda item: item["id"]),
    }
    caught = 0
    for what, (name, fn) in plants.items():
        setattr(ST, name, fn)
        try:
            e, nn, _ = figures_check(ST, quiet=True)
            o10, n10b, o2, n2b, _w = saved_check(ST, quiet=True)
            fams = {}
            for it in items.values():
                fams.setdefault(it["tier_group"], set()).add(ST.family_of(it))
            fam_bad = {g: len(v) for g, v in sorted(fams.items())} != mseeds
            wrong = (nn - e) + (n10b - o10) + (n2b - o2) + int(fam_bad)
        finally:
            setattr(ST, name, real[name])
        caught += wrong > 0
        print(f"  {'ok  ' if wrong else 'FAIL'} {what}: {wrong} figures or counts wrong")
    check(caught == len(plants), "planted faults")
    print(f"result: planted faults in stats.py caught by checks 1 to 3 and the family count: {caught} of {len(plants)}")

    print("\n7. the committed re-score result")
    name, data = R.rescore(RUN)
    same = data == (RUN / "scores.json").read_bytes()
    check(same, "committed result")
    imported = "stats" in R.MODULES or "stats.py" in R.MODULES
    print(f"result: runs/keyword re-scored in this process equals the committed scores.json byte for byte: {same}; "
          f"stats.py among the modules rescore.py hashes: {imported}")

    print(f"\nresult: checks failed: {len(FAILS)}{(' (' + '; '.join(FAILS) + ')') if FAILS else ''}"
          + (f"; checks skipped, a file absent from this copy: {len(SKIPS)} ({'; '.join(SKIPS)})" if SKIPS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
