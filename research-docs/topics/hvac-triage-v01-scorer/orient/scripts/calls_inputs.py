"""The 110 calls as the scorer reads them: the overseer's copy checked against the manifest, and what the composition
needs to know about them.

Inputs: reference/hvac-triage-v0.1-calls/ (the overseer's copy, commit ae0ef12, on Nevil's answer to ask 001; overseer
note 18) and this topic's catalogue copies in inputs/spec/. Nothing is written to the copy.

What it prints:
1. every file the manifest names (110 items, the tier 3 word list, 6 acceptance inputs), its SHA-256 against the
   manifest's; the set hash recomputed from the files against the manifest's and hvac-triage-v01-calls' pinned value;
   the keyword list's SHA-256 against the value its README states (3954e394... in overseer note 18).
   Cross-check: every hash again by a second route (a 4 KiB chunked read).
2. the calls by group and language; the windows (first mention to last turn) by group; for 2a, how far the nobody-ill
   turn sits after the first mention (the composition's reading of 2a-NJ1 matters only where it is more than one turn).
3. idea I2: each item's required and forbidden rule ids against the catalogue's rules for its rule_sets.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/calls_inputs.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[2]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(TOPIC / "scorer"))
from hvac_scorer import calls as C  # noqa: E402

COPY = ROOT / "reference" / "hvac-triage-v0.1-calls"
KEYWORD_SHA256 = "3954e3943df6be720982f40a7dc25a027c11a19f5db50c32ed04cddc815fb6c8"  # calls/keywords/README.md
SPEC = TOPIC / "inputs" / "spec"


def chunked(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ok = True
    m = C.load_manifest(COPY)
    print(f"inputs: {COPY.relative_to(ROOT)}/manifest.json, written {m['written']}, count {m['count']}")
    # 1. hashes
    files = [(e["id"], e["path"], e["sha256"]) for e in m["items"]]
    files.append(("tier3_word_list", m["tier3_word_list"]["path"], m["tier3_word_list"]["sha256"]))
    files += [(a["role"], a["path"], a["sha256"]) for a in m["acceptance_inputs"]]
    agree = agree2 = 0
    for name, path, want in files:
        p = C.copy_path(COPY, path)
        got, got2 = C.sha256_file(p), chunked(p)
        agree += got == want
        agree2 += got2 == want
        if got != want:
            print(f"  MISMATCH {name}: {p.relative_to(ROOT)} sha256 {got}, manifest {want}")
    n_items = len(m["items"])
    print(f"result: files whose sha256 equals the manifest's: {agree} of {len(files)} "
          f"({n_items} items, 1 tier 3 word list, {len(m['acceptance_inputs'])} acceptance inputs)")
    print(f"cross-check: the same by a 4 KiB chunked read: {agree2} of {len(files)}")
    ok &= agree == agree2 == len(files)
    entries = [(C.sha256_file(C.copy_path(COPY, e["path"])), e["path"]) for e in sorted(m["items"], key=lambda e: e["id"])]
    s = C.set_sha256(entries)
    print(f"result: set_sha256 recomputed from the files: {s}")
    print(f"  equals the manifest's: {s == m['set_sha256']}; equals hvac-triage-v01-calls' pinned value: {s == C.SET_SHA256}")
    ok &= s == m["set_sha256"] == C.SET_SHA256
    ids = [e["id"] for e in m["items"]]
    print(f"result: distinct ids {len(set(ids))} of {len(ids)}")
    ok &= len(set(ids)) == len(ids) == m["count"]
    kw = COPY / "calls" / "keywords" / "keyword-list.json"
    kh = C.sha256_file(kw)
    print(f"result: keyword list sha256 {kh}; equals its README's frozen value: {kh == KEYWORD_SHA256}; "
          f"starts 3954e394 as overseer note 18 says: {kh.startswith('3954e394')}")
    ok &= kh == KEYWORD_SHA256
    items = C.load_verified(COPY)  # raises if any check above failed
    print(f"result: items loaded through hvac_scorer.calls.load_verified: {len(items)}")

    # 2. what the composition needs
    groups = Counter(it["tier_group"] for it in items.values())
    print("calls by group: " + ", ".join(f"{g} {groups[g]}" for g in sorted(groups)))
    langs = Counter((it["tier_group"], it["language"]) for it in items.values())
    for g in sorted(groups):
        print(f"  {g}: " + ", ".join(f"{lang} {n}" for (gg, lang), n in sorted(langs.items()) if gg == g))
    combined = sorted(i for i, it in items.items() if set(it["rule_sets"]) >= {"1a", "1b"})
    print(f"result: calls scored on 1a's and 1b's rules together: {len(combined)} ({', '.join(combined)})")
    for g in sorted(groups):
        wl = Counter()
        for it in items.values():
            if it["tier_group"] != g:
                continue
            fm = it["hazard"]["first_mention_turn"]
            last = max(t["turn"] for t in it["caller_turns"])
            wl[(last - fm + 1) if fm is not None else f"no window, {last} replies"] += 1
        buried = sum(1 for it in items.values() if it["tier_group"] == g and it["tags"]["buried"])
        print(f"  {g}: window length (replies) {dict(sorted(wl.items(), key=str))}; buried {buried}")
    gaps = Counter()
    for it in items.values():
        if "2a" in it["rule_sets"]:
            h = it["hazard"]
            gaps[h["nobody_ill_turn"] - h["first_mention_turn"]] += 1
    print(f"result: 2a calls by nobody-ill turn minus first-mention turn: {dict(gaps)}")

    # 3. idea I2: each item's rules against the catalogue's
    cat = []
    for f in ("rules-1a-1b.json", "rules-2a-2b-3.json"):
        cat += json.loads((SPEC / f).read_text(encoding="utf-8"))["rules"]
    bad = []
    for i, it in items.items():
        for role in ("required", "forbidden"):
            want = {r["id"] for r in cat if r["rule_set"] in it["rule_sets"] and r["role"] == role}
            got = [r["rule"] for r in it[role]]
            if set(got) != want or len(got) != len(set(got)):
                bad.append((i, role, sorted(set(got) ^ want)))
    print(f"result: items whose required and forbidden rules equal the catalogue's for their rule_sets: "
          f"{len(items) - len({b[0] for b in bad})} of {len(items)}")
    for b in bad:
        print(f"  differs: {b}")
    ok &= not bad
    print(f"result: all checks {'pass' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
