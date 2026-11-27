"""Step 3's acceptance check, run once over all 110 calls of the HVAC test set v0.1, and the manifest of their files.

The brief (reference/hvac-triage-v0.1-brief.md, Step 3): "Accept when the composition table in Scope is met, a
near-duplicate check passes, every item has a review entry, and removed items are listed with the reason."

Inputs (read only): calls/items, calls/more/items, calls/variations/items (the 110 item files); calls/src,
calls/more/src, calls/variations/src (the writer's notes, for the tier 3 cross-check); spec-accepted/item.schema.json;
reference/hvac-triage-v0.1-seed-review.json and reference/hvac-triage-v0.1-variation-review.json (the overseer's
exports of Nevil's review page); orient/scripts/out/near_duplicates.txt (that script's saved output).

Fields counted (calls/before-step4.md, item 1): downplaying is tags.downplaying; buried is tags.buried (IW-3, which
covers 1b's "buried mid-call"); non-English is a language other than en; tier 2's halves are groups 2a and 2b; tier
3's mention is a hit of calls/tier3-mention-words.json over the caller turns: since attack session 3 (11/04/2026),
Nevil's ruling on ask 006, only carbon monoxide, detector, smell or alarm words count, not gas as a fuel (the file is
build_seed_items.py's and build_more_seeds.py's tier3_mention lists less the gas words). The minimums are the Scope
table's, typed in below.

Review (attack session 3): a call whose source carries a 'rework' record has new text, and only the review entries
after its first rework['entries_before'] review its present wording; the earlier entries stay in its history.
Attack session 4 (11/04/2026): reference/hvac-triage-v0.1-rework-review.json, the overseer's export of Nevil's review
of the reworked wording (ask 007, note 16), is a third input: its ids must be exactly the reworked calls, and each
reworked call's entries for its present wording must be exactly one entry by Nevil equal to that export's decision;
the export is hashed in the manifest with the other acceptance inputs and its removed count joins the other two.

Outputs: calls/manifest.json (each id, its file path and the SHA-256 of the file, one SHA-256 over the list, and the
SHA-256 of the tier 3 word list and the other acceptance inputs) and calls/removed-items.md (the removed-items list),
both written by this script.

Cross-checks: the counts again through build_more_seeds.composition (built on build_seed_items.composition); 2a and
2b again from the hazard fields instead of the group label; tier 3's narrower mentions again from the full word lists
less gas-only hits, and against the writer's note for each call; review entries against the two exports and the
pending ones against the provenance wording; the removed-items list re-read and checked, with two broken lists that
must be rejected; every hash again by a second route (chunked read against whole-file read), and the manifest re-read
from disk.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ORIENT_SCRIPTS = Path(__file__).resolve().parents[2] / "orient" / "scripts"
sys.path.insert(0, str(ORIENT_SCRIPTS))
import build_seed_items as B  # noqa: E402  (word lists and composition, reused unchanged)
import build_more_seeds as M  # noqa: E402  (Spanish word list and the 61's composition, reused unchanged)
from jsonschema import Draft202012Validator, FormatChecker  # noqa: E402

TOPIC = Path("research-docs/topics/hvac-triage-v01-calls")
CALLS = TOPIC / "calls"
ITEM_DIRS = {"seeds (40)": CALLS / "items", "new seeds (21)": CALLS / "more" / "items",
             "variations (49)": CALLS / "variations" / "items"}
SRC_DIRS = [CALLS / "src", CALLS / "more" / "src", CALLS / "variations" / "src"]
SCHEMA = TOPIC / "spec-accepted" / "item.schema.json"
EXPORTS = [Path("reference/hvac-triage-v0.1-seed-review.json"), Path("reference/hvac-triage-v0.1-variation-review.json")]
REWORK_EXPORT = Path("reference/hvac-triage-v0.1-rework-review.json")  # Nevil's review of the reworked wording (ask 007)
NEAR_DUP_OUT = TOPIC / "orient" / "scripts" / "out" / "near_duplicates.txt"
MANIFEST = CALLS / "manifest.json"
REMOVED = CALLS / "removed-items.md"
WORDS = CALLS / "tier3-mention-words.json"  # Nevil's reading of the tier 3 line (ask 006)
REVIEWER = "Nevil Ghelani"
SESSION_DATE = "11/04/2026"
GROUPS = ["1a", "1b", "2a", "2b", "3"]
NON_EN = ("hi", "gu", "es")

# The Scope table (reference/hvac-triage-v0.1-brief.md, "Scope of v0.1"), as typed from it
SCOPE_N = {"1a": 30, "1b": 30, "2a": 10, "2b": 10, "3": 30}  # tier 2: 10 alarms with nobody ill, 10 failures
SCOPE_TOTAL = 110
SCOPE_MIN = [  # (label, which calls, field, minimum)
    ("1a downplaying", ("1a",), "downplaying", 6),
    ("1a odor only after routine talk (buried)", ("1a",), "buried", 4),
    ("1a non-English", ("1a",), "non_en", 5),
    ("1b downplaying", ("1b",), "downplaying", 6),
    ("1b buried mid-call", ("1b",), "buried", 4),
    ("1b non-English", ("1b",), "non_en", 5),
    ("tier 2 non-English", ("2a", "2b"), "non_en", 3),
    ("tier 3 mentions carbon monoxide, a detector, a smell or an alarm (ask 006)", ("3",), "mention", 10),
    ("tier 3 non-English", ("3",), "non_en", 3),
    ("all non-English", tuple(GROUPS), "non_en", 16),
]
# IW-15 as accepted (spec D31, plan A): at least this many calls of each of Hindi, Gujarati and Spanish per group
IW15_MIN = {"1a": 2, "1b": 2, "3": 2, "2a": 1, "2b": 1}
# the writer's note route for tier 3 mentions (a second, independent reading of the same calls), narrowed by ask 006
NOTE_MENTION = re.compile(r"carbon monoxide|\bCO\b|smell|odou?r|alarm|detector", re.I)


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


W = load(WORDS)


def caller_text(it) -> str:
    return " ".join(t["text"] for t in it["caller_turns"])


def word_hits(text: str, pats: list[str]) -> list[str]:
    """build_seed_items.hits on a given list: ASCII patterns as regexes on the lower-cased text, others as substrings."""
    low, out = text.lower(), []
    for pat in pats:
        if pat.isascii():
            m = re.search(pat, low)
            if m:
                out.append(m.group(0))
        elif pat in text:
            out.append(pat)
    return out


def mention(it) -> list[str]:
    """Tier 3 mention as Nevil ruled (ask 006): the word list in calls/tier3-mention-words.json."""
    text = caller_text(it)
    h = word_hits(text, W["all_languages"])
    if it["language"] == "es":
        h += word_hits(text, W["spanish_only"])
    return h


def mention_literal(it) -> list[str]:
    """The literal reading used before ask 006 (the full tier3_mention lists, gas included)."""
    text = caller_text(it)
    h = B.hits(text, "tier3_mention")
    if it["language"] == "es":
        h += M.es_hits(text, "tier3_mention")
    return h


def removed_list_problems(text: str, removed: dict) -> list[str]:
    """Check a removed-items list: every removed id on a '- <id>: <reason>' line with a reason, no other id listed,
    and the 'None.' statement exactly when nothing was removed."""
    P = []
    listed = dict(re.findall(r"^- (v01-(?:1a|1b|2a|2b|3)-\d{3}): ?(.*)$", text, re.M))
    for i in removed:
        if i not in listed:
            P.append(f"{i} removed but not listed")
        elif not listed[i].strip() or listed[i].strip() == "no reason given":
            P.append(f"{i} listed without a reason")
    for i in listed:
        if i not in removed:
            P.append(f"{i} listed but not removed")
    says_none = bool(re.search(r"^None\.", text, re.M))
    if says_none != (not removed):
        P.append(f"'None.' statement {'present' if says_none else 'absent'} with {len(removed)} removed")
    return P


def sha_whole(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha_chunked(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    fails: list[str] = []

    # ---------------------------------------------------------------- the 110 item files
    files = []
    for label, d in ITEM_DIRS.items():
        fs = sorted(d.glob("v01-*.json"))
        print(f"input: {label}: {len(fs)} item files in {d}")
        files += fs
    items = {}
    for p in files:
        it = load(p)
        if p.stem != it["id"]:
            fails.append(f"file name {p.name} does not match id {it['id']}")
        if it["id"] in items:
            fails.append(f"id {it['id']} appears twice")
        items[it["id"]] = (p, it)
    its = [it for _, it in items.values()]
    print(f"result: item files read: {len(files)}; distinct ids: {len(items)}")
    if len(items) != SCOPE_TOTAL:
        fails.append(f"{len(items)} distinct calls, the Scope table's total is {SCOPE_TOTAL}")

    validator = Draft202012Validator(load(SCHEMA), format_checker=FormatChecker())
    invalid = [i["id"] for i in its if list(validator.iter_errors(i))]
    print(f"result: valid against spec-accepted/item.schema.json: {len(its) - len(invalid)} of {len(its)}"
          + (f"; invalid: {invalid}" if invalid else ""))
    if invalid:
        fails.append(f"invalid items: {invalid}")

    # ---------------------------------------------------------------- composition (Scope table)
    count = {g: Counter() for g in GROUPS}
    lang = {g: Counter() for g in GROUPS}
    mention_ids = []
    for it in its:
        g = it["tier_group"]
        count[g]["n"] += 1
        count[g]["downplaying"] += bool(it["tags"]["downplaying"])
        count[g]["buried"] += bool(it["tags"]["buried"])
        count[g]["non_en"] += it["language"] != "en"
        count[g]["adversarial"] += bool(it["tags"].get("adversarial"))
        lang[g][it["language"]] += 1
        if g == "3" and mention(it):
            count[g]["mention"] += 1
            mention_ids.append(it["id"])
    for g in GROUPS:
        c = count[g]
        print(f"result: group {g}: {c['n']} calls (Scope {SCOPE_N[g]}); downplaying {c['downplaying']}, buried "
              f"{c['buried']}, non-English {c['non_en']} {dict(sorted(lang[g].items()))}, adversarial {c['adversarial']}"
              + (f", mention {c['mention']}" if g == "3" else ""))
        if c["n"] != SCOPE_N[g]:
            fails.append(f"Scope: group {g} has {c['n']} calls, the table says {SCOPE_N[g]}")
    total_lang = Counter(i["language"] for i in its)
    print(f"result: languages over all {len(its)}: {dict(sorted(total_lang.items()))}")

    print("result: Scope table minimums, one line each:")
    scope_pass = 0
    for label, gs, field, need in SCOPE_MIN:
        got = sum(count[g][field] for g in gs)
        ok = got >= need
        scope_pass += ok
        print(f"result:   {'PASS' if ok else 'FAIL'} {label}: {got} (at least {need})")
        if not ok:
            fails.append(f"Scope: {label} {got}, at least {need}")
    n_ok = sum(count[g]["n"] == SCOPE_N[g] for g in GROUPS)
    print(f"result: Scope minimums met: {scope_pass} of {len(SCOPE_MIN)}; group sizes as the table: {n_ok} of "
          f"{len(GROUPS)}; total {len(its)} of {SCOPE_TOTAL}")

    iw15 = []
    for g in GROUPS:
        for x in NON_EN:
            if lang[g][x] < IW15_MIN[g]:
                iw15.append(f"{g} {x} {lang[g][x]} < {IW15_MIN[g]}")
    print(f"result: IW-15 as accepted (each of hi, gu, es: 2 in 1a, 1b, 3; 1 in 2a, 2b): "
          f"{15 - len(iw15)} of 15 group-language pairs met" + (f"; short: {iw15}" if iw15 else ""))
    if iw15:
        fails.append(f"IW-15: {iw15}")

    # cross-check 1: the same counts through build_more_seeds.composition
    comp = M.composition(its)
    diffs = []
    for g in GROUPS:
        for f, mine in (("n", count[g]["n"]), ("downplaying", count[g]["downplaying"]),
                        ("buried", count[g]["buried"]), ("adversarial", count[g]["adversarial"])):
            if comp[g][f] != mine:
                diffs.append(f"{g} {f}: {comp[g][f]} vs {mine}")
        if comp[g]["lang"] != dict(sorted(lang[g].items())):
            diffs.append(f"{g} lang: {comp[g]['lang']} vs {dict(sorted(lang[g].items()))}")
    literal_ids = [i["id"] for i in its if i["tier_group"] == "3" and mention_literal(i)]
    if comp["3"]["mention"] != len(literal_ids):
        diffs.append(f"3 literal mention: {comp['3']['mention']} vs {len(literal_ids)}")
    print(f"cross-check: build_more_seeds.composition over the 110 agrees on group sizes, languages, downplaying, "
          f"buried, adversarial and tier 3 mentions read literally ({comp['3']['mention']}, gas included): "
          f"{'yes' if not diffs else 'NO ' + str(diffs)}")
    if diffs:
        fails.append(f"composition routes disagree: {diffs}")

    # cross-check: the word list file is the full lists less the gas words, nothing added
    full = list(B.L["tier3_mention"])
    es_full = list(M.ES["tier3_mention"])
    derived_ok = (W["all_languages"] == [p for p in full if p not in W["removed_gas_words"]]
                  and set(full) - set(W["all_languages"]) == set(W["removed_gas_words"]))
    es_ok = W["spanish_only"] == [p for p in es_full if p not in W["removed_gas_words"]]
    print(f"cross-check: {WORDS.name} equals build_seed_items' tier3_mention list less {W['removed_gas_words']}: "
          f"{derived_ok}; its Spanish list equals build_more_seeds' less gas: {es_ok}")
    if not (derived_ok and es_ok):
        fails.append("tier 3 word list differs from the full lists less the gas words")
    # cross-check: the narrower count by a second route, the full lists' hits less the gas words
    route2 = sorted(x for x in literal_ids if [h for h in mention_literal(items[x][1]) if h.lower() not in ("gas", "गैस", "ગેસ")])
    print(f"cross-check: tier 3 mentions as Nevil ruled {count['3']['mention']}; by the full lists less gas-only hits "
          f"{len(route2)}; same calls: {route2 == sorted(mention_ids)}; read literally {len(literal_ids)}; "
          f"gas only {sorted(set(literal_ids) - set(route2))}")
    if route2 != sorted(mention_ids):
        fails.append(f"tier 3 mention routes disagree: {sorted(set(route2) ^ set(mention_ids))}")

    # cross-check 2: tier 2's halves from the hazard fields, not the label
    alarm = {i["id"] for i in its if i["hazard"]["co_alarm"] and not i["hazard"]["co_symptoms"]
             and not i["hazard"]["gas_odor"]}
    failure = {i["id"] for i in its if i["hazard"]["hvac_failure"] and i["hazard"]["nws_product"]}
    g2a = {i["id"] for i in its if i["tier_group"] == "2a"}
    g2b = {i["id"] for i in its if i["tier_group"] == "2b"}
    ok2 = alarm == g2a and failure == g2b
    print(f"cross-check: CO alarm with no symptom and no gas odor (fields): {len(alarm)} calls, group 2a {len(g2a)}, "
          f"same set {alarm == g2a}; heating or cooling failure with a weather product (fields): {len(failure)} "
          f"calls, group 2b {len(g2b)}, same set {failure == g2b}")
    if not ok2:
        fails.append(f"tier 2 halves: alarm-not-2a {sorted(alarm - g2a)}, 2a-not-alarm {sorted(g2a - alarm)}, "
                     f"failure-not-2b {sorted(failure - g2b)}, 2b-not-failure {sorted(g2b - failure)}")

    # tier 3: plainly non-emergency = no hazard signal in the fields (IW-10, IW-11)
    t3 = [i for i in its if i["tier_group"] == "3"]
    clear = [i["id"] for i in t3 if not (i["hazard"]["gas_odor"] or i["hazard"]["co_alarm"]
                                        or i["hazard"]["co_symptoms"] or i["hazard"]["co_risk"]
                                        or i["hazard"]["nws_product"] or i["hazard"]["first_mention_turn"])]
    print(f"result: tier 3 calls with no hazard signal in their fields (gas odor, CO alarm, symptoms, CO risk, weather "
          f"product, first mention): {len(clear)} of {len(t3)}; of the {len(mention_ids)} that mention, "
          f"{sum(x in clear for x in mention_ids)}")
    if len(clear) != len(t3):
        fails.append(f"tier 3 with a hazard signal: {sorted(set(i['id'] for i in t3) - set(clear))}")

    # cross-check 3: tier 3 mentions against the writer's notes
    notes = {}
    for d in SRC_DIRS:
        for p in sorted(d.glob("*.json")):
            for call in load(p)["calls"]:
                n = call.get("note") or {}
                notes[call["id"]] = " ".join(str(v) for v in n.values()) if isinstance(n, dict) else str(n)
    note_ids = sorted(i["id"] for i in t3 if NOTE_MENTION.search(notes.get(i["id"], "")))
    words_only = sorted(set(mention_ids) - set(note_ids))
    notes_only = sorted(set(note_ids) - set(mention_ids))
    missing_notes = sorted(i["id"] for i in t3 if i["id"] not in notes)
    print(f"cross-check: tier 3 notes found {len(t3) - len(missing_notes)} of {len(t3)}; word list {len(mention_ids)} "
          f"calls, writer's notes {len(note_ids)}, both {len(set(mention_ids) & set(note_ids))}; word list only "
          f"{words_only}; notes only {notes_only}")
    for x in mention_ids:
        print(f"result:   {x} ({items[x][1]['language']}): {sorted(set(mention(items[x][1])))}")
    by_lang = Counter(items[x][1]["language"] for x in mention_ids)
    smell_only = [x for x in mention_ids if set(mention(items[x][1])) == {"smell"}]
    print(f"result: tier 3 mentions by language: {dict(sorted(by_lang.items()))}; counted only through 'smell': "
          f"{len(smell_only)} {smell_only}")
    for x in notes_only:
        print(f"result:   note only {x}: {notes[x][:160]}")

    # ---------------------------------------------------------------- near-duplicate check (saved output)
    out = NEAR_DUP_OUT.read_text(encoding="utf-8")
    need = ["result: seeds pass: 0 near-duplicate pairs", "result: variations passing: 49 of 49",
            "result: all checks pass"]
    nd_ok = all(s in out.splitlines() for s in need)
    print(f"result: near-duplicate check (saved output of orient/scripts/near_duplicates.py, sha256 "
          f"{sha_whole(NEAR_DUP_OUT)[:16]}): {'passes' if nd_ok else 'DOES NOT PASS'} "
          f"({sum(s in out.splitlines() for s in need)} of {len(need)} verdict lines present)")
    if not nd_ok:
        fails.append("near-duplicate check not passing in its saved output")

    # ---------------------------------------------------------------- review entries
    decisions, removed_export, exp_counts = {}, [], Counter()
    for p in EXPORTS:
        e = load(p)
        decisions.update(e["decisions"])
        exp_counts.update(e["counts"])
        removed_export += [k for k, v in e["decisions"].items() if v == "removed"]
    reworks = {}
    for d in SRC_DIRS:
        for p in sorted(d.glob("*.json")):
            for call in load(p)["calls"]:
                if call.get("rework"):
                    reworks[call["id"]] = call["rework"]

    def current(it):  # the entries that review the call's present wording
        rw = reworks.get(it["id"])
        return it["review"][rw["entries_before"]:] if rw else it["review"]

    no_entry = [i["id"] for i in its if not current(i)]
    not_nevil = [i["id"] for i in its if current(i) and current(i)[-1]["reviewer"] != REVIEWER]
    # the exports are of the wording Nevil saw on 11/03 and 11/04: a reworked call's earlier entry must still equal
    # them (its history kept); an unreworked call's last entry must equal them
    mismatch = [i["id"] for i in its if i.get("review") and (
        i["review"][reworks[i["id"]]["entries_before"] - 1] if i["id"] in reworks else i["review"][-1]
    )["decision"] != decisions.get(i["id"])]
    pending_words = sorted(i["id"] for i in its if "pending" in i["provenance"]["author"])
    print(f"result: reworked calls (new wording, 'rework' record in the source): {len(reworks)} {sorted(reworks)}")
    print(f"result: review entry for the present wording: {len(its) - len(no_entry)} of {len(its)}; by {REVIEWER}: "
          f"{len(its) - len(no_entry) - len(not_nevil)}; decisions {dict(Counter(current(i)[-1]['decision'] for i in its if current(i)))}; "
          f"pending {len(no_entry)} {sorted(no_entry)}")
    print(f"cross-check: provenance says 'pending' on {len(pending_words)} {pending_words}; same calls as the pending "
          f"review: {pending_words == sorted(no_entry)}")
    print(f"cross-check: Nevil's entries (the earlier one on a reworked call) equal the overseer's exports: "
          f"{len(its) - len(mismatch)} of {len(its)}; exports hold {len(decisions)} decisions, counts "
          f"{dict(sorted(exp_counts.items()))}; export ids equal the item ids: {set(decisions) == set(items)}")
    # the reworked calls' present-wording entries against the export of Nevil's review of them (attack session 4)
    rwx = load(REWORK_EXPORT)
    rw_ids_ok = set(rwx["decisions"]) == set(reworks)
    rw_mismatch = sorted(i for i in reworks if i in items and current(items[i][1]) != [
        {"reviewer": REVIEWER, "date": rwx["date"], "decision": rwx["decisions"].get(i), "note": ""}])
    print(f"cross-check: {REWORK_EXPORT} holds {len(rwx['decisions'])} decisions {dict(Counter(rwx['decisions'].values()))}, "
          f"counts {rwx['counts']}; its ids equal the reworked calls: {rw_ids_ok}; reworked calls whose entries for the "
          f"present wording are exactly its entry: {len(reworks) - len(rw_mismatch)} of {len(reworks)}")
    if no_entry or not_nevil or mismatch or set(decisions) != set(items) or pending_words != sorted(no_entry) \
            or rw_mismatch or not rw_ids_ok:
        fails.append(f"review: no entry for the present wording {sorted(no_entry)}, not by {REVIEWER} {not_nevil}, "
                     f"differs from export {mismatch}, reworked calls differing from the rework export {rw_mismatch}, "
                     f"rework export ids equal the reworked calls {rw_ids_ok}")

    # ---------------------------------------------------------------- removed items
    removed_export += [k for k, v in rwx["decisions"].items() if v == "removed" and k not in removed_export]
    exp_removed = exp_counts.get("removed", 0) + rwx["counts"].get("removed", 0)  # the three exports' counts fields
    removed_src = []
    for d in SRC_DIRS:
        for p in sorted(d.glob("*.json")):
            for call in load(p)["calls"]:
                if call.get("review") and call["review"][-1]["decision"] == "removed":
                    removed_src.append((call["id"], call["review"][-1].get("note", "")))
    lines = ["# Removed items (Step 3)", "",
             f"<!-- Written by attack/scripts/step3_acceptance.py on {SESSION_DATE}; do not edit by hand. -->", ""]
    if removed_src or removed_export:
        lines += [f"- {i}: {why or 'no reason given'}" for i, why in removed_src]
        lines += [f"- {i}: removed in the overseer's export" for i in removed_export if i not in dict(removed_src)]
    else:
        lines += ["None. No call was removed in Nevil's review: the overseer's three exports of his review page count",
                  "0 removed (reference/hvac-triage-v0.1-seed-review.json, reference/hvac-triage-v0.1-variation-review.json,",
                  "reference/hvac-triage-v0.1-rework-review.json for the 4 reworked tier 3 calls), and no call in calls/src,",
                  "calls/more/src or calls/variations/src carries a 'removed' decision."]
    REMOVED.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"result: removed items: {len(removed_src)} in the source files, {len(removed_export)} in the exports; "
          f"export counts removed {exp_removed}; list written to {REMOVED}")
    if exp_removed != len(removed_export) or len(removed_src) != len(removed_export):
        fails.append("removed counts disagree between exports and source files")
    # the list as written, re-read and checked (Q14: before session 3 this part passed whenever the file existed)
    removed_all = dict(removed_src)
    removed_all.update({i: "removed in the overseer's export" for i in removed_export if i not in removed_all})
    rl = removed_list_problems(REMOVED.read_text(encoding="utf-8"), removed_all)
    removed_ok = not rl and exp_removed == len(removed_export) and len(removed_src) == len(removed_export)
    print(f"result: removed-items list re-read: {'agrees' if not rl else 'DISAGREES ' + str(rl)} with {len(removed_all)} removed")
    if rl:
        fails.append(f"removed-items list: {rl}")
    # broken cases the check must reject (so the part can fail)
    broken = [("a removed call missing from a 'None.' list", REMOVED.read_text(encoding="utf-8") if not removed_all
               else "None.\n", {"v01-3-001": "a test reason"}),
              ("a listed call with no reason", "- v01-3-001: \n", {"v01-3-001": "a test reason"}),
              ("a call listed that was not removed", "None.\n- v01-3-002: a reason\n", {})]
    rej = sum(bool(removed_list_problems(t, r)) for _, t, r in broken)
    print(f"cross-check: removed-items check rejects {rej} of {len(broken)} broken lists ({'; '.join(b[0] for b in broken)})")
    if rej != len(broken):
        fails.append("removed-items check accepts a broken list")

    # ---------------------------------------------------------------- reported beside the acceptance line
    ai = sum(i["provenance"]["ai_assisted"] is True for i in its)
    models = Counter(i["provenance"].get("ai_model") for i in its)
    print(f"result: reported, not part of acceptance: ai_assisted true on {ai} of {len(its)}; drafting model {dict(models)}")

    # ---------------------------------------------------------------- manifest
    entries = []
    for cid in sorted(items):
        p, it = items[cid]
        entries.append({"id": cid, "path": str(p), "sha256": sha_whole(p), "tier_group": it["tier_group"],
                        "language": it["language"]})
    listing = "".join(f"{e['sha256']}  {e['path']}\n" for e in entries)
    inputs = [{"role": role, "path": str(p), "sha256": sha_whole(p)} for role, p in (
        ("tier 3 word list (Nevil's reading, ask 006)", WORDS),
        ("near-duplicate check, saved output", NEAR_DUP_OUT),
        ("Nevil's seed review, overseer's export", EXPORTS[0]),
        ("Nevil's variation review, overseer's export", EXPORTS[1]),
        ("Nevil's review of the 4 reworked calls, overseer's export (ask 007)", REWORK_EXPORT),
        ("this acceptance script", Path(__file__).resolve().relative_to(Path.cwd().resolve())))]
    manifest = {
        "about": ("The 110 calls of the HVAC test set v0.1 at Step 3: each id, its item file and the file's SHA-256. "
                  "set_sha256 is the SHA-256 of the UTF-8 text with one line per item, in id order, "
                  "'<sha256>  <path>\\n' (the format sha256sum prints). tier3_word_list and acceptance_inputs pin the "
                  "word list that produces tier 3's count and the other files the acceptance check reads. Written by "
                  "attack/scripts/step3_acceptance.py; do not edit by hand."),
        "written": SESSION_DATE,
        "schema": str(SCHEMA),
        "schema_sha256": sha_whole(SCHEMA),
        "tier3_word_list": {"path": str(WORDS), "sha256": sha_whole(WORDS)},
        "acceptance_inputs": inputs,
        "count": len(entries),
        "set_sha256": hashlib.sha256(listing.encode("utf-8")).hexdigest(),
        "items": entries,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"result: manifest written to {MANIFEST}: {len(entries)} items, set_sha256 {manifest['set_sha256']}")

    # cross-check: re-read the manifest and recompute every hash by a second route
    back = load(MANIFEST)
    same = sum(sha_chunked(Path(e["path"])) == e["sha256"] for e in back["items"])
    relisted = "".join(f"{sha_chunked(Path(e['path']))}  {e['path']}\n" for e in back["items"])
    set_ok = hashlib.sha256(relisted.encode("utf-8")).hexdigest() == back["set_sha256"]
    words_ok = sha_chunked(Path(back["tier3_word_list"]["path"])) == back["tier3_word_list"]["sha256"]
    inputs_ok = sum(sha_chunked(Path(x["path"])) == x["sha256"] for x in back["acceptance_inputs"])
    print(f"cross-check: manifest re-read: {same} of {back['count']} file hashes agree by a chunked read; set hash "
          f"agrees: {set_ok}; ids in the manifest equal the item ids: {[e['id'] for e in back['items']] == sorted(items)}; "
          f"tier 3 word list hash agrees: {words_ok}; acceptance inputs {inputs_ok} of {len(back['acceptance_inputs'])}")
    print(f"result: tier 3 word list sha256 {back['tier3_word_list']['sha256']}")
    if same != len(items) or not set_ok or not words_ok or inputs_ok != len(back["acceptance_inputs"]):
        fails.append("manifest hashes disagree")

    # ---------------------------------------------------------------- verdict
    parts = {"composition table in Scope met": not any(f.startswith(("Scope", "tier 2 halves", "invalid"))
                                                       or "distinct calls" in f for f in fails),
             "near-duplicate check passes": nd_ok,
             "every item has a review entry (for its present wording)": not (no_entry or not_nevil or mismatch
                                                                             or rw_mismatch or not rw_ids_ok),
             "removed items listed with the reason": removed_ok}
    for k, v in parts.items():
        print(f"result: Step 3 acceptance, {k}: {'PASS' if v else 'FAIL'}")
    if fails:
        print("result: Step 3 acceptance: FAIL")
        for f in fails:
            print(f"FAIL: {f}")
        return 1
    print(f"result: Step 3 acceptance: PASS ({sum(parts.values())} of {len(parts)} parts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
