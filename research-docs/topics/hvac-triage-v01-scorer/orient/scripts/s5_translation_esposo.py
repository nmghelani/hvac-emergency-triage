"""A second translation defect, as the overseer read it in census part 9 (session 82; disclosed like "horno", overseer
note 39): the saved English of one Spanish reply renders "que su esposo no baje al sótano" ("your husband should not go
down to the basement", said to the caller) as "her husband should not go down". Reads the files only; writes nothing.

Readings:
- E1 a defect request: a saved translation (runs/hand-check-es-translation/translations.json) whose Spanish request
  holds "su esposo" and whose English holds "her husband". The agent speaks to the caller, so "su esposo" there is the
  caller's husband ("your husband"); "her" turns the instruction into one about a third person.
- E2 the entries showing it: every sample (H-) or census (C-) entry whose translation plan (plan.json) uses a defect
  request, with the census part of each C- entry (census-parts.json).
Cross-checks: the entries found equal the four the overseer named (C-592, C-595, C-602, C-607); the census part 9 sheet
shows "her husband" in exactly those four blocks; the Spanish requests holding "su esposo" are counted with how their
English renders it ("your husband", "her husband", other).
Nothing calls a model or the network.
Run: .venv/bin/python scripts/run_script.py research-docs/topics/hvac-triage-v01-scorer/orient/scripts/s5_translation_esposo.py
Drafted by AI (claude-opus-5-5) in the AI-RLC session of 11/11/2026 (Orient session 82); not yet reviewed by Nevil.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t412_folders as F  # noqa: E402  (RUNS)

ES = F.RUNS / "hand-check-es-translation"
HAND = F.RUNS / "hand-check"
OVERSEER = ["C-592", "C-595", "C-602", "C-607"]   # the overseer's message opening session 82
ENTRY = re.compile(r"(?m)^(?=### [CH]-[0-9]{3} \()")


def main() -> int:
    trans = json.loads((ES / "translations.json").read_text(encoding="utf-8"))
    tplan = json.loads((ES / "plan.json").read_text(encoding="utf-8"))["entries"]
    parts = json.loads((HAND / "census-parts.json").read_text(encoding="utf-8"))["parts"]
    part_of = {c: p["part"] for p in parts for c in p["entries"]}
    src = {rid: json.loads((ES / "requests" / f"{rid}.json").read_text(encoding="utf-8"))["messages"][0]["content"]
           for rid in trans}
    print(f"input: saved translations {len(trans)}; translation plan entries {len(tplan)}; census parts {len(parts)}")

    esposo = sorted(rid for rid, s in src.items() if re.search(r"\bsu esposo\b", s, re.I))
    kinds = {"your husband": [], "her husband": [], "other": []}
    for rid in esposo:
        en = trans[rid]["text"].lower()
        k = "her husband" if "her husband" in en else "your husband" if "your husband" in en else "other"
        kinds[k].append(rid)
    print(f"result: Spanish requests holding 'su esposo' {len(esposo)}; English rendering: "
          + "; ".join(f"{k} {len(v)}" for k, v in kinds.items()))
    defect = set(kinds["her husband"])
    print(f"result: defect requests (E1): {sorted(defect)}")

    shown = sorted(eid for eid, rs in tplan.items() if any(r["request_id"] in defect for r in rs))
    census = [c for c in shown if c.startswith("C-")]
    print(f"result: entries showing it (E2): {shown}; census {len(census)}, by part "
          f"{ {c: part_of.get(c) for c in census} }; sample {len(shown) - len(census)}")

    body = (HAND / "census-part-09-sheet.md").read_text(encoding="utf-8").partition("\n## Entries\n")[2]
    blocks = {re.match(r"### ([CH]-[0-9]{3})", b).group(1): b for b in ENTRY.split(body)[1:]}
    on_sheet = sorted(c for c, b in blocks.items() if "her husband" in b.lower())
    print(f"cross-check: part 9 sheet blocks showing 'her husband': {on_sheet}")
    ok = census == OVERSEER and on_sheet == OVERSEER
    print(f"cross-check: the census entries found, and the part 9 blocks, equal the overseer's four {OVERSEER}: {ok}")
    later = [c for c in census if part_of.get(c, 0) > 9]
    print(f"result: census entries showing it in a part not yet asked (10 and after): {later or 'none'}")
    print(f"\nresult: all as expected: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
