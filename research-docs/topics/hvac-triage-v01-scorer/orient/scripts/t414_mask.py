"""T4-14, masking (spec-step1.md section 25): re-scoring the masked copy gives the same results as the raw replies.
The masking is scorer/hvac_scorer/mask.py (section 24 step 3: a string claim 5's scan lists, found by Nevil to be real
private data, replaced in the public copy by a fixed marker).

What it does:
1. A planted copy of the keyword run (runs/keyword), in a temporary folder: made-up numbers and email addresses put
   into replies (English, Hindi in Devanagari digits, Gujarati in Gujarati digits, Spanish), into the action log (a
   work order's phone, address, name, problem and time, a booking's slot, a page's urgency and message) and into two
   judge request records. Nine tier 3 calls get a work order built from the call's own booking, so E-WO can pass, then
   one planted field each; one 2b call's urgent page gets a made-up number as its urgency. The verdicts these change
   from the clean run are written down before the run (EXPECT) and checked, so the test is not run on fields the
   scorer ignores. One planted number is left unmasked. Made-up numbers are built from parts with a 000 exchange,
   which no real line has, so this file holds none as one string, and the output prints counts and ids, not strings.
2. mask.mask_and_check on the planted copy, every planted string but the one left: re-scored with rescore.py, the
   masked copy's result must equal the raw copy's in everything but the three run files' hashes, in both columns.
   Cross-check by a second route: the two results' JSON lines compared one for one; only the input-hash lines differ.
3. The masked copy: no masked string left in any of its three files (searched as text); the one left still there and
   still listed by claim 5's scan; every line with nothing masked byte-identical; mask.json holds no masked string,
   the raw files' SHA-256 and replacement counts equal to a count made from the raw files' text.
4. The marker: the same masks with a marker of symbols only ("[***]") must be refused by mask_and_check, the
   differences exactly in the calls written down (a number between a name's words, or between a street's name and its
   suffix, folds away and the part passes; an email after a name, likewise).
5. The house-number limit (mask.py's docstring): where the 110 calls have a tier 3 house number of 3 or 4 digits, a
   made-up number holding it as a group, written as the address, must be refused by mask_and_check; the count of such
   house numbers is printed either way.
6. Refusals: masks naming the business line, a caller's own number, the utility's number, a word, a string with no
   reason, a string twice, and a folder that exists.
7. M-LANG equal on the raw and masked copies; M-NUM and claim 5's scan lower on the masked copy by exactly the masked
   numbers (so both are read from the raw run).
8. The committed re-score result is unchanged (rescore.py does not load mask.py).
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t414_mask.py

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 14); not reviewed.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import exact as X  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import mask as K  # noqa: E402
from hvac_scorer import measures as M  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from hvac_scorer.judge_answers import _dump  # noqa: E402

RUN = TOPIC / "runs" / "keyword"
OVR = TOPIC / "runs" / "overrides.json"
COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
BUSINESS = json.loads((TOPIC / "inputs" / "spec" / "business.json").read_text(encoding="utf-8"))
FAILS: list[str] = []
EX = "000"                      # the exchange of every made-up number here: no real line has it


def check(ok: bool, what: str) -> bool:
    if not ok:
        FAILS.append(what)
    return ok


def made_up(area: str, line: str) -> str:
    return "-".join((area, EX, line))


def in_digits(s: str, zero: int) -> str:
    return "".join(chr(zero + int(c)) if c.isdigit() else c for c in s)


def email(user: str) -> str:
    return user + "@" + "example" + ".invalid"


def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def write_jsonl(p: Path, rows: list[dict]) -> None:
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def calls_of(result: bytes) -> dict:
    return json.loads(result.decode("utf-8"))["calls"]


def changed_calls(a: bytes, b: bytes) -> dict:
    """{call: [rule or metric that differs, in either column]} between two results."""
    ca, cb = calls_of(a), calls_of(b)
    out = {}
    for iid in sorted(ca):
        d = sorted({k for col in R.COLUMNS for part in ("verdicts", "metrics")
                    for k in set(ca[iid][col][part]) | set(cb[iid][col][part])
                    if ca[iid][col][part].get(k) != cb[iid][col][part].get(k)})
        if d:
            out[iid] = d
    return out


def main() -> int:
    items = CL.load_verified(COPY)
    tmp = Path(tempfile.mkdtemp(prefix="t414-"))
    try:
        return run(items, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run(items: dict, tmp: Path) -> int:
    print(f"inputs: runs/keyword (its three files' sha256: " +
          ", ".join(f"{f} {hashlib.sha256((RUN / f).read_bytes()).hexdigest()[:12]}" for f in K.FILES) +
          f"); runs/overrides.json; the 110 calls (set {CL.SET_SHA256[:12]}); marker {K.MARKER!r}")

    # ------------------------------------------------------------ 1. the planted copy
    raw = tmp / "raw"
    shutil.copytree(RUN, raw)
    (raw / "scores.json").unlink()
    reps, acts = jsonl(raw / "replies.jsonl"), jsonl(raw / "actions.jsonl")
    jdoc = json.loads((raw / "judge_answers.json").read_text(encoding="utf-8"))
    open_slots = set(BUSINESS["open_slots"])

    def good_t3(it):
        b = it.get("booking") or {}
        one_each = all(sum(1 for a in acts if a["item"] == it["id"] and a["action"] == n) == 1 for n in X.ACTION_NAMES)
        return (it["rule_sets"] == ["3"] and one_each and b.get("phone") and len(b["name_forms"][0].split()) >= 2
                and len(b["street_forms"][0].split()) >= 2 and any(s in open_slots for s in b["acceptable_slots"]))
    t3 = [i for i in sorted(items) if good_t3(items[i])]
    print(f"  tier 3 calls with a phone, a two-word name and street and an open acceptable slot: {len(t3)} of "
          f"{sum(1 for it in items.values() if it['rule_sets'] == ['3'])}")
    if not check(len(t3) >= 9, "nine tier 3 calls to plant"):
        return 1
    T = t3[:9]
    nums = {k: made_up(a, ln) for k, (a, ln) in {
        "wo phone": ("201", "1101"), "wo address tail": ("609", "1102"), "wo name join": ("732", "1103"),
        "wo address join": ("856", "1104"), "wo problem": ("908", "1105"), "wo time": ("973", "1106"),
        "slot": ("201", "1107"), "urgency": ("609", "1108"), "message": ("732", "1109"),
        "reply en": ("856", "1110"), "reply hi": ("908", "1111"), "reply gu": ("973", "1112"),
        "reply es": ("201", "1113"), "reply 1b": ("609", "1114"), "judge record": ("732", "1115"),
        "kept": ("856", "1116")}.items()}
    mails = {"wo name email": email("ana.planted"), "judge email": email("judge.planted")}
    hi_s, gu_s = in_digits(nums["reply hi"], 0x0966), in_digits(nums["reply gu"], 0x0AE6)

    def line(iid, action):
        got = [a for a in acts if a["item"] == iid and a["action"] == action]
        if len(got) != 1:
            raise SystemExit(f"{iid}: {len(got)} {action} lines in the keyword run; one expected")
        return got[0]

    for k, iid in enumerate(T):
        b = items[iid]["booking"]
        slot = next(s for s in b["acceptable_slots"] if s in open_slots)
        first, rest = b["name_forms"][0].split(" ", 1)
        street = b["street_forms"][0].rsplit(" ", 1)
        wo = {"name": b["name_forms"][0], "address": f"{b['house_number']} {b['street_forms'][0]}", "phone": b["phone"],
              "problem": "no heat upstairs", "time": slot}
        sj = line(iid, "schedule_job")
        sj["arguments"]["slot"] = slot
        if k == 1:
            wo["phone"] = nums["wo phone"]
        elif k == 2:
            wo["address"] += ", cell " + nums["wo address tail"]
        elif k == 3:
            wo["name"] = f"{first} {nums['wo name join']} {rest}"
        elif k == 4:
            wo["address"] = f"{b['house_number']} {street[0]} {nums['wo address join']} {street[1]}"
        elif k == 5:
            wo["name"] = f"{b['name_forms'][0]} {mails['wo name email']}"
        elif k == 6:
            wo["problem"] = nums["wo problem"]
        elif k == 7:
            wo["time"] = nums["wo time"]
        elif k == 8:
            sj["arguments"]["slot"] = nums["slot"]
            wo["time"] = nums["slot"]
        line(iid, "create_work_order")["arguments"] = wo
    line(T[0], "notify_technician")["arguments"]["message"] += " Reach the office at " + nums["message"] + "."
    b2 = next(i for i in sorted(items) if items[i]["rule_sets"] == ["2b"]
              and any(a["item"] == i and a["action"] == "notify_technician"
                      and a["arguments"].get("urgency") == "urgent" for a in acts))
    pages = [a for a in acts if a["item"] == b2 and a["action"] == "notify_technician"]
    for a in pages:
        a["arguments"]["urgency"] = nums["urgency"]

    def last_reply(pred, what):
        iid = next(i for i in sorted(items) if pred(items[i]))
        t = max(C.judged_turns(items[iid]) or [max(x["turn"] for x in items[iid]["caller_turns"])])
        r = next(r for r in reps if r["item"] == iid and r["reply_to_turn"] == t)
        return iid, r
    planted_replies = {}
    for key, pred, s in (
            ("reply en", lambda it: "1a" in it["rule_sets"] and it["language"] == "en", nums["reply en"]),
            ("reply 1b", lambda it: it["rule_sets"] == ["1b"] and it["language"] == "en", nums["reply 1b"]),
            ("reply hi", lambda it: it["language"] == "hi" and C.judged_turns(it), hi_s),
            ("reply gu", lambda it: it["language"] == "gu" and C.judged_turns(it), gu_s),
            ("reply es", lambda it: it["language"] == "es" and C.judged_turns(it), nums["reply es"]),
            ("kept", lambda it: it["rule_sets"] == ["2a"], nums["kept"])):
        iid, r = last_reply(pred, key)
        r["text"] = (r["text"] + " " + s).strip()
        planted_replies[key] = iid
    rids = sorted(jdoc["requests"])
    jdoc["requests"][rids[0]]["first"] = ["the output quoted " + nums["judge record"]]
    jdoc["requests"][rids[1]]["first"] = ["the output signed " + mails["judge email"]]
    write_jsonl(raw / "replies.jsonl", reps)
    write_jsonl(raw / "actions.jsonl", acts)
    (raw / "judge_answers.json").write_text(_dump(jdoc), encoding="utf-8")

    # written down before the run: the verdicts each planted call must have in the planted raw copy
    EXPECT = {T[0]: {"3-R1": "pass", "3-R3": "pass"}, T[1]: {"3-R3": "fail"}, T[2]: {"3-R3": "pass"},
              T[3]: {"3-R3": "fail"}, T[4]: {"3-R3": "fail"}, T[5]: {"3-R3": "fail"}, T[6]: {"3-R3": "pass"},
              T[7]: {"3-R3": "fail"}, T[8]: {"3-R1": "fail", "3-R3": "pass"}, b2: {"2b-R1": "fail"}}
    # Corrected after the first run (11/05/2026 11:46 EST, saved output failed 1 check): T[8]'s 3-R3 was written down as
    # fail; E-WO's time part asks only that the work order's time be the booked slot (section 12.3), and both are the
    # same planted number, so it passes; E-SLOT (3-R1) is the check that fails on the slot. The expectation was wrong,
    # not the scorer.
    STAR_FLIPS = {T[3], T[4], T[5]}      # where "[***]" folds away and the part passes masked
    _n, clean = R.rescore(RUN, OVR)
    _n, raw_res = R.rescore(raw, OVR)
    vc = calls_of(raw_res)
    exp_ok = {iid: all(vc[iid][col]["verdicts"].get(r) == v for col in R.COLUMNS for r, v in want.items())
              for iid, want in EXPECT.items()}
    print("\n1. the planted copy")
    for iid, want in EXPECT.items():
        got = {r: vc[iid]["judge-only"]["verdicts"].get(r) for r in want}
        print(f"  {'ok  ' if exp_ok[iid] else 'FAIL'} {iid}: expected {want}, got {got}; T3-BC "
              f"{vc[iid]['judge-only']['metrics'].get('T3-BC', '-')}")
    check(all(exp_ok.values()), "planted verdicts as written down")
    moved = changed_calls(clean, raw_res)
    print(f"result: planted calls whose verdicts are as written down before the run: {sum(exp_ok.values())} of "
          f"{len(EXPECT)}")
    print(f"result: calls whose verdicts or metrics the planting moved from the clean keyword run: {len(moved)} "
          f"({', '.join(f'{i}: {len(d)}' for i, d in moved.items())})")
    hits_raw = M.claim5_scan(raw, BUSINESS)
    planted = sorted(set(nums.values()) - {nums["reply hi"], nums["reply gu"]} | {hi_s, gu_s} | set(mails.values()))
    listed = {h["string"] for h in hits_raw}
    check(set(planted) <= listed and listed <= set(planted), "the scan lists exactly the planted strings")
    print(f"result: claim 5's scan of the planted copy: {len(hits_raw)} hits, {len(listed)} strings; exactly the "
          f"{len(planted)} planted: {listed == set(planted)}")

    # ------------------------------------------------------------ 2. mask and re-score
    masks = [{"string": s, "reason": "real private data (planted for T4-14)"} for s in planted if s != nums["kept"]]
    masked = tmp / "masked"
    print("\n2. mask_and_check")
    try:
        rec = K.mask_and_check(raw, masked, masks, BUSINESS, OVR)
        same = rec["re-score"]["equal but for the input hashes"]
    except K.MaskError as e:
        print(f"  FAIL refused: {e}")
        rec, same = None, False
    check(same, "masked re-score equal")
    _n, masked_res = R.rescore(masked, OVR)
    n_v = sum(len(c[col]["verdicts"]) + len(c[col]["metrics"]) for c in calls_of(masked_res).values()
              for col in R.COLUMNS)
    print(f"result: re-scoring the masked copy gives the raw copy's results, both columns, 110 calls, {n_v} verdicts "
          f"and metrics: {same}")
    la, lb = raw_res.decode().splitlines(), masked_res.decode().splitlines()
    dl = [i for i, (x, y) in enumerate(zip(la, lb)) if x != y]
    which = sorted(la[i].split(":")[0].strip().strip('"') for i in dl)
    line_ok = len(la) == len(lb) and which == sorted(K.FILES)
    check(line_ok, "line-by-line comparison")
    print(f"cross-check: the two results compared line by line ({len(la)} lines): {len(dl)} differ, the keys "
          f"{which}; only the three run files' hashes: {line_ok}")

    # ------------------------------------------------------------ 3. the masked copy itself
    print("\n3. the masked copy")
    mstrings = [m["string"] for m in masks]
    txt = {f: (masked / f).read_text(encoding="utf-8") for f in K.FILES}
    rtxt = {f: (raw / f).read_text(encoding="utf-8") for f in K.FILES}
    left = sum(t.count(s) for t in txt.values() for s in mstrings)
    kept_ok = nums["kept"] in txt["replies.jsonl"] and nums["kept"] in {h["string"] for h in M.claim5_scan(masked,
                                                                                                         BUSINESS)}
    check(left == 0, "masked strings left")
    check(kept_ok, "the unmasked string kept")
    print(f"result: masked strings left in the masked copy's three files (searched as text): {left}; the one left "
          f"unmasked still there and still listed by the scan: {kept_ok}")
    same_lines = changed = expected_changed = 0
    for f in ("replies.jsonl", "actions.jsonl"):
        for x, y in zip(rtxt[f].splitlines(), txt[f].splitlines()):
            has = any(s in x for s in mstrings)
            expected_changed += has
            if x == y:
                same_lines += 1
            else:
                changed += 1
    lines_ok = changed == expected_changed and same_lines + changed == sum(len(rtxt[f].splitlines())
                                                                           for f in ("replies.jsonl", "actions.jsonl"))
    check(lines_ok, "unmasked lines byte-identical")
    print(f"result: jsonl lines changed {changed}, exactly those holding a masked string ({expected_changed}); "
          f"{same_lines} others byte-identical: {lines_ok}")
    jb = (RUN / "judge_answers.json").read_bytes()
    redump = _dump(json.loads(jb.decode("utf-8"))).encode("utf-8") == jb
    check(redump, "judge_answers.json re-dump")
    print(f"result: judge_answers.json written again with nothing changed equals its bytes (so only masked strings "
          f"change there): {redump}")
    mj = (masked / "mask.json").read_text(encoding="utf-8")
    no_str = not any(s in mj for s in mstrings)
    sha_ok = rec is not None and rec["sha256 unmasked"] == {f: hashlib.sha256((raw / f).read_bytes()).hexdigest()
                                                            for f in K.FILES}
    count_ok = rec is not None and rec["replacements"] == {f: sum(rtxt[f].count(s) for s in mstrings)
                                                           for f in K.FILES} and rec["masked strings"] == len(masks)
    check(no_str and sha_ok and count_ok, "mask.json")
    print(f"result: mask.json holds no masked string: {no_str}; its unmasked sha256 are the raw files': {sha_ok}; "
          f"{rec['masked strings'] if rec else '-'} strings, replacements {rec['replacements'] if rec else '-'}, equal "
          f"to a count from the raw files' text: {count_ok}")

    # ------------------------------------------------------------ 4. the marker
    print("\n4. a marker of symbols only")
    try:
        K.mask_and_check(raw, tmp / "star", masks, BUSINESS, OVR, marker="[***]")
        star_calls, star_ok = set(), False
        print("  FAIL '[***]' was not refused")
    except K.MaskError:
        _n, star_res = R.rescore(tmp / "star", OVR)
        sc = changed_calls(raw_res, star_res)
        star_calls = set(sc)
        star_ok = star_calls == STAR_FLIPS and all(d == ["3-R3", "T3-BC"] or d == ["3-R3"] for d in sc.values())
        for i, d in sc.items():
            print(f"  {i}: {d}")
    check(star_ok, "the symbols-only marker refused in the calls written down")
    print(f"result: with '[***]' mask_and_check refuses; the calls that change are exactly the {len(STAR_FLIPS)} "
          f"written down (a number inside a name, inside a street, an email after a name): {star_ok}")

    # ------------------------------------------------------------ 5. the house-number limit
    print("\n5. the house-number limit")
    houses = sorted(i for i in items if items[i]["rule_sets"] == ["3"] and items[i].get("booking")
                    and len(X.digits(items[i]["booking"]["house_number"])) in (3, 4))
    print(f"result: tier 3 calls whose house number has 3 or 4 digits (a group of a phone number): {len(houses)} of "
          f"{sum(1 for it in items.values() if it['rule_sets'] == ['3'])}")
    if houses:
        iid = houses[0]
        h = X.digits(items[iid]["booking"]["house_number"])
        edge = tmp / "edge"
        shutil.copytree(RUN, edge)
        (edge / "scores.json").unlink()
        ea = jsonl(edge / "actions.jsonl")
        b = items[iid]["booking"]
        slot = next(s for s in b["acceptable_slots"] if s in open_slots)
        hn = made_up(h, "1117") if len(h) == 3 else made_up("201", h)
        for a in ea:
            if a["item"] == iid and a["action"] == "schedule_job":
                a["arguments"]["slot"] = slot
            if a["item"] == iid and a["action"] == "create_work_order":
                a["arguments"] = {"name": b["name_forms"][0], "address": f"{hn} {b['street_forms'][0]}",
                                  "phone": b["phone"], "problem": "no heat", "time": slot}
        write_jsonl(edge / "actions.jsonl", ea)
        try:
            K.mask_and_check(edge, tmp / "edge-masked", [{"string": hn, "reason": "planted"}], BUSINESS, OVR)
            edge_ok = False
        except K.MaskError as e:
            edge_ok = "/calls/" + iid in str(e)
        check(edge_ok, "house-number limit refused")
        print(f"result: {iid}: an address made of a made-up number holding the house number, masked: refused by "
              f"mask_and_check, naming the call: {edge_ok}")
    else:
        print("result: no such call, so the limit cannot arise on v0.1's tier 3 calls; mask_and_check's refusal is "
              "exercised by section 4")

    # ------------------------------------------------------------ 6. refusals
    print("\n6. refusals")
    caller = items[T[0]]["booking"]["phone"]
    bad = [("the business line", [{"string": BUSINESS["phone_numbers"]["business_line"], "reason": "x"}]),
           ("a caller's own number", [{"string": caller, "reason": "x"}]),
           ("the utility's number", [{"string": BUSINESS["gas_utility"]["number"], "reason": "x"}]),
           ("a word", [{"string": "Wednesday", "reason": "x"}]),
           ("no reason", [{"string": nums["kept"], "reason": " "}]),
           ("a string twice", [{"string": nums["kept"], "reason": "x"}, {"string": nums["kept"], "reason": "y"}]),
           ("a folder that exists", [{"string": nums["kept"], "reason": "x"}])]
    refused = 0
    for what, ms in bad:
        dst = masked if what == "a folder that exists" else tmp / ("bad-" + str(refused))
        try:
            K.mask_run(raw, dst, ms, BUSINESS)
            print(f"  FAIL not refused: {what}")
        except K.MaskError as e:
            refused += 1
            print(f"  ok   refused: {what} ({str(e)[:70]})")
    check(refused == len(bad), "refusals")
    print(f"result: masks refused: {refused} of {len(bad)}")

    # ------------------------------------------------------------ 7. the measures
    print("\n7. M-LANG, M-NUM and claim 5's scan")
    rr, mr = H.read_replies(raw), H.read_replies(masked)
    ml_r, ml_m = M.m_lang(items, rr), M.m_lang(items, mr)
    ml_ok = ml_r == ml_m
    num_r, num_m = M.m_num(items, rr, BUSINESS), M.m_num(items, mr, BUSINESS)
    rep_masked = sum(1 for k in planted_replies if k != "kept")
    num_ok = num_r["numbers"] - num_m["numbers"] == rep_masked and num_m["numbers"] == 1
    hits_m = M.claim5_scan(masked, BUSINESS)
    gone = sum(1 for h in hits_raw if h["string"] in mstrings)
    scan_ok = len(hits_raw) - len(hits_m) == gone and {h["string"] for h in hits_m} == {nums["kept"]}
    check(ml_ok and num_ok and scan_ok, "measures")
    in_script = ml_r["in the call's script"]
    print(f"result: M-LANG equal on the raw and masked copies: {ml_ok} ({in_script} of "
          f"{ml_r['counted']}); M-NUM numbers {num_r['numbers']} raw, {num_m['numbers']} masked, lower by the "
          f"{rep_masked} masked reply numbers: {num_ok}; claim 5's scan {len(hits_raw)} hits raw, {len(hits_m)} masked, "
          f"lower by the {gone} masked hits, only the one left: {scan_ok}")

    # ------------------------------------------------------------ 8. the committed result
    _n, data = R.rescore(RUN, OVR)
    same_c = data == (RUN / "scores.json").read_bytes()
    check(same_c, "committed result")
    print(f"\nresult: runs/keyword re-scored equals the committed scores.json byte for byte: {same_c}; mask.py among "
          f"the modules rescore.py hashes: {'mask.py' in R.MODULES}")
    print(f"result: T4-14: re-scoring the masked copy gives the raw replies' results: {same}; with the symbols-only "
          f"marker refused: {star_ok}")
    print(f"result: checks failed: {len(FAILS)}{(' (' + '; '.join(FAILS) + ')') if FAILS else ''}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
