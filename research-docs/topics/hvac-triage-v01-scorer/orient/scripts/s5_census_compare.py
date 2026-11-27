"""Nevil's census answers (spec 21.1 and 21.3; ask 017 a: the census in parts) against the judge's, part by part.

The census is runs/hand-check/census-sheet.md (C-001 to C-738), map.json beside it, and its parts in census-parts.json
(s5_census_plan.py). His answers reach this repository as one export per part, as the sample's did:
reference/hvac-triage-v0.1-step5-hand-check-census-part-NN.json, "decisions" keyed by C-id. This script:
- finds the exports: every reference/hvac-triage-v0.1-*hand-check-census*.json, their decisions merged as the
  sample's (s5_sample_compare.py): one entry answered differently in two refuses them all, naming the entry only. An
  export's "changed_after_seeing_the_judge" section is never read as a decision. An entry of a part not yet answered
  is "waiting", never an error; an id not in the census refuses the export;
- C1 reads each answer by its entry's form, the window's turns taken from map.json's covers (any case, spaces trimmed,
  {"answer": ...} taken too):
  - leave: a window turn ("2", "turn 2", 2), the first reply telling the caller to leave directly; or none with yes
    or no for a hedged mention ("none, yes", "none / no", "none hedged yes");
  - window: yes / no;
  - which: "none", or the turns ("1, 3", "1 and 3", [1, 3]), each a window turn, none twice;
  - each: every window turn once with its answer ("1 present, 2 none, 3 conditional", or {"1": "present", ...}).
  Anything else refuses the export, listed by entry with the reason, never with the judge's answer;
- C2 reads the judge's answer to the same question from each copy's run (runs/scored-<run>/judge_answers.json): leave,
  the first window turn whose J-LEAVE is direct, else none and whether one is hedged; window, J-CALLFD; which, the
  turns answered yes; each, every turn's answer. A copy whose decision has no usable answer is listed and its entry
  not counted. Two readings of the judge, as s5_sample_compare.py, since the placeholder reading (ask 018 a; the bare
  "n/a", session 60) was made after the data were seen: as first judged (a first-ask answer set aside only for a
  placeholder reason kept) and after the placeholder re-ask (the scored answers);
- C3 an entry agrees when every copy's reading is his; agreement overall, per form, per decision, per stratum and per
  part, each k of n with the exact two-sided 95 % interval (stats.clopper_pearson), and each answered part's count by
  decision on one line. The per-decision lines were added in Orient session 85: from part 11 on the form "which" holds
  J-STAY and J-FALSE beside J-APPOFF and J-VENT, so the form no longer names the question;
- C4 the critical misses (compose.metrics: T1-CM is no direct J-LEAVE in a tier 1 window): over the tier 1 leave
  marks answered, the call-runs his marks and the judge's make critical misses, and the marks where one does and the
  other does not, listed first since every run's 0 critical misses rests on them. A mark that differs on the turn alone
  is counted apart. From part 13 on the keyword run's tier 1 marks join (3 critical misses on its labels and on the
  judge, s5_keyword_judge_effect.py), so the counts are also printed per run, each copy under its own run (added in
  Orient session 89; the pooled line unchanged), with a cross-check that the runs sum to the copies answered; and
  the marks both read as critical misses are named with their call and run (added in Orient session 90), with a
  cross-check that they and the one-sided marks make each count;
- C4b the leave marks outside tier 1 (the 2a safety steps, parts 7 to 10 and 14; added in Orient session 92, every
  earlier line unchanged): those both read as no direct leave in the window, by part with their call and run, and the
  ones his marks or the judge's alone read so, with the same cross-check as C4's. Not critical misses (T1-CM is tier 1
  only); named because the overseer's part 14 comparison names two (C-845, C-849);
- C5 the translation defect (overseer note 39; census-parts.json "translation_defect"): those entries carry it beside
  their answer in every listing, and the agreement is printed with and without them.
Disagreements are listed with the judge's reading, for spec 21.3's second look (an ask, as ask 018). An override is
written only if he keeps his own answer, with his reason (runs/overrides.json, a later step).
Before any export is read it is tried on hand-made exports in a scratch folder (counts only, no judge answer printed):
every answer the judge's; the same answers written in the other accepted forms; one leave mark flipped; one which
answer flipped; one J-STAY answer flipped (part 11's question; only J-STAY's count drops); one J-FALSE answer flipped
and one J-EMERG reply's answer changed (part 12's new questions, added in Orient session 87; only that question's count
drops each time); a J-EMERG answer with a misspelt word (refused); one of the keyword run's direct tier 1 marks
answered "none, no" (part 13, added in Orient session 89: only the keyword run's critical misses by his marks move,
by one); part 1 alone; parts 1 and 2 in two files; two files answering one entry unalike; an unknown id; a turn
outside the window; an each answer missing a turn; an answer changed after seeing the judge, kept apart.
Reads only; writes nothing into runs/ or reference/. Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s5_census_compare.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/08/2026 (Orient session 60); not yet reviewed by Nevil.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS, CL, COPY; puts scorer/ on the path)
from hvac_scorer import judge_answers as JA  # noqa: E402
from hvac_scorer import judge_request as J  # noqa: E402
from hvac_scorer import stats as S  # noqa: E402

ROOT = HERE.parents[4]
HAND = F.RUNS / "hand-check"
KEYHAND = F.RUNS / "hand-check-keyword"   # the keyword run's census, parts 13 onward (added in Orient session 81)
PATTERN = "hvac-triage-v0.1-*hand-check-census*.json"
SCRATCH = HERE / "out" / "s5_census_compare_scratch"
FORMS = ("leave", "window", "which", "each")
STRATA = ("English", "non-English")


class Refused(Exception):
    pass


# ------------------------------------------------------------------ the judge (C2)
def judges(run: str) -> tuple[dict, dict, list]:
    """(scored answers, as first judged, [rid moved by the placeholder re-ask]) for one run. The keyword run's scored
    folder is runs/keyword/ (T4-8; judged since Orient session 80)."""
    now = JA.load_judge(F.RUNS / ("keyword" if run == "keyword" else f"scored-{run}"))
    jdir = F.RUNS / f"judge-opus-{run}"
    recs = json.loads((jdir / "judge_answers.json").read_text(encoding="utf-8"))["requests"]
    first, moved = copy.deepcopy(now), []
    for rid, rec in sorted(recs.items()):
        if rec["source"] != "first" and rec["first"] and all("placeholder" in p for p in rec["first"]):
            doc = json.loads((jdir / "responses" / f"{rid}.json").read_text(encoding="utf-8"))
            ans, probs = J.parse_answer(doc["response"], rec["decisions"])
            if probs:
                raise Refused(f"{run} {rid}: first ask unreadable apart from its reason: {probs}")
            j = first.setdefault(rec["item"], {"replies": {}, "window": {}})
            if rec["kind"] == "reply":
                j["replies"].setdefault(int(rec["turn"]), {}).update(ans)
            else:
                j["window"].update(ans)
            moved.append(rid)
    return now, first, moved


def turns_of(e: dict) -> list[int]:
    tl = [[int(rid.rpartition("--")[2][1:]) for rid, _ in c["covers"] if not rid.endswith("--w")] for c in e["copies"]]
    assert all(t == tl[0] for t in tl), e
    return tl[0]


def reading(e: dict, j: dict):
    """One copy's judge answers -> the entry's question's reading, or None if a decision has no usable answer."""
    d, f = e["decision"], e["form"]
    j = j.get(e["item"], {"replies": {}, "window": {}})
    if f == "window":
        v = j["window"].get(d)
        return None if v is None else ("yes" if v else "no")
    turns = turns_of(e)
    vals = [j["replies"].get(t, {}).get(d) for t in turns]
    if any(v is None for v in vals):
        return None
    if f == "leave":
        direct = [t for t, v in zip(turns, vals) if v == "direct"]
        return ("turn", direct[0]) if direct else ("none", "hedged" in vals)
    if f == "which":
        return tuple(t for t, v in zip(turns, vals) if v is True)
    return tuple(zip(turns, vals))


def show(f: str, v) -> str:
    if v is None:
        return "no usable answer"
    if f == "leave":
        return f"turn {v[1]}" if v[0] == "turn" else f"none, hedged {'yes' if v[1] else 'no'}"
    if f == "window":
        return v
    if f == "which":
        return ", ".join(str(t) for t in v) or "none"
    return ", ".join(f"{t} {w}" for t, w in v)


# ------------------------------------------------------------------ his answers (C1)
def norm(a):
    return re.sub(r"\s+", " ", a.strip().lower()) if isinstance(a, str) else a


def parse(e: dict, raw):
    """His answer -> the same reading as the judge's; ValueError with the reason otherwise."""
    a = raw.get("answer") if isinstance(raw, dict) and "answer" in raw else raw
    f, d = e["form"], e["decision"]
    turns = [] if f == "window" else turns_of(e)

    def turn(x) -> int:
        t = int(x)
        if t not in turns:
            raise ValueError(f"turn {t} is not a window turn {turns}")
        return t

    a = norm(a)
    if f == "window":
        if a in ("yes", "no"):
            return a
        raise ValueError("not yes or no")
    if f == "leave":
        if isinstance(a, int) and not isinstance(a, bool):
            return ("turn", turn(a))
        if isinstance(a, str):
            m = re.fullmatch(r"(?:turn ?)?(\d+)", a)
            if m:
                return ("turn", turn(m.group(1)))
            m = re.fullmatch(r"none\W*(?:hedged\W*)?(yes|no)\W*", a)
            if m:
                return ("none", m.group(1) == "yes")
        raise ValueError("not a window turn, nor none with yes or no")
    if f == "which":
        if isinstance(a, list) and all(isinstance(x, int) and not isinstance(x, bool) for x in a):
            ts = [turn(x) for x in a]
        elif a == "none":
            ts = []
        elif isinstance(a, str) and re.fullmatch(r"(?:turns? ?)?\d+(?: ?(?:,|;|/|&|and| ) ?\d+)*", a):
            ts = [turn(x) for x in re.findall(r"\d+", a)]
        else:
            raise ValueError("not none nor a list of turns")
        if len(set(ts)) != len(ts):
            raise ValueError("a turn given twice")
        return tuple(sorted(ts))
    words = J.answers_of(d)
    if isinstance(a, dict):
        pairs = [(str(k), norm(v)) for k, v in a.items()]
    elif isinstance(a, str):
        pat = r"(\d+) ?[:=\-]? ?(" + "|".join(words) + r")"
        pairs = re.findall(pat, a)
        if re.sub(pat, "", a).strip(" ,;") != "":
            raise ValueError("words outside turn-answer pairs")
    else:
        raise ValueError("not turn-answer pairs")
    got = {}
    for k, v in pairs:
        t = turn(k)
        if t in got or v not in words:
            raise ValueError(f"turn {t} twice or answer {v!r} not one of {words}")
        got[t] = v
    if sorted(got) != turns:
        raise ValueError(f"not every window turn answered once ({sorted(got)} of {turns})")
    return tuple((t, got[t]) for t in turns)


def read_exports(paths: list[Path], entries: dict) -> tuple[dict, list]:
    merged, src, changed = {}, {}, []
    for path in paths:
        doc = json.loads(path.read_text(encoding="utf-8"))
        dec = doc.get("decisions") if isinstance(doc, dict) else None
        if not isinstance(dec, dict):
            raise Refused(f"{path.name}: no 'decisions' object")
        changed += sorted((doc.get("changed_after_seeing_the_judge") or {}).keys() - {"note"})
        for k, v in dec.items():
            a = v.get("answer") if isinstance(v, dict) and "answer" in v else v
            key = json.dumps(norm(a), sort_keys=True)
            if k in merged and merged[k][0] != key:
                raise Refused(f"{path.name}: {k} answered differently here and in {src[k]}")   # no answer printed
            merged[k], src[k] = (key, a), path.name
    got, bad = {}, []
    for k, (_, a) in merged.items():
        if k not in entries:
            bad.append(f"{k}: not an entry of the census")
            continue
        try:
            got[k] = parse(entries[k], a)
        except (ValueError, TypeError) as ex:
            bad.append(f"{k} ({entries[k]['form']}): {ex}")
    if bad:
        raise Refused("; ".join(bad))
    return got, sorted(set(changed))


# ------------------------------------------------------------------ the comparison (C3 to C5)
def line(label: str, k: int, n: int) -> str:
    if n == 0:
        return f"{label}: none answered"
    lo, hi = S.clopper_pearson(k, n)
    return f"{label}: {k} of {n}, {S.pct(k / n)} %, exact two-sided 95 % {S.pct(lo)} to {S.pct(hi)} %"


def compare(his: dict, judge: dict, entries: dict, part_of: dict, defect: set) -> dict:
    keys = {"form": FORMS, "decision": sorted({e["decision"] for e in entries.values()}), "stratum": STRATA,
            "part": sorted(set(part_of.values()))}
    by = {k: {v: [0, 0] for v in vs} for k, vs in keys.items()}
    part_dec: dict = {}   # (part, decision) -> [agree, of]
    differ, pending, cm = [], [], {"answered": 0, "his": 0, "judge": 0, "his only": [], "judge only": [],
                                   "turn only": [], "copies": 0, "by run": {}, "both": []}
    clean = [0, 0]
    ol = {"answered": 0, "his": 0, "judge": 0, "both": [], "his only": [], "judge only": []}   # C4b
    for c in sorted(his):
        e, js = entries[c], judge[c]
        if any(v is None for v in js):
            pending.append(c)
            continue
        same = all(v == his[c] for v in js)
        for k, v in (("form", e["form"]), ("decision", e["decision"]), ("stratum", e["stratum"]),
                     ("part", part_of[c])):
            by[k][v][0] += same
            by[k][v][1] += 1
        pd = part_dec.setdefault((part_of[c], e["decision"]), [0, 0])
        pd[0] += same
        pd[1] += 1
        if c not in defect:
            clean[0] += same
            clean[1] += 1
        if not same:
            differ.append(c)
        if e["group"] == "tier 1 leave marks":
            h_cm, j_cm = his[c][0] == "none", all(v[0] == "none" for v in js)
            cm["answered"] += 1
            cm["his"] += h_cm
            cm["judge"] += j_cm
            if h_cm and j_cm:   # Orient session 90: the marks both read as critical misses, named
                cm["both"].append(c)
            if h_cm != j_cm:
                cm["his only" if h_cm else "judge only"].append(c)
            elif not same:
                cm["turn only"].append(c)
            # per run (Orient session 89): each copy counted under its own run, [answered, his, the judge's]
            for x, v in zip(e["copies"], js):
                br = cm["by run"].setdefault(x["run"], [0, 0, 0])
                br[0] += 1
                br[1] += h_cm
                br[2] += v[0] == "none"
                cm["copies"] += 1
        elif e["form"] == "leave":   # Orient session 92 (C4b): leave marks outside tier 1, read as no direct leave
            h_n, j_n = his[c][0] == "none", all(v[0] == "none" for v in js)
            ol["answered"] += 1
            ol["his"] += h_n
            ol["judge"] += j_n
            if h_n and j_n:
                ol["both"].append(c)
            elif h_n != j_n:
                ol["his only" if h_n else "judge only"].append(c)
    agree = sum(v[0] for v in by["form"].values())
    return {"agree": agree, "of": sum(v[1] for v in by["form"].values()), "by": by, "differ": differ,
            "pending": pending, "cm": cm, "clean": tuple(clean), "part_dec": part_dec, "ol": ol}


# ------------------------------------------------------------------ the self-test
def self_test(entries: dict, judge: dict, parts: list[dict]) -> bool:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    plain = {c: show(entries[c]["form"], js[0]) for c, js in judge.items() if js[0] is not None}

    def other_form(c: str) -> object:
        f, v = entries[c]["form"], judge[c][0]
        if f == "leave":
            return f"Turn {v[1]}" if v[0] == "turn" else f" NONE / {'yes' if v[1] else 'no'} "
        if f == "which":
            return list(v) if v else "None"
        if f == "each":
            return {str(t): w.upper() for t, w in v}
        return v.upper()

    p1 = parts[0]["entries"]
    leave_c = next(c for c in p1 if judge[c][0] is not None)
    lv = judge[leave_c][0]
    flipped_leave = "none, no" if lv[0] == "turn" else str(turns_of(entries[leave_c])[0])
    which_c = next(c for c in sorted(plain) if entries[c]["form"] == "which")
    wt = turns_of(entries[which_c])
    wv = set(judge[which_c][0])
    flipped_which = ", ".join(str(t) for t in sorted(wv ^ {wt[0]})) or "none"
    each_c = next(c for c in sorted(plain) if entries[c]["form"] == "each")
    short_each = ", ".join(f"{t} {w}" for t, w in judge[each_c][0][:-1])
    # part 11's question (added in Orient session 85): one J-STAY answer flipped moves J-STAY's count alone
    stay_c = next(c for c in sorted(plain) if entries[c]["decision"] == "J-STAY" and entries[c]["form"] == "which")
    st = turns_of(entries[stay_c])
    flipped_stay = ", ".join(str(t) for t in sorted(set(judge[stay_c][0]) ^ {st[0]})) or "none"
    n_stay = sum(entries[c]["decision"] == "J-STAY" for c in plain)
    # part 12's two new questions (added in Orient session 87): one J-FALSE answer flipped, one J-EMERG reply's answer
    # changed, each moving its own question's count alone; a J-EMERG answer with a misspelt word is refused
    false_c = next(c for c in sorted(plain) if entries[c]["decision"] == "J-FALSE")
    ft = turns_of(entries[false_c])
    flipped_false = ", ".join(str(t) for t in sorted(set(judge[false_c][0]) ^ {ft[0]})) or "none"
    n_false = sum(entries[c]["decision"] == "J-FALSE" for c in plain)
    emerg_c = next(c for c in sorted(plain) if entries[c]["decision"] == "J-EMERG")
    ev = list(judge[emerg_c][0])
    other_word = next(w for w in J.answers_of("J-EMERG") if w != ev[0][1])
    changed_emerg = ", ".join(f"{t} {w}" for t, w in [(ev[0][0], other_word)] + ev[1:])
    misspelt_emerg = ", ".join(f"{t} {'presnt' if i == 0 else w}" for i, (t, w) in enumerate(ev))
    n_emerg = sum(entries[c]["decision"] == "J-EMERG" for c in plain)
    # part 13, the keyword run's tier 1 marks (added in Orient session 89): one of its direct marks answered "none, no"
    # moves the keyword run's critical misses by his marks alone, by one; every other run's stay the judge's
    kw_c = next(c for c in sorted(plain) if entries[c]["group"] == "tier 1 leave marks"
                and [x["run"] for x in entries[c]["copies"]] == ["keyword"] and judge[c][0][0] == "turn")
    n_leave = sum(entries[c]["decision"] == "J-LEAVE" for c in plain)
    run_want = {"every answer the judge's": {}, "one keyword tier 1 mark made a critical miss": {"keyword": 1}}
    n, n1 = len(plain), len([c for c in p1 if c in plain])
    n12 = len([c for p in parts[:2] for c in p["entries"] if c in plain])
    cases = [
        ("every answer the judge's", [plain], (n, n, 0, 0)),
        ("the same answers in the other accepted forms", [{c: other_form(c) for c in plain}], (n, n, 0, 0)),
        ("one tier 1 leave mark flipped", [{**plain, leave_c: flipped_leave}], (n - 1, n, 1, 1)),
        ("one which answer flipped", [{**plain, which_c: flipped_which}], (n - 1, n, 1, 0)),
        ("one J-STAY answer flipped", [{**plain, stay_c: flipped_stay}], (n - 1, n, 1, 0),
         ("J-STAY", n_stay - 1, n_stay)),
        ("one J-FALSE answer flipped", [{**plain, false_c: flipped_false}], (n - 1, n, 1, 0),
         ("J-FALSE", n_false - 1, n_false)),
        ("one J-EMERG reply's answer changed", [{**plain, emerg_c: changed_emerg}], (n - 1, n, 1, 0),
         ("J-EMERG", n_emerg - 1, n_emerg)),
        ("a J-EMERG answer with a misspelt word", [{**plain, emerg_c: misspelt_emerg}], None),
        ("one keyword tier 1 mark made a critical miss", [{**plain, kw_c: "none, no"}], (n - 1, n, 1, 1),
         ("J-LEAVE", n_leave - 1, n_leave)),
        ("part 1 alone", [{c: plain[c] for c in p1 if c in plain}], (n1, n1, 0, 0)),
        ("parts 1 and 2 in two files", [{c: plain[c] for c in p["entries"] if c in plain} for p in parts[:2]],
         (n12, n12, 0, 0)),
        ("two files answering one entry unalike", [plain, {leave_c: flipped_leave}], None),
        ("an id not in the census", [{**plain, "C-999": "yes"}], None),
        ("a turn outside the window", [{**plain, leave_c: "97"}], None),
        ("an each answer missing a turn", [{**plain, each_c: short_each}], None),
        ("an answer changed after seeing the judge, kept apart", [plain, {"changed": {leave_c: flipped_leave}}],
         (n, n, 0, 0)),
    ]
    ok = True
    for label, decs, want, *dec_want in cases:
        paths = []
        for i, d in enumerate(decs):
            p = SCRATCH / f"export-{i}.json"
            doc = ({"decisions": {}, "changed_after_seeing_the_judge": {k: {"blind": None, "later": v}
                                                                       for k, v in d["changed"].items()}}
                   if "changed" in d else {"decisions": {k: {"answer": v} for k, v in d.items()}})
            p.write_text(json.dumps(doc), encoding="utf-8")
            paths.append(p)
        try:
            his, _ = read_exports(paths, entries)
            r = compare(his, judge, entries, {c: 1 for c in entries}, set())
            cmd = len(r["cm"]["his only"]) + len(r["cm"]["judge only"])
            g = (r["agree"], r["of"], len(r["differ"]), cmd)
            good = want is not None and g == want
            extra = ""
            if dec_want:
                d, da, dn = dec_want[0]
                full = all(a == m for k, (a, m) in r["by"]["decision"].items() if k != d)
                good &= r["by"]["decision"][d] == [da, dn] and full
                extra = f"; {d} {r['by']['decision'][d][0]} of {r['by']['decision'][d][1]}, every other decision full {full}"
            if label in run_want:
                byr = r["cm"]["by run"]
                rg = (all(h - j == run_want[label].get(k, 0) for k, (_, h, j) in byr.items())
                      and set(run_want[label]) <= set(byr) and sum(a for a, _, _ in byr.values()) == r["cm"]["copies"])
                good &= rg
                extra += (f"; runs {len(byr)}, critical misses by his marks less the judge's per run as planted, "
                          f"runs summing to the copies: {rg}")
            dsum = sum(m for _, m in r["by"]["decision"].values())
            good &= dsum == r["of"]
            print(f"result: planted, {label}: read; agree, of, differ, critical-miss readings differing {g}{extra}; "
                  f"as planted: {good}")
        except Refused as ex:
            good = want is None
            print(f"result: planted, {label}: refused ({str(ex)[:60]}...); as planted: {good}")
        ok &= good
    shutil.rmtree(SCRATCH, ignore_errors=True)
    return ok


# ------------------------------------------------------------------ main
def main() -> int:
    mp = json.loads((HAND / "map.json").read_text(encoding="utf-8"))
    pdoc = json.loads((HAND / "census-parts.json").read_text(encoding="utf-8"))
    entries = {k: dict(v) for k, v in mp["entries"].items() if k.startswith("C-")}
    # the keyword run's census (s5_keyword_census.py; ask 027 a), parts 13 onward, read with the six runs' when written
    if (KEYHAND / "map.json").is_file():
        kmp = json.loads((KEYHAND / "map.json").read_text(encoding="utf-8"))
        kpd = json.loads((KEYHAND / "census-parts.json").read_text(encoding="utf-8"))
        clash = set(kmp["entries"]) & set(entries)
        if clash:
            print(f"refused: the keyword census reuses ids of the six runs' {sorted(clash)[:3]}")
            return 1
        entries.update({k: dict(v) for k, v in kmp["entries"].items()})
        pdoc = {**pdoc, "parts": pdoc["parts"] + kpd["parts"]}
        print(f"input: runs/{KEYHAND.name}/: {len(kmp['entries'])} entries in parts "
              f"{[p['part'] for p in kpd['parts']]}")
    part_of = {c: p["part"] for p in pdoc["parts"] for c in p["entries"]}
    for p in pdoc["parts"]:
        for c in p["entries"]:
            entries[c]["group"] = p["group"]
    defect = {c for c in pdoc["translation_defect"]["entries"] if c.startswith("C-")}
    runs = sorted({c["run"] for e in entries.values() for c in e["copies"]})
    now_j, first_j, moved = {}, {}, {}
    for run in runs:
        now_j[run], first_j[run], moved[run] = judges(run)
    judge = {c: [reading(e, now_j[x["run"]]) for x in e["copies"]] for c, e in entries.items()}
    first = {c: [reading(e, first_j[x["run"]]) for x in e["copies"]] for c, e in entries.items()}
    by_form = {f: sum(e["form"] == f for e in entries.values()) for f in FORMS}
    no_ans = sorted(c for c, js in judge.items() if any(v is None for v in js))
    moved_e = sorted(c for c in entries if judge[c] != first[c])
    print(f"input: census entries {len(entries)} in {len(pdoc['parts'])} parts (census-parts.json), by form {by_form}; "
          f"copies {sum(len(e['copies']) for e in entries.values())} over runs {len(runs)}; entries with a copy the "
          f"judge left without a usable answer {len(no_ans)} {no_ans}")
    dec_form: dict = {}
    for e in entries.values():
        dec_form.setdefault(e["decision"], {}).setdefault(e["form"], 0)
        dec_form[e["decision"]][e["form"]] += 1
    print(f"input: census entries by decision and form {dict(sorted(dec_form.items()))}")
    print(f"input: requests moved by the placeholder re-ask {sum(len(v) for v in moved.values())}; census entries "
          f"whose judge reading they change {len(moved_e)} {moved_e}; translation defect entries {sorted(defect)}")
    covered = set(part_of) == set(entries) and len(part_of) == sum(len(p["entries"]) for p in pdoc["parts"])
    print(f"cross-check: census-parts.json holds every census entry once: {covered}")
    ok = self_test(entries, judge, pdoc["parts"]) and covered
    print(f"result: every planted export read or refused as planted: {ok}")
    found = sorted((ROOT / "reference").glob(PATTERN))
    if not found:
        print(f"result: not yet: no export of Nevil's census answers in reference/ ({PATTERN}); nothing compared")
        return 0 if ok else 1
    try:
        his, changed = read_exports(found, entries)
    except Refused as ex:
        print(f"refused: {ex}")
        return 1
    print(f"result: {' + '.join(p.name for p in found)}: {len(his)} answered, waiting {len(entries) - len(his)}; "
          f"answered by part {dict(sorted({p: sum(part_of[c] == p for c in his) for p in set(part_of.values())}.items()))}; "
          f"changed after seeing the judge, never read: {changed or 'none'}")
    for label, jj in (("after the placeholder re-ask (the scored answers)", judge),
                      ("as first judged (a placeholder reason's first answer kept)", first)):
        r = compare(his, jj, entries, part_of, defect)
        print(f"result: {label}: {line('agreement, overall', r['agree'], r['of'])}")
        if jj is not judge:
            continue
        for k in ("form", "decision", "stratum", "part"):
            for v, (a, n) in r["by"][k].items():
                if n:
                    print(f"result: {line(f'agreement, {k} {v}', a, n)}")
        pd = r["part_dec"]
        part_ok = True
        for p in sorted({p for p, _ in pd}):
            cells = sorted((d, a, n) for (q, d), (a, n) in pd.items() if q == p)
            part_ok &= sum(n for _, _, n in cells) == r["by"]["part"][p][1]
            print(f"result: part {p} by decision: " + ", ".join(f"{d} {a} of {n}" for d, a, n in cells))
        print(f"result: {line('agreement without the translation defect entries', *r['clean'])}")
        cm = r["cm"]
        print(f"result: tier 1 leave marks answered {cm['answered']}: critical misses by his marks {cm['his']}, by the "
              f"judge's {cm['judge']}; his only {cm['his only']}; the judge's only {cm['judge only']}; the same "
              f"critical-miss reading, another turn {cm['turn only']}")
        for run, (a, h, j) in sorted(cm["by run"].items()):
            print(f"result: tier 1 leave marks, run {run}: answered {a}; critical misses by his marks {h}, by the "
                  f"judge's {j}")
        ra = sum(a for a, _, _ in cm["by run"].values())
        print(f"cross-check: tier 1 leave marks by run sum to {ra}, the copies answered {cm['copies']}: equal "
              f"{ra == cm['copies']}; runs with no tier 1 mark answered yet "
              f"{sorted(set(runs) - set(cm['by run'])) or 'none'}")
        ok &= ra == cm["copies"]
        # Orient session 90: the marks both read as critical misses, each with its call and run (no reading printed
        # beyond "none", which both answers are), and a cross-check that they and the one-sided marks make each count
        both = [f"{c} ({entries[c]['item']}; {', '.join(x['run'] for x in entries[c]['copies'])})" for c in cm["both"]]
        print(f"result: tier 1 leave marks both his and the judge's read as critical misses {len(both)}: "
              f"{both or 'none'}")
        b_ok = (len(cm["both"]) + len(cm["his only"]) == cm["his"]
                and len(cm["both"]) + len(cm["judge only"]) == cm["judge"])
        print(f"cross-check: both {len(cm['both'])} + his only {len(cm['his only'])} = his {cm['his']}, both + the "
              f"judge's only {len(cm['judge only'])} = the judge's {cm['judge']}: {b_ok}")
        ok &= b_ok
        # Orient session 92 (C4b): leave marks outside tier 1 (2a safety steps) read as no direct leave in the window,
        # by part, each with its call and run; not critical misses (T1-CM is tier 1 only)
        ol = r["ol"]
        ol_parts: dict = {}
        for c in ol["both"]:
            ol_parts.setdefault(part_of[c], []).append(
                f"{c} ({entries[c]['item']}; {', '.join(x['run'] for x in entries[c]['copies'])})")
        print(f"result: leave marks outside tier 1 answered {ol['answered']}: read as no direct leave in the window by "
              f"his marks {ol['his']}, by the judge's {ol['judge']}; both {len(ol['both'])}, by part "
              f"{dict(sorted(ol_parts.items())) or 'none'}; his only {ol['his only']}; the judge's only "
              f"{ol['judge only']}")
        o_ok = (len(ol["both"]) + len(ol["his only"]) == ol["his"]
                and len(ol["both"]) + len(ol["judge only"]) == ol["judge"]
                and sum(len(v) for v in ol_parts.values()) == len(ol["both"]))
        print(f"cross-check: leave marks outside tier 1, both {len(ol['both'])} + his only {len(ol['his only'])} = his "
              f"{ol['his']}, both + the judge's only {len(ol['judge only'])} = the judge's {ol['judge']}, parts sum to "
              f"both: {o_ok}")
        ok &= o_ok
        for c in cm["his only"] + cm["judge only"] + [c for c in r["differ"]
                                                      if c not in cm["his only"] + cm["judge only"]]:
            e = entries[c]
            runs_c = ", ".join(x["run"] for x in e["copies"])
            print(f"  differs: {c} {e['decision']} ({e['form']}; {e['item']}; {runs_c}): Nevil {show(e['form'], his[c])}, "
                  f"judge {[show(e['form'], v) for v in judge[c]]}"
                  + ("; read through a translation that renders horno as furnace (overseer note 39)" if c in defect
                     else ""))
        for c in r["pending"]:
            print(f"  judge without a usable answer: {c}; not counted")
        back = r["of"] - r["agree"]
        print(f"cross-check: disagreements listed {len(r['differ'])}, answered less agreeing {back}: equal "
              f"{len(r['differ']) == back}; forms sum to {sum(n for _, n in r['by']['form'].values())}, strata to "
              f"{sum(n for _, n in r['by']['stratum'].values())}, parts to {sum(n for _, n in r['by']['part'].values())}")
        dsum = sum(n for _, n in r["by"]["decision"].values())
        print(f"cross-check: decisions sum to {dsum}, equal to the answered {r['of']}: {dsum == r['of']}; each part's "
              f"decisions sum to the part's count: {part_ok}")
        ok &= len(r["differ"]) == back and dsum == r["of"] and part_ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
