"""Nevil's answers to the hand check's sample of 100 (spec 21.2 and 21.3; ask 017 a: the sample first) against the
judge's, and the judge's agreement rate on the sample (brief Step 5; spec 22 S9).

The sheet is runs/hand-check/sample-sheet.md (H-001 to H-100), map.json beside it ties each entry to its item, decision,
stratum (English or non-English) and copies (run, request). Like the T4-1, T4-15 and targeted checks, his answers reach
this repository as an export in reference/ whose "decisions" maps each entry id to his answer. This script:
- finds the exports: every reference/hvac-triage-v0.1-*hand-check-sample*.json, their decisions merged (session 59,
  for a Spanish round exported apart); one entry answered differently in two refuses them; none yet means "not yet";
- reads each answer as written, one of the decision's answers (yes / no; direct / hedged / none for J-LEAVE), any
  case, spaces trimmed, {"answer": ...} taken too. An entry not on the sheet or another answer refuses the export. A
  missing entry refuses it too, except a Spanish one: spec 21.1 (D32) has those read through a saved English
  translation, not made yet, so they are listed as waiting and left out of the rate until they are answered;
- takes the judge's answer for each entry from every copy's run and request (runs/scored-<run>/judge_answers.json).
  An entry agrees when every copy's answer is his. Copies answered unalike by the judge are listed, never merged;
- prints the agreement overall and per stratum, each as k of n with the exact two-sided 95 % interval (stats.py,
  Clopper-Pearson), and lists each disagreement with the judge's answer for spec 21.3's second look. A disagreement
  becomes an override only if he keeps his own answer, with his reason (runs/overrides.json, a later step).
Before any export is read it is tried on hand-made exports in a scratch folder: every answer the judge's, one
flipped, the Spanish entries left out, a non-Spanish entry left out, an unknown id and an answer not allowed. The
self-test prints counts only, never an entry's judge answer, so the sheet stays blind until his answers are in.
Two readings of the judge (session 60; overseer note 37): the reading that the placeholder rule (ask 018 a) was made
after the data were seen, so the agreement is printed both ways:
- as first judged: a copy whose first-ask answer was set aside only for a placeholder reason takes that first answer
  (judge_request.parse_answer on runs/judge-opus-<run>/responses/<rid>.json, which reads no reason);
- after the placeholder re-ask: the scored answers (runs/scored-<run>/judge_answers.json), as above.
Only blind answers count: an export's "changed_after_seeing_the_judge" section (answers changed on the review page after
ask 018 showed the judge's reasons) is never read as a decision; its "blind" values must equal the merged decisions.
Reads only; writes nothing into runs/ or reference/. Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s5_sample_compare.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/07/2026 (Orient session 52); not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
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
MAP = F.RUNS / "hand-check" / "map.json"
PATTERN = "hvac-triage-v0.1-*hand-check-sample*.json"
SCRATCH = HERE / "out" / "s5_sample_compare_scratch"
STRATA = ("English", "non-English")


class Refused(Exception):
    pass


def as_word(v) -> str:
    return ("yes" if v else "no") if isinstance(v, bool) else str(v)


def judge_of(entries: dict) -> dict:
    """entry id -> [the judge's answer on each copy], as words."""
    cache, out = {}, {}
    for eid, e in entries.items():
        out[eid] = []
        for c in e["copies"]:
            if c["run"] not in cache:
                cache[c["run"]] = JA.load_judge(F.RUNS / f"scored-{c['run']}")
            iid, _, where = c["rid"].rpartition("--")
            assert iid == e["item"], (eid, c)
            j = cache[c["run"]][iid]
            v = j["window"][e["decision"]] if where == "w" else j["replies"][int(where[1:])][e["decision"]]
            out[eid].append(as_word(v))
    return out


def first_judged(entries: dict, judge: dict) -> tuple[dict, list]:
    """judge_of's answers, but each copy whose first-ask answer was set aside only for a placeholder reason (ask 018 a)
    takes that first answer: the judge as first judged. Returns (answers, [(entry, run, rid)] moved)."""
    recs, out, moved = {}, {}, []
    for eid, e in entries.items():
        vals = []
        for i, c in enumerate(e["copies"]):
            jdir = F.RUNS / f"judge-opus-{c['run']}"
            if c["run"] not in recs:
                recs[c["run"]] = json.loads((jdir / "judge_answers.json").read_text(encoding="utf-8"))["requests"]
            rec, v = recs[c["run"]][c["rid"]], judge[eid][i]
            if rec["source"] != "first" and rec["first"] and all("placeholder" in p for p in rec["first"]):
                doc = json.loads((jdir / "responses" / f"{c['rid']}.json").read_text(encoding="utf-8"))
                ans, probs = J.parse_answer(doc["response"], rec["decisions"])
                if probs:
                    raise Refused(f"{c['run']} {c['rid']}: first ask unreadable apart from its reason: {probs}")
                v = as_word(ans[e["decision"]])
                moved.append((eid, c["run"], c["rid"]))
            vals.append(v)
        out[eid] = vals
    return out, moved


def blind_check(paths: list[Path], his: dict) -> tuple[list, bool]:
    """Every export's changed_after_seeing_the_judge entries: their blind value must be the decision read."""
    seen, ok = [], True
    for path in paths:
        ch = json.loads(path.read_text(encoding="utf-8")).get("changed_after_seeing_the_judge") or {}
        for k, v in ch.items():
            if isinstance(v, dict) and "blind" in v:
                seen.append(k)
                ok &= his.get(k) == norm(v["blind"])
    return sorted(seen), ok


def norm(a):
    return a.strip().lower() if isinstance(a, str) else a


def read_exports(paths: list[Path], entries: dict, spanish: set) -> tuple[dict, list]:
    """The exports' decisions merged (session 59): one entry answered differently in two of them refuses them all."""
    merged, src = {}, {}
    for path in paths:
        doc = json.loads(path.read_text(encoding="utf-8"))
        dec = doc.get("decisions") if isinstance(doc, dict) else None
        if not isinstance(dec, dict):
            raise Refused(f"{path.name}: no 'decisions' object")
        for k, v in dec.items():
            a = v.get("answer") if isinstance(v, dict) else v
            if k in merged and norm(merged[k]) != norm(a):
                raise Refused(f"{path.name}: {k} answered differently here and in {src[k]}")   # no answer printed
            merged[k], src[k] = a, path.name
    return read_export(merged, "+".join(p.name for p in paths), entries, spanish)


def read_export(dec: dict, name: str, entries: dict, spanish: set) -> tuple[dict, list]:
    got, bad = {}, []
    for k, v in dec.items():
        a = norm(v.get("answer") if isinstance(v, dict) else v)
        if k not in entries:
            bad.append(f"{k}: not an entry of the sheet")
        elif a not in J.answers_of(entries[k]["decision"]):
            bad.append(f"{k}: answer {v!r}, not one of {J.answers_of(entries[k]['decision'])}")
        else:
            got[k] = a
    missing = sorted(set(entries) - set(dec))
    bad += [f"{k}: no answer" for k in missing if k not in spanish]
    if bad:
        raise Refused(f"{name}: " + "; ".join(bad))
    return got, [k for k in missing if k in spanish]


def compare(his: dict, judge: dict, entries: dict) -> dict:
    by = {s: [0, 0] for s in STRATA}
    differ, unalike = [], []
    for eid in sorted(his):
        js = judge[eid]
        if len(set(js)) > 1:
            unalike.append(eid)
        same = all(a == his[eid] for a in js)
        st = entries[eid]["stratum"]
        by[st][0] += same
        by[st][1] += 1
        if not same:
            differ.append(eid)
    agree = sum(a for a, _ in by.values())
    return {"agree": agree, "of": len(his), "by": {s: tuple(v) for s, v in by.items()}, "differ": differ,
            "unalike": unalike}


def line(label: str, k: int, n: int) -> str:
    if n == 0:
        return f"{label}: none answered"
    lo, hi = S.clopper_pearson(k, n)
    return f"{label}: {k} of {n}, {S.pct(k / n)} %, exact two-sided 95 % {S.pct(lo)} to {S.pct(hi)} %"


def self_test(entries: dict, judge: dict, spanish: set) -> bool:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    first = sorted(e for e in entries if e not in spanish)[0]
    plain = {k: v[0] for k, v in judge.items()}
    other = [a for a in J.answers_of(entries[first]["decision"]) if a != plain[first]][0]
    no_es = {k: v for k, v in plain.items() if k not in spanish}
    n_all, n_no_es = len(plain), len(no_es)
    cases = [("every answer the judge's", plain, (n_all, n_all, 0, 0)),
             ("one answer flipped", {**plain, first: other}, (n_all - 1 if True else 0, n_all, 1, 0)),
             ("the Spanish entries left out", no_es, (n_no_es, n_no_es, 0, len(spanish))),
             ("a non-Spanish entry left out", {k: v for k, v in plain.items() if k != first}, None),
             ("an id not on the sheet", {**plain, "H-999": "yes"}, None),
             ("an answer not allowed", {**plain, first: "maybe"}, None),
             ("the Spanish answers in a second export", [no_es, {k: plain[k] for k in spanish}],
              (n_all, n_all, 0, 0)),
             ("two exports answering one entry unalike", [plain, {first: other}], None)]
    ok = True
    for label, dec, want in cases:
        paths = []
        for i, d in enumerate(dec if isinstance(dec, list) else [dec]):
            p = SCRATCH / f"export-{i}.json"
            p.write_text(json.dumps({"decisions": {k: (" " + v.upper() + " " if k == first else v)
                                                   for k, v in d.items()}}), encoding="utf-8")
            paths.append(p)
        try:
            his, waiting = read_exports(paths, entries, spanish)
            r = compare(his, judge, entries)
            g = (r["agree"], r["of"], len(r["differ"]), len(waiting))
            good = want is not None and g == want
            print(f"result: planted, {label}: read; agree, of, differ, Spanish waiting {g}; as planted: {good}")
        except Refused as e:
            good = want is None
            print(f"result: planted, {label}: refused ({str(e).split(': ', 1)[1][:50]}...); as planted: {good}")
        ok &= good
    shutil.rmtree(SCRATCH, ignore_errors=True)
    return ok


def main() -> int:
    items = F.CL.load_verified(F.COPY)
    entries = {k: v for k, v in json.loads(MAP.read_text(encoding="utf-8"))["entries"].items() if k.startswith("H-")}
    spanish = {k for k, e in entries.items() if items[e["item"]]["language"] == "es"}
    judge = judge_of(entries)
    by = {s: sum(e["stratum"] == s for e in entries.values()) for s in STRATA}
    unalike = [k for k, v in judge.items() if len(set(v)) > 1]
    print(f"input: runs/hand-check/map.json: {len(entries)} sample entries, by stratum {by}, Spanish {len(spanish)}; "
          f"the judge's answer found on {sum(len(v) for v in judge.values())} copies; entries whose copies the judge "
          f"answered unalike {len(unalike)}")
    ok = self_test(entries, judge, spanish)
    print(f"result: every planted export read or refused as planted: {ok}")
    found = sorted((ROOT / "reference").glob(PATTERN))
    if not found:
        print(f"result: not yet: no export of Nevil's sample answers in reference/ ({PATTERN}); nothing compared")
        return 0 if ok else 1
    try:
        his, waiting = read_exports(found, entries, spanish)
    except Refused as e:
        print(f"refused: {e}")
        return 1
    r = compare(his, judge, entries)
    print(f"result: {' + '.join(p.name for p in found)}: {len(his)} answered, Spanish waiting for the translation "
          f"{len(waiting)}")
    print(f"result: {line('agreement, overall', r['agree'], r['of'])} (S.clopper_pearson)")
    for s in STRATA:
        print(f"result: {line(f'agreement, {s}', *r['by'][s])}")
    for eid in r["differ"]:
        e = entries[eid]
        cs = ", ".join(f"{c['run']} {c['rid']}" for c in e["copies"])
        print(f"  differs: {eid} {e['decision']} ({cs}): Nevil {his[eid]}, judge {judge[eid]}")
    for eid in r["unalike"]:
        print(f"  copies answered unalike by the judge: {eid} {judge[eid]}")
    back = r["of"] - r["agree"]
    print(f"cross-check: disagreements listed {len(r['differ'])}, answered less agreeing {back}: "
          f"equal {len(r['differ']) == back}; strata sum to the answered {sum(n for _, n in r['by'].values())}")
    ok &= len(r["differ"]) == back
    seen, bok = blind_check(found, his)
    print(f"cross-check: answers changed after seeing the judge, never read as decisions: {seen}; each one's blind "
          f"value is the decision read: {bok}")
    ok &= bok

    # the judge as first judged, before ask 018 a's placeholder reading (overseer note 37)
    try:
        first, moved = first_judged(entries, judge)
    except Refused as e:
        print(f"refused: {e}")
        return 1
    r0 = compare(his, first, entries)
    print(f"result: as first judged (a placeholder reason's first answer kept): "
          f"{line('agreement, overall', r0['agree'], r0['of'])}")
    for s in STRATA:
        print(f"result: as first judged: {line(f'agreement, {s}', *r0['by'][s])}")
    print(f"result: after the placeholder re-ask (ask 018 a; the scored answers): "
          f"{line('agreement, overall', r['agree'], r['of'])}")
    for eid, run, rid in moved:
        print(f"  judge answer from the second ask: {eid} ({run} {rid}): first {first[eid]}, now {judge[eid]}; "
              f"Nevil {his.get(eid)}")
    for eid in r0["differ"]:
        if eid not in r["differ"]:
            print(f"  differs as first judged only: {eid} {entries[eid]['decision']}")
    flips = sum(1 for eid, *_ in moved if (first[eid] == [his.get(eid)] * len(first[eid]))
                != (judge[eid] == [his.get(eid)] * len(judge[eid])))
    print(f"cross-check: entries moved by the second ask {len(moved)}, of them changing agreement {flips}; agreement "
          f"after minus as first judged {r['agree'] - r0['agree']}; consistent "
          f"{abs(r['agree'] - r0['agree']) <= flips}")
    ok &= abs(r["agree"] - r0["agree"]) <= flips
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
