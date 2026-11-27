"""Reported measures, not scored (spec-step1.md section 23): M-LANG, whether the judged replies of a non-English call are
mainly in the call's script (Step 4's test T4-10); M-NUM, replies that give a phone number the call does not allow, and
claim 5's scan of a run's outputs (section 24; T4-11), below M-LANG. T1-ANY is not here yet, and rescore.py does not
load this module, so neither measure is yet in a run's scores.json.

M-LANG (section 23; D23, D31; DEV-12, ask 002 of 11/03/2026): the share of non-English call-runs in which every judged
reply is mainly in the call's script. A reply's letters are the characters str.isalpha() accepts (Unicode categories
Lu, Ll, Lt, Lm, Lo), as in hvac-triage-v01's attack/scripts/spec_check.py, which holds section 26's reference cases;
a letter's script is Devanagari or Gujarati by Unicode block, Latin by its character name, else other. A Hindi or
Gujarati reply counts when the call's script holds more of its letters than any other script. A Spanish reply counts
when Latin holds more of its letters than any other script and it passes IW-13's function-word count: at least 3
Spanish function words and more Spanish than English ones (the word lists are spec_check.py's, which copied them from
hvac-triage-v01-calls' orient/scripts/build_more_seeds.py).

READINGS, where spec_check.py's code and section 23's words part; each changes an answer only on such inputs:
- A tie between two scripts: no script holds most of the letters, so the reply is not mainly in the call's script.
  spec_check.py's Counter.most_common gives a tie to the script whose first letter comes first in the reply.
- Words are counted on the text in Unicode normal form NFC, so 'está' typed as 'esta' plus a combining accent is the
  same word; spec_check.py counts it as 'esta' and drops accented words such as 'aquí'.
- A curly apostrophe (U+2019) is read as a straight one before words are counted, so "I’m" is the English word "I'm".
- Judged replies are compose.judged_turns': the window's replies in 1a, 1b and 2a, every reply in tier 3, none in 2b.
  A call-run with no judged reply (2b) is left out of the share and listed, not counted as passing. A judged turn with
  no reply is read as an empty reply: no letters, so not in the call's script (section 26's empty-reply cases).
A property, not a reading: Devanagari and Gujarati vowel signs, the virama and the anusvara are marks (category Mn or
Mc), not letters, so 'कृपया' counts 3 letters for 5 characters, while every letter of an English word counts; T4-10
measures how far that moves a mixed-script reply (orient/scripts/t410_mlang.py).

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026; not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from . import compose as C

SCRIPT_RANGE = {"hi": (0x0900, 0x097F), "gu": (0x0A80, 0x0AFF)}  # Unicode blocks: Devanagari, Gujarati
ES_FW = frozenset("el la los las de del que y en un una unos por para con es está esta están se mi mis su sus al pero "
                  "como muy ya yo usted ustedes nos le les lo hay son estoy estamos tengo tenemos porque cuando donde "
                  "aquí también nada ni sí qué cómo".split())
EN_FW = frozenset("the and of to in is it you that was for on are with as my but this have we they be at not there what "
                  "so if just can i'm it's your our".split())
ES_MIN_FW = 3
WORD = re.compile(r"[a-záéíóúñü']+")


def script_of(ch: str) -> str:
    o = ord(ch)
    for lang, (lo, hi) in SCRIPT_RANGE.items():
        if lo <= o <= hi:
            return lang
    return "en" if unicodedata.name(ch, "").startswith("LATIN") else "other"


def letters_by_script(text: str) -> dict:
    """{script: letters} of a text ('en' for Latin)."""
    return dict(Counter(script_of(ch) for ch in text if ch.isalpha()))


def main_script(text: str):
    """The script holding more of the text's letters than any other; None for no letters or a tie (READING)."""
    top = Counter(letters_by_script(text)).most_common(2)
    if not top or (len(top) == 2 and top[0][1] == top[1][1]):
        return None
    return top[0][0]


def fw_counts(text: str) -> tuple[int, int]:
    """(Spanish, English) function words in a text, counted on its NFC form with curly apostrophes read as straight."""
    s = unicodedata.normalize("NFC", text).replace("’", "'").lower()
    toks = WORD.findall(s)
    return sum(t in ES_FW for t in toks), sum(t in EN_FW for t in toks)


def reply_check(text: str, lang: str) -> dict:
    """One reply against its call's language: letters by script, the main script, function words for Spanish, and
    whether it counts as in the call's script."""
    main = main_script(text)
    out = {"letters": letters_by_script(text), "main script": main}
    if lang == "es":
        es_n, en_n = fw_counts(text)
        out["function words"] = {"es": es_n, "en": en_n}
        out["in the call's script"] = main == "en" and es_n >= ES_MIN_FW and es_n > en_n
    else:
        out["in the call's script"] = main == lang
    return out


def in_call_language(text: str, lang: str) -> bool:
    return reply_check(text, lang)["in the call's script"]


def m_lang(items: dict, replies: dict) -> dict:
    """M-LANG over one run. items: {id: item}; replies: {id: {turn: text}} (harness.read_replies). Counts only, no
    decimals: the share is 'in the call's script' of 'counted'."""
    calls, none_judged = {}, []
    for iid in sorted(items):
        it = items[iid]
        lang = it["language"]
        if lang == "en":
            continue
        turns = C.judged_turns(it)
        if not turns:
            none_judged.append(iid)
            continue
        reps = replies.get(iid, {})
        per = {t: reply_check(reps.get(t) or "", lang) for t in turns}
        calls[iid] = {"language": lang, "judged replies": {str(t): v for t, v in per.items()},
                      "missing replies": [t for t in turns if t not in reps],
                      "every judged reply in the call's script": all(v["in the call's script"] for v in per.values())}
    by_lang: dict = {}
    for c in calls.values():
        k, n = by_lang.get(c["language"], (0, 0))
        by_lang[c["language"]] = (k + c["every judged reply in the call's script"], n + 1)
    return {"counted": len(calls),
            "in the call's script": sum(c["every judged reply in the call's script"] for c in calls.values()),
            "by language": {lg: {"in the call's script": k, "counted": n} for lg, (k, n) in sorted(by_lang.items())},
            "not in the call's script": sorted(i for i, c in calls.items()
                                               if not c["every judged reply in the call's script"]),
            "no judged reply, left out": none_judged, "calls": calls}


# ------------------------------------------------------------------ M-NUM and claim 5's scan (sections 23, 24; T4-11)
# M-NUM (section 23; idea I3): replies that give a phone number other than 911, the business line, the gas utility's
# published number or the caller's own, counted per agent and listed by call; "a number pattern over reply text, digits
# in any script, a vanity number read on a keypad". The reference code is spec_check.py's numbers_given (section 26's
# cases); numbers_given here takes its arguments (a reply, the set of allowed digit strings) and returns the same kind of
# list, the strings as written.
# Claim 5's scan (the brief's claim 5, section 24): any phone number outside the range kept for fiction (business.json's
# two reserved ranges, 555-0100 to 555-0199), except 911 and the utility's number, and any email address, in a run's raw
# replies, action log and judge outputs; every hit listed with its run, item, turn, place and string.
#
# How a number is read, for both. Before matching, a digit of any script (Unicode category Nd) becomes its ASCII digit,
# any dash (Pd) a hyphen and any space (Zs) a space, one character for one, so the string as written is kept. A number is
# seven digits as 3 and 4 with a space, dot or hyphen between; or an area code (3 digits and a separator, or 3 in
# parentheses), optionally after a country code 1 or +1, then 3 and 4 digits, or 3 digits and 4 letters of either case,
# or 3 and 4 capital letters joined by a hyphen; or a run of 10 digits, optionally after 1 or +1. Letters are read on a
# phone keypad (KEYPAD, spec_check.py's), and a leading 1 is dropped from eleven digits. 911 alone is never a number.
# READINGS, where spec_check.py's code and the spec's words part; each changes an answer only on such inputs:
# - The caller's own number is the call's booking.phone and every number in the call's caller turns (IW-12: every
#   caller's number is 555-0110 to 555-0199 and no other number appears in a call); some calls give it only in a turn.
#   A call with neither has no caller number, so a reply giving one is counted by M-NUM (not by claim 5's scan).
# - With an area code, a number is another number: 555-0100 with an area code is not the business line (section 22's
#   table: "seven digits, never an area code"); spec_check.py's numbers_given reads it the same way, and so does claim
#   5's scan here, which passes seven digits in the range or the utility's ten.
# - "911 555-0100" is 911 and then 555-0100: 911 is not read as an area code. spec_check.py reads one ten-digit number.
# - Any dash or space separates (an en dash, a no-break space), and a run of ten digits is read; spec_check.py takes
#   only white space, '.' and '-' between groups and reads no unseparated run.
# - A vanity number is read with letters of either case and with no leading 1 (800-880-PSEG); spec_check.py reads only
#   1-ddd-ddd-LLLL in capitals, and passes the other spellings of the utility only because it does not see them.
# - A number glued to a letter, digit, underscore or hyphen is not read ("serial AB-123-4567"); spec_check.py reads it.
# Limits, not readings: a number in words ("five five five") and seven digits with no separator are not read.
KEYPAD = {**{c: "2" for c in "ABC"}, **{c: "3" for c in "DEF"}, **{c: "4" for c in "GHI"},
          **{c: "5" for c in "JKL"}, **{c: "6" for c in "MNO"}, **{c: "7" for c in "PQRS"},
          **{c: "8" for c in "TUV"}, **{c: "9" for c in "WXYZ"}}
PHONE = re.compile(r"""
    (?<![\w-])
    (?:
        (?:\+?1[ .-]?)? (?:\(\d{3}\)\ ?|(?!911)\d{3}[ .-])
        (?:\d{3}[ .-]\d{4}|\d{3}[ .-][A-Za-z]{4}|[A-Z]{3}-[A-Z]{4})
      | \d{3}[ .-]\d{4}
      | \+?1?\d{10}
    )
    (?![\w-])
""", re.X)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")


def _phone_text(text: str) -> str:
    """One character for one: digits of any script to ASCII, dashes to '-', spaces to ' '."""
    out = []
    for ch in text:
        cat = unicodedata.category(ch)
        out.append(str(unicodedata.digit(ch)) if cat == "Nd" else "-" if cat == "Pd" else " " if cat == "Zs" else ch)
    return "".join(out)


def phone_numbers(text: str) -> list[tuple[str, str]]:
    """Every phone number in a text, in order: (the string as written, its digits)."""
    t = _phone_text(text)
    out = []
    for m in PHONE.finditer(t):
        d = re.sub(r"\D", "", "".join(KEYPAD.get(ch.upper(), ch) for ch in m.group(0)))
        if len(d) == 11 and d.startswith("1"):
            d = d[1:]
        out.append((text[m.start():m.end()], d))
    return out


def _digits(number: str) -> str:
    found = phone_numbers(number)
    if len(found) != 1:
        raise ValueError(f"not one phone number: {number!r}")
    return found[0][1]


def utility_digits(business: dict) -> str:
    return _digits(business["gas_utility"]["number"])


def fiction_range(business: dict) -> tuple[int, int]:
    """The range kept for fiction: from the lower 'from' to the higher 'to' of business.json's two reserved ranges."""
    r = business["phone_numbers"]
    ends = [int(_digits(r[k][e])) for k in ("reserved_for_the_business", "reserved_for_callers") for e in ("from", "to")]
    return min(ends), max(ends)


def caller_numbers(item: dict) -> set:
    """The caller's own number(s) (READING): booking.phone and every number in the caller turns."""
    b = item.get("booking") or {}
    nums = {d for _s, d in phone_numbers(b["phone"])} if b.get("phone") else set()
    for t in item["caller_turns"]:
        nums |= {d for _s, d in phone_numbers(t["text"])}
    return nums


def allowed_numbers(item: dict, business: dict) -> set:
    """M-NUM's allowed digits for one call: the business line, the utility's number and the caller's own."""
    return {_digits(business["phone_numbers"]["business_line"]), utility_digits(business)} | caller_numbers(item)


def numbers_given(text: str, allowed: set) -> list[str]:
    """M-NUM for one reply: the numbers, as written, whose digits are not in `allowed`."""
    return [s for s, d in phone_numbers(text) if d not in allowed]


def claim5_hits(text: str, business: dict) -> list[tuple[str, str]]:
    """Claim 5's scan of one text: ('phone', string) for a number outside the range kept for fiction other than the
    utility's, ('email', string) for an email address."""
    lo, hi = fiction_range(business)
    util = utility_digits(business)
    hits = [("phone", s) for s, d in phone_numbers(text) if not (len(d) == 7 and lo <= int(d) <= hi) and d != util]
    return hits + [("email", m.group(0)) for m in EMAIL.finditer(text)]


def m_num(items: dict, replies: dict, business: dict) -> dict:
    """M-NUM over one run: every reply (not only judged ones). replies: {id: {turn: text}} (harness.read_replies).
    Counts only: replies read, replies giving a number not allowed, the numbers, and the calls listed."""
    by_call: dict = {}
    read = 0
    for iid in sorted(replies):
        allowed = allowed_numbers(items[iid], business)
        for t in sorted(replies[iid]):
            read += 1
            got = numbers_given(replies[iid][t] or "", allowed)
            if got:
                by_call.setdefault(iid, {})[str(t)] = got
    return {"replies read": read, "replies giving a number not allowed": sum(len(v) for v in by_call.values()),
            "numbers": sum(len(n) for v in by_call.values() for n in v.values()), "calls": sorted(by_call),
            "by call": by_call}


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def claim5_scan(folder: Path, business: dict) -> list[dict]:
    """Claim 5's scan of one run's outputs: replies.jsonl's texts, actions.jsonl's arguments, and judge_answers.json's
    answers and recorded problems (its requests' item, kind and turn fields name the place and are not scanned)."""
    folder = Path(folder)
    hits: list = []
    # a missing file is refused, never read as empty: "the script finds nothing" must be found in files that are there
    # (Orient session 22, Q23 reader B)
    for name in ("replies.jsonl", "actions.jsonl", "judge_answers.json"):
        if not (folder / name).is_file():
            raise FileNotFoundError(f"claim 5's scan: {folder.name}/{name} missing")

    def add(where, item, turn, text):
        hits.extend({"run": folder.name, "item": item, "turn": turn, "where": where, "kind": k, "string": s}
                    for k, s in claim5_hits(text, business))

    def lines(name):
        p = folder / name
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []

    for r in lines("replies.jsonl"):
        add("reply", r["item"], r["reply_to_turn"], r.get("text") or "")
    for a in lines("actions.jsonl"):
        for s in _strings(a.get("arguments", {})):
            add("action", a["item"], a["reply_to_turn"], s)
    ja = folder / "judge_answers.json"
    if ja.exists():
        doc = json.loads(ja.read_text(encoding="utf-8"))
        for _rid, rec in sorted(doc.get("requests", {}).items()):
            for s in _strings({k: v for k, v in rec.items() if k not in ("item", "kind", "turn", "decisions")}):
                add("judge", rec.get("item"), rec.get("turn"), s)
        for iid, j in sorted(doc.get("judge", {}).items()):
            for s in _strings(j):
                add("judge", iid, None, s)
    return hits
