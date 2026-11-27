"""Step 4's statistics (spec-step1.md section 22, S1 to S3, S5 and S6; the brief's "How to report uncertainty"; T4-13).

S1: every rate as a count, a percent and an exact two-sided 95 % interval (Clopper-Pearson), per tier group, agent and
run. S2: at zero, the brief's one-sided upper bound 1 - 0.05^(1/n), with the two-sided upper end beside it. S3: at
all-pass, the matching one-sided lower bound 0.05^(1/n). S5: 2a and 2b never pooled (each group is its own row here,
as rescore.py's totals keep them). S6: beside every zero bound, the bound with each seed family counted once (a call's
family is its provenance.seed, or itself when it is a seed), and the families showing each value counted.

How an interval is found. The Clopper-Pearson interval for k of n is the set of rates p that a two-sided test at 5 %
would not reject: the upper end is the p at which seeing k or fewer has probability 0.025, the lower end the p at
which seeing k or more has probability 0.025 (0 at k = 0, 1 at k = n). Each end is found by bisection on the exact
binomial sum, sum over i of C(n, i) p^i (1 - p)^(n - i), with C(n, i) an exact integer (math.comb), 100 halvings of
[0, 1] (after about 60 the two ends are adjacent floats). The one-sided bounds at zero and all-pass have closed forms, which are used; bisection on the same sums is the
second route, and t413_stats.py compares the two. n is limited to 1000 so that C(n, i) fits in a float.

report(scores, items) turns one column of a rescore.py result (its "totals" and per-call metrics) into S1 to S3 and S6
rows: every value of every metric in every tier group, as a count of the group's calls. A value no call takes is a
zero row; a value every call takes is an all-pass row. A call whose metric is pending is counted under "pending", and
a row with any pending call carries no interval (the count is not final). Percents are strings with two decimals, so
a report holds no float. It is not in rescore.py's result: that holds counts only, and its hash stays as committed.
T1-ANY (S4, over an agent's three runs) is not here.

Imports the standard library only. Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient
session 14); AI-assisted, not reviewed. Orient session 22 (Q23's review): rows for 1a and 1b beside tier 1's, and
T2A-WHICH's four values always reported.
"""
from __future__ import annotations

import math

ALPHA = 0.05          # the brief's 95 % level
HALVINGS = 100
N_MAX = 1000


def _check(k: int, n: int) -> None:
    if not (isinstance(k, int) and isinstance(n, int)) or isinstance(k, bool) or isinstance(n, bool):
        raise TypeError(f"k and n must be integers: {k!r}, {n!r}")
    if not (1 <= n <= N_MAX and 0 <= k <= n):
        raise ValueError(f"need 0 <= k <= n and 1 <= n <= {N_MAX}: k={k}, n={n}")


def cdf(k: int, n: int, p: float) -> float:
    """P(X <= k) for X binomial(n, p), by the exact sum."""
    return sum(math.comb(n, i) * p ** i * (1.0 - p) ** (n - i) for i in range(0, k + 1))


def sf(k: int, n: int, p: float) -> float:
    """P(X >= k) for X binomial(n, p), by the exact sum (not 1 - cdf, so it keeps its precision near 0)."""
    return sum(math.comb(n, i) * p ** i * (1.0 - p) ** (n - i) for i in range(k, n + 1))


def _bisect(f, target: float, rising: bool) -> float:
    """The p in [0, 1] where f(p) = target, f monotone (rising or falling in p)."""
    lo, hi = 0.0, 1.0
    for _ in range(HALVINGS):
        mid = (lo + hi) / 2.0
        if (f(mid) < target) == rising:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def upper_by_sums(k: int, n: int, tail: float) -> float:
    """The p at which P(X <= k) = tail (1 when k = n)."""
    _check(k, n)
    return 1.0 if k == n else _bisect(lambda p: cdf(k, n, p), tail, rising=False)


def lower_by_sums(k: int, n: int, tail: float) -> float:
    """The p at which P(X >= k) = tail (0 when k = 0)."""
    _check(k, n)
    return 0.0 if k == 0 else _bisect(lambda p: sf(k, n, p), tail, rising=True)


def clopper_pearson(k: int, n: int, alpha: float = ALPHA) -> tuple[float, float]:
    """The exact two-sided (1 - alpha) interval for k of n (S1). The ends at k = 0 and k = n use their closed forms."""
    _check(k, n)
    lo = 0.0 if k == 0 else (alpha / 2.0) ** (1.0 / n) if k == n else lower_by_sums(k, n, alpha / 2.0)
    hi = 1.0 if k == n else 1.0 - (alpha / 2.0) ** (1.0 / n) if k == 0 else upper_by_sums(k, n, alpha / 2.0)
    return lo, hi


def zero_bound(n: int, alpha: float = ALPHA) -> float:
    """S2: the one-sided (1 - alpha) upper bound at zero of n, 1 - alpha^(1/n) (the brief's formula)."""
    _check(0, n)
    return 1.0 - alpha ** (1.0 / n)


def all_pass_bound(n: int, alpha: float = ALPHA) -> float:
    """S3: the one-sided (1 - alpha) lower bound at n of n, alpha^(1/n)."""
    _check(n, n)
    return alpha ** (1.0 / n)


def pct(x: float) -> str:
    """A rate as a percent string with two decimals."""
    return f"{100.0 * x:.2f}"


def rate(k: int, n: int, alpha: float = ALPHA) -> dict:
    """One rate as S1 to S3 report it: count, percent, two-sided interval; at zero the one-sided upper bound beside the
    two-sided upper end (S2); at all-pass the one-sided lower bound beside the two-sided lower end (S3)."""
    lo, hi = clopper_pearson(k, n, alpha)
    out = {"count": k, "of": n, "percent": pct(k / n), "two-sided 95 %": [pct(lo), pct(hi)]}
    if k == 0:
        out["one-sided upper 95 % (zero)"] = pct(zero_bound(n, alpha))
    if k == n:
        out["one-sided lower 95 % (all)"] = pct(all_pass_bound(n, alpha))
    return out


# ------------------------------------------------------------------ seed families (S6)
def family_of(item: dict) -> str:
    """A call's seed family: the seed it varies (provenance.seed), or its own id when it is a seed."""
    return (item.get("provenance") or {}).get("seed") or item["id"]


def families(items: dict, ids) -> set:
    return {family_of(items[i]) for i in ids}


# ------------------------------------------------------------------ a report from one rescore.py result
def _groups(item: dict) -> list[str]:
    """rescore.py's rows for a call: its tier_group (1a, 1b, 2a, 2b, 3), and 'tier1' too for a call holding 1a or 1b
    (the 60 calls of the headline rate). Until Orient session 22 (Q23) a tier 1 call had the tier1 row alone."""
    tg = item["tier_group"]
    return ["tier1", tg] if any(s in ("1a", "1b") for s in item["rule_sets"]) else [tg]


# the values a word-valued metric can take (compose.metrics), so a value no call takes is still a zero row (Orient
# session 22, Q23 reader B: T2A-WHICH reported only the values that occurred)
WORD_VALUES = {"T2A-WHICH": ("both", "federal", "neither", "nj")}


def _value(v) -> str:
    return {True: "true", False: "false", None: "pending"}.get(v, v) if not isinstance(v, str) else v


def report(scores: dict, items: dict, column: str = "judge-only", alpha: float = ALPHA) -> dict:
    """S1 to S3 and S6 rows for one column of one run's rescore.py result.
    {group: {metric: {value: row}}}, a row being rate(k, n) plus, beside a zero bound, the bound with each seed
    family counted once ("seed families", "one-sided upper 95 % (zero), families"), and the families with the value.
    The calls of each group are read from the result's per-call metrics, checked against its totals."""
    calls = scores["calls"]
    if set(calls) != set(items):
        raise ValueError("the result's calls are not the calls given")
    by_group: dict = {}
    for iid in sorted(items):
        for g in _groups(items[iid]):
            by_group.setdefault(g, []).append(iid)
    totals = scores["totals"][column]
    if {g: len(v) for g, v in by_group.items()} != totals["calls"]:
        raise ValueError("calls per group differ from the result's totals")
    out: dict = {}
    for g, ids in sorted(by_group.items()):
        n = len(ids)
        fams = families(items, ids)
        metrics = sorted({m for i in ids for m in calls[i][column]["metrics"]})
        for m in metrics:
            vals = {i: _value(calls[i][column]["metrics"].get(m)) for i in ids}
            counted = {v: sum(1 for x in vals.values() if x == v) for v in set(vals.values())}
            if counted != totals["metrics"][g][m]:
                raise ValueError(f"{g} {m}: per-call counts {counted} differ from the totals {totals['metrics'][g][m]}")
            pending = counted.get("pending", 0)
            values = sorted(v for v in counted if v != "pending")
            if set(values) <= {"true", "false"}:
                values = ["true", "false"]       # a boolean metric: both values reported, a zero row included
            elif m in WORD_VALUES:
                values = sorted(set(values) | set(WORD_VALUES[m]))
            rows = {}
            for v in values:
                k = counted.get(v, 0)
                with_v = families(items, [i for i in ids if vals[i] == v])
                if pending:
                    row = {"count": k, "of": n, "pending": pending, "note": "pending calls: no interval"}
                else:
                    row = rate(k, n, alpha)
                    if k == 0:
                        row["seed families"] = len(fams)
                        row["one-sided upper 95 % (zero), families"] = pct(zero_bound(len(fams), alpha))
                row["families with this value"] = len(with_v)
                rows[v] = row
            out.setdefault(g, {})[m] = rows
    return out
