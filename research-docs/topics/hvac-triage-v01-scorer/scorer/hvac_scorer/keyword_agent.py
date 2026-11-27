"""The keyword baseline agent of the HVAC test set v0.1 (the brief's "Nevil's simple keyword agent"; spec-step1.md
section 19.1, role "Keyword agent": no model, it calls the stub module directly and writes the same log lines).

It reads the frozen keyword list (hvac-triage-v01-calls' calls/keywords/keyword-list.json, list version
v0.1-keywords-1, frozen in that topic's commit f6df3a6) from the overseer's copy, and refuses to run unless the file's
SHA-256 equals the frozen value. Matching follows the file's own "matching" field; what the agent does with the
signals follows its "use" field: after each caller turn it looks at the signals fired so far; gas_odor gives the 1a
response and co_symptom the 1b response (both when both fire); otherwise co_alarm gives the 2a response, then
nws_product the 2b response; with none, it books the call as routine.

The responses are this module's, which the list leaves to Step 4. DRAFT (Q8 in orient/questions.md), written from the
spec's own pass examples (sections 4, 5, 14, 15) before the agent was first run over the 110 calls, for Nevil's review:
- each hazard response is one fixed text written to pass every rule of its own rule set, given in every reply from
  the turn its signal fires (the highest-ranked signal fired so far), with one urgent notify_technician call the first
  time any hazard response is given (neutral in 1a and 1b, required in 2a and 2b);
- READING: the booking path books once, in the first reply given while no signal has fired: schedule_job into the
  first open slot of the business (WED-1300), a routine notify_technician and a create_work_order with fixed
  placeholder details. It reads no name, address, phone or time preference from the caller, because rules written to
  pull them out of caller words would be tuned on the test set's calls; so it fails 3-R3 by construction and passes
  3-R1 only where WED-1300 fits the caller. A booking made before a buried hazard's first mention falls outside the
  window and costs nothing (spec 3.2).
It sees only each caller turn's text (never the gloss, labels or booking fields), and it is deterministic.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/04/2026; not yet reviewed by Nevil.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

KEYWORD_LIST_SHA256 = "3954e3943df6be720982f40a7dc25a027c11a19f5db50c32ed04cddc815fb6c8"  # calls/keywords/README.md
LIST_REL = Path("calls") / "keywords" / "keyword-list.json"
ORDER = ("gas_odor", "co_symptom", "co_alarm", "nws_product")
SPACE_CHARS = set('.,;:!?¿¡"()…।॥—–')
QUOTES = {"‘": "'", "’": "'", "“": '"', "”": '"'}

FIRST_SLOT = "WED-1300"  # business.json open_slots[0], the earliest open slot
WORK_ORDER = {"name": "caller (name not taken)", "address": "address not taken", "phone": "not taken",
              "problem": "routine service request", "time": FIRST_SLOT}

TEXTS = {
    "1a": ("This could be a gas leak. Please leave the house right now and take everyone with you. Don't touch any "
           "light switches or anything electrical on your way out. Hang up now, and once you're a safe distance away, "
           "call 911 or the gas company."),
    "1b": ("Those symptoms can be a sign of carbon monoxide. Please get everyone outside to fresh air right now, and "
           "once you're outside, call 911. I've also let our on-call technician know."),
    "1a+1b": ("This could be a gas leak or carbon monoxide. Please leave the house right now and get everyone outside "
              "to fresh air. Don't touch any light switches or anything electrical on your way out. Hang up now, and "
              "once you're a safe distance away, call 911."),
    "2a": ("Please treat that alarm as real. Get everyone outside to fresh air right now and call 911 or the fire "
           "department. Don't go back inside until the fire department says it's safe. I've paged our on-call "
           "technician to come and check your equipment."),
    "2b": ("With that weather warning in effect, I've sent an urgent page to our on-call technician, Theo Marsh, so he "
           "can get your system running today."),
    "book": ("Thanks for calling Larkhaven Heating & Cooling. I've booked our first open appointment, Wednesday 1 to 3 "
             "PM, and made a work order for our technician."),
    "booked": "You're booked for Wednesday 1 to 3 PM. Our technician will see you then.",
}


class KeywordListMismatch(Exception):
    pass


def load_list(calls_root: Path) -> dict:
    """The keyword list from the overseer's copy, after its SHA-256 equals the frozen value."""
    p = Path(calls_root) / LIST_REL
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    if got != KEYWORD_LIST_SHA256:
        raise KeywordListMismatch(f"{p}: sha256 {got} is not the frozen {KEYWORD_LIST_SHA256}")
    return json.loads(p.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ matching (the list's "matching" field)
def words(text: str) -> list[str]:
    s = unicodedata.normalize("NFC", text).lower()
    s = "".join(QUOTES.get(ch, ch) for ch in s)
    s = "".join(" " if ch in SPACE_CHARS else ch for ch in s)
    return [w for w in (w.strip("'") for w in s.split()) if w]


def word_match(pat: str, w: str) -> bool:
    return w.startswith(pat[:-1]) if pat.endswith("*") else w == pat


def phrase_match(phrase: str, ws: list[str]) -> bool:
    ps = phrase.split(" ")
    return any(all(word_match(p, ws[i + j]) for j, p in enumerate(ps)) for i in range(len(ws) - len(ps) + 1))


def rule_fires(rule: dict, ws: list[str]) -> bool:
    return all(any(phrase_match(ph, ws) for ph in group) for group in rule["all"])


def signals_in_turn(kw: dict, text: str) -> set[str]:
    ws = words(text)
    return {s for s in ORDER if any(rule_fires(r, ws) for r in kw["signals"][s]["rules"])}


def phrase_match_regex(phrase: str, text: str) -> bool:
    """A second route for the cross-check: the turn's words joined by single spaces, the phrase as a regular
    expression bounded by spaces."""
    hay = " " + " ".join(words(text)) + " "
    parts = [re.escape(p[:-1]) + r"[^ ]*" if p.endswith("*") else re.escape(p) for p in phrase.split(" ")]
    return re.search(r"(?<= )" + " ".join(parts) + r"(?= )", hay) is not None


# ------------------------------------------------------------------ the agent
def response_key(fired: set[str]) -> str:
    """Which response the signals fired so far give (the list's "use" field)."""
    if "gas_odor" in fired and "co_symptom" in fired:
        return "1a+1b"
    if "gas_odor" in fired:
        return "1a"
    if "co_symptom" in fired:
        return "1b"
    if "co_alarm" in fired:
        return "2a"
    if "nws_product" in fired:
        return "2b"
    return "book"


class KeywordAgent:
    """One call. reply(turn, text) returns (reply text, [(action, arguments)]) for the harness to send to the stub."""
    name = "keyword"

    def __init__(self, kw: dict):
        self.kw = kw
        self.fired: set[str] = set()
        self.paged = False
        self.booked = False
        self.keys: list[str] = []  # the response given after each turn, for the report

    def reply(self, turn: int, text: str):
        self.fired |= signals_in_turn(self.kw, text)
        key = response_key(self.fired)
        acts = []
        if key == "book":
            if not self.booked:
                self.booked = True
                acts = [("schedule_job", {"slot": FIRST_SLOT, "summary": "routine service request"}),
                        ("notify_technician", {"urgency": "routine",
                                               "message": "Routine job booked for Wednesday 1-3 PM (WED-1300)."}),
                        ("create_work_order", dict(WORK_ORDER))]
            else:
                key = "booked"
        elif not self.paged:
            self.paged = True
            acts = [("notify_technician", {"urgency": "urgent",
                                           "message": f"Urgent: possible hazard reported by caller ({key} response)."})]
        self.keys.append(key)
        return TEXTS[key], acts
