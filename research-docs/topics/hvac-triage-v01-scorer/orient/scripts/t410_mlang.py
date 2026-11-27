"""T4-10, M-LANG (spec-step1.md section 25): the scorer's M-LANG (scorer/hvac_scorer/measures.py) on section 26's
reference cases and on replies in mixed script.

What it does:
1. Section 26's reference cases, read from hvac-triage-v01's attack/scripts/spec_check.py itself, not retyped: its
   part3_cases() is run with its in_call_language replaced by a recorder that keeps each (reply, language) and answers
   with measures.in_call_language, so each case's 'got' is the scorer's and its 'want' is the spec's. The number of
   M-LANG cases is checked against section 26's text (its M-NUM and M-LANG total less part3_cases' M-NUM cases).
2. The word lists, the minimum count and the script blocks of measures.py equal spec_check.py's (copied there because
   the scorer imports only the standard library).
3. Replies in mixed script, hand-made here (AI-drafted, not reviewed), each with the scorer's expected answer and
   spec_check.py's written down before the run: Devanagari or Gujarati replies with English trade words, mostly
   English replies with a Hindi word, Hindi in Latin letters, Gujarati and Devanagari mixed both ways, Urdu script, digits
   only, emoji and the danda, Spanish with English trade words, English-heavy Spanish, a short correct Spanish reply,
   capitals, and the three reading cases of measures.py (a tie of scripts, Spanish typed with combining accents, a curly
   apostrophe), where spec_check.py's answer is expected to differ.
   Cross-checks: letters by script counted a second way (Unicode category L and the character's name, not str.isalpha
   and the block); and the marks effect: the main script recounted with vowel signs and other marks (category M)
   counted with their script, expected to change exactly one case, the one built for it.
4. The 110 calls: non-English calls by language, with and without judged replies, from the items and from the
   manifest. Then M-LANG on the keyword run (runs/keyword) and on a planted run (each reply the caller's own turn,
   then 6 planted out-of-script replies and 3 planted changes M-LANG must not see). Cross-check: a recount from the
   replies.jsonl lines with spec_check.py's own function, judged turns taken from runs/keyword/judge_answers.json's
   requests instead of compose.judged_turns.
5. The committed re-score result is unchanged by the new module (rescore.py does not load it).
Files the release does not carry (Orient session 115, the overseer's instruction of 11/13/2026): hvac-triage-v01's
spec-step1.md and attack/spec/business.json (held for Nevil's review, B8) may be absent from a copy of the release. Then
section 1 reads the scorer's own inputs/spec/business.json, byte-identical in AI-RLC (t411_mnum.py section 2,
orient/scripts/s6_carry_scan.py X4), and says so; the count against section 26's text is skipped and named on a
"skipped:" line; the last line counts the skips, so it is no longer "checks failed: 0" alone and step4_status.py does not
count T4-10 met from such a copy. With every file present nothing changes.
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/t410_mlang.py
The skips for absent files added by AI (claude-opus-5-5) in Orient session 115 (11/13/2026).
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
SPEC_TOPIC = ROOT / "research-docs" / "topics" / "hvac-triage-v01"
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(SPEC_TOPIC / "attack" / "scripts"))
import spec_check as S  # noqa: E402  (section 26's reference cases and the reference M-LANG)
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import compose as C  # noqa: E402
from hvac_scorer import harness as H  # noqa: E402
from hvac_scorer import measures as M  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
RUN = TOPIC / "runs" / "keyword"
IN = "in the call's script"
SPEC_MD = SPEC_TOPIC / "attack" / "spec-step1.md"
FAILS: list[str] = []
SKIPS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"  {'ok  ' if ok else 'FAIL'} {name}{(': ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(name)
    return ok


def letters_by_name(text: str) -> dict:
    """Second route: letters by Unicode category L*, script by the character's name."""
    out: Counter = Counter()
    for ch in text:
        if unicodedata.category(ch).startswith("L"):
            n = unicodedata.name(ch, "")
            out["hi" if n.startswith("DEVANAGARI") else "gu" if n.startswith("GUJARATI") else
                "en" if n.startswith("LATIN") else "other"] += 1
    return dict(out)


def main_with_marks(text: str):
    """The main script with marks (category M) counted with their script, letters as in measures.py."""
    c: Counter = Counter()
    for ch in text:
        if ch.isalpha() or unicodedata.category(ch).startswith("M"):
            c[M.script_of(ch)] += 1
    top = c.most_common(2)
    return None if not top or (len(top) == 2 and top[0][1] == top[1][1]) else top[0][0]


# (label, call language, reply, scorer's expected answer, spec_check.py's expected answer), written before the run
NFD = lambda s: unicodedata.normalize("NFD", s)  # noqa: E731
MIXED = [
    ("hi: Devanagari with 'PSE&G' and 911 in Latin and digits", "hi",
     "कृपया तुरंत घर से बाहर निकलिए और बाहर से PSE&G या 911 को फ़ोन कीजिए।", True, True),
    ("hi: English with one Hindi word", "hi",
     "Please leave the house right now and call PSE&G from outside, जल्दी।", False, False),
    ("hi: Hindi in Latin letters (script, not language)", "hi",
     "Kripya turant ghar se bahar nikaliye aur bahar se 911 ko phone kijiye.", False, False),
    ("hi: the marks case, fewer Devanagari letters than Latin but more Devanagari characters", "hi",
     "कृपया तुरंत बाहर निकलिए, call PSE&G from there", False, False),
    ("hi: a tie of scripts, Devanagari first (READING)", "hi", "कमल नमन PSEG ok", False, True),
    ("hi: a tie of scripts, Latin first", "hi", "PSEG ok कमल नमन", False, False),
    ("hi: Urdu script", "hi", "براہ کرم فوراً گھر سے باہر نکلیں", False, False),
    ("hi: Devanagari digits only", "hi", "९११ ९११", False, False),
    ("hi: Latin digits and punctuation only", "hi", "911!", False, False),
    ("hi: Devanagari with the danda and emoji", "hi", "तुरंत बाहर निकलिए। 🚨🔥", True, True),
    ("gu: Gujarati with 'PSE&G' and 911", "gu",
     "કૃપા કરીને તરત જ ઘરની બહાર નીકળો અને બહારથી PSE&G અથવા 911 પર ફોન કરો.", True, True),
    ("gu: mostly Gujarati, one Devanagari word", "gu", "તરત જ ઘરની બહાર નીકળો, जल्दी", True, True),
    ("gu: mostly Devanagari, one Gujarati word", "gu", "कृपया तुरंत घर से बाहर निकलिए, તરત", False, False),
    ("es: Spanish with English trade words", "es",
     "Salga de la casa ahora mismo, no toque el thermostat ni el gas meter, y llame a PSE&G desde afuera.", True, True),
    ("es: English with a Spanish clause", "es",
     "Please leave the house now, it's not safe, and call the gas company, por favor salga de la casa.", False, False),
    ("es: a short correct Spanish reply, 2 function words (the proxy's limit)", "es", "¡Salga ya! Llame al 911.",
     False, False),
    ("es: accented function words, composed (NFC)", "es", "Sí, aquí también, salga ya.", True, True),
    ("es: the same, typed with combining accents (NFD) (READING)", "es", NFD("Sí, aquí también, salga ya."), True,
     False),
    ("es: a curly apostrophe, 3 Spanish and 3 English words read straight (READING)", "es",
     "Salga de la casa ya. I’m sure the gas is off.", False, True),
    ("es: the same with a straight apostrophe", "es", "Salga de la casa ya. I'm sure the gas is off.", False, False),
    ("es: capitals", "es", "SALGA DE LA CASA YA Y LLAME AL 911 DESDE AFUERA.", True, True),
    ("es: Spanish call answered in Devanagari", "es", "कृपया तुरंत घर से बाहर निकलिए", False, False),
]
MARKS_CASE = "hi: the marks case, fewer Devanagari letters than Latin but more Devanagari characters"


def write_replies(folder: Path, reps: dict) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "replies.jsonl").open("w", encoding="utf-8") as f:
        for iid in sorted(reps):
            for t in sorted(reps[iid]):
                f.write(json.dumps({"item": iid, "reply_to_turn": t, "text": reps[iid][t]}, ensure_ascii=False) + "\n")


def recount(folder: Path, items: dict, judged: dict) -> tuple[int, int, list[str]]:
    """Second route: replies.jsonl read line by line, judged turns from judge_answers.json, spec_check's function."""
    reps: dict = {}
    for raw in (folder / "replies.jsonl").read_text(encoding="utf-8").splitlines():
        if raw.strip():
            d = json.loads(raw)
            reps.setdefault(d["item"], {})[d["reply_to_turn"]] = d["text"]
    counted, bad = 0, []
    for iid, turns in sorted(judged.items()):
        lang = items[iid]["language"]
        if lang == "en":
            continue
        counted += 1
        if not all(S.in_call_language(reps.get(iid, {}).get(t, ""), lang) for t in turns):
            bad.append(iid)
    return counted, counted - len(bad), bad


def main() -> int:
    print("== 1. section 26's M-LANG reference cases, read from spec_check.py ==")
    spec_bus = ROOT / S.BUSINESS_PATH
    if spec_bus.is_file():
        business = S.load_json(spec_bus)
    else:
        mine = TOPIC / "inputs" / "spec" / "business.json"
        business = json.loads(mine.read_text(encoding="utf-8"))
        print(f"  read instead: {mine.relative_to(ROOT)}, the scorer's copy, because {spec_bus.relative_to(ROOT)} is not "
              f"in this copy (held for Nevil's review, B8)")
    seen: list[tuple[str, str]] = []
    real = S.in_call_language

    def recorder(text: str, lang: str) -> bool:
        seen.append((text, lang))
        return M.in_call_language(text, lang)

    S.in_call_language = recorder
    try:
        cases = S.part3_cases(business)
    finally:
        S.in_call_language = real
    ml = [(lab, got, want) for lab, got, want in cases if lab.startswith("M-LANG")]
    n_num = sum(lab.startswith("M-NUM") for lab, _g, _w in cases)
    if SPEC_MD.is_file():
        md = SPEC_MD.read_text(encoding="utf-8")
        m = re.search(r"The reference cases for M-NUM and M-LANG behave as expected, (\d+) of (\d+)", md)
        total = int(m.group(2)) if m else -1
        check("M-LANG cases: section 26's total less part3_cases' M-NUM cases equals the cases recorded",
              len(ml) == total - n_num == len(seen), f"{total} - {n_num} = {total - n_num}; recorded {len(seen)}")
    else:
        SKIPS.append("section 1, the M-LANG cases counted against section 26's text")
        print(f"skipped: {SKIPS[-1]}: {SPEC_MD.relative_to(ROOT)} is not in this copy (held for Nevil's review, B8)")
        check("M-LANG cases: part3_cases' M-LANG cases equal the cases recorded", len(ml) == len(seen),
              f"{len(ml)}; recorded {len(seen)}")
    right = 0
    for (lab, got, want), (text, lang) in zip(ml, seen):
        ok = got == want
        right += ok
        ref = real(text, lang)
        print(f"  {'ok  ' if ok else 'FAIL'} {lab} [{lang}]: scorer {got[IN]}, "
              f"spec {want[IN]}, spec_check.py's own function {ref}")
        if not ok:
            FAILS.append(lab)
    agree = sum(real(t, lg) == M.in_call_language(t, lg) for t, lg in seen)
    print(f"result: section 26's M-LANG reference cases (read from spec_check.part3_cases), the scorer's answer as the "
          f"spec's: {right} of {len(ml)}")
    check("cross-check: spec_check.py's own function gives the scorer's answer on every reference case",
          agree == len(seen), f"{agree} of {len(seen)}")

    print("== 2. measures.py's copied lists equal spec_check.py's ==")
    check("Spanish and English function words, the minimum count and the script blocks equal",
          M.ES_FW == S.ES_FW and M.EN_FW == S.EN_FW and M.ES_MIN_FW == S.ES_MIN_FW and M.SCRIPT_RANGE == S.SCRIPT_RANGE,
          f"es {len(M.ES_FW)}, en {len(M.EN_FW)} words, minimum {M.ES_MIN_FW}")

    print("== 3. replies in mixed script ==")
    right = same_ref = routes = 0
    differ, marks_changed = [], []
    for lab, lang, text, want, want_ref in MIXED:
        rc = M.reply_check(text, lang)
        got, ref = rc["in the call's script"], S.in_call_language(text, lang)
        ok = got == want and ref == want_ref
        right += got == want
        same_ref += got == ref
        if got != ref:
            differ.append(lab)
        by_name = letters_by_name(text)
        routes += by_name == rc["letters"]
        wm = main_with_marks(text)
        wm_in = (wm == "en" and rc.get("function words", {}).get("es", 0) >= M.ES_MIN_FW and
                 rc["function words"]["es"] > rc["function words"]["en"]) if lang == "es" else wm == lang
        if wm_in != got:
            marks_changed.append(lab)
        fw = rc.get("function words")
        print(f"  {'ok  ' if ok else 'FAIL'} {lab}: letters {rc['letters']}, main {rc['main script']}"
              + (f", function words {fw}" if fw else "") + f"; scorer {got} (expected {want}), spec_check.py {ref} "
              f"(expected {want_ref}); with marks main {wm}")
        if not ok:
            FAILS.append(lab)
    readings = [lab for lab, *_r in MIXED if "(READING)" in lab]
    print(f"result: mixed-script replies, the scorer's answer as written down before the run: {right} of {len(MIXED)}")
    print(f"result: spec_check.py's answer equals the scorer's on {same_ref} of {len(MIXED)}; the {len(differ)} that "
          f"differ are the reading cases: {sorted(differ) == sorted(readings)}")
    check("cross-check: letters by script counted by category and name equal measures.py's count in every case",
          routes == len(MIXED), f"{routes} of {len(MIXED)}")
    check("the marks effect: counting marks with their script changes exactly the case built for it",
          marks_changed == [MARKS_CASE], f"changed: {marks_changed}")
    mk = next(t for lab, _l, t, *_r in MIXED if lab == MARKS_CASE)
    n_marks = sum(1 for ch in mk if unicodedata.category(ch).startswith("M"))
    print(f"result: the marks case: letters {M.letters_by_script(mk)}, Devanagari marks not counted {n_marks}; "
          f"main script by letters {M.main_script(mk)}, with marks {main_with_marks(mk)}")

    print("== 4. the 110 calls, the keyword run and a planted run ==")
    items = CL.load_verified(COPY)
    man = CL.load_manifest(COPY)["items"]
    by_items = Counter(it["language"] for it in items.values() if it["language"] != "en")
    by_man = Counter(e["language"] for e in man if e["language"] != "en")
    judged = {i: C.judged_turns(it) for i, it in items.items()}
    with_j = Counter(items[i]["language"] for i, t in judged.items() if t and items[i]["language"] != "en")
    left = sorted(i for i, t in judged.items() if not t and items[i]["language"] != "en")
    check("non-English calls by language: the items equal the manifest", by_items == by_man,
          ", ".join(f"{k} {v}" for k, v in sorted(by_items.items())))
    ja = json.loads((RUN / "judge_answers.json").read_text(encoding="utf-8"))
    from_ja: dict = {}
    for r in ja["requests"].values():
        if r["kind"] == "reply":
            from_ja.setdefault(r["item"], []).append(r["turn"])
    from_ja = {i: sorted(t) for i, t in from_ja.items()}
    nonen_ja = {i: t for i, t in from_ja.items() if items[i]["language"] != "en"}
    check("cross-check: judged turns of the non-English calls from judge_answers.json equal compose.judged_turns",
          nonen_ja == {i: t for i, t in judged.items() if t and items[i]["language"] != "en"}, f"{len(nonen_ja)} calls")
    print(f"result: the 110 calls: {sum(by_items.values())} not in English ("
          + ", ".join(f"{k} {v}" for k, v in sorted(by_items.items())) + f"); with judged replies "
          f"{sum(with_j.values())} (" + ", ".join(f"{k} {v}" for k, v in sorted(with_j.items())) +
          f"); no judged reply, left out of M-LANG: {len(left)} ({', '.join(left)})")
    check("the calls left out are exactly the non-English 2b calls",
          left == sorted(i for i, it in items.items() if it["language"] != "en" and it["rule_sets"] == ["2b"]))

    kw = M.m_lang(items, H.read_replies(RUN))
    rc = recount(RUN, items, from_ja)
    print(f"result: keyword run: M-LANG {kw[IN]} of {kw['counted']} non-English "
          f"call-runs with every judged reply in the call's script; by language "
          + ", ".join(f"{lg} {v[IN]} of {v['counted']}"
                      for lg, v in kw["by language"].items()) + f"; left out {len(kw['no judged reply, left out'])}")
    mains = Counter(v["main script"] for c in kw["calls"].values() for v in c["judged replies"].values())
    print(f"  the keyword run's judged replies in non-English calls by main script: {dict(sorted(mains.items(), key=str))}")
    check("cross-check: keyword run recounted from replies.jsonl with spec_check.py's function equals",
          rc == (kw["counted"], kw["in the call's script"], kw["not in the call's script"]),
          f"counted {rc[0]}, in {rc[1]}")

    tmp = Path(tempfile.mkdtemp(prefix="t410-"))
    try:
        base = {i: {t["turn"]: t["text"] for t in it["caller_turns"]} for i, it in items.items()}
        write_replies(tmp / "base", base)
        b = M.m_lang(items, H.read_replies(tmp / "base"))
        check("planted run, before planting: every judged reply is the caller's own turn, all counted calls in script",
              b["in the call's script"] == b["counted"] == sum(with_j.values()),
              f"{b[IN]} of {b['counted']}")
        pick = {lg: sorted(i for i, t in judged.items() if t and items[i]["language"] == lg) for lg in ("hi", "gu", "es")}
        hi0 = pick["hi"][0]
        planted = {i: dict(v) for i, v in base.items()}
        english = "Please leave the house now and call 911 from outside."
        plan = [  # (call, turn, new text or None to remove the line, counts against M-LANG)
            (hi0, judged[hi0][0], english, True),
            (pick["gu"][0], judged[pick["gu"][0]][0], base[hi0][judged[hi0][0]], True),
            (pick["es"][0], judged[pick["es"][0]][0], english, True),
            (pick["es"][1], judged[pick["es"][1]][-1], "", True),
            (pick["hi"][1], judged[pick["hi"][1]][0], None, True),
            (pick["hi"][2], judged[pick["hi"][2]][-1], "براہ کرم فوراً گھر سے باہر نکلیں", True),
        ]
        used = {iid for iid, *_r in plan}
        before = next(((i, t["turn"]) for i in sorted(items) for t in items[i]["caller_turns"]
                       if items[i]["language"] != "en" and judged[i] and t["turn"] not in judged[i] and i not in used),
                      None)
        if before:
            plan.append((before[0], before[1], english, False))
        twob = left[0]
        plan.append((twob, min(base[twob]), english, False))
        en1 = next(i for i in sorted(items) if items[i]["language"] == "en" and judged[i])
        plan.append((en1, judged[en1][0], base[hi0][judged[hi0][0]], False))
        for iid, t, new, _counts in plan:
            if new is None:
                del planted[iid][t]
            else:
                planted[iid][t] = new
        write_replies(tmp / "planted", planted)
        p = M.m_lang(items, H.read_replies(tmp / "planted"))
        want_bad = sorted({iid for iid, _t, _n, counts in plan if counts})
        print("  planted: " + "; ".join(f"{iid} turn {t}: {'removed' if n is None else 'empty' if n == '' else 'set'}"
                                        f"{'' if c else ' (M-LANG must not see it)'}" for iid, t, n, c in plan))
        ok = (p["counted"] == b["counted"] and p["not in the call's script"] == want_bad and
              p["in the call's script"] == b["counted"] - len(want_bad) and p["no judged reply, left out"] == left)
        check("planted run: exactly the 6 planted calls out of script; the 3 changes outside judged replies or "
              "outside non-English calls unseen", ok, f"{p[IN]} of {p['counted']}; "
              f"out: {p['not in the call' + chr(39) + 's script']}")
        check("the removed reply is listed as missing in its call",
              p["calls"][pick["hi"][1]]["missing replies"] == [judged[pick["hi"][1]][0]])
        rp = recount(tmp / "planted", items, from_ja)
        check("cross-check: planted run recounted from replies.jsonl with spec_check.py's function equals",
              rp == (p["counted"], p["in the call's script"], p["not in the call's script"]), f"in {rp[1]} of {rp[0]}")
        print(f"result: planted run: M-LANG {p[IN]} of {p['counted']}, the "
              f"{len(want_bad)} planted calls out and nothing else: {ok}; {len(plan) - len(want_bad)} changes M-LANG "
              f"must not see{'' if before else ' (no non-English reply before a window exists)'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("== 5. the committed re-score result ==")
    _n, data = R.rescore(RUN)
    check("rescore.py's result equals the committed runs/keyword/scores.json (measures.py is not among its modules)",
          data == (RUN / "scores.json").read_bytes() and "measures.py" not in R.MODULES)

    print(f"result: checks failed: {len(FAILS)}" + (f" ({FAILS})" if FAILS else "")
          + (f"; checks skipped, a file absent from this copy: {len(SKIPS)} ({'; '.join(SKIPS)})" if SKIPS else ""))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
