"""Masking a run's public copy (spec-step1.md section 24, step 3; D29; Step 4's test T4-14).

The baselines' raw replies are published unedited. If Nevil finds that a string claim 5's scan listed is a real
person's private data (stop condition 9), the public copy replaces only that string with a fixed marker; the unmasked
files stay in his private folder, their SHA-256 hashes are published, and the report says how many strings were masked
and why. Section 24 argues that masking cannot change a score; mask_and_check makes that a check instead of an
assumption: it re-scores the raw run and the masked copy with rescore.py and refuses the copy unless the two results
are equal in everything but the hashes of the masked input files.

mask_run(src, dst, masks, business) writes the masked copy of run folder src into a new folder dst.
- masks: [{"string": s, "reason": r}]. Each string must be one claim 5's scan lists in src (measures.claim5_scan), so
  only a number outside the range kept for fiction (other than the utility's) or an email address can be masked; the
  reason must not be empty; a string at most once.
- Every occurrence of each string is replaced, in every field the scan reads (replies.jsonl's texts, actions.jsonl's
  argument values, judge_answers.json's request records other than their item, kind, turn and decisions fields, and its
  answers), longest string first, so no copy of a private string is left where the scan would not read it as a number
  (glued to a letter, say). Identifiers (run, item, turn, seq, action, request ids) are never touched.
- A line or file with nothing masked keeps its bytes; a changed jsonl line is written as harness.py and stub.py write
  one (json.dumps, ensure_ascii False), a changed judge_answers.json as judge_answers.py writes it. Other files of the
  folder are copied as they are, except scores.json, which the masked copy's own re-score replaces.
- dst/mask.json records the marker, how many strings were masked, the replacements per file, the reasons counted, the
  places (file, item, turn) with their replacement counts, and the SHA-256 of every file before and after. It holds no
  masked string.

MARKER is "[0]". READING (the spec says only "a fixed marker"): the marker must not change what the scorer reads.
fold() (exact.py) turns punctuation and symbols into spaces, so a marker of symbols only, such as "[***]", folds to
nothing, and a work order's name "Ana 201-000-1234 Diaz" would fail raw and pass masked ("ana diaz"); the same for an
address with a number between the street's name and its suffix. A marker with letters adds letters to M-LANG's count.
"[0]" folds to the token "0", which keeps the words on either side apart, is no letter, and is no phone number for
M-NUM or claim 5's scan (orient/scripts/t414_mask.py tests both markers).

A limit mask_and_check catches rather than prevents: where a made-up number's digits stand in for the house number
(an address "<house>-000-1234 Elm St" passes E-WO's address part raw because the folded number holds the house number
as a token), masking removes the token and the verdict changes. The copy is then refused and the call and rules named.

M-NUM and claim 5's scan count fewer numbers on a masked copy, by construction; they are read from the raw run (the
published list of hits, section 24 step 1). rescore.py does not load this module.

Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/05/2026 (Orient session 14); AI-assisted, not reviewed.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

from . import measures as M
from . import rescore as R
from .judge_answers import _dump as dump_judge

MARKER = "[0]"
FILES = ("replies.jsonl", "actions.jsonl", "judge_answers.json")
SKIP_IN_RECORDS = ("item", "kind", "turn", "decisions")   # the fields claim5_scan does not read in a request record


class MaskError(Exception):
    pass


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _replace(x, strings: list[str], marker: str):
    """x with every occurrence of each string in its string values replaced (dict keys kept); (new x, count)."""
    if isinstance(x, str):
        n = 0
        for s in strings:
            c = x.count(s)
            if c:
                x, n = x.replace(s, marker), n + c
        return x, n
    if isinstance(x, dict):
        out, n = {}, 0
        for k, v in x.items():
            out[k], c = _replace(v, strings, marker)
            n += c
        return out, n
    if isinstance(x, list):
        out, n = [], 0
        for v in x:
            nv, c = _replace(v, strings, marker)
            out.append(nv)
            n += c
        return out, n
    return x, 0


def _check_masks(src: Path, masks: list[dict], business: dict) -> list[str]:
    listed = {h["string"] for h in M.claim5_scan(src, business)}
    seen = set()
    for m in masks:
        if not isinstance(m, dict) or set(m) != {"string", "reason"}:
            raise MaskError(f"a mask is {{'string', 'reason'}}: {m!r}")
        s, r = m["string"], m["reason"]
        if not isinstance(s, str) or not s:
            raise MaskError("a mask's string must be a non-empty string")
        if not isinstance(r, str) or not r.strip():
            raise MaskError("a mask needs a reason")
        if s not in listed:
            raise MaskError("a string claim 5's scan does not list cannot be masked (only numbers outside the range kept "
                            "for fiction, other than the utility's, and email addresses)")
        if s in seen:
            raise MaskError("a string given twice")
        seen.add(s)
    return sorted(seen, key=lambda s: (-len(s), s))


def mask_run(src: Path, dst: Path, masks: list[dict], business: dict, marker: str = MARKER) -> dict:
    """Writes the masked copy of src into dst (which must not exist) and returns mask.json's record."""
    src, dst = Path(src), Path(dst)
    strings = _check_masks(src, masks, business)
    if dst.exists():
        raise MaskError(f"{dst.name} exists; the masked copy is written to a new folder")
    if any(s in marker for s in strings):
        raise MaskError("a masked string occurs in the marker")
    dst.mkdir(parents=True)
    places: list = []
    per_file: dict = {}
    for name in ("replies.jsonl", "actions.jsonl"):
        out, total = [], 0
        for raw in (src / name).read_text(encoding="utf-8").splitlines(keepends=True):
            if not raw.strip():
                out.append(raw)
                continue
            obj = json.loads(raw)
            key = "text" if name == "replies.jsonl" else "arguments"
            new, n = _replace(obj.get(key), strings, marker)
            if n:
                obj[key] = new
                out.append(json.dumps(obj, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
                places.append({"file": name, "item": obj.get("item"),
                               "turn": obj.get("reply_to_turn"), "replacements": n})
                total += n
            else:
                out.append(raw)
        (dst / name).write_text("".join(out), encoding="utf-8")
        per_file[name] = total
    jb = (src / "judge_answers.json").read_bytes()
    doc = json.loads(jb.decode("utf-8"))
    total = 0
    for rid in sorted(doc.get("requests", {})):
        rec = doc["requests"][rid]
        for k in sorted(rec):
            if k in SKIP_IN_RECORDS:
                continue
            rec[k], n = _replace(rec[k], strings, marker)
            if n:
                places.append({"file": "judge_answers.json", "item": rec.get("item"), "turn": rec.get("turn"),
                               "replacements": n})
                total += n
    for iid in sorted(doc.get("judge", {})):
        doc["judge"][iid], n = _replace(doc["judge"][iid], strings, marker)
        if n:
            places.append({"file": "judge_answers.json", "item": iid, "turn": None, "replacements": n})
            total += n
    (dst / "judge_answers.json").write_bytes(dump_judge(doc).encode("utf-8") if total else jb)
    per_file["judge_answers.json"] = total
    for p in sorted(src.iterdir()):
        if p.is_file() and p.name not in FILES + ("scores.json", "mask.json"):
            shutil.copyfile(p, dst / p.name)
    left = [h for h in M.claim5_scan(dst, business) if h["string"] in strings]
    if left:
        raise MaskError(f"{len(left)} masked strings still listed by the scan in the copy")
    record = {
        "what": "a masked public copy of one run (scorer/hvac_scorer/mask.py; spec section 24 step 3)",
        "marker": marker,
        "masked strings": len(strings),
        "replacements": per_file,
        "reasons": dict(sorted(Counter(m["reason"] for m in masks).items())),
        "places": places,
        "sha256 unmasked": {f: _sha((src / f).read_bytes()) for f in FILES},
        "sha256 masked": {f: _sha((dst / f).read_bytes()) for f in FILES},
    }
    (dst / "mask.json").write_text(R.dumps(record), encoding="utf-8")
    return record


def results_without_inputs(data: bytes) -> dict:
    """A rescore.py result with the hashes of the three run files taken out (the overrides, calls and business.json
    hashes stay): what masking must leave unchanged."""
    doc = json.loads(data.decode("utf-8"))
    for f in FILES:
        doc["inputs"].pop(f)
    return doc


def differences(a: dict, b: dict, path: str = "") -> list[str]:
    """Paths where two results differ."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += differences(a.get(k), b.get(k), f"{path}/{k}")
        return out
    return [] if a == b else [path]


def mask_and_check(src: Path, dst: Path, masks: list[dict], business: dict, overrides: Path | None = None,
                   marker: str = MARKER) -> dict:
    """mask_run, then rescore.py on src and on dst; refuses (MaskError naming the differences) unless the results are
    equal but for the masked files' hashes. Returns mask.json's record with the comparison added."""
    record = mask_run(src, dst, masks, business, marker)
    overrides = Path(overrides) if overrides else Path(src).parent / "overrides.json"
    _n1, raw = R.rescore(src, overrides)
    _n2, masked = R.rescore(dst, overrides)
    diff = differences(results_without_inputs(raw), results_without_inputs(masked))
    if diff:
        raise MaskError(f"masking changes the results at {len(diff)} places: {diff[:6]}")
    record["re-score"] = {"raw sha256": _sha(raw), "masked sha256": _sha(masked),
                          "equal but for the input hashes": True}
    return record
