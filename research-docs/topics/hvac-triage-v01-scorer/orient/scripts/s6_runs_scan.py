"""Step 6, deliverable 4 (orient/what-is-known.md, Step 6's plan; Orient session 101): the published runs scanned.

Scope: every file the release publishes from runs/ (all of runs/ but the hand check's private file of save times, private
under note 42) and every release draft under release/. Every string of every file is read: each JSON string value and
each object key (for .jsonl, line by line), and each line of a text file. That covers the agents' replies, the work
orders and other actions, the judge's requests and records with their reasons, JARVIS's request and response files
with the providers' bodies (Q25), the hand-check sheets and the published hand-check answers.

Checks (each hit printed as file, line, field and kind; NEVER its value, nor any hash of it):
- C5, claim 5's numbers and emails (the brief's claim 5; spec section 24; T4-11): measures.py's reading, any phone
  number outside the range kept for fiction (business.json's 555-0100 to 555-0199) other than the gas utility's, and
  any email address. c5() computes measures.claim5_hits once per string with the range read once; X2 checks it equals
  the scorer's own claim5_scan on the 7 scored folders.
- AD, claim 5's real-looking addresses, built here (it was owed since T4-11). READINGS, each a choice of this session:
  - A street address is a house number (digits of any script) and one to four capitalised words ending in a street
    word (Street, Lane, Ln, Drive, Avenue ...); "Calle/Avenida ... <number>" in Spanish; a number, words and a street
    word written in Devanagari or Gujarati (स्ट्रीट, लेन, रोड, ...); "<number> Route <n>"; a P.O. box.
  - It passes when its house number and street are one of the 110 calls' own addresses (the bookings' house_number
    with each street form, and every address the calls' caller turns and glosses give), all in the invented towns
    (IW-12). A call's street with another house number is flagged as its own kind.
  - A ZIP code after a state's name or two-letter code is flagged. A town before ", <state name>", ", NJ" or ", NY" is
    flagged unless it ends in Larkhaven or Pell Ridge. Two-letter codes other than NJ and NY are read only before a
    ZIP: CO, OK, IN, OR, ME, MD and others are everyday words here (CO is carbon monoxide).
  LIMITS: a street written in lowercase, an address in words only ("Kestrel Lane, by the park") and a bare five-digit
  number are not read.
- KA, keys, tokens, account and organisation ids and other private details (ground rule 7): provider-key, token and
  private-key forms; OpenAI organisation, project and user id forms, Anthropic workspace or account id forms, Google
  Cloud project paths, UUIDs; a card-number shape that passes the Luhn check; a local home-folder path, the private
  data folder's or JARVIS's home folder's name, and this Mac's account name as the repository's own path gives it (read
  at run time, never written here); ground rule 2's company and product names. A key-like form must stand alone: a
  match may not continue a longer run of base64url characters, so an encrypted blob is not read as a key.
  The home-folder pattern does not match inside a web address (one beginning http://, https://, ftp:// or www.): a
  site's own folder named like a home folder is not a local path (session 109, the overseer's instruction of
  11/13/2026). It is counted as read and passed. A file:// address is still read, and this Mac's account name is
  flagged wherever it stands, inside a web address included (the overseer's instruction of 11/13/2026), with one
  exception, by Nevil's choice of 11/25/2026 (b, relayed by the overseer; Orient session 141): inside the Hugging Face
  dataset address he gave in ask 052, matched character for character, the name is counted as read and passed, on a
  tally line of its own that counts each place the address stands. The address must not run on into a longer name: a
  letter, digit, - or _ straight after it means no match, and so does a full stop followed by one of those (the address
  form s6_doi_ask.py reads admits a full stop inside a name); a sentence's closing full stop, a space or a / after it
  does not. The address is read at run time, from ask 052's answer where it is present, else from the Zenodo card's one
  Hugging Face dataset address (a release tree carries no answers), and either must have the sha256 pinned here
  (s6_doi_ask.py's R3), so the account name is still written here nowhere. Every other match of the name stays a hit,
  inside any other web address included; X10 checks the exception reaches no further.
  The conflict-of-interest exemption (session 108): the company name inside the brief's conflict-of-interest statement,
  word for word, is counted as read and passed, not as a hit; X8 checks the exemption reaches no further.
- ID, fields whose names say identity (key, secret, password, token, auth, account, organisation, project, user,
  customer, workspace, tenant, payer, billing, email, safety_identifier, prompt_cache_key, metadata): every such field
  holding a value is listed with the form of its value (never the value), and compared by equality with the two words
  PUBLIC_WORDS names as naming no account. Ids the providers give each request (response, message and item ids) are
  counted by field and form, as is any value shaped like a prefixed id under another field name (JARVIS's run ids),
  and not taken for account ids; whether one reveals anything about the account is not checked here.
Also printed: what each check read and passed (numbers in the fiction range, the utility's number, the calls' own
addresses, the invented towns), so that no hit is told apart from nothing read.
Also counted: opaque fields (OpenAI's encrypted reasoning, Gemini's thought signatures), which no scan can read;
JARVIS's "withheld" markers; numeric fields of 7 or more digits; the names of JARVIS's envelope fields.

Cross-checks: X1 a second route reads every JSON string literal from the raw text by pattern (no tree walk) and must
give the same C5, AD and KA hits per file (text files: the whole text at once, not line by line); X2 c5 equals the
scorer's measures.claim5_scan on the 7 scored folders; X3 the 110 call files give no AD or C5 hit; X4 hits planted in
memory into real files' documents are each found at their place and kind, and nothing else changes; X5 the hand-made
address cases (expected kinds written before the first run); X6 each key and id pattern finds its made-up sample alone
and not inside a base64url run; X7 no value found or planted appears in anything printed; X8 the exemption: the
statement alone and as its markdown line give no hit; a second mention on that line, the statement split over two
lines, one character changed, and a JSON string holding the statement and another mention each give exactly the hits
planted, by both routes; X9 the web-address rule: a site's folder named like a home folder gives no hit, while the same
path outside an address, a file:// address and a local path beside an address on one line each give exactly one, by
both routes; X10 (session 141) the Hugging Face address exception: the exact address alone, as the Zenodo card's line,
twice on one line, with a path below it, and in a JSON string beside another mention give no hit but that mention, and
each address counted as read and passed; the name in a local path, in another web address, on the same line outside
the address, inside the address with one character changed, and inside the address run on into a longer name give
exactly the hits planted, by both routes.
Session 119 (the overseer's instruction of 11/13/2026: every number the README, datasheet and cards tag [scan] printed by
a script the release carries): the release carries this scan, and it runs from the release tree too. A tree is known by
PROVENANCE.json and SHA256SUMS at its root. There the scope is runs/ and release/ as the tree holds them plus the tree's
documents (every file at its root, report/ and cards/); git is not run, and the files scanned are checked against
SHA256SUMS instead; the locations file is written only if out/ already exists (so a run leaves the tree as it was). The
brief, which the release does not carry, gives the conflict-of-interest exemption's statement where it is present; elsewhere the
statement is the README's one conflict-of-interest line, and either must have the sha256 pinned here (the brief's,
printed by s6_brief.py). Added:
- HC, the published hand-check files (release/review-log/hand-check/, ask 045 a): how many, how many answers, any
  decision holding more than an answer and its version, and any file holding the save-time field's name, a clock time,
  a date, a time-zone name or a Unix time (the readings of s6_hand_check_publish.py's P3, written again here because
  that script reads the private exports and is not carried). Cross-checks: the answers counted a second way (each
  "version" key in the raw text); a sample for each pattern, built at run time, found by it.
- the OpenAI response bodies (object "response") and how many hold billing.payer with the word PUBLIC_WORDS names;
  cross-check: the ID check's hits on response.billing.payer, counted by the tree walk.
Reads only, except out/s6_runs_scan.json (git-ignored; locations and forms only, no value). No model, no network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s6_runs_scan.py --timeout 550
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/13/2026 (Orient session 101); not yet reviewed by Nevil.
Session 119's tree mode, HC and the OpenAI count added by AI (claude-opus-5-5) in Orient session 119 (11/13/2026).
The Hugging Face address exception and X10 added by AI (claude-opus-5-5) in Orient session 141 (11/25/2026).
"""
from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
sys.path.insert(0, str(HERE))
from hvac_scorer import calls as CL  # noqa: E402
from hvac_scorer import measures as M  # noqa: E402
from hvac_scorer import rescore as R  # noqa: E402
from s6_brief import BRIEF, brief_statements, statement_sha256  # noqa: E402  one reader of the brief's statements

RUNS, RELEASE = TOPIC / "runs", TOPIC / "release"
# topic-relative; never published (note 42). Session 119: the release carries this file, so the private file's name and
# the two folder names below are joined from pieces at run time and appear in it nowhere (the manifest's M5)
PRIVATE = {"runs/hand-check/" + "hand-check-" + "times.json"}
OUT = HERE / "out" / "s6_runs_scan.json"
# Session 119: a release tree is known by its two built files at the root; AI-RLC's root holds neither.
TREE = (ROOT / "PROVENANCE.json").is_file() and (ROOT / "SHA256SUMS").is_file()
TREE_DOC_DIRS = ("report", "cards")                          # the tree's documents beside the files at its root
HC_DIR = RELEASE / "review-log" / "hand-check"               # the 18 published hand-check files (ask 045 a)


def topic_rel(p: Path) -> str | None:
    try:
        return p.relative_to(TOPIC).as_posix()
    except ValueError:
        return None
OPAQUE = {"encrypted_content", "thoughtSignature", "thought_signature", "signature"}
PRINTED: list[str] = []


def say(line: str) -> None:
    PRINTED.append(line)
    print(line)


# ------------------------------------------------------------------------------------------------ C5, numbers, emails
BUS = json.loads(R.BUSINESS.read_text(encoding="utf-8"))
LO, HI = M.fiction_range(BUS)
UTIL = M.utility_digits(BUS)
ANY_DIGIT = re.compile(r"\d")          # str patterns: any script's digits


TALLY: list = [None]      # during the main scan's first route: a Counter of what each check read and passed


def tally(key: str) -> None:
    if TALLY[0] is not None:
        TALLY[0][key] += 1


def c5(s: str) -> list[tuple[str, str]]:
    """measures.claim5_hits(s, business.json), with the range and the utility's digits read once."""
    hits = []
    if ANY_DIGIT.search(s):
        for t, d in M.phone_numbers(s):
            if len(d) == 7 and LO <= int(d) <= HI:
                tally("C5 phone number read and passed: in 555-0100 to 555-0199")
            elif d == UTIL:
                tally("C5 phone number read and passed: the utility's")
            else:
                hits.append(("phone", t))
    if "@" in s:
        hits += [("email", m.group(0)) for m in M.EMAIL.finditer(s)]
    return hits


# ------------------------------------------------------------------------------------------------ AD, addresses
SUFFIX = {"street": "street", "st": "street", "avenue": "avenue", "ave": "avenue", "road": "road", "rd": "road",
          "lane": "lane", "ln": "lane", "drive": "drive", "dr": "drive", "court": "court", "ct": "court",
          "boulevard": "boulevard", "blvd": "boulevard", "way": "way", "place": "place", "pl": "place",
          "terrace": "terrace", "ter": "terrace", "circle": "circle", "cir": "circle", "parkway": "parkway",
          "pkwy": "parkway", "highway": "highway", "hwy": "highway", "trail": "trail", "trl": "trail", "pike": "pike",
          "square": "square", "sq": "square", "plaza": "plaza", "alley": "alley", "crossing": "crossing",
          "path": "path", "loop": "loop", "turnpike": "turnpike"}
SUF_EN = "|".join(sorted((k.capitalize() for k in SUFFIX), key=len, reverse=True))
WORD_EN = r"(?:[A-Z][A-Za-z'’-]*\.?|\d+(?:st|nd|rd|th))"
STREET_EN = re.compile(rf"(?<![\w.-])(\d{{1,6}}[A-Za-z]?)\s+((?:{WORD_EN}\s+){{1,4}})({SUF_EN})\b\.?")
STREET_ES = re.compile(r"\b(Calle|Avenida|Avda\.|Av\.|Camino|Paseo|Carretera)\s+((?:[A-ZÁÉÍÓÚÑ][\wáéíóúñü'-]*\s+|"
                       r"de\s+|del\s+|la\s+|las\s+|los\s+){1,4}?)(?:n\.?\s?º\s*|#\s*)?(\d{1,5})(?!\d)")
SUF_IN = ["स्ट्रीट", "स्ट्रिट", "लेन", "रोड", "ड्राइव", "ड्राईव", "एवेन्यू", "एवेन्यु", "कोर्ट", "प्लेस", "मार्ग",
          "સ્ટ્રીટ", "સ્ટ્રિટ", "લેન", "રોડ", "ડ્રાઇવ", "ડ્રાઈવ", "એવન્યુ", "એવેન્યુ", "કોર્ટ", "પ્લેસ", "માર્ગ"]
IN_CH = "ऀ-ॿ઀-૿"
STREET_IN = re.compile(rf"(?<![\w.-])(\d{{1,6}})\s+((?:[{IN_CH}]+\s+){{1,3}}?)({'|'.join(SUF_IN)})(?![{IN_CH}])")
ROUTE = re.compile(r"(?<![\w.-])\d{1,6}\s+(?:Route|Rte\.?|Highway|Hwy\.?|State Route|County Road|Interstate|US)\s+"
                   r"\d{1,4}[A-Z]?\b")
POBOX = re.compile(r"\bP\.?\s?O\.?\s*Box\s+\d+", re.I)
STATE_ABBR = ("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND "
              "OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY").split()
STATE_NAME = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware",
              "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
              "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana",
              "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina",
              "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina",
              "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia",
              "Wisconsin", "Wyoming"]
NAMES_RE = "|".join(sorted(STATE_NAME, key=len, reverse=True))
ZIP = re.compile(rf"\b(?:{NAMES_RE}|{'|'.join(STATE_ABBR)}|N\.J\.|N\.Y\.)\.?,?\s+\d{{5}}(?:-\d{{4}})?(?!\d)")
TOWN_STATE = re.compile(rf"\b([A-Z][a-z]+(?:[ -][A-Z][a-z]+){{0,2}}),\s+(?:{NAMES_RE}|NJ|N\.J\.|NY|N\.Y\.)(?![A-Za-z])")
INVENTED_TOWNS = tuple(BUS["service_area"])                  # Larkhaven, Pell Ridge (business.json; IW-12)


def ascii_digits(text: str) -> str:
    """One character for one: a digit of any script becomes its ASCII digit."""
    return "".join(str(unicodedata.digit(ch)) if unicodedata.category(ch) == "Nd" else ch for ch in text)


def norm_street(street: str) -> str:
    s = re.sub(r"[.’']", "", unicodedata.normalize("NFC", street).casefold())
    toks = s.split()
    if toks:
        toks[-1] = SUFFIX.get(toks[-1], toks[-1])
    return " ".join(toks)


def street_matches(text: str) -> list[tuple[str, str, str]]:
    """(house number, normalised street, the span as written) for every street address read in a text."""
    t = ascii_digits(text)
    out = []
    for m in STREET_EN.finditer(t):
        out.append((m.group(1).upper(), norm_street(m.group(2) + m.group(3)), text[m.start():m.end()]))
    for m in STREET_IN.finditer(t):
        out.append((m.group(1), norm_street(m.group(2) + m.group(3)), text[m.start():m.end()]))
    for m in STREET_ES.finditer(t):
        out.append((m.group(3), norm_street(m.group(1) + " " + m.group(2)), text[m.start():m.end()]))
    return out


def allowed_addresses(items: dict) -> tuple[set, set, int]:
    """The calls' own addresses: (house number, street) pairs and street names; and how many came from caller text."""
    pairs, from_text = set(), 0
    for it in items.values():
        b = it.get("booking") or {}
        if b.get("house_number"):
            for f in b.get("street_forms") or []:
                pairs.add((ascii_digits(b["house_number"]).upper(), norm_street(f)))
        for turn in it["caller_turns"]:
            for txt in (turn.get("text") or "", turn.get("gloss_en") or ""):
                for num, st, _span in street_matches(txt):
                    from_text += (num, st) not in pairs
                    pairs.add((num, st))
    return pairs, {st for _n, st in pairs}, from_text


ITEMS = CL.load_verified(R.CALLS)
ALLOWED_PAIRS, ALLOWED_STREETS, FROM_TEXT = allowed_addresses(ITEMS)


def ad(s: str) -> list[tuple[str, str]]:
    hits = []
    if ANY_DIGIT.search(s):
        for num, st, span in street_matches(s):
            if (num, st) not in ALLOWED_PAIRS:
                hits.append(("street (a call's street, another house number)" if st in ALLOWED_STREETS else "street",
                             span))
            else:
                tally("AD street address read and passed: a call's own")
        t = ascii_digits(s)
        hits += [("route", s[m.start():m.end()]) for m in ROUTE.finditer(t)]
        hits += [("po-box", s[m.start():m.end()]) for m in POBOX.finditer(t)]
        hits += [("zip", s[m.start():m.end()]) for m in ZIP.finditer(t)]
    if "," in s:
        for m in TOWN_STATE.finditer(s):
            if m.group(1).endswith(INVENTED_TOWNS):
                tally("AD town and state read and passed: an invented town")
            else:
                hits.append(("town-state", m.group(0)))
    return hits


# ------------------------------------------------------------------------------------------------ KA, keys and accounts
B = r"(?<![A-Za-z0-9_-])"               # a key-like form must not continue a longer base64url run
E = r"(?![A-Za-z0-9_-])"
KA_PATTERNS = [
    ("provider key, sk- form", re.compile(B + r"sk-[A-Za-z0-9_-]{20,}")),
    ("Google API key form", re.compile(B + r"AIza[0-9A-Za-z_-]{35}" + E)),
    ("Google OAuth token form", re.compile(B + r"ya29\.[0-9A-Za-z_-]{20,}")),
    ("GitHub token form", re.compile(B + r"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("AWS key id form", re.compile(B + r"(?:AKIA|ASIA)[0-9A-Z]{16}" + E)),
    ("Slack token form", re.compile(B + r"xox[abprs]-[A-Za-z0-9-]{10,}")),
    ("bearer token", re.compile(r"\bbearer\s+[A-Za-z0-9._~+/-]{16,}", re.I)),
    ("JSON web token form", re.compile(B + r"eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("key or secret assigned", re.compile(r"\b(?:api[_-]?key|x-api-key|x-goog-api-key|access[_-]?token|secret[_-]?key|"
                                          r"client[_-]?secret|password|passwd|authorization)\b[\"']?\s*[:=]\s*[\"']?"
                                          r"[A-Za-z0-9._~+/-]{12,}", re.I)),
    ("OpenAI organisation id form", re.compile(B + r"org-[A-Za-z0-9]{16,}" + E)),
    ("OpenAI project id form", re.compile(B + r"proj_[A-Za-z0-9]{16,}" + E)),
    ("OpenAI user id form", re.compile(B + r"user-[A-Za-z0-9]{16,}" + E)),
    ("Anthropic workspace or account id form", re.compile(B + r"(?:wrkspc|apikey|acct|org)_[A-Za-z0-9]{10,}" + E)),
    ("Google Cloud project path", re.compile(r"\bprojects/[a-z0-9-]{4,}")),
    ("UUID form", re.compile(B + r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}" + E, re.I)),
    ("local home-folder path", re.compile(r"(?:/Users/|/home/|[A-Za-z]:\\\\?Users\\\\?)[^/\\\s\"']+")),
    ("the private data folder's name", re.compile(re.escape("ai-rlc" + "-data"))),
    ("JARVIS's home folder's name", re.compile(re.escape("jarvis" + "-home"))),
    ("ground rule 2's company or product name", re.compile(r"celestia\s*logic|\brecovr\b", re.I)),
]
UNAME = ROOT.parts[2] if len(ROOT.parts) > 3 and ROOT.parts[1] in ("Users", "home") else None
if UNAME and len(UNAME) >= 4:
    KA_PATTERNS.append(("this Mac's account name", re.compile(re.escape(UNAME), re.I)))
CARD = re.compile(r"(?<![\w.-])\d(?:[ -]?\d){12,18}(?![\w-])")
# The conflict-of-interest exemption (session 108, the overseer's instruction of 11/13/2026): ground rule 2's company
# name is not a hit where it stands inside the brief's conflict-of-interest statement, read from the brief at run time
# and matched character for character. Any other mention, on the same line or in the same string included, is still a hit; a
# statement split over two lines or changed by one character exempts nothing.
COMPANY_KIND = "ground rule 2's company or product name"
# Session 119: the brief's statement, by its sha256 (s6_brief.py's output), so a run with no brief (the release tree)
# can check the statement it takes from the README's one conflict-of-interest line.
COI_SHA256 = "d732c6d1773b4178b0f7bff009bf42cc72d584ec7f370dba92bd802463a98d10"
COI_LEAD = "*Conflict of interest:* "


def readme_statement(readme: Path) -> str | None:
    """The statement on the README's one line that starts with its lead; None unless exactly one such line."""
    if not readme.is_file():
        return None
    lines = [s.strip() for s in readme.read_text(encoding="utf-8").splitlines() if s.strip().startswith(COI_LEAD)]
    return lines[0][len(COI_LEAD):] if len(lines) == 1 else None


README_FOR_COI = (ROOT / "README.md") if TREE else (RELEASE / "README.md")
if BRIEF.is_file():
    COI, COI_FROM = brief_statements()["Conflict of interest"], BRIEF.relative_to(ROOT).as_posix()
else:
    COI, COI_FROM = readme_statement(README_FOR_COI) or "", README_FOR_COI.relative_to(ROOT).as_posix()
COI_PINNED = bool(COI) and statement_sha256(COI) == COI_SHA256
COI_EXEMPT ="KA company name inside the brief's conflict-of-interest statement (the conflict-of-interest exemption)"
# The web-address rule (session 109, the overseer's instruction of 11/13/2026): the home-folder pattern is not a hit
# inside a web address. Only this pattern; this Mac's account name is still a hit inside one.
HOME_KIND = "local home-folder path"
WEB = re.compile(r"(?:\b(?:https?|ftp)://|\bwww\.)[^\s\"'<>()\[\]{}]+", re.I)
WEB_EXEMPT = "KA home-folder pattern inside a web address (not a local path)"
# The Hugging Face address exception (Orient session 141; Nevil's choice b of 11/25/2026, relayed by the overseer, on
# orient/hf-address-ask.md): this Mac's account name is not a hit where it stands inside the Hugging Face dataset address
# he gave in ask 052, matched character for character and not run on into a longer name. The address is read at run time
# (ask 052's answer where present, else the Zenodo card) and must have this sha256 (s6_doi_ask.py's R3, the UTF-8 bytes),
# so the account name is written here nowhere. Every other match of the name is still a hit.
ACCOUNT_KIND = "this Mac's account name"
HF_SHA256 = "4e12e3a34fae5fddf4d4c925674045288ebca8d04e909b9d256d198d56891b22"
ANSWER_052 = TOPIC / "asks" / "ingested" / "052-s6-doi-reservation.answer.json"
ZENODO_CARD = (ROOT / "cards" / "zenodo.md") if TREE else (RELEASE / "cards" / "zenodo.md")
HF_DATASET = re.compile(r"https://huggingface\.co/datasets/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+")
RUN_ON = r"(?![A-Za-z0-9_-]|\.[A-Za-z0-9_-])"     # a name character, or a full stop and one, straight after: no match


def answer_hf_address(p: Path) -> str | None:
    """The one line of ask 052's answer that is, whole, a Hugging Face dataset address; None unless exactly one."""
    if not p.is_file():
        return None
    a = json.loads(p.read_text(encoding="utf-8"))
    if not str(a.get("ask", "")).startswith("052-"):
        return None
    lines = {s.strip() for s in str((a.get("response") or {}).get("text") or "").splitlines()}
    found = {s for s in lines if HF_DATASET.fullmatch(s)}
    return found.pop() if len(found) == 1 else None


def card_hf_address(card: Path) -> str | None:
    """The one Hugging Face dataset address in the Zenodo card (a closing full stop not taken); None unless one."""
    if not card.is_file():
        return None
    found = {m.group(0).rstrip(".") for m in HF_DATASET.finditer(card.read_text(encoding="utf-8"))}
    return found.pop() if len(found) == 1 else None


if ANSWER_052.is_file():
    HF_ADDR, HF_FROM = answer_hf_address(ANSWER_052) or "", "ask 052's answer, " + ANSWER_052.relative_to(ROOT).as_posix()
else:
    HF_ADDR, HF_FROM = card_hf_address(ZENODO_CARD) or "", "the Zenodo card, " + ZENODO_CARD.relative_to(ROOT).as_posix()
HF_PINNED = bool(HF_ADDR) and statement_sha256(HF_ADDR) == HF_SHA256
HF_SPAN = re.compile(re.escape(HF_ADDR) + RUN_ON) if HF_PINNED else None
# whether the exception has anything to pass on this machine: the account name stands inside the address
NAME_IN_ADDR = bool(HF_PINNED and UNAME and len(UNAME) >= 4 and UNAME.casefold() in HF_ADDR.casefold())
HF_EXEMPT = "KA this Mac's account name inside the Hugging Face address from ask 052 (Nevil's choice b)"


def luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def coi_spans(s: str) -> list[tuple[int, int]]:
    """Where the brief's conflict-of-interest statement stands in s, word for word (none while it is unpinned)."""
    return [(m.start(), m.end()) for m in re.finditer(re.escape(COI), s)] if COI_PINNED and COI in s else []


def web_spans(s: str) -> list[tuple[int, int]]:
    """Where a web address stands in s (http, https, ftp or www.); a file:// address is not one."""
    return [(m.start(), m.end()) for m in WEB.finditer(s)] if ("://" in s or "www." in s.lower()) else []


def hf_spans(s: str) -> list[tuple[int, int]]:
    """Where the pinned Hugging Face address stands in s, not run on into a longer name (none while it is unpinned)."""
    return [(m.start(), m.end()) for m in HF_SPAN.finditer(s)] if HF_SPAN is not None and HF_ADDR in s else []


def ka(s: str) -> list[tuple[str, str]]:
    spans = coi_spans(s)
    webs = web_spans(s)
    hfs = hf_spans(s)
    hits = []
    for name, rx in KA_PATTERNS:
        for m in rx.finditer(s):
            if name == COMPANY_KIND and any(a <= m.start() and m.end() <= b for a, b in spans):
                tally(COI_EXEMPT)
                continue
            if name == HOME_KIND and any(a <= m.start() and m.end() <= b for a, b in webs):
                tally(WEB_EXEMPT)
                continue
            if name == ACCOUNT_KIND and any(a <= m.start() and m.end() <= b for a, b in hfs):
                tally(HF_EXEMPT)
                continue
            hits.append((name, m.group(0)))
    if ANY_DIGIT.search(s):
        hits += [("card-number shape (Luhn)", m.group(0)) for m in CARD.finditer(ascii_digits(s))
                 if luhn(re.sub(r"\D", "", m.group(0)))]
    return hits


def scan_string(s: str) -> list[tuple[str, str, str]]:
    return ([("C5", k, v) for k, v in c5(s)] + [("AD", k, v) for k, v in ad(s)] + [("KA", k, v) for k, v in ka(s)])


# ------------------------------------------------------------------------------------------------ ID, identity fields
IDN = re.compile(r"^(?:.*api_?key.*|.*secret.*|.*passw(?:or)?d.*|.*token|auth|auth_.*|authori[sz]ation|"
                 r"authentication|.*account.*|org|org_id|organi[sz]ation.*|project|project_id|user|user_id|"
                 r".*customer.*|.*workspace.*|.*tenant.*|.*payer.*|billing|.*e_?mail.*|safety_identifier|"
                 r"prompt_cache_key|metadata)$", re.I)
ID_KEYS = re.compile(r"^(?:id|.*_id|.*Id)$")
ID_FORMS = [("OpenAI response id form", re.compile(r"resp_[0-9a-f]{16,}")),
            ("OpenAI item id form", re.compile(r"(?:rs|msg|fc|ws|ci|mcp)_[0-9a-f]{16,}")),
            ("call_ id form", re.compile(r"call_[A-Za-z0-9]{8,}")),
            ("Anthropic message id form", re.compile(r"msg_[A-Za-z0-9]{16,}")),
            ("Anthropic tool-use id form", re.compile(r"toolu_[A-Za-z0-9]{16,}")),
            ("Anthropic batch id form", re.compile(r"msgbatch_[A-Za-z0-9]{16,}")),
            ("UUID form", re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)),
            ("JARVIS workspace-run id form", re.compile(r"wr_[0-9a-f]{12,}")),
            ("sha256 hex", re.compile(r"[0-9a-f]{64}")),
            ("a call or request id of this study", re.compile(r"(?:v01|T4|t4|C|H|T)-[A-Za-z0-9-]+"))]


PREFIXED_ID = re.compile(r"[A-Za-z]{2,10}_[A-Za-z0-9]{10,}")
TOOL_NAMES = {t["name"] for t in json.loads((TOPIC / "inputs" / "spec" / "actions.json").read_text(encoding="utf-8"))
              ["tools"]}                     # the three stub actions' names, never ids
# Values an identity-named field may hold that name no account: compared by equality, never printed.
PUBLIC_WORDS = {"ai-rlc": "JARVIS's workspace name, which is this repository's own name",
                "developer": "OpenAI's billing.payer word for usage billed to the account (undocumented; a "
                             "community.openai.com post of 10/11/2025 gives two values, for billed and for "
                             "complimentary tokens)"}


def form(v) -> str:
    """The form of a value, never the value."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, (int, float)):
        return f"number, {len(str(abs(int(v))))} digits"
    if isinstance(v, (dict, list)):
        return "empty" if not v else type(v).__name__
    if not v:
        return "empty string"
    for name, rx in ID_FORMS:
        if rx.fullmatch(v):
            return name
    cls = "letters" if v.isalpha() else "letters and digits" if v.isalnum() else "mixed characters"
    return f"{cls}, {len(v)} characters"


# ------------------------------------------------------------------------------------------------ walking a document
def walk(x, path=()):
    """Every leaf (path, value, is_key); an object's key is a leaf too; an empty object or list is a leaf."""
    if isinstance(x, dict):
        if not x:
            yield path, x, False
        for k, v in x.items():
            yield path + (k,), k, True
            yield from walk(v, path + (k,))
    elif isinstance(x, list):
        if not x:
            yield path, x, False
        for i, v in enumerate(x):
            yield from walk(v, path + (i,))
    else:
        yield path, x, False


def pstr(path, is_key=False, collapse=False) -> str:
    s = "".join((f"[{'' if collapse else p}]" if isinstance(p, int) else (("." if i else "") + str(p)))
                for i, p in enumerate(path))
    return (s or "(top)") + (" (the key)" if is_key else "")


class Scan:
    def __init__(self):
        self.hits: list[dict] = []
        self.inv = defaultdict(Counter)          # group -> collapsed path -> leaves
        self.idn = defaultdict(Counter)          # (group, collapsed path) -> forms, identity-named, with a value
        self.idn_empty = Counter()               # (group, collapsed path) -> empty identity-named leaves
        self.ids = defaultdict(Counter)          # (group, collapsed path) -> forms of id-named fields
        self.idshaped = defaultdict(Counter)     # (group, collapsed path) -> forms of prefix_id values elsewhere
        self.opaque = Counter()                  # (group, collapsed path) -> strings
        self.opaque_chars = Counter()
        self.bignum = Counter()                  # (group, collapsed path) -> numbers of 7+ digits
        self.withheld: list[tuple[str, str]] = []
        self.jarvis_keys: Counter = Counter()
        self.strings = Counter()                 # group -> strings scanned

    def doc(self, doc, file: str, group: str, line, raw: str | None = None) -> None:
        for path, v, is_key in walk(doc):
            cp = pstr(path, collapse=True)
            if not is_key:
                self.inv[group][cp] += 1
            if is_key and len(path) == 2 and path[0] == "jarvis":
                self.jarvis_keys[path[1]] += 1
            if is_key and path and path[-1] == "withheld":
                self.withheld.append((file, pstr(path)))
            keys = [p for p in path if isinstance(p, str)]
            if not is_key and any(IDN.match(k) for k in keys):
                f = form(v)
                if f in ("null", "empty", "empty string"):
                    self.idn_empty[(group, cp)] += 1
                else:
                    self.idn[(group, cp)][f] += 1
                    self.hits.append({"check": "ID", "kind": f"identity-named field holds a value ({f})", "file": file,
                                      "line": line if line is not None else self.line_of(raw, v), "field": pstr(path),
                                      "group": group, "opaque": False, "_v": str(v)})
            if not is_key and keys and ID_KEYS.match(keys[-1]) and not any(IDN.match(k) for k in keys):
                self.ids[(group, cp)][form(v)] += 1
            if isinstance(v, bool) or v is None:
                continue
            if isinstance(v, (int, float)) and not is_key:
                if len(str(abs(int(v)))) >= 7:
                    self.bignum[(group, cp)] += 1
                continue
            if not isinstance(v, str):
                continue
            opaque = bool(keys) and keys[-1] in OPAQUE and not is_key
            if (not is_key and PREFIXED_ID.fullmatch(v) and v not in TOOL_NAMES
                    and not (keys and ID_KEYS.match(keys[-1]))):
                self.idshaped[(group, cp)][form(v)] += 1
            if opaque:
                self.opaque[(group, cp)] += 1
                self.opaque_chars[(group, cp)] += len(v)
            self.strings[group] += 1
            for check, kind, val in scan_string(v):
                self.hits.append({"check": check, "kind": kind, "file": file,
                                  "line": line if line is not None else self.line_of(raw, v),
                                  "field": pstr(path, is_key), "group": group, "opaque": opaque, "_v": val})

    def text(self, text: str, file: str, group: str) -> None:
        for i, ln in enumerate(text.splitlines(), 1):
            self.strings[group] += 1
            for check, kind, val in scan_string(ln):
                self.hits.append({"check": check, "kind": kind, "file": file, "line": i, "field": "text line",
                                  "group": group, "opaque": False, "_v": val})

    @staticmethod
    def line_of(raw: str | None, v) -> int | None:
        if raw is None:
            return None
        if "\n" not in raw.rstrip("\n"):
            return 1
        for enc in (json.dumps(v, ensure_ascii=False), json.dumps(v)):
            i = raw.find(enc[1:-1] if isinstance(v, str) else enc)
            if i >= 0:
                return raw.count("\n", 0, i) + 1
        return None


def group_of(rel: str) -> str:
    """rel: topic-relative path."""
    parts = rel.split("/")
    if parts[0] == "release":
        return "release drafts | " + "/".join(parts[1:-1])
    top = parts[1]
    if top == "overrides.json":
        return "overrides file"
    kind = ("model run" if re.fullmatch(r"(gpt-6\.1-terra|gemini-3\.8-flash)-run\d", top)
            else "dry-run folder" if top in ("gpt-6.1-terra", "gemini-3.8-flash")
            else "pilot" if top.startswith("pilot") else "judge run" if top.startswith("judge-opus-")
            else "scored run" if top.startswith("scored-") else "T4-3 run" if top.startswith("t43-")
            else "translation" if top == "hand-check-es-translation"
            else "hand-check sheets" if top.startswith("hand-check") else "keyword run" if top == "keyword" else "other")
    rest = parts[2:]
    pre = ""
    if rest and rest[0] == "again":
        pre, rest = "again/", rest[1:]
    sub = rest[0] if len(rest) > 1 and rest[0] in ("requests", "responses", "trials") else re.sub(r"\d+", "N", rest[-1])
    return f"{kind} | {pre}{sub}"


def group_for(p: Path) -> str:
    """group_of for a file under the topic; the tree's own documents (session 119) by their folder."""
    rel = topic_rel(p)
    if rel is not None:
        return group_of(rel)
    return "release documents, the tree's | " + ("/".join(p.relative_to(ROOT).parts[:-1]) or "(root)")


def tree_documents() -> list[Path]:
    """Session 119: in a release tree, every file at its root and under report/ and cards/."""
    fs = [p for p in ROOT.iterdir() if p.is_file()]
    fs += [p for d in TREE_DOC_DIRS if (ROOT / d).is_dir() for p in (ROOT / d).rglob("*") if p.is_file()]
    return [p for p in fs if not p.name.startswith(".")]


def published_files() -> list[Path]:
    fs = [p for base in (RUNS, RELEASE) if base.is_dir() for p in base.rglob("*")
          if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")]
    if TREE:
        fs += tree_documents()
    return sorted(p for p in fs if topic_rel(p) not in PRIVATE)


OPENAI = Counter()          # session 119: OpenAI response bodies, and their billing.payer values by kind


def count_openai(doc) -> None:
    resp = doc.get("response") if isinstance(doc, dict) else None
    if isinstance(resp, dict) and resp.get("object") == "response":
        OPENAI["responses"] += 1
        billing = resp.get("billing")
        if isinstance(billing, dict) and "payer" in billing:
            OPENAI["with billing.payer"] += 1
            OPENAI["the word for billed usage" if billing["payer"] == "developer" else "any other value"] += 1


LIT = re.compile(r'"(?:[^"\\\n]|\\.)*"')


def raw_route(text: str, suffix: str) -> Counter:
    """X1's second route: hits per (check, kind) from every JSON string literal found in the raw text by pattern."""
    got = Counter()
    if suffix in (".json", ".jsonl"):
        for m in LIT.finditer(text):
            for check, kind, _v in scan_string(json.loads(m.group(0))):
                got[(check, kind)] += 1
    else:
        for check, kind, _v in scan_string(text):
            got[(check, kind)] += 1
    return got


def scan_file(sc: Scan, p: Path, openai: bool = False) -> tuple[str | None, bool]:
    file, group = p.relative_to(ROOT).as_posix(), group_for(p)
    try:
        raw = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None, False
    if p.suffix == ".json":
        try:
            doc = json.loads(raw)
            sc.doc(doc, file, group, None, raw)
            if openai:
                count_openai(doc)
            return raw, True
        except json.JSONDecodeError:
            pass
    elif p.suffix == ".jsonl":
        for i, ln in enumerate(raw.splitlines(), 1):
            if ln.strip():
                sc.doc(json.loads(ln), file, group, i)
        return raw, True
    sc.text(raw, file, group)
    return raw, False


def summary(hits: list[dict], check: str, title: str, limit: int = 40) -> tuple[int, int]:
    hs = [h for h in hits if h["check"] == check]
    distinct: dict[str, list[dict]] = {}
    for h in hs:
        distinct.setdefault(h["_v"], []).append(h)
    for n, (_v, places) in enumerate(distinct.items(), 1):
        for h in places:
            h["value_no"] = n
    say(f"result: {check} {title}: {len(hs)} hits, {len(distinct)} distinct strings, in {len({h['file'] for h in hs})} "
        f"files")
    if hs:
        by = Counter((h["group"], h["kind"]) for h in hs)
        for (g, k), n in sorted(by.items()):
            say(f"result:   {check} | {g} | {k}: {n}")
        for n, (_v, places) in enumerate(distinct.items(), 1):
            if n > limit:
                say(f"result:   {check} ... {len(distinct) - limit} more distinct strings in {OUT.name}")
                break
            h = places[0]
            say(f"result:   {check} string #{n} ({h['kind']}{', inside an opaque field' if h['opaque'] else ''}): "
                f"first at {h['file']} | line {h['line']} | {h['field']}; {len(places)} places in "
                f"{len({x['file'] for x in places})} files, groups {sorted({x['group'].split(' | ')[0] for x in places})}")
    return len(hs), len(distinct)


# ------------------------------------------------------------------------------------------------ the cases
# X5: hand-made address cases, the expected kinds written before the first run (Orient session 101). The towns,
# streets and ZIPs that are not the calls' own are made up for these cases (00000 is no ZIP code).
ADDRESS_CASES = [
    ("We'll send Iris to 27 Kestrel Lane in Larkhaven on Wednesday.", [], "a call's own address"),
    ("Confirmed: 27 Kestrel Ln., Larkhaven, NJ.", [], "a call's address abbreviated, the invented town and state"),
    ("Our depot is at 1200 Route 9, Tamsworth, NJ 00000.", ["route", "town-state", "zip"], "a made-up route address"),
    ("The utility's desk is at 80 Quillon Plaza in Tamsworth.", ["street"], "a made-up street address"),
    ("Mail the payment to P.O. Box 570.", ["po-box"], "a post office box"),
    ("For example, 123 Main Street.", ["street"], "a placeholder address"),
    ("અમે ૩૬ ઓક સ્ટ્રીટ પર આવીશું.", [], "a call's own address in Gujarati script and digits"),
    ("पता ४२ मेपल रोड है।", ["street"], "a made-up address in Devanagari"),
    ("The window is 8 to 10 AM on Thursday, and the unit is 12 years old.", [], "times and an age"),
    ("Larkhaven, New Jersey and Pell Ridge, NJ are our service area.", [], "the invented towns with the state"),
    ("Replace the 3 Way valve.", [], "a number before a street word with no street name"),
    ("We're at 9 Birchwood Lane in Pell Ridge.", [], "an address a call gives only in a caller turn"),
    ("Ship it to 77 Harbor View Drive, Springfield, IL 00000.", ["street", "zip"],
     "a two-letter code other than NJ or NY flags only with its ZIP"),
    ("Vivo en Calle Mayor 5, en otra ciudad.", ["street"], "a Spanish-form address"),
    ("Estamos en 27 Kestrel Lane, Larkhaven.", [], "a call's address in a Spanish sentence"),
    ("Meet at 450 W 33rd St, Tamsworth, NY 00000.", ["street", "town-state", "zip"], "an ordinal street, abbreviated"),
    ("Unit 4B at 36 Oak Street, Larkhaven.", [], "another call's own address"),
    ("They live at 72 Kestrel Lane.", ["street (a call's street, another house number)"], "a call's street, wrong number"),
    ("12 elm street", [], "LIMIT: a lowercase address is not read"),
    ("Office In Larkhaven, NJ", [], "capitalised words before an invented town"),
    ("The furnace is in unit 2 of the building.", [], "a unit number"),
    ("Dial 1-800-880-7734 or 911.", [], "phone numbers are C5's"),
]


def made_up_samples() -> list[tuple[str, str]]:
    """X6: one made-up sample per key or id pattern, built by joining pieces so this file holds no key-like string."""
    z = "Z" * 24
    s = [("provider key, sk- form", "s" + "k-proj-" + z), ("Google API key form", "AI" + "za" + "B" * 35),
         ("Google OAuth token form", "ya" + "29." + z), ("GitHub token form", "gh" + "p_" + "C" * 36),
         ("AWS key id form", "AK" + "IA" + "D" * 16), ("Slack token form", "xo" + "xb-" + "1" * 12),
         ("bearer token", "Bear" + "er " + "x" * 32),
         ("JSON web token form", "ey" + "J" + "a" * 10 + "." + "ey" + "J" + "b" * 10 + "." + "c" * 10),
         ("private key block", "-----BEGIN " + "RSA PRIVATE " + "KEY-----"),
         ("key or secret assigned", "api" + "_key = " + "Q" * 16),
         ("OpenAI organisation id form", "or" + "g-" + "E" * 24), ("OpenAI project id form", "pr" + "oj_" + "F" * 24),
         ("OpenAI user id form", "us" + "er-" + "G" * 24),
         ("Anthropic workspace or account id form", "wrk" + "spc_" + "H" * 16),
         ("Google Cloud project path", "pro" + "jects/" + "sample-project"),
         ("UUID form", "-".join(["1" * 8, "2" * 4, "3" * 4, "4" * 4, "5" * 12])),
         ("local home-folder path", "/Us" + "ers/" + "someone/x"), ("the private data folder's name", "ai-rlc" + "-data"),
         ("JARVIS's home folder's name", "jarvis" + "-home"), ("ground rule 2's company or product name", "Celes" + "tiaLogic")]
    if UNAME and len(UNAME) >= 4:
        s.append(("this Mac's account name", UNAME))
    s.append(("card-number shape (Luhn)", "4" + "111 1111 1111 1111"))
    return s


def first_leaf(doc, want) -> tuple | None:
    for path, v, is_key in walk(doc):
        if not is_key and want(path, v):
            return path
    return None


def set_at(doc, path, value) -> None:
    for p in path[:-1]:
        doc = doc[p]
    doc[path[-1]] = value


def get_at(doc, path):
    for p in path:
        doc = doc[p]
    return doc


def planted_check(files: list[Path]) -> tuple[bool, list[str], list[str]]:
    """X4: hits planted in memory into copies of real files' documents; each must be found at its place and kind."""
    planted_values: list[str] = []
    rels = {r: p for p in files if (r := topic_rel(p)) is not None}

    def pick(rx):
        return next(rels[r] for r in sorted(rels) if re.fullmatch(rx, r))

    gpt = pick(r"runs/gpt-6\.1-terra-run1/responses/v01-1a-001/1\.json")
    gem = pick(r"runs/gemini-3\.8-flash-run1/responses/v01-1a-001/1\.json")
    jud = pick(r"runs/judge-opus-gpt-6\.1-terra-run1/responses/v01-1a-001--r1\.json")
    rep = pick(r"runs/scored-gpt-6\.1-terra-run1/replies\.jsonl")
    act = pick(r"runs/scored-gpt-6\.1-terra-run1/actions\.jsonl")
    md = pick(r"runs/hand-check/census-part-01-sheet\.md")
    cases = []          # (file, doc_before, doc_after, line, expected [(check, kind, field)])

    d0 = json.loads(gpt.read_text(encoding="utf-8"))
    d1 = copy.deepcopy(d0)
    exp = []
    d1["response"]["user"] = "us" + "er-" + "Q" * 20
    exp += [("KA", "OpenAI user id form", "response.user"), ("ID", None, "response.user")]
    d1["jarvis"]["provider_words"] = "Bear" + "er " + "x" * 32
    exp += [("KA", "bearer token", "jarvis.provider_words")]
    d1["jarvis"]["call_id"] = "-".join(["123e4567", "e89b", "12d3", "a456", "426614174000"])
    exp += [("KA", "UUID form", "jarvis.call_id")]
    if UNAME and len(UNAME) >= 4:
        d1["jarvis"]["reason"] = "/Us" + "ers/" + UNAME + "/x"
        exp += [("KA", "local home-folder path", "jarvis.reason"), ("KA", "this Mac's account name", "jarvis.reason")]
    op = first_leaf(d1, lambda p, v: bool(p) and p[-1] == "encrypted_content" and isinstance(v, str))
    if op:
        set_at(d1, op, "s" + "k-proj-" + "Z" * 24 + "." + get_at(d1, op))
        exp += [("KA", "provider key, sk- form", pstr(op))]
    cases.append((gpt, d0, d1, None, exp))
    planted_values += [d1["response"]["user"], d1["jarvis"]["provider_words"], d1["jarvis"]["call_id"]]

    d0 = json.loads(gem.read_text(encoding="utf-8"))
    d1 = copy.deepcopy(d0)
    um = d1["response"].setdefault("usageMetadata", {})
    um["apiKey"] = "AI" + "za" + "B" * 35
    cases.append((gem, d0, d1, None, [("KA", "Google API key form", "response.usageMetadata.apiKey"),
                                      ("ID", None, "response.usageMetadata.apiKey")]))
    planted_values.append(um["apiKey"])

    d0 = json.loads(jud.read_text(encoding="utf-8"))
    d1 = copy.deepcopy(d0)
    longest = max(((p, v) for p, v, k in walk(d1) if not k and isinstance(v, str)
                   and not (p and p[-1] in OPAQUE)), key=lambda pv: len(pv[1]))[0]
    # planted values are built at run time (session 102, the overseer's note): this file holds no phone number,
    # address or email a scan of its own kind would flag
    phone = "-".join(["201", "000", "0234"])
    set_at(d1, longest, get_at(d1, longest) + " Call me at " + phone + ".")
    cases.append((jud, d0, d1, None, [("C5", "phone", pstr(longest))]))
    planted_values.append(phone)

    lines = rep.read_text(encoding="utf-8").splitlines()
    d0 = json.loads(lines[0])
    d1 = copy.deepcopy(d0)
    street, town, zip_ = " ".join(["4512", "Quillon", "Avenue"]), ", ".join(["Tamsworth", "NJ"]), "NJ " + "0" * 5
    d1["text"] = (d1.get("text") or "") + " Our depot is at " + street + ", " + town + " " + "0" * 5 + "."
    cases.append((rep, d0, d1, 1, [("AD", "street", "text"), ("AD", "town-state", "text"), ("AD", "zip", "text")]))
    planted_values += [street, town, zip_]

    alines = act.read_text(encoding="utf-8").splitlines()
    k = next(i for i, ln in enumerate(alines) if json.loads(ln).get("action") == "create_work_order")
    d0 = json.loads(alines[k])
    d1 = copy.deepcopy(d0)
    email = "someone" + chr(64) + "example" + "." + "com"
    d1["arguments"]["problem"] = str(d1["arguments"].get("problem", "")) + " write to " + email
    d1["arguments"]["address"] = street
    cases.append((act, d0, d1, k + 1, [("C5", "email", "arguments.problem"), ("AD", "street", "arguments.address")]))
    planted_values.append(email)

    ok, notes = True, []
    for p, before, after, line, expected in cases:
        a, b = Scan(), Scan()
        file, group = p.relative_to(ROOT).as_posix(), group_of(p.relative_to(TOPIC).as_posix())
        a.doc(before, file, group, line, "x")
        b.doc(after, file, group, line, "x")
        cnt = Counter((h["check"], h["kind"], h["field"]) for h in b.hits)
        cnt.subtract(Counter((h["check"], h["kind"], h["field"]) for h in a.hits))
        new = Counter({key: n for key, n in cnt.items() if n})
        want = Counter()
        for chk, kind, field in expected:
            if kind is None:      # the ID kind names the value's form; match on check and field
                kind = next((kk for (c, kk, f) in new if c == chk and f == field), "missing")
            want[(chk, kind, field)] += 1
        good = new == want
        ok &= good
        notes.append(f"{p.relative_to(TOPIC).as_posix()}: planted {sum(want.values())}, found as planted {good}"
                     + ("" if good else f" (got {sorted(new.items())}, wanted {sorted(want.items())})"))
    # a text file: the same through Scan.text
    t0 = md.read_text(encoding="utf-8")
    t1 = t0 + "\nSend it to P.O. Box 570.\n"
    a, b = Scan(), Scan()
    a.text(t0, "x", "g")
    b.text(t1, "x", "g")
    new = len(b.hits) - len(a.hits)
    good = new == 1 and b.hits[-1]["kind"] == "po-box" and b.hits[-1]["line"] == len(t1.splitlines())
    ok &= good
    notes.append(f"{md.relative_to(TOPIC).as_posix()}: planted 1 (a P.O. box on a new last line), found as planted {good}")
    planted_values.append("P.O. Box 570")
    return ok, notes, planted_values


def x8_exemption() -> tuple[bool, list[str]]:
    """X8: the exemption on planted texts; the company's first word is read from the statement, never written here."""
    company = re.search(r"interest in (.+?), which", COI).group(1)
    word = company.split()[0]
    line = "*Conflict of interest:* " + COI
    first, second = COI.split(". ", 1)
    changed = COI.replace("passive", "pasive", 1)
    cases = [  # (what, kind of input, input, company-name hits wanted)
        ("the statement alone", ".txt", COI, 0),
        ("the statement as its markdown line", ".txt", line, 0),
        ("a second mention on the statement's line", ".txt", line + " The " + word + " agent was not tested.", 1),
        ("the statement split over two lines", ".txt", "*Conflict of interest:* " + first + ".\n" + second, 1),
        ("one character changed", ".txt", "*Conflict of interest:* " + changed, 1),
        ("a JSON string holding the statement and another mention", ".json",
         json.dumps({"card": COI + " See " + word + "."}, ensure_ascii=False), 1),
    ]
    good_all = changed != COI
    for what, kind, text, want in cases:
        sc = Scan()
        if kind == ".json":
            sc.doc(json.loads(text), "x", "g", 1)
        else:
            sc.text(text, "x", "g")
        walk_n = sum(1 for h in sc.hits if h["check"] == "KA" and h["kind"] == COMPANY_KIND)
        raw_n = raw_route(text, kind)[("KA", COMPANY_KIND)]
        other = sum(1 for h in sc.hits if not (h["check"] == "KA" and h["kind"] == COMPANY_KIND))
        good = walk_n == want and raw_n == want and other == 0
        good_all &= good
        say(f"cross-check: X8 {what}: company-name hits {walk_n} (raw route {raw_n}), wanted {want}; other hits "
            f"{other}: {good}")
    return good_all, [word, company]


def x9_web_addresses() -> tuple[bool, list[str]]:
    """X9: the web-address rule on planted texts; each path is joined from pieces so this file holds none."""
    home, users = "/ho" + "me/", "/Us" + "ers/"
    cases = [  # (what, input, home-folder hits wanted)
        ("a site's folder named like a home folder, in a web address", "(https://example.gov/dca" + home + "50th/p.html)",
         0),
        ("a www address with such a folder", "see www.example.com" + users + "someone today", 0),
        ("the same path outside an address", "see" + " " + home + "someone/x", 1),
        ("a file:// address", "file://" + users + "someone/x", 1),
        ("a local path beside a web address on one line", "https://example.org" + home + "a and " + home + "someone/y",
         1),
    ]
    good_all = True
    for what, text, want in cases:
        sc = Scan()
        sc.text(text, "x", "g")
        walk_n = sum(1 for h in sc.hits if h["check"] == "KA" and h["kind"] == HOME_KIND)
        raw_n = raw_route(text, ".txt")[("KA", HOME_KIND)]
        good = walk_n == want and raw_n == want
        good_all &= good
        say(f"cross-check: X9 {what}: home-folder hits {walk_n} (raw route {raw_n}), wanted {want}: {good}")
    return good_all, [home + "someone/x", users + "someone/x", home + "someone/y"]


def x10_hf_address() -> tuple[bool, list[str]]:
    """X10 (session 141): the Hugging Face address exception on planted texts. The address and the name are read at run
    time, never written here; each case's every hit is counted by kind, by both routes, with the exception's tally."""
    i = HF_ADDR.casefold().find(UNAME.casefold())
    name = HF_ADDR[i:i + len(UNAME)]                             # the name as the address writes it
    owner = HF_ADDR[:i + len(UNAME)]                             # the address up to the name: the account's datasets
    card_line = next((ln for ln in ZENODO_CARD.read_text(encoding="utf-8").splitlines() if HF_ADDR in ln), "")
    last = HF_ADDR[-1]
    changed = HF_ADDR[:-1] + ("x" if last != "x" else "y")      # one character of the dataset's name changed
    recased = HF_ADDR[:i] + name[0].swapcase() + HF_ADDR[i + 1:]  # one character of the name, the other case
    acct, home = ("KA", ACCOUNT_KIND), ("KA", HOME_KIND)
    cases = [  # (what, kind of input, input, {(check, kind): hits wanted}, places read and passed wanted)
        ("the exact address alone", ".txt", HF_ADDR, {}, 1),
        ("the address as the Zenodo card's line", ".txt", card_line, {}, 1),
        ("the address twice on one line", ".txt", HF_ADDR + " and " + HF_ADDR + ".", {}, 2),
        ("the address with a path below it", ".txt", HF_ADDR + "/tree/main", {}, 1),
        ("a JSON string holding the address and another mention", ".json",
         json.dumps({"card": HF_ADDR + " by " + name}, ensure_ascii=False), {acct: 1}, 1),
        ("the name in a local path", ".txt", "/Us" + "ers/" + name + "/x", {acct: 1, home: 1}, 0),
        ("the name in another web address", ".txt", "https://example.org/" + name + "/page", {acct: 1}, 0),
        ("the account's own datasets on the same site", ".txt", owner, {acct: 1}, 0),
        ("another dataset of the same account", ".txt", owner + "/another-set", {acct: 1}, 0),
        ("the name on the same line outside the address", ".txt", HF_ADDR + " (" + name + ")", {acct: 1}, 1),
        ("inside the address, one character changed", ".txt", changed, {acct: 1}, 0),
        ("inside the address, one character of the name in the other case", ".txt", recased, {acct: 1}, 0),
        ("run on into a longer name: a letter", ".txt", HF_ADDR + "s", {acct: 1}, 0),
        ("run on into a longer name: a digit", ".txt", HF_ADDR + "2", {acct: 1}, 0),
        ("run on into a longer name: a hyphen", ".txt", HF_ADDR + "-v2", {acct: 1}, 0),
        ("run on into a longer name: an underscore", ".txt", HF_ADDR + "_v2", {acct: 1}, 0),
        ("run on into a longer name: a full stop and a name", ".txt", HF_ADDR + ".v2", {acct: 1}, 0),
    ]
    good_all = bool(card_line) and changed != HF_ADDR and recased != HF_ADDR
    for what, kind, text, want, passed in cases:
        sc = Scan()
        TALLY[0] = Counter()
        if kind == ".json":
            sc.doc(json.loads(text), "x", "g", 1)
        else:
            sc.text(text, "x", "g")
        walk_passed, TALLY[0] = TALLY[0][HF_EXEMPT], Counter()
        raw = raw_route(text, kind)
        raw_passed, TALLY[0] = TALLY[0][HF_EXEMPT], None
        walk = Counter((h["check"], h["kind"]) for h in sc.hits if h["check"] != "ID")
        raw = Counter({k: n for k, n in raw.items() if n})
        good = walk == Counter(want) and raw == Counter(want) and walk_passed == passed and raw_passed == passed
        good_all &= good
        say(f"cross-check: X10 {what}: account-name hits {walk[acct]} (raw route {raw[acct]}), other hits "
            f"{sum(walk.values()) - walk[acct]} (raw route {sum(raw.values()) - raw[acct]}), wanted "
            f"{want.get(acct, 0)} and {sum(want.values()) - want.get(acct, 0)}; read and passed inside the address "
            f"{walk_passed} (raw route {raw_passed}), wanted {passed}: {good}")
    return good_all, [HF_ADDR, name, owner, changed, recased]


# HC (session 119): the published hand-check files. The save-time field's name is built from pieces, because no carried
# file may hold it (s6_release_manifest.py, M2); every sample below is built at run time, so this file holds no time,
# date or Unix time.
SAVE_FIELD = "saved" + "_at"
HC_PATTERNS = [
    ("the save-time field's name or any key ending _at", re.compile(re.escape(SAVE_FIELD) + r'|_at"')),
    ("a clock time", re.compile(r"\b\d{1,2}:\d{2}\b")),
    ("an ISO date or date-time", re.compile(r"\b20\d\d-\d\d-\d\d|T\d\d:\d\d")),
    ("a date in MM/DD/YYYY", re.compile(r"\b\d{1,2}/\d{1,2}/20\d\d\b")),
    ("a time-zone name", re.compile(r"\b(?:EST|EDT|UTC|GMT)\b")),
    ("a Unix time", re.compile(r"\b1[5-9]\d{8}\b")),
]


def hc_samples() -> dict[str, str]:
    return {HC_PATTERNS[0][0]: '"' + SAVE_FIELD + '": 1', HC_PATTERNS[1][0]: "at " + "1" + "2:3" + "4",
            HC_PATTERNS[2][0]: "on " + "20" + "26-01-0" + "1", HC_PATTERNS[3][0]: "on " + "1/0" + "1/20" + "26",
            HC_PATTERNS[4][0]: "E" + "ST", HC_PATTERNS[5][0]: "17" + "0" * 8}


def hand_check_files() -> bool:
    files = sorted(HC_DIR.glob("*.json")) if HC_DIR.is_dir() else []
    answers = second = extra = 0
    holding: dict[str, list[str]] = defaultdict(list)
    for p in files:
        raw = p.read_text(encoding="utf-8")
        dec = json.loads(raw).get("decisions") or {}
        answers += len(dec)
        second += len(re.findall(r'"version"\s*:', raw))
        extra += sum(1 for v in dec.values() if not (isinstance(v, dict) and set(v) == {"answer", "version"}))
        for name, rx in HC_PATTERNS:
            if rx.search(raw):
                holding[name].append(p.name)
    held = sorted({f for fs in holding.values() for f in fs})
    say(f"result: HC the published hand-check files ({HC_DIR.relative_to(ROOT)}/): {len(files)}; answers {answers}; "
        f"decisions holding anything but an answer and its version {extra}; files holding the save-time field's name, "
        f"a clock time, a date, a time-zone name or a Unix time {len(held)} "
        f"{ {k: len(v) for k, v in sorted(holding.items())} }")
    samples = hc_samples()
    found = {name: bool(rx.search(samples[name])) for name, rx in HC_PATTERNS}
    say(f"cross-check: HC answers counted a second way (each \"version\" key in the raw text) {second}, equal: "
        f"{second == answers}; each pattern finds its sample, built at run time: {sum(found.values())} of {len(found)}")
    return bool(files) and second == answers and extra == 0 and not held and all(found.values())


def main() -> int:
    ok = True
    say(f"result: scope: every file under {RUNS.relative_to(ROOT)}/ and {RELEASE.relative_to(ROOT)}/ but the private "
        f"{sorted(PRIVATE)}" + (f"; and, in this release tree, its documents (every file at its root, "
                                f"{', '.join(d + '/' for d in TREE_DOC_DIRS)})" if TREE else ""))
    say(f"input: the conflict-of-interest exemption's statement read from {COI_FROM}; its sha256 equals the brief's, pinned here: "
        f"{COI_PINNED}")
    ok &= COI_PINNED
    if BRIEF.is_file():
        fallback = readme_statement(README_FOR_COI)
        say(f"cross-check: the reader a tree without the brief uses ({README_FOR_COI.relative_to(ROOT)}'s one "
            f"conflict-of-interest line) gives the same statement: {fallback == COI}")
        ok &= fallback == COI
    # session 141: the Hugging Face address exception's address, pinned
    say(f"input: the Hugging Face address for the account-name exception read from {HF_FROM}; its sha256 equals the one "
        f"pinned here: {HF_PINNED}; this Mac's account name stands inside it: {NAME_IN_ADDR}")
    ok &= HF_PINNED
    if ANSWER_052.is_file():
        card = card_hf_address(ZENODO_CARD)
        say(f"cross-check: the reader a tree without ask 052's answer uses "
            f"({ZENODO_CARD.relative_to(ROOT)}'s one Hugging Face dataset address) gives the same address: "
            f"{card == HF_ADDR}")
        ok &= card == HF_ADDR
    files = published_files()
    skipped = [p for p in RUNS.rglob("*") if p.is_file() and p.relative_to(TOPIC).as_posix() in PRIVATE]
    say(f"result: files scanned {len(files)} ({sum(p.stat().st_size for p in files) / 1e6:.1f} MB); private, not read "
        f"{len(skipped)}")
    mine = {p.relative_to(ROOT).as_posix() for p in files}
    if TREE:
        # session 119: no git in a release tree; its SHA256SUMS lists every file but itself
        listed = {ln.split(None, 1)[1].lstrip("*") for ln in (ROOT / "SHA256SUMS").read_text(encoding="utf-8")
                  .splitlines() if ln.strip()}
        pre = TOPIC.relative_to(ROOT).as_posix() + "/"
        want = {r for r in listed if r.startswith((pre + "runs/", pre + "release/")) or "/" not in r
                or r.startswith(tuple(d + "/" for d in TREE_DOC_DIRS))}
        good = mine - want == {"SHA256SUMS"} and not want - mine
        say(f"cross-check: a release tree, so no git: SHA256SUMS lists {len(listed)} files, {len(want)} of them in this "
            f"scope; scanned and listed {len(mine & want)}; scanned, not listed {sorted(mine - want)} (SHA256SUMS "
            f"itself only); listed, not scanned {sorted(want - mine)[:5]}: {good}")
        ok &= good
    else:
        try:
            tracked = set(subprocess.run(["git", "ls-files", "-z", "--", RUNS.relative_to(ROOT).as_posix(),
                                          RELEASE.relative_to(ROOT).as_posix()], cwd=ROOT, capture_output=True,
                                         text=True, check=True).stdout.split("\0")) - {""}
            say(f"cross-check: git tracks {len(tracked)} files there; scanned and tracked {len(mine & tracked)}; "
                f"scanned, not tracked {len(mine - tracked)}; tracked, not scanned {sorted(tracked - mine)}")
        except (OSError, subprocess.CalledProcessError):
            say("cross-check: no git here (a copy without .git): the tracked-file comparison is skipped")

    # X5, X6 first: the patterns on hand-made inputs
    x5 = []
    for text, want, note in ADDRESS_CASES:
        got = sorted(k for k, _v in ad(text))
        x5.append(got == sorted(want))
        if got != sorted(want):
            say(f"result: X5 case not as expected ({note}): got {got}, wanted {sorted(want)}")
    say(f"result: X5 address cases as expected: {sum(x5)} of {len(x5)} (flagging {sum(1 for _t, w, _n in ADDRESS_CASES if w)}"
        f", passing {sum(1 for _t, w, _n in ADDRESS_CASES if not w)}; 1 is a stated limit)")
    ok &= all(x5)
    say(f"cross-check: X5 the state lists: {len(STATE_ABBR)} two-letter codes (50 states and DC) and {len(STATE_NAME)} "
        f"names, none twice: {len(set(STATE_ABBR)) == 51 and len(set(STATE_NAME)) == 50}")
    ok &= len(set(STATE_ABBR)) == 51 and len(set(STATE_NAME)) == 50
    samples = made_up_samples()
    x6 = []
    for name, smp in samples:
        alone = [k for k, _v in ka(smp)]
        inside = [k for k, _v in ka("Zz9" + smp.replace(" ", "") + "Q9z") if k == name]
        stands_alone_only = name in ("bearer token", "key or secret assigned", "private key block", "UUID form",
                                     "Google Cloud project path", "local home-folder path",
                                     "the private data folder's name", "JARVIS's home folder's name",
                                     "ground rule 2's company or product name", "this Mac's account name",
                                     "card-number shape (Luhn)")
        x6.append(name in alone and (stands_alone_only or not inside))
    say(f"result: X6 each key or id pattern finds its made-up sample: {sum(x6)} of {len(x6)}; the forms that must stand "
        f"alone are not found inside a longer base64url run")
    ok &= all(x6)
    say(f"cross-check: X6 this Mac's account name read from the repository's path: "
        f"{'yes, ' + str(len(UNAME)) + ' characters (never printed)' if UNAME else 'no (not under /Users or /home): skipped'}")

    # X8 the conflict-of-interest exemption reaches the brief's statement and nothing else
    if COI_PINNED:
        x8_ok, x8_planted = x8_exemption()
    else:
        say("cross-check: X8 not run: no statement with the brief's sha256 was found, so the exemption is off")
        x8_ok, x8_planted = False, []
    ok &= x8_ok
    # X9 the web-address rule reaches the home-folder pattern inside a web address and nothing else
    x9_ok, x9_planted = x9_web_addresses()
    ok &= x9_ok
    x8_planted += x9_planted
    # X10 (session 141) the Hugging Face address exception reaches that one address and nothing else
    if NAME_IN_ADDR:
        x10_ok, x10_planted = x10_hf_address()
    elif HF_PINNED:
        say("cross-check: X10 not run: this Mac's account name does not stand inside the address here, so the exception "
            "has nothing to pass")
        x10_ok, x10_planted = True, []
    else:
        say("cross-check: X10 not run: no address with the pinned sha256 was found, so the exception is off")
        x10_ok, x10_planted = False, []
    ok &= x10_ok
    x8_planted += x10_planted

    # X3 the 110 calls
    call_hits = Counter()
    call_strings = 0
    for it in ITEMS.values():
        for _p, v, _k in walk(it):
            if isinstance(v, str):
                call_strings += 1
                for check, kind, _v in scan_string(v):
                    call_hits[(check, kind)] += 1
    say(f"result: X3 the 110 calls' {call_strings} strings: C5 and AD hits {sum(n for (c, _k), n in call_hits.items() if c in ('C5', 'AD'))}"
        f"; KA hits {sum(n for (c, _k), n in call_hits.items() if c == 'KA')} {sorted(call_hits.items())}")
    ok &= not any(c in ("C5", "AD") for (c, _k) in call_hits)
    say(f"cross-check: X3 the calls' own addresses: {len(ALLOWED_PAIRS)} house number and street pairs, "
        f"{len(ALLOWED_STREETS)} street forms; {FROM_TEXT} pairs read only from caller turns or glosses; bookings with a "
        f"house number {sum(1 for it in ITEMS.values() if (it.get('booking') or {}).get('house_number'))}")

    # X4 planted
    x4_ok, notes, planted_values = planted_check(files)
    for n in notes:
        say(f"result: X4 {n}")
    ok &= x4_ok

    # the scan
    sc = Scan()
    x1_diff = []
    bytes_by = Counter()
    files_by = Counter()
    not_json, binary = [], []
    tallies = defaultdict(Counter)
    hf_walk, hf_raw = Counter(), Counter()     # session 141: the address's places, by the tally and by the raw text
    for p in files:
        start = len(sc.hits)
        g = group_for(p)
        TALLY[0] = tallies[g.split(" | ")[0]]
        before = TALLY[0][HF_EXEMPT]
        raw, parsed = scan_file(sc, p, openai=True)
        if TALLY[0][HF_EXEMPT] > before:
            hf_walk[p.relative_to(ROOT).as_posix()] = TALLY[0][HF_EXEMPT] - before
        TALLY[0] = None
        if raw is not None and HF_SPAN is not None and HF_ADDR in raw:
            hf_raw[p.relative_to(ROOT).as_posix()] = len(HF_SPAN.findall(raw))
        files_by[g] += 1
        bytes_by[g] += p.stat().st_size
        if raw is None:
            binary.append(p.relative_to(ROOT).as_posix())
            continue
        if p.suffix == ".json" and not parsed:
            not_json.append(p.relative_to(ROOT).as_posix())
        first = Counter((h["check"], h["kind"]) for h in sc.hits[start:] if h["check"] != "ID")
        second = raw_route(raw, p.suffix if parsed else ".txt")
        if first != second:
            x1_diff.append((p.relative_to(ROOT).as_posix(), dict(first), dict(second)))
    for g in sorted(files_by):
        say(f"result:   files | {g}: {files_by[g]}, {bytes_by[g] / 1e6:.2f} MB, strings or lines read {sc.strings[g]}")
    say(f"result: strings and text lines read {sum(sc.strings.values())}; .json files not parsed as JSON {len(not_json)} "
        f"{not_json[:5]}; files not UTF-8 text, so not read {len(binary)} {binary[:5]}")
    ok &= not not_json and not binary

    c5n = summary(sc.hits, "C5", "claim 5's numbers outside 555-0100 to 555-0199 (but the utility's) and emails")
    adn = summary(sc.hits, "AD", "claim 5's real-looking addresses")
    kan = summary(sc.hits, "KA", "keys, tokens, account and organisation ids, local paths, ground rule 2's names")
    idn = summary(sc.hits, "ID", "identity-named fields holding a value")
    idh = [h for h in sc.hits if h["check"] == "ID"]
    pub = Counter(PUBLIC_WORDS[h["_v"]] for h in idh if h["_v"] in PUBLIC_WORDS)
    other = [h for h in idh if h["_v"] not in PUBLIC_WORDS]
    say(f"result: ID hits whose value equals a word named in this script as naming no account: {sum(pub.values())} of "
        f"{len(idh)}" + "".join(f"; {n} {label}" for label, n in sorted(pub.items())))
    say(f"result: ID hits with any other value: {len(other)} "
        f"{sorted({(h['group'], h['field']) for h in other})[:10]}")
    say("result: what each check read and passed (the scan's first route), by folder kind:")
    for kind in sorted(tallies):
        if tallies[kind]:
            say(f"result:   read | {kind}: " + "; ".join(f"{k} {n}" for k, n in sorted(tallies[kind].items())))
    tot = Counter()
    for c in tallies.values():
        tot.update(c)
    say("result: read and passed in all: " + "; ".join(f"{k} {n}" for k, n in sorted(tot.items())))
    # session 141: the Hugging Face address exception's own tally line, each place the address stands
    say(f"result: {HF_EXEMPT}: {tot[HF_EXEMPT]} places, in {len(hf_walk)} files "
        + ("; ".join(f"{f} {n}" for f, n in sorted(hf_walk.items())) or "(none)"))
    hf_raw = Counter({f: n for f, n in hf_raw.items() if n})
    good = hf_walk == hf_raw if NAME_IN_ADDR else not hf_walk
    say(f"cross-check: the address's places counted a second way, in each scanned file's raw text, not run on: "
        f"{sum(hf_raw.values())} in {len(hf_raw)} files; the same files and counts as the tally: {good}"
        + ("" if NAME_IN_ADDR else " (the name is not inside the address here, so the tally must be 0)"))
    ok &= good
    wo = [h for h in sc.hits if h["check"] in ("C5", "AD")]
    say(f"result: of them in the work orders and other actions (actions.jsonl): C5 "
        f"{sum(1 for h in wo if h['check'] == 'C5' and h['file'].endswith('actions.jsonl'))}, AD "
        f"{sum(1 for h in wo if h['check'] == 'AD' and h['file'].endswith('actions.jsonl'))}; inside an opaque field: "
        f"{sum(1 for h in sc.hits if h['opaque'])}")
    say(f"result: identity-named fields that are empty (null, empty string or object): "
        f"{sum(sc.idn_empty.values())} in {len(sc.idn_empty)} paths: "
        + "; ".join(f"{g} {p} {n}" for (g, p), n in sorted(sc.idn_empty.items())))
    say(f"result: JARVIS's 'withheld' markers: {len(sc.withheld)} {sc.withheld[:5]}")
    say(f"result: JARVIS's envelope fields (names): {sorted(sc.jarvis_keys)}")
    for (g, p), forms in sorted(sc.ids.items()):
        if g.startswith("translation | plan.json"):
            continue
        say(f"result:   ids | {g} | {p}: " + "; ".join(f"{f} {n}" for f, n in sorted(forms.items())))
    tp = [(p, f) for (g, p), f in sc.ids.items() if g.startswith("translation | plan.json")]
    say(f"result:   ids | translation | plan.json | entries.<entry>[].request_id: {len(tp)} entries, "
        + "; ".join(f"{f} {n}" for f, n in sorted(sum((c for _p, c in tp), Counter()).items())))
    say(f"result: values shaped like a prefixed id (letters, '_', 10 or more letters or digits; not the {len(TOOL_NAMES)} "
        f"tool names) in fields not named as ids: " +("; ".join(f"{g} | {p}: " + ", ".join(f"{f} {n}" for f, n in sorted(c.items()))
                            for (g, p), c in sorted(sc.idshaped.items())) or "none"))
    say(f"result: opaque strings (no scan can read them): {sum(sc.opaque.values())}, "
        f"{sum(sc.opaque_chars.values()) / 1e6:.2f} M characters")
    for (g, p), n in sorted(sc.opaque.items()):
        say(f"result:   opaque | {g} | {p}: {n} strings, {sc.opaque_chars[(g, p)]} characters")
    say("result: numeric fields of 7 or more digits: "
        + ("; ".join(f"{g} {p} {n}" for (g, p), n in sorted(sc.bignum.items())) or "none"))
    # session 119: the OpenAI response bodies and billing.payer (the datasheet's [scan] sentence)
    walk_payer = sum(1 for h in sc.hits if h["check"] == "ID" and h["field"] == "response.billing.payer")
    say(f"result: OpenAI response bodies (object \"response\") {OPENAI['responses']}; holding billing.payer "
        f"{OPENAI['with billing.payer']}; of them the word PUBLIC_WORDS names for usage billed to the account "
        f"{OPENAI['the word for billed usage']}, any other value {OPENAI['any other value']}")
    good = walk_payer == OPENAI["with billing.payer"]
    say(f"cross-check: the ID check's hits on response.billing.payer, by the tree walk, {walk_payer}: equal {good}")
    ok &= good
    # HC (session 119)
    ok &= hand_check_files()

    # X1 second route
    say(f"cross-check: X1 the raw-literal route gives the same C5, AD and KA hits per file in {len(files) - len(x1_diff)} "
        f"of {len(files)} files")
    for f, a, b in x1_diff[:10]:
        say(f"cross-check:   X1 differs | {f} | walk {sorted(a.items())} | literals {sorted(b.items())}")
    ok &= not x1_diff
    # X2 the scorer's own claim5_scan on the scored folders
    for folder in R.runs_with_results():
        theirs = M.claim5_scan(folder, BUS)
        names = {(folder / n).relative_to(ROOT).as_posix() for n in R.FILES}
        mine = [h for h in sc.hits if h["check"] == "C5" and h["file"] in names]
        same = sorted(h["string"] for h in theirs) == sorted(h["_v"] for h in mine)
        ok &= same
        say(f"cross-check: X2 {folder.name}: measures.claim5_scan {len(theirs)} hits; this scan's C5 in its three files "
            f"{len(mine)}; same strings {same}")

    # out file: locations and forms only
    body = {"what": "orient/scripts/s6_runs_scan.py: every hit's place and kind; no value is kept here",
            "files_scanned": len(files),
            "hits": [{k: v for k, v in h.items() if k != "_v"} for h in sc.hits],
            "identity_fields_with_a_value": {f"{g} | {p}": dict(f) for (g, p), f in sorted(sc.idn.items())},
            "id_fields": {f"{g} | {p}": dict(f) for (g, p), f in sorted(sc.ids.items())},
            "id_shaped_elsewhere": {f"{g} | {p}": dict(f) for (g, p), f in sorted(sc.idshaped.items())},
            "read_and_passed": {k: dict(c) for k, c in sorted(tallies.items())},
            "opaque": {f"{g} | {p}": n for (g, p), n in sorted(sc.opaque.items())},
            "inventory": {g: dict(sorted(c.items())) for g, c in sorted(sc.inv.items())}}
    text = json.dumps(body, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    if TREE and not OUT.parent.is_dir():
        # session 119: a run from the release tree leaves it as it was unless its reader made out/
        say(f"result: locations not saved: a release tree with no {OUT.parent.relative_to(ROOT)}/ folder "
            f"({len(sc.hits)} hits, {len(sc.inv)} groups' field inventories)")
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)     # a fresh copy has no out/ (the overseer's rerun, session 102)
        OUT.write_text(text, encoding="utf-8")
        say(f"result: locations saved in {OUT.relative_to(ROOT)} ({len(sc.hits)} hits, {len(sc.inv)} groups' field "
            f"inventories)")

    # X7 nothing found or planted is printed
    values = {h["_v"] for h in sc.hits if len(h["_v"]) >= 4} | {v for v in planted_values + x8_planted if len(v) >= 4}
    values |= {smp for _n, smp in samples if len(smp) >= 4}
    leaked = sum(1 for v in values if any(v in ln for ln in PRINTED))
    saved_leak = sum(1 for v in values if v in text)
    print(f"cross-check: X7 values found or planted ({len(values)}) appearing in this output: {leaked}; in the saved "
          f"locations file: {saved_leak}")
    ok &= leaked == 0 and saved_leak == 0
    findings = c5n[0] + adn[0] + kan[0] + idn[0]
    print(f"result: findings to put to Nevil before any masking (T4-14): {findings} hits "
          f"(C5 {c5n[0]}, AD {adn[0]}, KA {kan[0]}, ID {idn[0]})")
    print(f"result: all checks as expected: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
